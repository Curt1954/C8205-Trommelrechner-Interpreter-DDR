# -*- coding: utf-8 -*-
"""Pruefungen der Signalschnittstelle des GRAFIK-Pults fuer den Bedien-Commander (grafik_pultport.py PP-001, --PULTPORT).
Quelle der Sollwerte: Bedien-Commander/Dokumentation/C8205_Bedien-Commander_Beschreibung.md, Abschnitt 11.5 (Protokolltabelle) und 11.6.
Ohne Tkinter und ohne den Ordner pult/ (Ersatz-Manifest in einem Temp-Ordner: PultSteuerung liest beim Anlegen nur pult_manifest.json).
Echter Rechner (c8205_grafik.Rechner im Rechner-Thread wie im Fensterbetrieb), echte Sockets auf 127.0.0.1 (Port 0 = freier Port).
Aufruf: python3 -I testscripte/grafik_pultport_tests.py
Sperren: das Netz laeuft ohne Hochlauf-Verzoegerung (hochlauf_s = auslauf_s = 0), tick() ruft der Test selbst auf."""
import json, os, shutil, socket, subprocess, sys, tempfile, threading, time, unittest, unittest.mock
HIER = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.dirname(HIER)
sys.path.insert(0, PROJ); sys.path.insert(0, os.path.join(PROJ, 'grafik-interpreter-module'))
import c8205_grafik as G
from grafik_trommel import GrafikTrommel
from grafik_pult import PultSteuerung, AUS, HOCHLAUF, BETRIEB, AUSLAUF, ENDE
from grafik_virtuellpult import ersatz_ordner
import grafik_pultport as GP
from grafik_pultport import (PultSchnittstelle, MeldeFlags, art_aus_grund, FLAG_LAMPEN, ZUSTANDSELEMENTE, ELEMENTE_MIT_ZUSTAND, HOST)

WARTE = 5.0         # Obergrenze je Warten auf ein Signal (Sekunden); ein Fehlschlag kostet so hoechstens diese Zeit


def _z(adr, op):
    return (adr << 9) | op


# Mini-Programm 1 (Schleife): Transport 0100 -> AC, Transport 0101 -> AC, Sprung 0003, AC -> 0100, Sprung 0000
SCHLEIFE = {0o0000: _z(0o0100, 0o211), 0o0001: _z(0o0101, 0o211), 0o0002: _z(0o0003, 0o000), 0o0003: _z(0o0100, 0o240),
            0o0004: _z(0o0000, 0o000), 0o0100: 0o1234, 0o0101: 0o4321}
# Mini-Programm 2 (unbedingter Stopp): Transport 0100 -> AC, dann Stopp-Befehl 020 (Handbuch 4.1: 020 haelt)
STOPP = {0o0000: _z(0o0100, 0o211), 0o0001: _z(0o0000, 0o020), 0o0100: 0o1234}


def _trommel(zellen):
    d = tempfile.mkdtemp(); p = os.path.join(d, 'trommel.txt')
    with open(p, 'w') as f:
        for a in range(4096):
            f.write(f'{a:04o}: {zellen.get(a, 0):011o}\n')
    return d, p


class Client:
    """Der Commander: liest die Zeilen des Ports in einem Thread (Liste aller Signale in der Reihenfolge des Empfangs)."""
    def __init__(self, port):
        self.s = socket.create_connection((HOST, port), timeout=WARTE)
        self.zeilen = []
        self.roh = []
        self.cv = threading.Condition()
        self.ende = False
        threading.Thread(target=self._lesen, daemon=True).start()

    def _lesen(self):
        try:
            with self.s.makefile('rb') as f:
                for roh in f:
                    with self.cv:
                        self.roh.append(roh)
                        self.zeilen.append(json.loads(roh.decode('utf-8')))
                        self.cv.notify_all()
        except (OSError, ValueError):
            pass
        with self.cv:
            self.ende = True
            self.cv.notify_all()

    def sende(self, **d):
        self.s.sendall((json.dumps(d) + '\n').encode('utf-8'))

    def warte(self, pred, ab=0, t=WARTE):
        """Erstes Signal ab Index ab, fuer das pred wahr ist: (Index, Signal) oder (None, None)."""
        ende = time.monotonic() + t
        with self.cv:
            while True:
                for i in range(ab, len(self.zeilen)):
                    if pred(self.zeilen[i]):
                        return i, self.zeilen[i]
                rest = ende - time.monotonic()
                if rest <= 0 or self.ende:
                    return None, None
                self.cv.wait(rest)

    def schluss(self):
        try:
            self.s.shutdown(socket.SHUT_RDWR)      # der Lese-Thread haelt ein makefile auf dem Socket: close() allein schliesst die Verbindung dann nicht wirklich
        except OSError:
            pass
        try:
            self.s.close()
        except OSError:
            pass


class Basis(unittest.TestCase):
    PROGRAMM = SCHLEIFE

    def setUp(self):
        self.pd = ersatz_ordner()                   # Ersatz-Manifest zentral in grafik_virtuellpult.py (nicht doppelt pflegen)
        self.td, tp = _trommel(self.PROGRAMM)
        self.tr = GrafikTrommel(tp)
        self.r = G.Rechner(G.lade_graph(os.path.join(PROJ, 'markdown-dateien')), self.tr, pult_modus=True)
        self.stop = threading.Event()
        self.st = PultSteuerung(self.pd, self.r, hochlauf_s=0.0, auslauf_s=0.0, tastenzeit_s=0.0)
        self.st.bei_betrieb = self._bei_betrieb
        self.st.bei_ende = lambda: (self.stop.set(), self.r.abbrechen())
        self.schn = PultSchnittstelle(self.st, self.r, 0)
        self.schn.oeffnen(); self.schn.einhaengen()
        self.port = self.schn.port.port
        self.clients = []

        def aufraeumen():
            for c in self.clients:
                c.schluss()
            self.stop.set()
            self.schn.schliessen()
            self.tr.schliessen()
            shutil.rmtree(self.pd, ignore_errors=True); shutil.rmtree(self.td, ignore_errors=True)
        self.addCleanup(aufraeumen)

    def _bei_betrieb(self):
        r = self.r
        r.taste('H'); r.taste('SW=0')                # wie pult_betrieb: Startstellung H und T
        r.thread_modus = True
        threading.Thread(target=G.rechner_schleife, args=(r, self.stop), name='rechner', daemon=True).start()

    def commander(self):
        c = Client(self.port)
        self.clients.append(c)
        return c

    def betrieb(self):
        """Netz ein bis Betrieb (ohne Commander)."""
        self.st.netz_klick(time.monotonic())
        self.st.tick(time.monotonic() + 1)
        self.assertEqual(self.st.netz, BETRIEB)

    def erwarte(self, c, pred, ab=0, was=''):
        i, z = c.warte(pred, ab)
        self.assertIsNotNone(z, f'Signal nicht gekommen: {was}\nbisher: {c.zeilen[ab:]}')
        return i, z

    def stille(self, c, ab, t=0.3):
        """Es kommt in t Sekunden nichts mehr ab Index ab."""
        time.sleep(t)
        self.assertEqual(c.zeilen[ab:], [], 'unerwartete Signale')


def sig(name, **kw):
    return lambda z: z.get('signal') == name and all(z.get(k) == v for k, v in kw.items())


class Transport(Basis):
    def test_gesamtzustand_beim_verbinden(self):
        """AF-03: beim Verbinden kommt von selbst gesamtzustand (folge 1); Felder wie 9.1; Netz aus: nur NETZ bedienbar."""
        c = self.commander()
        _, z = self.erwarte(c, sig('gesamtzustand'), was='gesamtzustand')
        self.assertEqual(z['folge'], 1)
        self.assertIsInstance(z['zeit'], float)
        self.assertEqual((z['netz'], z['lauf'], z['halt']), ('aus', False, None))
        self.assertEqual(sorted(z['bedienbar']), sorted(ELEMENTE_MIT_ZUSTAND))
        self.assertEqual([k for k, v in z['bedienbar'].items() if v], ['NETZ'])
        self.assertEqual(sorted(z['stellung']), sorted(ZUSTANDSELEMENTE))
        self.assertEqual({k for k, v in z['stellung'].items() if v}, {'H', 'T', 'K0'})
        self.assertEqual(sorted(z['lampen']), sorted(FLAG_LAMPEN))
        self.assertFalse(any(z['lampen'].values()))

    def test_zeilenformat(self):
        """JSON-Zeile, UTF-8, LF, folge aufsteigend ab 1 ohne Luecke, zeit nicht fallend."""
        c = self.commander()
        self.erwarte(c, sig('gesamtzustand'))
        self.st.netz_klick(time.monotonic()); self.st.tick(time.monotonic() + 1)
        self.erwarte(c, sig('netz', zustand='betrieb'))
        self.assertTrue(all(r.endswith(b'\n') and not r.endswith(b'\r\n') for r in c.roh))
        folgen = [z['folge'] for z in c.zeilen]
        self.assertEqual(folgen, list(range(1, len(folgen) + 1)))
        zeiten = [z['zeit'] for z in c.zeilen]
        self.assertEqual(zeiten, sorted(zeiten))

    def test_zweite_verbindung_abgewiesen(self):
        """Genau ein Commander: die zweite Verbindung wird geschlossen, der erste bleibt unberuehrt."""
        c1 = self.commander()
        self.erwarte(c1, sig('gesamtzustand'))
        c2 = self.commander()
        for _ in range(100):
            if c2.ende:
                break
            time.sleep(0.05)
        self.assertTrue(c2.ende, 'zweite Verbindung wurde nicht geschlossen')
        self.assertEqual(c2.zeilen, [])
        self.assertEqual(self.schn.port.abgewiesen, 1)
        self.assertFalse(c1.ende)

    def test_ohne_commander_nichts_aufgehoben(self):
        """AL-08: ohne Verbindung wird nichts aufgehoben; nach dem Verbinden steht nur der Gesamtzustand (der den neuen Stand nennt)."""
        self.betrieb()
        c = self.commander()
        i, z = self.erwarte(c, sig('gesamtzustand'))
        self.assertEqual(i, 0)
        self.assertEqual(z['netz'], 'betrieb')
        self.assertEqual(len(c.zeilen), 1)

    def test_neu_verbinden(self):
        """Trennen und neu Verbinden aendert am Pult nichts; der neue Commander bekommt wieder den Gesamtzustand."""
        c1 = self.commander()
        self.erwarte(c1, sig('gesamtzustand'))
        c1.schluss()
        for _ in range(100):
            if not self.schn.port.verbunden():
                break
            time.sleep(0.05)
        self.assertFalse(self.schn.port.verbunden())
        c2 = self.commander()
        _, z = self.erwarte(c2, sig('gesamtzustand'))
        self.assertEqual(z['folge'], 2)           # die Zaehlung geht weiter (kein Neubeginn), jede Zeile des Pults hat eine eigene Nummer

    def test_unbekanntes_und_kaputtes_ohne_antwort(self):
        """AL-08: kaputte Zeile, unbekanntes Signal, unbekanntes Element, Abfrage nach Klick-Taste: keine Antwort, keine Abweisung, Verbindung bleibt."""
        c = self.commander()
        self.erwarte(c, sig('gesamtzustand'))
        n = len(c.zeilen)
        c.s.sendall(b'das ist kein json\n')
        c.sende(signal='gibtsnicht')
        c.sende(signal='klicken', element='XYZ')
        c.sende(signal='frage_element', element='E')               # Klick-Taste: kein Zustand
        c.sende(signal='frage_element', element='K1', lampe='E')    # genau eines von beiden
        c.sende(signal='frage_element', lampe='GIBTSNICHT')
        self.stille(c, n)
        c.sende(signal='frage_gesamt')
        self.erwarte(c, sig('gesamtzustand'), ab=n, was='Verbindung lebt noch')


class Netz(Basis):
    def test_netz_ein_und_aus(self):
        """AS-01, ZS-01: netz_ein (wirkt) vor netz hochlauf; im Betrieb netz betrieb und bedienbar; netz_aus, netz auslauf."""
        c = self.commander()
        self.erwarte(c, sig('gesamtzustand'))
        c.sende(signal='netz_schalten', ein=True)
        i, _ = self.erwarte(c, sig('netz_ein', wirkt=True))
        j, _ = self.erwarte(c, sig('netz', zustand='hochlauf'), ab=i)
        self.assertLess(i, j)
        self.assertEqual(self.st.netz, HOCHLAUF)
        self.st.tick(time.monotonic() + 1)
        k, _ = self.erwarte(c, sig('netz', zustand='betrieb'), ab=j)
        _, b = self.erwarte(c, sig('bedienbar'), ab=k)
        self.assertTrue(all(b['elemente'].values()))
        n = len(c.zeilen)
        c.sende(signal='netz_schalten', ein=False)
        i, _ = self.erwarte(c, sig('netz_aus', wirkt=True), ab=n)
        self.erwarte(c, sig('netz', zustand='auslauf'), ab=i)
        _, b = self.erwarte(c, sig('bedienbar'), ab=i)
        self.assertFalse(any(b['elemente'].values()))
        self.assertEqual(self.st.netz, AUSLAUF)

    def test_netz_schon_in_stellung_und_auslauf(self):
        """netz_schalten ein bei schon eingeschaltetem Netz: netz_ein wirkt false, grund schon_in_stellung. Im Auslauf: grund auslauf."""
        c = self.commander()
        self.erwarte(c, sig('gesamtzustand'))
        c.sende(signal='netz_schalten', ein=False)         # Netz ist aus: netz_aus ohne Wirkung
        self.erwarte(c, sig('netz_aus', wirkt=False, grund='schon_in_stellung'))
        self.betrieb()
        n = len(c.zeilen)
        c.sende(signal='netz_schalten', ein=True)
        self.erwarte(c, sig('netz_ein', wirkt=False, grund='schon_in_stellung'), ab=n)
        c.sende(signal='klicken', element='NETZ')          # Netz aus
        self.erwarte(c, sig('netz', zustand='auslauf'), ab=n)
        n = len(c.zeilen)
        c.sende(signal='klicken', element='NETZ')          # Auslauf: kein Element nimmt Klicks an
        self.erwarte(c, sig('netz_ein', wirkt=False, grund='auslauf'), ab=n)

    def test_netz_ausserhalb_des_betriebs_gruende(self):
        """AS-03: im Netz aus 'rechner_aus', im Hochlauf 'hochlauf' (nur der Netzschalter nimmt Klicks an)."""
        c = self.commander()
        self.erwarte(c, sig('gesamtzustand'))
        c.sende(signal='klicken', element='K1')
        self.erwarte(c, sig('taste_gedrueckt', element='K1', wirkt=False, grund='rechner_aus'))
        n = len(c.zeilen)
        c.sende(signal='netz_schalten', ein=True)
        self.erwarte(c, sig('netz', zustand='hochlauf'), ab=n)
        n = len(c.zeilen)
        c.sende(signal='klicken', element='SP')
        self.erwarte(c, sig('taste_gedrueckt', element='SP', wirkt=False, grund='hochlauf'), ab=n)


class Tasten(Basis):
    def setUp(self):
        super().setUp()
        self.c = self.commander()
        self.erwarte(self.c, sig('gesamtzustand'))
        self.betrieb()
        self.erwarte(self.c, sig('bedienbar'))
        self.n = len(self.c.zeilen)

    def klick(self, el):
        n = len(self.c.zeilen)
        self.c.sende(signal='klicken', element=el)
        return n

    def keine_tastensignale(self, n, t=0.4):
        """Kein taste_gedrueckt und keine stellung ab Index n (lampen und lauf kommen vom Rechner-Thread, der die Tasten spaeter ausfuehrt)."""
        time.sleep(t)
        z = [x for x in self.c.zeilen[n:] if x.get('signal') in ('taste_gedrueckt', 'stellung')]
        self.assertEqual(z, [], 'unerwartete Pult-Signale')

    def test_selektor_wirkt_und_stellung(self):
        """AS-03 wirkt true, danach stellung (ein true); noch einmal klicken loest (ein false)."""
        n = self.klick('SP')
        i, _ = self.erwarte(self.c, sig('taste_gedrueckt', element='SP', wirkt=True), ab=n)
        self.erwarte(self.c, sig('stellung', element='SP', ein=True), ab=i)
        self.assertIn('SP', self.st.rastet)
        n = self.klick('SP')
        i, _ = self.erwarte(self.c, sig('taste_gedrueckt', element='SP', wirkt=True), ab=n)
        self.erwarte(self.c, sig('stellung', element='SP', ein=False), ab=i)

    def test_kanaltaste_zuerst_geloest_dann_eingerastet(self):
        """Regel zu stellung: bei wechselseitigen Tasten zuerst das gelöste Element (false), dann das eingerastete (true)."""
        n = self.klick('K1')
        i, _ = self.erwarte(self.c, sig('stellung', element='K0', ein=False), ab=n)
        j, _ = self.erwarte(self.c, sig('stellung', element='K1', ein=True), ab=n)
        self.assertLess(i, j)
        a, _ = self.erwarte(self.c, sig('taste_gedrueckt', element='K1', wirkt=True), ab=n)
        self.assertLess(a, i)                                # erst das Aktionssignal, dann die Zustandssignale

    def test_schon_in_stellung(self):
        n = self.klick('H')
        self.erwarte(self.c, sig('taste_gedrueckt', element='H', wirkt=False, grund='schon_in_stellung'), ab=n)
        n = self.klick('K0')
        self.erwarte(self.c, sig('taste_gedrueckt', element='K0', wirkt=False, grund='schon_in_stellung'), ab=n)

    def test_bei_R_gesperrt_und_bedienbar(self):
        """Stellung R: T und SW gesperrt (grund bei_R_gesperrt), bedienbar false fuer T und SW; zurueck auf H gibt sie frei."""
        n = self.klick('R')
        i, _ = self.erwarte(self.c, sig('taste_gedrueckt', element='R', wirkt=True), ab=n)
        _, b = self.erwarte(self.c, sig('bedienbar'), ab=i)
        self.assertFalse(b['elemente']['T']); self.assertFalse(b['elemente']['SW']); self.assertTrue(b['elemente']['SP'])
        n = self.klick('T')
        self.erwarte(self.c, sig('taste_gedrueckt', element='T', wirkt=False, grund='bei_R_gesperrt'), ab=n)
        n = self.klick('H')
        i, _ = self.erwarte(self.c, sig('taste_gedrueckt', element='H', wirkt=True), ab=n)
        _, b = self.erwarte(self.c, sig('bedienbar'), ab=i)
        self.assertTrue(b['elemente']['T'] and b['elemente']['SW'])

    def test_R_bei_M_gehalten(self):
        """9.3, 9.7: druecken M haelt M wie Umschalt+Klick; R ist dann gesperrt (R_bei_M_gehalten); nach loslassen M wirkt R. Zu M kommt nichts."""
        n = len(self.c.zeilen)
        self.c.sende(signal='druecken', element='M')
        for _ in range(100):
            if 'M' in self.st.halter:
                break
            time.sleep(0.02)
        self.assertIn('M', self.st.halter)
        n = self.klick('R')
        self.erwarte(self.c, sig('taste_gedrueckt', element='R', wirkt=False, grund='R_bei_M_gehalten'), ab=n)
        n = len(self.c.zeilen)
        self.c.sende(signal='loslassen', element='M')
        for _ in range(100):
            if 'M' not in self.st.halter:
                break
            time.sleep(0.02)
        self.assertNotIn('M', self.st.halter)
        n = self.klick('R')
        self.erwarte(self.c, sig('taste_gedrueckt', element='R', wirkt=True), ab=n)
        self.assertFalse(any(z.get('element') == 'M' for z in self.c.zeilen), 'zu M darf nichts gemeldet werden (9.7)')

    def test_klicktasten_ohne_meldung(self):
        """9.7: zu Klick-Tasten (G, E, UE, ST, Ziffern) kommt weder taste_gedrueckt noch sonst eine Meldung mit dem Element."""
        n = len(self.c.zeilen)
        for el in ('G', 'UE', 'ST', '5'):
            self.c.sende(signal='klicken', element=el)
        time.sleep(0.5)
        self.assertFalse(any(z.get('signal') == 'taste_gedrueckt' for z in self.c.zeilen[n:]), self.c.zeilen[n:])

    def test_setze(self):
        """EI-06: setze bringt den Zielzustand; steht das Element schon so, geschieht nichts (keine Meldung)."""
        n = len(self.c.zeilen)
        self.c.sende(signal='setze', element='H', ein=True)         # steht schon auf H
        self.keine_tastensignale(n)
        self.c.sende(signal='setze', element='R', ein=True)
        self.erwarte(self.c, sig('taste_gedrueckt', element='R', wirkt=True), ab=n)
        self.assertIn('R', self.st.rastet)
        n = len(self.c.zeilen)
        self.c.sende(signal='setze', element='R', ein=False)        # ein false = die andere Stellung (H)
        self.erwarte(self.c, sig('taste_gedrueckt', element='H', wirkt=True), ab=n)
        self.assertIn('H', self.st.rastet)
        n = len(self.c.zeilen)
        self.c.sende(signal='setze', element='K2', ein=True)
        self.erwarte(self.c, sig('stellung', element='K2', ein=True), ab=n)
        n = len(self.c.zeilen)
        self.c.sende(signal='setze', element='K2', ein=False)       # Kanaltaste laesst sich nur anwaehlen, nicht loesen
        self.keine_tastensignale(n)


class Abfragen(Basis):
    def test_frage_gesamt_und_element(self):
        c = self.commander()
        self.erwarte(c, sig('gesamtzustand'))
        self.betrieb()
        self.erwarte(c, sig('bedienbar'))
        n = len(c.zeilen)
        c.sende(signal='frage_gesamt')
        _, z = self.erwarte(c, sig('gesamtzustand'), ab=n)
        self.assertEqual((z['netz'], z['lauf']), ('betrieb', False))
        self.assertEqual(z['halt'], {'art': 'sonstig'})                      # Annahme (c): nach dem Hochlauf nennt gesamtzustand halt sonstig
        self.assertTrue(all(z['bedienbar'].values()))
        n = len(c.zeilen)
        c.sende(signal='frage_element', element='NETZ')
        _, e = self.erwarte(c, sig('elementzustand', element='NETZ'), ab=n)
        self.assertEqual((e['zustand'], e['bedienbar']), ('betrieb', True))
        c.sende(signal='frage_element', element='K0')
        _, e = self.erwarte(c, sig('elementzustand', element='K0'), ab=n)
        self.assertEqual((e['ein'], e['bedienbar']), (True, True))
        c.sende(signal='frage_element', lampe='FE')
        _, e = self.erwarte(c, sig('elementzustand', lampe='FE'), ab=n)
        self.assertEqual(e['ein'], False)
        self.assertNotIn('element', e)


class Lampen(Basis):
    def test_lampenwechsel(self):
        """ZS-06: jeder Wechsel einer Flag-Lampe ein Signal, aus dem Wechsel der Flags (nicht aus der gemittelten Anzeige); gleicher Wert: nichts."""
        c = self.commander()
        self.erwarte(c, sig('gesamtzustand'))
        self.assertIsInstance(self.r.m.fl, MeldeFlags)
        n = len(c.zeilen)
        self.r.m.fl['FE'] = 1
        self.erwarte(c, sig('lampen', lampe='FE', ein=True), ab=n)
        n = len(c.zeilen)
        self.r.m.fl['FE'] = 1
        self.r.m.fl['V1'] = 1                                    # keine Lampe des Pults (ZS-06 nennt 12 Lampen): nichts
        self.stille(c, n)
        self.r.m.fl['FE'] = 0
        self.erwarte(c, sig('lampen', lampe='FE', ein=False), ab=n)


class OhnePort(unittest.TestCase):
    def test_ohne_port_einfaches_dict(self):
        """AL-02: ohne --PULTPORT bleibt m.fl ein einfaches dict, der Rechner hat keine Schnittstelle, das Pult auch nicht."""
        d, p = _trommel(SCHLEIFE)
        tr = GrafikTrommel(p)
        try:
            r = G.Rechner(G.lade_graph(os.path.join(PROJ, 'markdown-dateien')), tr, pult_modus=True)
            self.assertIs(type(r.m.fl), dict)
            self.assertIsNone(r.schnittstelle)
            pd = ersatz_ordner()
            try:
                st = PultSteuerung(pd, r, hochlauf_s=0.0, auslauf_s=0.0)
                self.assertIsNone(st.schnittstelle)
                st.netz_klick(time.monotonic()); st.tick(time.monotonic() + 1)
                self.assertEqual(st.netz, BETRIEB)
            finally:
                shutil.rmtree(pd, ignore_errors=True)
        finally:
            tr.schliessen(); shutil.rmtree(d, ignore_errors=True)


class HaltArt(unittest.TestCase):
    def test_art_aus_grund(self):
        """ZS-03: Zuordnung des Haltgrunds des Interpreters zur Halt-Art."""
        self.assertEqual(art_aus_grund('Unbedingter Stop (020)'), 'us')
        self.assertEqual(art_aus_grund('Bedingter Stop (BS)'), 'bs')
        self.assertEqual(art_aus_grund('Halt wegen Ueberlauf'), 'ueberlauf')
        self.assertEqual(art_aus_grund('Fehler bei Eingabe (FE)'), 'fehler_eingabe')
        self.assertEqual(art_aus_grund('Lochbandleser am Ende'), 'eingabe_halt')
        self.assertEqual(art_aus_grund('Taste H'), 'sonstig')
        self.assertEqual(art_aus_grund(''), 'sonstig')
        self.assertEqual(art_aus_grund(None), 'sonstig')


class LaufBasis(Basis):
    """Echter Lauf im Rechner-Thread: Start mit G und R, Halt mit H oder durch den Stopp-Befehl."""

    def setUp(self):
        super().setUp()
        self.c = self.commander()
        self.erwarte(self.c, sig('gesamtzustand'))
        self.betrieb()
        self.erwarte(self.c, sig('bedienbar'))


class LaufUndHalt(LaufBasis):
    PROGRAMM = SCHLEIFE

    def test_lauf_und_halt_mit_H(self):
        """ZS-02, ZS-03: R startet (lauf true), H haelt: zuerst lauf false, dann halt (sonstig)."""
        n = len(self.c.zeilen)
        self.c.sende(signal='klicken', element='G')
        self.c.sende(signal='klicken', element='R')
        i, _ = self.erwarte(self.c, sig('lauf', laeuft=True), ab=n, was='lauf true')
        self.c.sende(signal='klicken', element='H')
        j, _ = self.erwarte(self.c, sig('lauf', laeuft=False), ab=i, was='lauf false')
        k, h = self.erwarte(self.c, sig('halt'), ab=j, was='halt')
        self.assertEqual(h['art'], 'sonstig')
        self.assertNotIn('adresse', h)
        self.assertLess(j, k)
        self.assertTrue(any(z.get('signal') == 'lauf' for z in self.c.zeilen[n:]))
        n2 = len(self.c.zeilen)
        self.c.sende(signal='frage_gesamt')
        _, z = self.erwarte(self.c, sig('gesamtzustand'), ab=n2)
        self.assertEqual((z['lauf'], z['halt']), (False, {'art': 'sonstig'}))


class StoppBefehl(LaufBasis):
    PROGRAMM = STOPP

    def test_unbedingter_stopp(self):
        """Stopp-Befehl 020: lauf false, dann halt us; die Lampe US wechselt auf true (ZS-06)."""
        n = len(self.c.zeilen)
        self.c.sende(signal='klicken', element='G')
        self.c.sende(signal='klicken', element='R')
        i, _ = self.erwarte(self.c, sig('lauf', laeuft=True), ab=n)
        j, _ = self.erwarte(self.c, sig('lauf', laeuft=False), ab=i)
        k, h = self.erwarte(self.c, sig('halt'), ab=j)
        self.assertEqual(h['art'], 'us', self.c.zeilen[n:])
        self.erwarte(self.c, sig('lampen', lampe='US', ein=True), ab=n, was='Lampe US')


# Mini-Programm 4 (Messung, PP-006): wie der Sofortbefehl 1 0 <adr> .: 0000 springt auf PX (7755), PX springt auf 0100 (Programmstart), dort ein
# Transportbefehl und der Stopp 020 auf 0101. Gezaehlt werden 2 Befehle (0100, 0101). MESS_KEIN_SPRUNG: PX ist kein Sprung, PX1 (7756) haelt.
MESS_SPRUNG = {0o0000: _z(0o7755, 0o000), 0o7755: _z(0o0100, 0o000), 0o0100: _z(0o0200, 0o211), 0o0101: _z(0o0000, 0o020), 0o0200: 0o1234}
MESS_KEIN_SPRUNG = {0o0000: _z(0o7755, 0o000), 0o7755: _z(0o0200, 0o211), 0o7756: _z(0o0000, 0o020), 0o0200: 0o1234}


class Messung(LaufBasis):
    """PP-006: Geschwindigkeitsmessung nur nach messung_scharf, nur bei einem Sprung auf PX, Meldung messung beim Ende des Laufs."""
    PROGRAMM = MESS_SPRUNG

    def starte(self):
        n = len(self.c.zeilen)
        self.c.sende(signal='klicken', element='G')
        self.c.sende(signal='klicken', element='R')
        self.erwarte(self.c, sig('halt', art='us'), ab=n, was='Halt am Ende des Laufs')
        return n

    def test_messung_nach_scharf(self):
        """Mit messung_scharf: ab 0100, 2 Befehle, Ende us; trommelzeit_s nur mit Zeitmodell echt oder schnell, sonst null (Wanduhr zaehlt)."""
        self.c.sende(signal='messung_scharf')
        n = self.starte()
        _, m = self.erwarte(self.c, sig('messung'), ab=n, was='messung')
        self.assertEqual((m['ab'], m['befehle'], m['ende']), ('0100', 2, 'us'), m)
        self.assertGreaterEqual(m['wanduhr_s'], 0)
        if m['zeitmodell'] == 'alt':
            self.assertIsNone(m['trommelzeit_s'], m)
        else:
            self.assertGreater(m['trommelzeit_s'], 0, m)

    def test_ohne_scharf_keine_messung(self):
        """Start ohne messung_scharf (Baustein-POSTCOMMAND, Band mit Sofortbefehl): keine Meldung messung."""
        n = self.starte()
        time.sleep(0.3)
        self.assertFalse(any(z.get('signal') == 'messung' for z in self.c.zeilen[n:]), self.c.zeilen[n:])

    def test_haken_nur_waehrend_der_messung(self):
        """AL-02: ohne Messung kein Haken an Anweisung 005; nach messung_scharf haengt er, nach dem Ergebnis ist er wieder weg und die Messung verbraucht."""
        orig = self.r.exec_node
        self.assertIsNone(self.schn._mess_orig)
        self.c.sende(signal='messung_scharf')
        n = len(self.c.zeilen)
        self.erwarte(self.c, sig('gesamtzustand'), ab=0, was='Vorzustand')
        t0 = time.monotonic()
        while self.schn._mess_orig is None and time.monotonic() - t0 < 2:
            time.sleep(0.02)
        self.assertIsNotNone(self.schn._mess_orig, 'Haken haengt nicht nach messung_scharf')
        self.starte()
        self.erwarte(self.c, sig('messung'), ab=n, was='messung')
        self.assertIsNone(self.schn._mess)
        self.assertIsNone(self.schn._mess_orig)
        self.assertEqual(self.r.exec_node, orig)


# Mini-Programm 5 (Messung mit langem Vorlauf): sechs Spruenge hintereinander, dann PX. Mit MESS_FRIST = 3 verfaellt eine Messung ohne ohne_frist vor PX.
MESS_VORLAUF = {0o0000: _z(0o0001, 0o000), 0o0001: _z(0o0002, 0o000), 0o0002: _z(0o0003, 0o000), 0o0003: _z(0o0004, 0o000), 0o0004: _z(0o0005, 0o000),
                0o0005: _z(0o7755, 0o000), 0o7755: _z(0o0100, 0o000), 0o0100: _z(0o0200, 0o211), 0o0101: _z(0o0000, 0o020), 0o0200: 0o1234}


class MessungFrist(LaufBasis):
    """PP-007: messung_scharf verfaellt still nach MESS_FRIST Befehlen ohne PX; mit ohne_frist (MESSUNG:SCHARF im Ablauf) wartet es auf PX, so lange es dauert."""
    PROGRAMM = MESS_VORLAUF

    def lauf(self):
        n = len(self.c.zeilen)
        self.c.sende(signal='klicken', element='G')
        self.c.sende(signal='klicken', element='R')
        self.erwarte(self.c, sig('halt', art='us'), ab=n, was='Halt am Ende des Laufs')
        time.sleep(0.3)
        return n

    def test_mit_frist_verfaellt(self):
        with unittest.mock.patch.object(GP, 'MESS_FRIST', 3):
            self.c.sende(signal='messung_scharf')
            time.sleep(0.2)
            n = self.lauf()
        self.assertFalse(any(z.get('signal') == 'messung' for z in self.c.zeilen[n:]), self.c.zeilen[n:])

    def test_ohne_frist_misst(self):
        with unittest.mock.patch.object(GP, 'MESS_FRIST', 3):
            self.c.sende(signal='messung_scharf', ohne_frist=True)
            time.sleep(0.2)
            n = self.lauf()
        _, m = self.erwarte(self.c, sig('messung'), ab=n, was='messung trotz langem Vorlauf')
        self.assertEqual((m['ab'], m['befehle'], m['ende']), ('0100', 2, 'us'), m)


class MessungKeinSprung(LaufBasis):
    PROGRAMM = MESS_KEIN_SPRUNG

    def test_px1_verwirft(self):
        """Der Sofortbefehl war kein Sprung (nach PX folgt PX1): kein Programmstart, keine Meldung messung."""
        self.c.sende(signal='messung_scharf')
        n = len(self.c.zeilen)
        self.c.sende(signal='klicken', element='G')
        self.c.sende(signal='klicken', element='R')
        self.erwarte(self.c, sig('halt', art='us'), ab=n, was='Halt')
        time.sleep(0.3)
        self.assertFalse(any(z.get('signal') == 'messung' for z in self.c.zeilen[n:]))


# Mini-Programm 3 (Eingabe-Halt): Sprung 0003, dort Eingabebefehl 010 (Zeichen von K0 mit dem Adressteil 0200 verodert); der wartende Befehl
# steht auf 0003, damit eine Verwechslung mit BZ oder dem Programmanfang auffaellt (Annahme (a): Adresse = BZ - 1).
EINGABE = {0o0000: _z(0o0003, 0o000), 0o0003: _z(0o0200, 0o010), 0o0004: _z(0o0000, 0o020)}


class EingabeHalt(LaufBasis):
    PROGRAMM = EINGABE

    def test_eingabe_halt_mit_adresse(self):
        """ZS-03: wartet der Rechner auf ein K0-Zeichen, kommt lauf false, dann halt eingabe_halt mit der Adresse des wartenden Befehls (vier Oktalziffern).
        Ein Zeichen (Taste 5) laesst den Rechner weiterrechnen: lauf true (ea_weiter), danach hat der Halt ein Ende."""
        n = len(self.c.zeilen)
        self.c.sende(signal='klicken', element='G')
        self.c.sende(signal='klicken', element='R')
        i, _ = self.erwarte(self.c, sig('lauf', laeuft=True), ab=n, was='lauf true')
        j, _ = self.erwarte(self.c, sig('lauf', laeuft=False), ab=i, was='lauf false im Eingabe-Halt')
        k, h = self.erwarte(self.c, sig('halt'), ab=j, was='halt eingabe_halt')
        self.assertEqual(h['art'], 'eingabe_halt', self.c.zeilen[n:])
        self.assertEqual(h['adresse'], '0003', self.c.zeilen[n:])
        self.assertTrue(self.st.eingabe_erwartet())
        n2 = len(self.c.zeilen)
        self.c.sende(signal='frage_gesamt')
        _, z = self.erwarte(self.c, sig('gesamtzustand'), ab=n2)
        self.assertEqual(z['halt'], {'art': 'eingabe_halt', 'adresse': '0003'})
        self.c.sende(signal='klicken', element='5')
        self.erwarte(self.c, sig('lauf', laeuft=True), ab=n2, was='lauf true nach dem Zeichen')


class HwCheck(LaufBasis):
    """PP-004: frage_hwcheck liefert BZ und BR wie das HW-Check-Fenster; im Eingabe-Halt den zuletzt fertigen Befehl."""
    PROGRAMM = {0o0000: _z(0o0100, 0o211), 0o0001: _z(0o0200, 0o010), 0o0002: _z(0o0000, 0o020), 0o0100: 0o1234}

    def frage(self):
        n = len(self.c.zeilen)
        self.c.sende(signal='frage_hwcheck')
        return self.erwarte(self.c, sig('hwcheck'), ab=n, was='hwcheck')[1]

    def test_register_und_halt(self):
        self.c.sende(signal='hwcheck_beobachten')
        self.c.sende(signal='klicken', element='G')
        z = self.frage()
        self.assertEqual((z['bz'], z['br'], z['halt']), ('0000', '0000000', {'art': 'sonstig'}))
        n = len(self.c.zeilen)
        self.c.sende(signal='klicken', element='R')
        self.erwarte(self.c, sig('halt', art='eingabe_halt'), ab=n)
        z = self.frage()
        self.assertEqual((z['bz'], z['br'], z['halt']), ('0000', '0100211', {'art': 'eingabe_halt', 'adresse': '0001'}))
        n = len(self.c.zeilen)
        self.c.sende(signal='klicken', element='H')
        self.erwarte(self.c, sig('halt', art='sonstig'), ab=n)
        z = self.frage()
        self.assertEqual((z['bz'], z['br'], z['lauf']), ('0001', '0200010', False))


class Aufruf(unittest.TestCase):
    """Schalter --PULTPORT von c8205_grafik.py: Pruefung der Werte und Ausschluesse (9.2, 9.8) ohne Fenster: Meldung und Rueckkehrcode 16."""
    def _lauf(self, *args):
        p = subprocess.run([sys.executable, os.path.join(PROJ, 'c8205_grafik.py'), *args], cwd=PROJ, capture_output=True, text=True, timeout=60)
        return p.returncode, p.stdout + p.stderr

    def test_ungueltige_werte(self):
        for wert in ('0', '65536', 'abc', '-1', ''):
            rc, text = self._lauf('--PULTPORT=' + wert)
            self.assertEqual(rc, 16, f'{wert!r}: {text[-300:]}')
            self.assertIn('--PULTPORT', text)

    def test_ausschluesse(self):
        for opt in (['--WIEDERGABE=x'], ['--AUFZEICHNUNG=x'], ['--DEBUGLOG=x'], ['--ohne-fenster'], ['--entwickler-tasten', 'H'], ['--entwickler-k0', 'x']):
            rc, text = self._lauf('--PULTPORT', *opt)
            self.assertEqual(rc, 16, f'{opt}: {text[-300:]}')
            self.assertIn('--PULTPORT', text)


if __name__ == '__main__':
    unittest.main(verbosity=1)
