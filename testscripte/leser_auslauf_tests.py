#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
leser_auslauf_tests.py - Tests fuer das Auslaufen des Lochstreifens im TEST-Interpreter (Klasse Leser in c8205_interp.py, ab 0.95-024).
Zweck: Man weiss danach, dass der Streifen mit dem Lesen des letzten Lochbilds aus dem Leser ist, wenn nur noch Leerzeilen (Transportlochungen)
oder das Dateiende folgen, dass er es nicht ist, solange noch ein Lochbild oder eine ungueltige Zeile folgt, und dass ein Streifen mit Leerzeilen
am Ende den Lauf eines Programms nicht veraendert.
Aufruf:  python3 testscripte/leser_auslauf_tests.py        (aus dem Projektordner; rund 5 s)
"""
import os
import subprocess
import sys
import tempfile
import unittest

PROJEKT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, PROJEKT)
from c8205_interp import Leser, KonfigFehler        # noqa: E402

D1, D2, D3 = '00000001', '00000010', '00000100'      # drei Lochbilder mit ungerader Lochzahl


def schreibe(ordner, name, zeilen):
    p = os.path.join(ordner, name)
    with open(p, 'w', encoding='utf-8') as f:
        f.write(''.join(z + '\n' for z in zeilen))
    return p


class LeserAuslauf(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.d = self.tmp.name

    def tearDown(self):
        self.tmp.cleanup()

    def lies(self, le, n):
        """Liest n Lochbilder; liefert die Liste der Lochbilder und die Liste im_leser nach jedem Lochbild."""
        z, im = [], []
        for _ in range(n):
            z.append(le.naechste())
            im.append(le.im_leser)
        return z, im

    def test_leerzeilen_am_ende(self):
        le = Leser(schreibe(self.d, 'a.txt', [D1, D2, D3, '', '', '']))
        self.assertFalse(le.im_leser)                       # vor dem ersten Lesen liegt kein Streifen im Leser
        z, im = self.lies(le, 3)
        self.assertEqual(z, [D1, D2, D3])
        self.assertEqual(im, [True, True, False])           # mit dem letzten Lochbild ausgelaufen, nicht erst beim naechsten Befehl

    def test_dateiende_ohne_leerzeile(self):
        p = os.path.join(self.d, 'b.txt')
        with open(p, 'w', encoding='utf-8') as f:
            f.write(D1 + '\n' + D2)                          # ohne Zeilenende am Dateiende
        z, im = self.lies(Leser(p), 2)
        self.assertEqual((z, im), ([D1, D2], [True, False]))

    def test_leerzeilen_vorn_und_dazwischen(self):
        le = Leser(schreibe(self.d, 'c.txt', ['', D1, '', '', D2, '']))
        z, im = self.lies(le, 2)
        self.assertEqual((z, im), ([D1, D2], [True, False]))   # nach D1 folgt noch D2: noch nicht ausgelaufen

    def test_ein_lochbild(self):
        z, im = self.lies(Leser(schreibe(self.d, 'd.txt', [D1])), 1)
        self.assertEqual((z, im), ([D1], [False]))

    def test_ungueltige_zeile_spaeter_ist_keine_transportlochung(self):
        le = Leser(schreibe(self.d, 'e.txt', [D1, '', 'xyz']))
        self.assertEqual(le.naechste(), D1)
        self.assertTrue(le.im_leser)                         # nicht ausgelaufen
        with self.assertRaises(KonfigFehler):
            le.naechste()

    def test_zeile_nur_nullen_ist_ein_lochbild(self):
        # 00000000 ist keine Leerzeile: der Leser liefert es (a032 meldet dann FE); ausgelaufen ist der Streifen erst danach.
        le = Leser(schreibe(self.d, 'f.txt', [D1, '00000000', '']))
        z, im = self.lies(le, 2)
        self.assertEqual((z, im), ([D1, '00000000'], [True, False]))

    def test_verzeichnis_leere_datei_und_zwei_streifen(self):
        schreibe(self.d, '1_leer.txt', ['', ''])
        schreibe(self.d, '2_a.txt', [D1, D2, ''])
        schreibe(self.d, '3_b.txt', [D3])
        le = Leser(self.d)
        z, im = self.lies(le, 3)
        self.assertEqual(z, [D1, D2, D3])
        self.assertEqual(im, [True, False, False])           # Streifen 2 laeuft mit D2 aus, Streifen 3 mit D3

    def test_nach_dem_auslaufen_wird_ein_weiterer_streifen_geholt(self):
        le = Leser(schreibe(self.d, 'g.txt', [D1]))
        self.assertEqual(le.naechste(), D1)
        self.assertFalse(le.im_leser)

        class Wartet(Exception):
            pass

        def stapel_naechste():
            raise Wartet()                                   # an dieser Stelle wartet der echte Stapel (endlos, still)
        le.stapel.naechste = stapel_naechste
        with self.assertRaises(Wartet):
            le.naechste()


class LauftUnveraendert(unittest.TestCase):
    def test_band_mit_leerzeilen_am_ende_aendert_den_lauf_nicht(self):
        """Bandkopie (Tests/k1_leser_stanzer.test): Band mit Leerzeilen hinter dem Endzeichen ':' stanzt dieselben 28 Zeilen."""
        quelle = os.path.join(PROJEKT, 'Test-virtuelleGeraete', 'Leser1_02', 'lb_kopie_quelle.txt')
        with open(quelle, encoding='utf-8') as f:
            zeilen = [x.strip() for x in f if x.strip()]
        with tempfile.TemporaryDirectory() as tmp:
            band = schreibe(tmp, 'band.txt', zeilen + ['', '', ''])
            stanzer = os.path.join(tmp, 'stanzer.txt')
            with open(os.path.join(PROJEKT, 'Tests', 'k1_leser_stanzer.test'), encoding='utf-8') as f:
                text = f.read()
            ersetzt = []
            for z in text.split('\n'):
                if z.startswith('--leser1 '):
                    z = '--leser1 ' + band
                elif z.startswith('--stanzer1 '):
                    z = '--stanzer1 ' + stanzer
                elif z.startswith('#TROMMEL=KEEP'):
                    z = '#TROMMEL=LEER'
                ersetzt.append(z)
            test = os.path.join(tmp, 'k1.test')
            with open(test, 'w', encoding='utf-8') as f:
                f.write('\n'.join(ersetzt))
            env = dict(os.environ, LC_ALL='C.UTF-8')
            r = subprocess.run([sys.executable, '-I', os.path.join(PROJEKT, 'c8205_interp.py'), '--MODUS=TEST',
                                '--out', os.path.join(tmp, 'protokoll'), test],        # Protokoll im Temp-Ordner, nicht im Projekt
                               cwd=PROJEKT, env=env, capture_output=True, text=True, timeout=60)
            ausgabe = []
            if os.path.exists(stanzer):
                with open(stanzer, encoding='utf-8') as f:
                    ausgabe = [x.strip() for x in f if x.strip()]
            self.assertEqual(len(ausgabe), len(zeilen) - 1, r.stdout[-400:] + r.stderr[-400:])   # ohne das Endzeichen ':'
            self.assertEqual(ausgabe, zeilen[:-1])


if __name__ == '__main__':
    unittest.main(verbosity=1)
