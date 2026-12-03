#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
grafik_geraete_tests.py - Tests fuer grafik_geraete.py (Leser: Ordner, Aenderungszeit, LOCHSTREIFENKORB, aktives Warten;
Stanzer: stanzer.ls fortschreiben; Start: gleicher Ordner) und fuer das Zusammenspiel mit dem Rechner.
Aufruf:  python3 testscripte/grafik_geraete_tests.py        (aus dem Projektordner)
Wichtig: nicht gleichzeitig mit den zeitkritischen Trommel-/Kerntests starten (ein Kern: Zeitgrenzen reissen).
"""
import os
import sys
import tempfile
import threading
import time
import unittest

PROJEKT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, PROJEKT); sys.path.insert(0, os.path.join(PROJEKT, 'grafik-interpreter-module'))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import c8205_grafik as G                                           # noqa: E402
from c8205_interp import KonfigFehler                              # noqa: E402
from grafik_geraete import GrafikLeser, GrafikStanzer, pruefe_verschieden, KORB   # noqa: E402
from grafik_trommel import GrafikAbbruch                           # noqa: E402
from grafik_kern_tests import Basis                                # noqa: E402


def schreibe(ordner, name, zeilen, mtime=None):
    p = os.path.join(ordner, name)
    with open(p, 'w', encoding='utf-8') as f:
        f.write(''.join(z + '\n' for z in zeilen))
    if mtime is not None:
        os.utime(p, ns=(mtime, mtime))
    return p


def inhalt(pfad):
    with open(pfad, encoding='utf-8') as f:
        return f.read()


def lies_alle(leser, n):
    return [leser.naechste() for _ in range(n)]


class LeserEinheit(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.d = self.tmp.name

    def tearDown(self):
        self.tmp.cleanup()

    def test_reihenfolge_aenderungszeit_vor_name(self):
        schreibe(self.d, 'a_neu.txt', ['00000011'], mtime=2_000_000_000_000_000_000)
        schreibe(self.d, 'z_alt.txt', ['00000001'], mtime=1_000_000_000_000_000_000)
        self.assertEqual(lies_alle(GrafikLeser(self.d), 2), ['00000001', '00000011'])

    def test_gleiche_zeit_dann_dateiname(self):
        t = 1_500_000_000_000_000_000
        schreibe(self.d, 'b.txt', ['00000010'], mtime=t)
        schreibe(self.d, 'a.txt', ['00000001'], mtime=t)
        self.assertEqual(lies_alle(GrafikLeser(self.d), 2), ['00000001', '00000010'])

    def test_komplett_gelesen_in_den_korb_teilgelesen_bleibt(self):
        schreibe(self.d, 'band.txt', ['00000001', '00000010', '00000100'])
        le = GrafikLeser(self.d)
        lies_alle(le, 2)
        self.assertTrue(os.path.isfile(os.path.join(self.d, 'band.txt')), 'teilgelesen: bleibt liegen')
        self.assertFalse(os.path.exists(os.path.join(self.d, KORB)))
        le.naechste()                                           # letztes Lochbild
        self.assertFalse(os.path.exists(os.path.join(self.d, 'band.txt')))
        self.assertTrue(os.path.isfile(os.path.join(self.d, KORB, 'band.txt')), 'komplett gelesen: im Korb')

    def test_gleicher_name_im_korb_wird_ueberschrieben(self):
        """OP-34, entschieden 21.10.2026 (Variante a): Liegt im Korb schon eine Datei gleichen Namens, wird sie ohne Meldung ueberschrieben."""
        os.makedirs(os.path.join(self.d, KORB))
        schreibe(os.path.join(self.d, KORB), 'band.txt', ['11111111'])          # alte Datei im Korb
        schreibe(self.d, 'band.txt', ['00000001'])                              # neue Datei gleichen Namens
        self.assertEqual(GrafikLeser(self.d).naechste(), '00000001')
        self.assertEqual(os.listdir(os.path.join(self.d, KORB)), ['band.txt'])
        self.assertEqual(inhalt(os.path.join(self.d, KORB, 'band.txt')), '00000001\n')     # nur noch die neue
        self.assertFalse(os.path.exists(os.path.join(self.d, 'band.txt')))

    def test_nachruecken_in_einem_aufruf_und_leerzeilen(self):
        schreibe(self.d, 'eins.txt', ['00000001', '', '00000010'], mtime=1_000_000_000_000_000_000)
        schreibe(self.d, 'zwei.txt', ['00000100'], mtime=2_000_000_000_000_000_000)
        le = GrafikLeser(self.d)
        self.assertEqual(lies_alle(le, 3), ['00000001', '00000010', '00000100'])
        self.assertEqual(sorted(os.listdir(os.path.join(self.d, KORB))), ['eins.txt', 'zwei.txt'])

    def test_neustart_liest_teilgelesene_von_vorn(self):
        schreibe(self.d, 'band.txt', ['00000001', '00000010'])
        self.assertEqual(GrafikLeser(self.d).naechste(), '00000001')     # Abbruch (X, Strg+C): Objekt verworfen, nicht Netz-Aus (G4-029)
        self.assertEqual(lies_alle(GrafikLeser(self.d), 2), ['00000001', '00000010'])

    # --- G4-029: Netz-Aus schiebt alle Lochstreifen aus dem Leser in den Korb ------------------------------------------
    def test_netz_aus_teilgelesene_und_wartende_dateien_in_den_korb(self):
        schreibe(self.d, 'a.txt', ['00000001', '00000010', '00000100'], mtime=1_000_000_000_000_000_000)
        schreibe(self.d, 'b.txt', ['00000011'], mtime=2_000_000_000_000_000_000)
        schreibe(self.d, 'c.txt', ['00000111'], mtime=3_000_000_000_000_000_000)
        le = GrafikLeser(self.d)
        lies_alle(le, 2)                                         # a.txt teilgelesen
        verschoben, fehler = le.alle_in_den_korb()
        self.assertEqual(verschoben, ['a.txt', 'b.txt', 'c.txt'])
        self.assertEqual(fehler, [])
        self.assertEqual(sorted(os.listdir(self.d)), [KORB])
        self.assertEqual(sorted(os.listdir(os.path.join(self.d, KORB))), ['a.txt', 'b.txt', 'c.txt'])
        self.assertEqual(inhalt(os.path.join(self.d, KORB, 'a.txt')), '00000001\n00000010\n00000100\n')   # unveraendert
        with self.assertRaises(GrafikAbbruch):                   # der Leser liest nach Netz-Aus nichts mehr
            le.naechste()

    def test_netz_aus_ohne_geoeffnete_datei_nur_wartende(self):
        schreibe(self.d, 'x.txt', ['00000001'])
        verschoben, fehler = GrafikLeser(self.d).alle_in_den_korb()
        self.assertEqual((verschoben, fehler), (['x.txt'], []))
        self.assertTrue(os.path.isfile(os.path.join(self.d, KORB, 'x.txt')))

    def test_netz_aus_leerer_leser_und_fehlender_ordner_sind_still(self):
        self.assertEqual(GrafikLeser(self.d).alle_in_den_korb(), ([], []))
        self.assertFalse(os.path.exists(os.path.join(self.d, KORB)), 'kein Korb anlegen, wenn nichts zu verschieben ist')
        self.assertEqual(GrafikLeser(os.path.join(self.d, 'gibt_es_nicht')).alle_in_den_korb(), ([], []))

    def test_netz_aus_unterordner_punktdateien_und_alter_korbinhalt_bleiben(self):
        os.makedirs(os.path.join(self.d, KORB))
        schreibe(os.path.join(self.d, KORB), 'alt.txt', ['11111111'])
        os.makedirs(os.path.join(self.d, 'unter'))
        schreibe(self.d, '.versteckt', ['00000010'])
        schreibe(self.d, 'neu.txt', ['00000001'])
        verschoben, _ = GrafikLeser(self.d).alle_in_den_korb()
        self.assertEqual(verschoben, ['neu.txt'])
        self.assertEqual(sorted(os.listdir(os.path.join(self.d, KORB))), ['alt.txt', 'neu.txt'])
        self.assertTrue(os.path.isfile(os.path.join(self.d, '.versteckt')))
        self.assertTrue(os.path.isdir(os.path.join(self.d, 'unter')))

    def test_netz_aus_gleichnamige_datei_im_korb_wird_ueberschrieben(self):
        os.makedirs(os.path.join(self.d, KORB))
        schreibe(os.path.join(self.d, KORB), 'band.txt', ['11111111'])
        schreibe(self.d, 'band.txt', ['00000001'])
        GrafikLeser(self.d).alle_in_den_korb()
        self.assertEqual(inhalt(os.path.join(self.d, KORB, 'band.txt')), '00000001\n')

    def test_netz_aus_korb_ist_eine_datei_meldet_fehler_ohne_ausnahme(self):
        schreibe(self.d, KORB, ['egal'])                         # LOCHSTREIFENKORB als Datei
        schreibe(self.d, 'band.txt', ['00000001'])
        verschoben, fehler = GrafikLeser(self.d).alle_in_den_korb()
        self.assertEqual(verschoben, [])
        self.assertEqual(len(fehler), 1)
        self.assertTrue(os.path.isfile(os.path.join(self.d, 'band.txt')), 'bleibt liegen')

    def test_netz_aus_beendet_wartenden_leser(self):
        le = GrafikLeser(self.d, takt=0.01)
        threading.Timer(0.1, le.alle_in_den_korb).start()
        with self.assertRaises(GrafikAbbruch):
            le.naechste()

    def test_treiber_leser_in_den_korb_beide_leser_und_meldung(self):
        import types
        d1, d2 = os.path.join(self.d, 'L1'), os.path.join(self.d, 'L2')
        os.makedirs(d1); os.makedirs(d2)
        schreibe(d1, 'eins.txt', ['00000001', '00000010'])
        schreibe(d2, 'zwei.txt', ['00000011'])
        schreibe(d2, 'drei.txt', ['00000111'])
        r = types.SimpleNamespace(m=types.SimpleNamespace(leser={1: GrafikLeser(d1), 2: GrafikLeser(d2), 3: None}))
        lies_alle_ = r.m.leser[1].naechste()                    # Leser 1: teilgelesen
        self.assertEqual(lies_alle_, '00000001')
        meldungen = []
        self.assertEqual(G.leser_in_den_korb(r, ausgabe=meldungen.append), 3)
        self.assertEqual(sorted(os.listdir(os.path.join(d1, KORB))), ['eins.txt'])
        self.assertEqual(sorted(os.listdir(os.path.join(d2, KORB))), ['drei.txt', 'zwei.txt'])
        self.assertEqual(len(meldungen), 2)
        self.assertIn('Leser 1', meldungen[0])
        self.assertIn('LOCHSTREIFENKORB', meldungen[1])
        self.assertEqual(G.leser_in_den_korb(r, ausgabe=meldungen.append), 0)    # zweites Mal: nichts mehr, keine Meldung
        self.assertEqual(len(meldungen), 2)

    def test_punktdateien_und_unterordner_bleiben_unbeachtet(self):
        os.makedirs(os.path.join(self.d, 'unter'))
        schreibe(os.path.join(self.d, 'unter'), 'x.txt', ['00000001'])
        schreibe(self.d, '.versteckt', ['00000010'])
        schreibe(self.d, 'echt.txt', ['00000100'])
        self.assertEqual(GrafikLeser(self.d).naechste(), '00000100')

    def test_fehler_sind_konfigfehler(self):
        schreibe(self.d, 'kaputt.txt', ['00000001', 'xyz'])
        with self.assertRaises(KonfigFehler):
            GrafikLeser(self.d).naechste()
        with self.assertRaises(KonfigFehler):
            GrafikLeser(os.path.join(self.d, 'gibt_es_nicht')).naechste()

    def test_korb_ist_eine_datei_datei_bleibt_liegen(self):
        schreibe(self.d, KORB, ['egal'])                         # LOCHSTREIFENKORB als Datei
        os.makedirs(os.path.join(self.d, 'l'))
        l = os.path.join(self.d, 'l')
        schreibe(l, 'band.txt', ['00000001'])
        with open(os.path.join(l, KORB), 'w'):
            pass
        with self.assertRaises(KonfigFehler):
            GrafikLeser(l).naechste()
        self.assertTrue(os.path.isfile(os.path.join(l, 'band.txt')))

    def test_wartet_aktiv_ruft_haken_und_nimmt_neue_datei(self):
        le = GrafikLeser(self.d, takt=0.01)
        aufrufe = []

        def haken():
            aufrufe.append(le.wartet)
            if len(aufrufe) == 3:
                schreibe(self.d, 'spaet.txt', ['00000001'])
        le.aufruf_beim_warten = haken
        self.assertEqual(le.naechste(), '00000001')
        self.assertEqual(aufrufe, [True, True, True])
        self.assertFalse(le.wartet)

    def test_ausnahme_im_haken_laesst_zustand_heil(self):
        le = GrafikLeser(self.d, takt=0.01)

        def haken():
            raise RuntimeError('H')
        le.aufruf_beim_warten = haken
        with self.assertRaises(RuntimeError):
            le.naechste()
        self.assertFalse(le.wartet)
        schreibe(self.d, 'band.txt', ['00000001'])
        le.aufruf_beim_warten = None
        self.assertEqual(le.naechste(), '00000001')

    def test_abbrechen_beendet_das_warten(self):
        le = GrafikLeser(self.d, takt=0.01)
        threading.Timer(0.1, le.abbrechen).start()
        with self.assertRaises(GrafikAbbruch):
            le.naechste()


class StanzerEinheit(unittest.TestCase):
    def test_anlegen_anhaengen_nie_ueberschreiben(self):
        with tempfile.TemporaryDirectory() as d:
            ordner = os.path.join(d, 'neu', 'Stanzer1')
            GrafikStanzer(ordner).stanze(0o101)
            self.assertEqual(inhalt(os.path.join(ordner, 'stanzer.ls')), '01000001\n')
            GrafikStanzer(ordner).stanze(0o377)                  # zweiter Start: fortschreiben
            self.assertEqual(inhalt(os.path.join(ordner, 'stanzer.ls')), '01000001\n11111111\n')

    def test_pfad_ist_eine_datei(self):
        with tempfile.TemporaryDirectory() as d:
            p = schreibe(d, 'datei.txt', ['x'])
            with self.assertRaises(KonfigFehler):
                GrafikStanzer(p).stanze(1)


class Start(unittest.TestCase):
    def test_gleicher_ordner_ist_startfehler(self):
        with tempfile.TemporaryDirectory() as d:
            with self.assertRaises(KonfigFehler):
                pruefe_verschieden(d, d + os.sep)
            self.assertEqual(G.hauptprogramm(['--leser1', d, '--leser2', d]), G.RC_START)

    def test_verschiedene_ordner_gehen(self):
        with tempfile.TemporaryDirectory() as d1, tempfile.TemporaryDirectory() as d2:
            pruefe_verschieden(d1, d2)
            pruefe_verschieden(d1, None)


# 0000: Sprung nach 2000; 2000: Anwahl Kanal K1 (Leser 1); 2001: Eingabe-Halt 1. Art; 2002: unbedingter Stopp;
# Zelle 0001 = 1 (das addiert die Eingabe der Ziffer 1 zum AC). Wie Tests/lb-002_ohne_Irrung_Zeichen.txt.
LB002 = {0: 0o00002000000, 0o2000: 0o00004600030, 0o2001: 0o010, 0o2002: 0o020, 1: 1}
# G4-029: 2000: Anwahl K1 (Leser 1); 2001: Eingabe-Halt (liest EIN Zeichen); 2002: Anwahl K2 (Leser 2); 2003: Eingabe-Halt (Leser 2 leer: wartet);
# 2004: Stopp. Leser 1 behaelt so eine teilgelesene Datei und eine wartende Datei, waehrend der Rechner im Halt auf Leser 2 steht.
LB_NETZAUS = {0: 0o00002000000, 0o2000: 0o00004600030, 0o2001: 0o010, 0o2002: 0o00004500030, 0o2003: 0o010, 0o2004: 0o020, 1: 1}


class MitRechner(Basis):
    def leser_ordner(self):
        d = os.path.join(self.verz, 'Leser1')
        os.makedirs(d)
        return d

    def starte(self, r):
        self.tasten(r, 'H', 'G')
        erg = {}

        def lauf():
            r.taste('R')
            erg['r'] = r.lauf_wenn_gewuenscht()
        t = threading.Thread(target=lauf)
        t.start()
        return t, erg

    def test_lochbild_wird_gelesen_und_datei_wandert_in_den_korb(self):
        d = self.leser_ordner()
        schreibe(d, 'lb.txt', ['00000001'])
        r = self.rechner(LB002)
        G.richte_geraete_ein(r, leser1=d)
        t, erg = self.starte(r)
        t.join(10)
        self.assertFalse(t.is_alive())
        m = r.m
        self.assertEqual((m.BZ, m.AC, m.fl['US'], m.fl['E'], m.fl['FE']), (0o2003, 1, 1, 0, 0))   # wie lb-002 in TEST
        self.assertTrue(os.path.isfile(os.path.join(d, KORB, 'lb.txt')))

    def test_leerer_ordner_wartet_dann_kommt_die_datei(self):
        d = self.leser_ordner()
        r = self.rechner(LB002)
        G.richte_geraete_ein(r, leser1=d)
        t, erg = self.starte(r)
        le = r.m.leser[1]
        for _ in range(200):
            if le.wartet:
                break
            time.sleep(0.02)
        self.assertTrue(le.wartet, 'der Leser muss im Eingabe-Halt aktiv warten')
        self.assertTrue(t.is_alive())
        self.assertEqual(r.m.fl['E'], 1, 'Lampe E leuchtet beim Warten')
        schreibe(d, 'spaet.txt', ['00000001'])
        t.join(10)
        self.assertFalse(t.is_alive())
        self.assertEqual((r.m.BZ, r.m.AC), (0o2003, 1))

    def test_netz_aus_waehrend_der_rechner_auf_leser_2_wartet_alle_streifen_in_den_korb(self):
        """G4-029 mit laufendem Rechner-Thread: Leser 1 hat eine teilgelesene und eine wartende Datei, Leser 2 ist leer und der Rechner
        wartet dort. Netz-Aus (leser_in_den_korb) schiebt alles in die Koerbe und beendet das Warten (GrafikAbbruch im Rechner-Thread)."""
        d1 = self.leser_ordner()
        d2 = os.path.join(self.verz, 'Leser2')
        os.makedirs(d2)
        schreibe(d1, 'a_teil.txt', ['00000001', '00000010'], mtime=1_000_000_000_000_000_000)
        schreibe(d1, 'b_wartet.txt', ['00000100'], mtime=2_000_000_000_000_000_000)
        r = self.rechner(LB_NETZAUS)
        G.richte_geraete_ein(r, leser1=d1, leser2=d2)
        self.tasten(r, 'H', 'G')
        erg = {}

        def lauf():
            try:
                r.taste('R')
                erg['r'] = r.lauf_wenn_gewuenscht()
            except GrafikAbbruch as e:
                erg['abbruch'] = str(e)
        t = threading.Thread(target=lauf)
        t.start()
        le2 = r.m.leser[2]
        for _ in range(300):
            if le2.wartet:
                break
            time.sleep(0.02)
        self.assertTrue(le2.wartet, 'der Rechner muss im Eingabe-Halt auf Leser 2 warten')
        self.assertTrue(os.path.isfile(os.path.join(d1, 'a_teil.txt')), 'vor Netz-Aus liegt die teilgelesene Datei noch im Leser 1')
        meldungen = []
        self.assertEqual(G.leser_in_den_korb(r, ausgabe=meldungen.append), 2)
        t.join(10)
        self.assertFalse(t.is_alive(), 'Netz-Aus muss das Warten beenden')
        self.assertEqual(sorted(os.listdir(os.path.join(d1, KORB))), ['a_teil.txt', 'b_wartet.txt'])
        self.assertEqual([x for x in os.listdir(d1) if x != KORB], [])
        self.assertEqual(len(meldungen), 1)

    def test_h_beendet_das_warten_und_die_datei_bleibt_nutzbar(self):
        d = self.leser_ordner()
        r = self.rechner(LB002)
        G.richte_geraete_ein(r, leser1=d)
        t, erg = self.starte(r)
        le = r.m.leser[1]
        for _ in range(200):
            if le.wartet:
                break
            time.sleep(0.02)
        self.assertTrue(le.wartet)
        r.unterbrechen()
        t.join(10)
        self.assertFalse(t.is_alive(), 'H muss das Warten auf den Leser beenden')
        self.assertFalse(le.wartet)
        self.assertEqual(r.m.fl['H'], 1)


if __name__ == '__main__':
    unittest.main(verbosity=2)
