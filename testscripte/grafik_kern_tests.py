#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
grafik_kern_tests.py - Tests des GRAFIK-Kerns (Stufe 1), soweit sie ueber den Gleichwertigkeitstest hinausgehen:
Dauerbetrieb am Pult (pult_modus=True), Unterbrechung durch H, Eingabe ueber die Warteschlange mit zwei Quellen (T/SW) aus
einem zweiten Thread, Abbruch, Bahnsperre und Schalterdatei ueber GrafikTrommel, Beobachtung der Schalterdatei im Betrieb (G5-004)
und das Hilfsprogramm c8205_basp_setzen.py.
Aufruf:  python3 testscripte/grafik_kern_tests.py        (aus dem Projektordner; braucht das gebaute C-Modul in c-module/python/)
"""
import contextlib
import importlib.util
import io
import os
import sys
import tempfile
import threading
import time
import unittest

PROJEKT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, PROJEKT); sys.path.insert(0, os.path.join(PROJEKT, 'grafik-interpreter-module'))
import c8205_interp as I          # noqa: E402
import c8205_grafik as G          # noqa: E402
from grafik_trommel import GrafikTrommel, GrafikAbbruch   # noqa: E402

GRAPH = None


def graph():
    global GRAPH
    if GRAPH is None:
        GRAPH = G.lade_graph(os.path.join(PROJEKT, 'markdown-dateien'))
    return GRAPH


def trommel_datei(verz, zellen):
    """Trommeldatei mit den Zellen {adresse: wert}, Rest 0."""
    pfad = os.path.join(verz, 'trommel.txt')
    with open(pfad, 'w', encoding='utf-8', newline='') as f:
        f.write(''.join(f'{a:04o}: {zellen.get(a, 0):011o}\n' for a in range(4096)))
    return pfad


class Basis(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.verz = self.tmp.name

    def tearDown(self):
        if getattr(self, 'trommel', None):
            self.trommel.schliessen()
        self.tmp.cleanup()

    def rechner(self, zellen, basp='000000', **kw):
        self.trommel = GrafikTrommel(trommel_datei(self.verz, zellen), basp=basp)
        return G.Rechner(graph(), self.trommel, pult_modus=True, **kw)

    def tasten(self, r, *ts):
        for t in ts:
            r.taste(t)
            r.lauf_wenn_gewuenscht()


class Dauerbetrieb(Basis):
    def test_stopp_st_r_setzt_fort(self):
        # 0001: unbedingter Sprung nach 0002 ist nicht noetig: Programm ab 0000: Stopp (020), danach Stopp (020) noch einmal
        r = self.rechner({0: 0o00000020020 | (1 << 9), 1: 0o00000020020 | (2 << 9), 2: 0o00000020020})
        self.tasten(r, 'H', 'G', 'R')
        self.assertTrue(r.m.halted)
        self.assertEqual(r.m.fl['US'], 1)
        bz1 = r.m.BZ
        self.tasten(r, 'H', 'R')                   # H hebt den Halt auf, R setzt fort
        self.assertTrue(r.m.halted or r.m.fl['US'])
        self.assertNotEqual((r.m.BZ, r.m.halt_grund), (None, None))
        self.assertGreaterEqual(r.m.BZ, bz1)

    def test_h_unterbricht_endlosschleife(self):
        # 0000: Operationsteil 000 = unbedingter Sprung, Adressteil 0000 -> Sprung auf sich selbst (Endlosschleife)
        r = self.rechner({0: (0 << 9) | 0o000})
        self.tasten(r, 'H', 'G')
        ergebnis = {}

        def lauf():
            r.taste('R')
            ergebnis['r'] = r.lauf_wenn_gewuenscht()

        t = threading.Thread(target=lauf)
        t.start()
        time.sleep(0.5)
        self.assertTrue(t.is_alive(), 'der Lauf muss ohne Eingriff weiterlaufen')
        r.unterbrechen()
        t.join(10)
        self.assertFalse(t.is_alive(), 'H muss den Lauf an der Befehlsgrenze anhalten')
        self.assertEqual(r.m.fl['H'], 1)
        self.assertTrue(ergebnis['r']['ok'])
        self.assertIn('Unterbrechung', ergebnis['r']['grund'])

    def test_k0_warteschlange_zwei_quellen(self):
        # Operationsteil 010 = Eingabebefehl 1. Art (030-037 waeren Ausgabe!), Kanal K0, Stellung T:
        # Zeichen kommt nur von T; ein Zeichen von SW wird nicht angenommen
        r = self.rechner({0: 0o010, 1: 0o020})              # 0000: Eingabe, 0001: Stopp
        k0 = r.m.k0
        self.tasten(r, 'H', 'G')
        ergebnis = {}

        def lauf():
            r.taste('R')
            ergebnis['r'] = r.lauf_wenn_gewuenscht()

        t = threading.Thread(target=lauf)
        t.start()
        for _ in range(100):
            if k0.erwartet('T'):
                break
            time.sleep(0.02)
        self.assertTrue(k0.erwartet('T'), 'der Rechner muss im Eingabe-Halt auf T warten')
        self.assertFalse(k0.erwartet('SW'))
        self.assertFalse(k0.annehmen('SW', 'A'), 'SW-Zeichen werden bei Stellung T nicht angenommen')
        self.assertTrue(k0.annehmen('T', '5'))
        t.join(10)
        self.assertFalse(t.is_alive())
        self.assertEqual(r.m.fl['E'], 0)
        # Die Ziffer wird im AR nur eingeodert und mit dem naechsten Befehl (0001: Stopp) ueberschrieben; geprueft wird
        # daher der Ablauf: Eingabe-Halt beendet (E=0), Folgebefehl 0001 ausgefuehrt (BZ=0002, unbedingter Stopp).
        self.assertEqual(r.m.BZ, 0o2)
        self.assertEqual(r.m.halt_grund, 'Unbedingter Stop (US:=1)')

    def test_abbruch_waehrend_eingabe_halt(self):
        r = self.rechner({0: 0o010})                        # 010 = Eingabebefehl 1. Art
        self.tasten(r, 'H', 'G')
        fehler = {}

        def lauf():
            try:
                r.taste('R')
                r.lauf_wenn_gewuenscht()
            except GrafikAbbruch as e:
                fehler['e'] = e

        t = threading.Thread(target=lauf)
        t.start()
        time.sleep(0.3)
        r.abbrechen()
        t.join(10)
        self.assertFalse(t.is_alive())
        self.assertIn('e', fehler)


class GKanal(Basis):
    """G4-019: G stellt den Kanal der eingerasteten Kanaltaste ein; nur ist keine andere eingerastet, gilt K0."""
    def neu(self):
        if getattr(self, 'trommel', None):              # die Trommel eines frueheren Rechners im selben Test zuerst schliessen
            self.trommel.schliessen(); self.trommel = None
        return self.rechner({})
    def kanal(self, r):
        m = r.m
        return ('K0' if not (m.fl['K1'] or m.fl['K2'] or m.fl['K3']) else [f'K{k}' for k in (1, 2, 3) if m.fl[f'K{k}']][0], m.fl['T'], m.fl['SW'])
    def test_g_stellt_den_kanal_der_gedrueckten_kanaltaste_ein(self):
        for kn in (1, 2, 3):
            r = self.neu(); self.tasten(r, 'H', f'K{kn}', 'G')
            self.assertEqual(self.kanal(r), (f'K{kn}', 0, 0), kn)
    def test_g_ohne_andere_kanaltaste_k0_mit_t_oder_sw(self):
        r = self.neu(); self.tasten(r, 'H', 'G'); self.assertEqual(self.kanal(r), ('K0', 1, 0))
        r = self.neu(); self.tasten(r, 'H', 'SW=1', 'G'); self.assertEqual(self.kanal(r), ('K0', 0, 1))
    def test_kanaltaste_zurueck_auf_k0_dann_g_k0(self):
        r = self.neu(); self.tasten(r, 'H', 'K2', 'G', 'K0', 'G'); self.assertEqual(self.kanal(r), ('K0', 1, 0))
    def test_g_nach_kanalwechsel_mehrfach_bleibt_der_kanal(self):
        r = self.neu(); self.tasten(r, 'H', 'K3', 'G', 'G', 'G'); self.assertEqual(self.kanal(r), ('K3', 0, 0))
        self.tasten(r, 'K1', 'G'); self.assertEqual(self.kanal(r), ('K1', 0, 0))
    def test_g_bei_gehaltenem_e_aendert_den_kanal_nicht(self):
        r = self.neu(); self.tasten(r, 'H', 'K2', 'E+', 'G'); self.assertEqual(self.kanal(r)[0], 'K2')


class TrommelUndBahnsperre(Basis):
    def test_schalterdatei_und_sperre(self):
        r = self.rechner({0o100: 7}, basp='100000')
        self.assertEqual(self.trommel.basp_stellung, '100000')
        self.trommel.wr(0, 0o777)                    # Spur 0 gesperrt
        self.assertEqual(self.trommel.rd(0), 0)
        self.assertEqual(self.trommel.gesperrte_schreibzugriffe, 1)
        self.trommel.wr(0o100, 0o11)                  # Spur 2 offen
        self.assertEqual(self.trommel.rd(0o100), 0o11)
        self.trommel.schliessen()
        self.trommel = GrafikTrommel(os.path.join(self.verz, 'trommel.txt'))     # ohne --BASP: Stellung aus der Datei
        self.assertEqual(self.trommel.basp_stellung, '100000')

    def test_fehlerhafte_trommeldatei(self):
        pfad = os.path.join(self.verz, 'kaputt.txt')
        with open(pfad, 'w') as f:
            f.write('0000: 1\n')
        with self.assertRaises(I.KonfigFehler):
            GrafikTrommel(pfad)

    def test_wartezeit_ist_echt(self):
        self.rechner({})
        t0 = time.perf_counter()
        for a in range(0, 32 * 40, 33):
            self.trommel.rd(a)
        self.assertGreater(self.trommel.wartezeit_summe, 0)
        self.assertGreater(time.perf_counter() - t0, 0.0005)


class BahnsperreImBetrieb(Basis):
    """G5-004: GRAFIK beobachtet die Schalterdatei; eine neue Stellung (z. B. vom Hilfsprogramm) gilt ohne Neustart."""

    def setUp(self):
        super().setUp()
        self.fehler = io.StringIO()
        self._umleitung = contextlib.redirect_stderr(self.fehler)
        self._umleitung.__enter__()

    def tearDown(self):
        super().tearDown()
        self._umleitung.__exit__(None, None, None)

    def trommel_neu(self, **kw):
        self.trommel = GrafikTrommel(trommel_datei(self.verz, {}), **kw)
        return self.trommel

    def schreibe(self, text):
        with open(self.trommel.basp_datei, 'wb') as f:
            f.write(text)

    def warte_auf(self, stellung, sekunden=3.0):
        ende = time.monotonic() + sekunden
        while time.monotonic() < ende and self.trommel.basp_stellung != stellung:
            time.sleep(0.02)
        return self.trommel.basp_stellung == stellung

    def test_dateiname_regel_wie_im_c_modul(self):
        from grafik_trommel import basp_dateiname
        self.assertEqual(basp_dateiname('/a/b/trommel.txt'), '/a/b/trommel.basp')
        self.assertEqual(basp_dateiname('/a.b/trommel'), '/a.b/trommel.basp')
        self.assertEqual(basp_dateiname('trommel.alt.txt'), 'trommel.alt.basp')
        self.assertEqual(basp_dateiname('/a/.versteckt'), '/a/.versteckt.basp')
        self.assertEqual(basp_dateiname('C:\\x\\t.txt'), 'C:\\x\\t.basp')

    def test_stellung_wechselt_im_betrieb(self):
        t = self.trommel_neu(basp='100000')
        t.wr(0, 0o777)
        self.assertEqual(t.rd(0), 0)                              # Spur 0 gesperrt
        self.schreibe(b'000000\n')
        self.assertTrue(self.warte_auf('000000'))
        t.wr(0, 0o777)
        self.assertEqual(t.rd(0), 0o777)                          # jetzt offen, ohne Neustart
        self.schreibe(b'100000\n')
        self.assertTrue(self.warte_auf('100000'))
        t.wr(0, 0o11)
        self.assertEqual(t.rd(0), 0o777)                          # wieder gesperrt
        self.assertIn('Bahnsperrenschalter im Betrieb auf 000000 gesetzt', self.fehler.getvalue())

    def test_unvollstaendige_oder_falsche_datei_wird_ignoriert(self):
        t = self.trommel_neu(basp='100000')
        for text in (b'', b'1010', b'abcdef\n', b'1000000\n'):
            self.schreibe(text)
            time.sleep(0.4)
            self.assertEqual(t.basp_stellung, '100000', text)
        self.schreibe(b'111100\n')
        self.assertTrue(self.warte_auf('111100'))

    def test_fehlende_datei_aendert_nichts(self):
        t = self.trommel_neu(basp='100000')
        os.remove(t.basp_datei)
        time.sleep(0.4)
        self.assertEqual(t.basp_stellung, '100000')
        self.assertTrue(t._basp_thread.is_alive())

    def test_ohne_beobachtung_bleibt_die_stellung(self):
        t = self.trommel_neu(basp='100000', basp_takt=None)
        self.assertIsNone(t._basp_thread)
        self.schreibe(b'000000\n')
        time.sleep(0.4)
        self.assertEqual(t.basp_stellung, '100000')
        self.assertEqual(t.basp_pruefen(), '000000')              # von Hand einmal abfragen

    def test_schliessen_beendet_den_beobachter(self):
        t = self.trommel_neu(basp='100000')
        th = t._basp_thread
        self.assertTrue(th.is_alive())
        t.schliessen()
        th.join(2.0)
        self.assertFalse(th.is_alive())

    def test_hilfsprogramm_wirkt_auf_laufende_trommel(self):
        t = self.trommel_neu(basp='100000')
        hilfe = hilfsprogramm_basp()
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(hilfe.main(['--BASP=111100', '--TROMMEL=' + t.pfad]), 0)
        self.assertTrue(self.warte_auf('111100'))


def hilfsprogramm_basp():
    spec = importlib.util.spec_from_file_location('c8205_basp_setzen', os.path.join(PROJEKT, 'Hilfsprogramme', 'c8205_basp_setzen.py'))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


class HilfsprogrammBasp(unittest.TestCase):
    def test_trommel_schreibt_die_schalterdatei_daneben(self):
        m = hilfsprogramm_basp()
        with tempfile.TemporaryDirectory() as d:
            with contextlib.redirect_stdout(io.StringIO()):
                self.assertEqual(m.main(['--BASP=111100', '--TROMMEL=' + os.path.join(d, 'trommel.txt')]), 0)
            with open(os.path.join(d, 'trommel.basp'), 'rb') as f:
                self.assertEqual(f.read(), b'111100\n')
            self.assertEqual(os.listdir(d), ['trommel.basp'])     # die Trommeldatei wird nicht angelegt

    def test_ungueltige_stellung_und_fehlender_ordner(self):
        m = hilfsprogramm_basp()
        with tempfile.TemporaryDirectory() as d, contextlib.redirect_stderr(io.StringIO()):
            with self.assertRaises(SystemExit) as e:
                m.main(['--BASP=11110', '--TROMMEL=' + os.path.join(d, 'trommel.txt')])
            self.assertEqual(e.exception.code, 2)
            self.assertEqual(os.listdir(d), [])
            self.assertEqual(m.main(['--BASP=000000', '--TROMMEL=' + os.path.join(d, 'fehlt', 'trommel.txt')]), 2)


if __name__ == '__main__':
    unittest.main(verbosity=2)
