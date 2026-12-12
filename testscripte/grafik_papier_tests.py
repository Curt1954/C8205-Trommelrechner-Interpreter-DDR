#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
grafik_papier_tests.py - Tests der Papierdatei SW<n>-ENDLOSPAPIER und des Schalters --VIRTUELLPULT (Aufgabe 025, Teil C1, C2 und C4).
Version: 0.01-002 (08.12.2026; 0.01-002: Weiterschreiben der juengsten Papierdatei, GP-003)

Ohne Tkinter. C1: grafik_papier.SwPapier (Name, Zeitstempel, Kollision, Ordner, Datei gleich Papiertext nach jedem Zeichen, Fehler ohne Abbruch;
GP-003: juengste Datei weiterschreiben, Wahl nach Aenderungszeit, neue Datei nur ohne Papier, nicht lesbare Datei, andere Schreibwerke).
C2: Laeufe von c8205_grafik.py als Unterprozess (--ohne-fenster --STUMM legt die Datei an; --VIRTUELLPULT: Argumentpruefung, Start mit gesperrtem tkinter,
Netz-Ein ueber den Port, Netz-Aus -> Rueckgabecode 0). Papierdateien, die ein Lauf dieses Tests im Papierkorb des Projekts anlegt, werden danach
wieder entfernt (Aufgabe 025 A6, Folge 2: kein Zumuellen; kein Schalter fuer einen anderen Ordner).
Aufruf: python3 -I testscripte/grafik_papier_tests.py
"""
import datetime, json, os, shutil, socket, subprocess, sys, tempfile, time, unittest

PROJ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PROJ, 'grafik-interpreter-module'))
sys.path.insert(0, PROJ)
sys.path.insert(0, os.path.join(PROJ, 'testscripte'))
import grafik_papier as GP
from papierkorb_sauber import papierkorb_sauber       # GP-003: ein Lauf schreibt eine vorhandene Papierdatei weiter, die des Inhabers wird beiseitegestellt
from grafik_sw import SwAnzeige

KORB = GP.papier_ordner(PROJ, 1)         # ab GP-002 liegt die laufende Papierdatei im Ordner SW1 (nicht im PAPIERKORB)


def _dateien(ordner):
    return [n for n in os.listdir(ordner) if os.path.isfile(os.path.join(ordner, n))]
T0 = datetime.datetime(2026, 12, 8, 3, 45, 12)


def lies_roh(pfad):
    with open(pfad, 'rb') as f:
        return f.read()


def lies(pfad):
    return lies_roh(pfad).decode('utf-8')


class Papier(unittest.TestCase):
    def setUp(self):
        self.d = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.d, ignore_errors=True)
        self.warn = []

    def neu(self, nr=1, jetzt=T0, weiter=True):
        p = GP.SwPapier(self.d, nr, jetzt=jetzt, warnung=self.warn.append, melde=False, weiter=weiter)
        self.addCleanup(p.schliessen)
        return p

    def test_name_zeitstempel_und_ordner_wird_angelegt(self):
        p = self.neu()
        self.assertTrue(p.offen)
        self.assertEqual(os.path.basename(p.pfad), 'SW1-ENDLOSPAPIER_20261208-034512.txt')
        self.assertEqual(os.path.dirname(p.pfad), os.path.abspath(os.path.join(self.d, 'virtuelle_Geraete', 'SW1')))
        self.assertEqual(lies(p.pfad), '')                       # die Datei entsteht schon beim Start, zunaechst leer

    def test_nummer_2_ergibt_sw2(self):
        p = self.neu(2)
        self.assertIn(os.path.join('SW2', 'SW2-ENDLOSPAPIER_20261208-034512.txt'), p.pfad)

    def test_kollision_gleiche_sekunde(self):
        a, b, c = self.neu(), self.neu(weiter=False), self.neu(weiter=False)        # GP-003: nur mit weiter=False entsteht je Start eine neue Datei
        for p, n in ((a, 'SW1-ENDLOSPAPIER_20261208-034512.txt'), (b, 'SW1-ENDLOSPAPIER_20261208-034512-2.txt'), (c, 'SW1-ENDLOSPAPIER_20261208-034512-3.txt')):
            self.assertEqual(os.path.basename(p.pfad), n)
        a.schreibe('x')
        self.assertEqual(lies(b.pfad), '')                        # nie eine vorhandene Datei ueberschreiben
        spaeter = self.neu(jetzt=T0 + datetime.timedelta(seconds=1), weiter=False)
        self.assertGreater(os.path.basename(spaeter.pfad), os.path.basename(c.pfad))      # der Zeitstempel im Namen waechst mit der Startzeit

    def test_datei_gleich_papier_nach_jedem_zeichen(self):
        p = self.neu()
        ref = SwAnzeige()
        folge = (list('AB1') + ['\r'] + list('xy') + ['<WR>'] + list('Z') + ['\t'] + list('t') + ['<Um. KB>'] + ['\b', '\b'] + list('q') + ['\n'] + ['\n']
                 + list('zweite') + ['\n'] + list('Ende'))
        for z in folge:
            p.schreibe(z)
            ref.schreibe(z)
            self.assertEqual(lies(p.pfad), ref.text(), f'nach {z!r}')
        self.assertFalse('<Um. KB>' in lies(p.pfad))               # benannte Zeichen werden nur ausgefuehrt

    def test_offene_zeile_und_lf_am_ende(self):
        p = self.neu()
        for z in 'abc':
            p.schreibe(z)
        self.assertEqual(lies(p.pfad), 'abc')                      # offene letzte Zeile ist lesbar, kein LF
        p.schreibe('\n')
        self.assertEqual(lies(p.pfad), 'abc\n')                    # Papier endet mit Zeilenvorschub: Datei endet mit LF
        self.assertEqual(lies_roh(p.pfad), b'abc\n')      # LF, kein CR

    def test_utf8(self):
        p = self.neu()
        for z in 'Grüße ä':
            p.schreibe(z)
        self.assertEqual(lies_roh(p.pfad).decode('utf-8'), 'Grüße ä')
        p.schreibe('\b')
        self.assertEqual(lies(p.pfad), 'Grüße ')

    def test_anschlag_130(self):
        p = self.neu()
        ref = SwAnzeige()
        for z in 'a' * 135 + 'Z':
            p.schreibe(z)
            ref.schreibe(z)
        self.assertEqual(lies(p.pfad), ref.text())
        self.assertEqual(len(lies(p.pfad)), 130)                   # Ueberdruck auf Spalte 130, kein Umbruch
        self.assertTrue(lies(p.pfad).endswith('Z'))

    def test_schreibfehler_warnung_ohne_abbruch(self):
        p = self.neu()
        p.schreibe('a')
        p._f.close()                                               # Schreiben schlaegt jetzt fehl
        p.schreibe('b')
        p.schreibe('c')
        self.assertEqual(len(self.warn), 1)                        # einmal gewarnt, nicht abgebrochen
        self.assertIn('Schreibfehler', self.warn[0])
        self.assertEqual(p.text(), 'abc')                          # das Papier selbst laeuft weiter

    def test_ordner_nicht_anlegbar(self):
        sperre = os.path.join(self.d, 'datei')
        open(sperre, 'w').close()
        p = GP.SwPapier(sperre, 1, jetzt=T0, warnung=self.warn.append, melde=False)    # unter einer Datei laesst sich kein Ordner anlegen
        self.assertFalse(p.offen)
        self.assertEqual(len(self.warn), 1)
        p.schreibe('x')                                            # kein Abbruch
        p.schliessen()

    # ---- GP-003: eine vorhandene Papierdatei weiterschreiben ----
    def ordner(self, nr=1):
        return GP.papier_ordner(self.d, nr)

    def lege(self, name, inhalt, mtime=None, nr=1):
        os.makedirs(self.ordner(nr), exist_ok=True)
        pfad = os.path.join(self.ordner(nr), name)
        with open(pfad, 'wb') as f:
            f.write(inhalt)
        if mtime is not None:
            os.utime(pfad, (mtime, mtime))
        return pfad

    def test_zweiter_start_schreibt_dieselbe_datei_weiter(self):
        a = self.neu()
        for z in 'abc\nde':
            a.schreibe(z)
        a.schliessen()
        b = self.neu(jetzt=T0 + datetime.timedelta(seconds=5))     # spaeterer Start: trotzdem keine neue Datei
        self.assertEqual(b.pfad, a.pfad)
        self.assertTrue(b.weitergeschrieben)
        self.assertEqual(b.zeilen_vorher, 1)
        self.assertEqual(b.text(), 'abc\nde')                     # der vorhandene Text steht im Zeilenmodell, nichts abgeschnitten
        self.assertEqual(lies(b.pfad), 'abc\nde')
        for z in 'f\n\ngh':
            b.schreibe(z)
        self.assertEqual(lies_roh(b.pfad), b'abc\ndef\n\ngh')
        self.assertEqual(len(_dateien(self.ordner())), 1)

    def test_weiterschreiben_datei_gleich_papier_nach_jedem_zeichen(self):
        a = self.neu()
        ref = SwAnzeige()
        for z in list('AB1\n') + ['<Um. KB>'] + list('xy'):
            a.schreibe(z)
            ref.schreibe(z)
        a.schliessen()
        b = self.neu()
        for z in list('z') + ['\t'] + list('t') + ['\b', '\b', '\b'] + list('q') + ['\n'] + list('Ende') + ['\n']:
            b.schreibe(z)
            ref.schreibe(z)
            self.assertEqual(lies(b.pfad), ref.text(), f'nach {z!r}')

    def test_weiterschreiben_ruecktaste_und_ueberdruck_wirken_auf_die_offene_zeile(self):
        self.lege('SW1-ENDLOSPAPIER_20261201-000000.txt', 'erste\nabc'.encode())
        p = self.neu()
        p.schreibe('\b')                                          # Ruecktaste nimmt das c der alten offenen Zeile weg
        p.schreibe('X')
        self.assertEqual(lies(p.pfad), 'erste\nabX')
        p.schreibe('<WR>')                                         # Wagenruecklauf: Ueberdruck der alten Zeile
        p.schreibe('Z')
        self.assertEqual(lies(p.pfad), 'erste\nZbX')

    def test_weiterschreiben_datei_mit_lf_am_ende_beginnt_neue_zeile(self):
        self.lege('SW1-ENDLOSPAPIER_20261201-000000.txt', b'a\nb\n')
        p = self.neu()
        self.assertEqual(p.zeilen_vorher, 2)
        p.schreibe('c')
        self.assertEqual(lies_roh(p.pfad), b'a\nb\nc')

    def test_weiterschreiben_utf8_und_anschlag(self):
        self.lege('SW1-ENDLOSPAPIER_20261201-000000.txt', ('Gr\u00fc\u00dfe\n' + 'x' * 129).encode('utf-8'))
        p = self.neu()
        p.schreibe('y')
        p.schreibe('Z')                                            # hinter Spalte 130: Ueberdruck auf Spalte 130
        self.assertEqual(lies(p.pfad), 'Gr\u00fc\u00dfe\n' + 'x' * 129 + 'Z')

    def test_juengste_nach_aenderungszeit_nicht_nach_name(self):
        alt_gross = self.lege('SW1-ENDLOSPAPIER_20261208-235959.txt', b'alt', mtime=1_000_000_000)
        jung_klein = self.lege('SW1-ENDLOSPAPIER_20261201-000000.txt', b'jung', mtime=1_800_000_000)
        self.assertEqual(GP.juengste_datei(self.ordner(), 1), jung_klein)
        p = self.neu()
        self.assertEqual(p.pfad, os.path.abspath(jung_klein))
        p.schreibe('!')
        self.assertEqual(lies(alt_gross), 'alt')                   # die aeltere Datei bleibt unberuehrt
        self.assertEqual(lies(jung_klein), 'jung!')

    def test_gleichstand_der_zeit_groesster_name(self):
        a = self.lege('SW1-ENDLOSPAPIER_20261201-000000.txt', b'a', mtime=1_700_000_000)
        b = self.lege('SW1-ENDLOSPAPIER_20261202-000000.txt', b'b', mtime=1_700_000_000)
        self.assertEqual(GP.juengste_datei(self.ordner(), 1), b)

    def test_ohne_papier_neue_datei_nach_dem_weglegen(self):
        a = self.neu()
        a.schreibe('x')
        a.schliessen()
        korb = GP.papierkorb_pfad(self.d, 1)                       # wie PAPIER:KORB: das Papier wird weggelegt
        os.makedirs(korb)
        os.rename(a.pfad, os.path.join(korb, os.path.basename(a.pfad)))
        b = self.neu(jetzt=T0 + datetime.timedelta(seconds=9))
        self.assertFalse(b.weitergeschrieben)
        self.assertEqual(os.path.basename(b.pfad), 'SW1-ENDLOSPAPIER_20261208-034521.txt')
        self.assertEqual(lies(b.pfad), '')                         # frisches Papier; die weggelegte Datei wird nicht mehr beruehrt

    def test_andere_schreibwerke_dateien_und_ordner_zaehlen_nicht(self):
        fremd = self.lege('SW2-ENDLOSPAPIER_20261208-100000.txt', b'sw2', nr=1)    # Name eines anderen Schreibwerks im Ordner SW1
        self.lege('SW2-ENDLOSPAPIER_20261208-110000.txt', b'sw2eigen', nr=2)          # die eigene Datei im Ordner SW2
        os.makedirs(os.path.join(self.ordner(1), 'SW1-ENDLOSPAPIER_20261209-000000.txt'))  # ein Verzeichnis mit passendem Namen
        os.makedirs(os.path.join(self.ordner(1), 'PAPIERKORB'))
        self.lege('notiz.txt', b'x')
        self.assertIsNone(GP.juengste_datei(self.ordner(1), 1))
        p = self.neu(1)
        self.assertFalse(p.weitergeschrieben)
        self.assertEqual(lies(fremd), 'sw2')
        q = self.neu(2)                                            # SW2 setzt seine eigene Datei fort
        self.assertTrue(q.weitergeschrieben)
        self.assertEqual(q.text(), 'sw2eigen')

    def test_nicht_lesbare_datei_neue_datei_mit_warnung(self):
        kaputt = self.lege('SW1-ENDLOSPAPIER_20261201-000000.txt', b'ab\xff\xfecd')       # kein UTF-8
        p = self.neu()
        self.assertFalse(p.weitergeschrieben)
        self.assertNotEqual(p.pfad, os.path.abspath(kaputt))
        self.assertEqual(len(self.warn), 1)
        self.assertIn('nicht weiterschreibbar', self.warn[0])
        self.assertEqual(lies_roh(kaputt), b'ab\xff\xfecd')       # die Datei bleibt, wie sie war

    def test_weiter_false_legt_immer_neu_an(self):
        a = self.neu()
        a.schreibe('x')
        b = self.neu(weiter=False)
        self.assertFalse(b.weitergeschrieben)
        self.assertNotEqual(b.pfad, a.pfad)
        self.assertEqual(lies(a.pfad), 'x')


def _lauf(args, **kw):
    code = "import sys;sys.modules['tkinter']=None;sys.argv=['c8205_grafik.py']+sys.argv[1:];sys.path.insert(0,%r);import runpy;runpy.run_path(%r,run_name='__main__')" % (
        PROJ, os.path.join(PROJ, 'c8205_grafik.py'))
    return subprocess.Popen([sys.executable, '-c', code] + args, cwd=PROJ, stderr=subprocess.PIPE, stdout=subprocess.PIPE, text=True, **kw)


class Laeufe(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.sauber = papierkorb_sauber(PROJ)                      # GP-003: vorhandene Papierdateien beiseite, der Lauf beginnt auf leerem Papier
        cls.sauber.__enter__()
        cls.vorher = set(_dateien(KORB)) if os.path.isdir(KORB) else set()
        cls.td = tempfile.mkdtemp()
        cls.trommel = os.path.join(cls.td, 'trommel.txt')
        r = subprocess.run([sys.executable, '-I', os.path.join(PROJ, 'testscripte', 'erzeuge_leere_trommel.py'), '--kep', '--aus', cls.trommel],
                           capture_output=True, text=True)
        assert r.returncode == 0, r.stderr

    @classmethod
    def tearDownClass(cls):
        cls.sauber.__exit__(None, None, None)                     # A6, Folge 2: erzeugte Papierdateien entfernen, die beiseitegestellten zurueck
        shutil.rmtree(cls.td, ignore_errors=True)

    def setUp(self):
        self.vor_test = set(_dateien(KORB)) if os.path.isdir(KORB) else set()
        self.addCleanup(self._raeume_auf)

    def _raeume_auf(self):                                        # A6, Folge 2: nach jedem Test die selbst erzeugten Papierdateien entfernen
        for n in self.neue_dateien():
            os.remove(os.path.join(KORB, n))

    def neue_dateien(self):
        return sorted(set(_dateien(KORB)) - self.vor_test) if os.path.isdir(KORB) else []

    def test_ohne_fenster_legt_leere_datei_an(self):
        p = _lauf(['--ohne-fenster', '--STUMM', '--trommel', self.trommel])
        out, err = p.communicate(timeout=60)
        self.assertEqual(p.returncode, 0, err[-300:])
        self.assertRegex(err, r'SW1-Endlospapier: .*SW1-ENDLOSPAPIER_\d{8}-\d{6}')
        neu = self.neue_dateien()
        self.assertEqual(len(neu), 1)
        self.assertEqual(lies(os.path.join(KORB, neu[0])), '')    # auch ein Lauf ohne Ausgabe legt die (leere) Datei an

    def test_zweiter_lauf_schreibt_die_datei_weiter(self):          # GP-003: keine neue Datei, die Startzeile nennt das Weiterschreiben
        p = _lauf(['--ohne-fenster', '--STUMM', '--trommel', self.trommel])
        out, err = p.communicate(timeout=60)
        self.assertEqual(p.returncode, 0, err[-300:])
        self.assertNotIn('weitergeschrieben', err)
        erste = self.neue_dateien()
        self.assertEqual(len(erste), 1)
        with open(os.path.join(KORB, erste[0]), 'ab') as f:
            f.write('frueher\n'.encode())                           # was ein frueherer Lauf geschrieben hat
        p = _lauf(['--ohne-fenster', '--STUMM', '--trommel', self.trommel])
        out, err = p.communicate(timeout=60)
        self.assertEqual(p.returncode, 0, err[-300:])
        self.assertRegex(err, r'SW1-Endlospapier: .*SW1-ENDLOSPAPIER_\d{8}-\d{6}.* \(weitergeschrieben, 1 Zeilen vorhanden\)')
        self.assertEqual(self.neue_dateien(), erste)                # dieselbe Datei, keine zweite
        self.assertEqual(lies(os.path.join(KORB, erste[0])), 'frueher\n')    # der Text bleibt erhalten

    def test_virtuellpult_argumentpruefung_rc16(self):
        faelle = [(['--VIRTUELLPULT'], 'braucht --STUMM'),
                  (['--VIRTUELLPULT', '--STUMM', '--PULTPORT'], '--PULTPORT'),
                  (['--VIRTUELLPULT', '--STUMM', '--ohne-fenster'], '--ohne-fenster'),
                  (['--VIRTUELLPULT', '--STUMM', '--entwickler-tasten', 'H'], '--entwickler-tasten'),
                  (['--VIRTUELLPULT', '--STUMM', '--entwickler-k0', 'x'], '--entwickler-k0'),
                  (['--VIRTUELLPULT', '--STUMM', '--WIEDERGABE'], '--WIEDERGABE'),
                  (['--VIRTUELLPULT', '--STUMM', '--AUFZEICHNUNG'], '--AUFZEICHNUNG'),
                  (['--VIRTUELLPULT', '--STUMM', '--DEBUGLOG'], '--DEBUGLOG'),
                  (['--VIRTUELLPULT=0', '--STUMM'], 'Portnummer'),
                  (['--VIRTUELLPULT=65536', '--STUMM'], 'Portnummer'),
                  (['--VIRTUELLPULT=abc', '--STUMM'], 'Portnummer')]
        for args, text in faelle:
            with self.subTest(args=args):
                p = _lauf(args + ['--trommel', self.trommel])
                out, err = p.communicate(timeout=30)
                self.assertEqual(p.returncode, 16, err[-300:])
                self.assertIn('FEHLER', err)
                self.assertIn(text, err)
                self.assertEqual(self.neue_dateien(), [], 'die Pruefung kommt vor allem anderen: keine Papierdatei')

    def test_virtuellpult_netz_ein_programm_netz_aus(self):
        s = socket.socket(); s.bind(('127.0.0.1', 0)); port = s.getsockname()[1]; s.close()
        p = _lauf([f'--VIRTUELLPULT={port}', '--STUMM', '--netz-schnell', '--trommel', self.trommel])       # tkinter ist gesperrt (sys.modules['tkinter'] = None)
        err = ''
        t = time.time()
        while time.time() - t < 20:
            z = p.stderr.readline()
            err += z
            if 'Pult-Port offen' in z or not z:
                break
        try:
            self.assertIn('Pult-Port offen', err)
            self.assertRegex(err, r'Pult-Manifest: (echt|Ersatz)')
            c = socket.create_connection(('127.0.0.1', port), timeout=5)
            f = c.makefile('rb')

            def warte(pred, sek=10):
                ende = time.time() + sek
                while time.time() < ende:
                    z = json.loads(f.readline())
                    if pred(z):
                        return z
                return None

            def sende(**d):
                c.sendall((json.dumps(d) + '\n').encode())
            sende(signal='netz_schalten', ein=True)
            self.assertIsNotNone(warte(lambda z: z.get('signal') == 'netz' and z.get('zustand') == 'betrieb'), 'kein Betrieb nach Netz-Ein')
            sende(signal='klicken', element='R')                      # ein kleines Programm laeuft: R auf der leeren Trommel (BZ 0, Befehl 0 = Halt/Nulloperation)
            self.assertIsNotNone(warte(lambda z: z.get('signal') in ('lauf', 'halt', 'bedienbar')), 'keine Antwort des Pults auf R')
            sende(signal='netz_schalten', ein=False)
            self.assertIsNotNone(warte(lambda z: z.get('signal') == 'netz' and z.get('zustand') == 'auslauf'))
            self.assertEqual(p.wait(20), 0)                           # Netz-Aus fuehrt zum Ende mit Rueckgabecode 0
            c.close()
        finally:
            if p.poll() is None:
                p.kill()
            p.stderr.close(); p.stdout.close()
        self.assertEqual(len(self.neue_dateien()), 1)                 # der Lauf hat seine Papierdatei angelegt (und schliesst sie am Ende)


def _lauf_lage(args, lage):
    """Wie _lauf, aber mit festgelegter Zeichenlage des Schreibwerks (GRAFIK wuerfelt sie sonst bei jedem Start): nur im Unterprozess, kein Schalter in GRAFIK."""
    code = ("import sys,random;sys.modules['tkinter']=None;_o=random.choice;"
            "random.choice=lambda s:(%r if list(s)==['KB','GB'] else _o(s));"
            "sys.argv=['c8205_grafik.py']+sys.argv[1:];sys.path.insert(0,%r);import runpy;runpy.run_path(%r,run_name='__main__')") % (
        lage, PROJ, os.path.join(PROJ, 'c8205_grafik.py'))
    return subprocess.Popen([sys.executable, '-c', code] + args, cwd=PROJ, stderr=subprocess.PIPE, stdout=subprocess.PIPE, text=True)


class Zeichenlage(unittest.TestCase):
    """Teil C4: Falle 6 (CLAUDE.md) im Lauf ohne Fenster belegen. Programm druckt nach K2 die Ziffern 1 und 2; das Papier zeigt in GB ohne
    gesetzte Zeichenlage Sonderzeichen, mit dz $inkb die Ziffern. Lauf in GRAFIK --VIRTUELLPULT (ohne Tk), Papierdatei als Pruefquelle."""
    PROG = os.path.join(PROJ, 'Assembler', 'Claude', 'papier_zeichenlage')

    @classmethod
    def setUpClass(cls):
        cls.sauber = papierkorb_sauber(PROJ)                      # GP-003: vorhandene Papierdateien beiseite (ein Lauf schriebe sie weiter)
        cls.sauber.__enter__()
        cls.vorher = set(_dateien(KORB)) if os.path.isdir(KORB) else set()
        cls.td = tempfile.mkdtemp()
        cls.basis = os.path.join(cls.td, 'basis.txt')
        r = subprocess.run([sys.executable, '-I', os.path.join(PROJ, 'testscripte', 'erzeuge_leere_trommel.py'), '--kep', '--aus', cls.basis],
                           capture_output=True, text=True)
        assert r.returncode == 0, r.stderr

    @classmethod
    def tearDownClass(cls):
        cls.sauber.__exit__(None, None, None)                     # A6, Folge 2: erzeugte Papierdateien entfernen, die beiseitegestellten zurueck
        shutil.rmtree(cls.td, ignore_errors=True)

    def papier_des_laufs(self, programm, lage):
        """Programm auf eine Trommelkopie laden, GRAFIK --VIRTUELLPULT starten, Netz ein, R, auf das Zeilenende im Papier warten, Netz aus; liefert den Papiertext."""
        test = os.path.join(self.PROG, programm + '.test')
        self.assertTrue(os.path.isfile(test), test + ' fehlt (asm_und_test.sh Claude/papier_zeichenlage ' + programm + ')')
        trommel = os.path.join(self.td, programm + '_' + lage + '.txt')
        shutil.copy(self.basis, trommel)
        r = subprocess.run([sys.executable, '-I', os.path.join(PROJ, 'c8205_interp.py'), '--MODUS=TEST', '--LOADONLY', '--trommel', trommel, test],
                           cwd=PROJ, capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stdout[-300:] + r.stderr[-300:])
        vor = set(_dateien(KORB)) if os.path.isdir(KORB) else set()
        self.addCleanup(lambda: [os.remove(os.path.join(KORB, n)) for n in set(_dateien(KORB)) - vor])    # GP-003: jeder Lauf beginnt auf leerem Papier
        s = socket.socket(); s.bind(('127.0.0.1', 0)); port = s.getsockname()[1]; s.close()
        p = _lauf_lage([f'--VIRTUELLPULT={port}', '--STUMM', '--netz-schnell', '--trommel', trommel], lage)
        try:
            err = ''
            t = time.time()
            while time.time() - t < 20:
                z = p.stderr.readline()
                err += z
                if 'Pult-Port offen' in z or not z:
                    break
            self.assertIn('Pult-Port offen', err)
            c = socket.create_connection(('127.0.0.1', port), timeout=5)
            f = c.makefile('rb')

            def warte(pred, sek=10):
                ende = time.time() + sek
                while time.time() < ende:
                    z = json.loads(f.readline())
                    if pred(z):
                        return z
                return None

            def sende(**d):
                c.sendall((json.dumps(d) + '\n').encode())
            sende(signal='netz_schalten', ein=True)
            self.assertIsNotNone(warte(lambda z: z.get('signal') == 'netz' and z.get('zustand') == 'betrieb'), 'kein Betrieb nach Netz-Ein')
            sende(signal='klicken', element='R')                      # Pultstart bei 0000: Sprung zum Programm
            neu = sorted(set(_dateien(KORB)) - vor)
            self.assertEqual(len(neu), 1, neu)
            datei = os.path.join(KORB, neu[0])
            text = ''
            ende = time.time() + 30
            while time.time() < ende:                                 # das Programm endet mit Zeilenschaltung: Papier endet auf LF
                text = lies(datei)
                if text.endswith('\n'):
                    break
                time.sleep(0.1)
            sende(signal='netz_schalten', ein=False)
            self.assertIsNotNone(warte(lambda z: z.get('signal') == 'netz' and z.get('zustand') == 'auslauf'))
            self.assertEqual(p.wait(20), 0)
            c.close()
            return text
        finally:
            if p.poll() is None:
                p.kill()
            p.stderr.close(); p.stdout.close()

    def test_ohne_zeichenlage_in_kb_ziffern(self):
        self.assertEqual(self.papier_des_laufs('papier_zl_ohne', 'KB'), '12\n')

    def test_ohne_zeichenlage_in_gb_sonderzeichen(self):          # Falle 6: statt 1 und 2 stehen Sonderzeichen im Papier
        t = self.papier_des_laufs('papier_zl_ohne', 'GB')
        self.assertTrue(t.endswith('\n') and len(t) == 3, repr(t))
        self.assertNotEqual(t, '12\n')
        self.assertFalse(any(ch.isdigit() for ch in t), repr(t))

    def test_mit_dz_inkb_in_gb_ziffern(self):                     # dz $inkb setzt die Zeichenlage: auch bei GB am Start stehen die Ziffern im Papier
        self.assertEqual(self.papier_des_laufs('papier_zl_mit', 'GB'), '12\n')

    def test_mit_dz_inkb_in_kb_ziffern(self):
        self.assertEqual(self.papier_des_laufs('papier_zl_mit', 'KB'), '12\n')


if __name__ == '__main__':
    unittest.main(verbosity=1)
