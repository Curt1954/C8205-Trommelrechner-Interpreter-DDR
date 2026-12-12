#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""kette520_messung.py - Takte je Ziffer der Stufenkette (B 4.4, kette520.asm), gemessen mit GRAFIK, fuer mehrere S0A (Version 0.01-001, 05.12.2026)

Aufruf (von ueberall): python3 Assembler/BIS-Bausteine/Bst4.4/kette520/kette520_messung.py [S0A ...]   (ohne Angabe: alle zulaessigen S0A)
Je S0A: Generator mit KETTE_S0A, asm_und_test.sh (Rueckgabecode 0 verlangt), Trommel mit KEP, Programm laden (--LOADONLY), GRAFIK ohne Fenster mit
Taktprotokoll (H G R). Gemessen wird die virtuelle Zeit vt in Wortzeiten (104 us): Abstand von Ausgabebefehl zu Ausgabebefehl innerhalb einer Zahl
(Ziffer zu Ziffer, ohne Geraetezeit). Grenze fuer den Stanzer (50 Zeichen/s): 192 Wortzeiten.
"""
import os, subprocess, sys, tempfile, statistics as st
HIER = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HIER, '..', '..', '..', '..'))
sys.path.insert(0, os.path.join(HIER, '..'))
from bst4_4_zeitmessung import befehle       # noqa: E402  (Taktprotokoll in Befehle zerlegen)
ZULAESSIG = [3, 4, 9, 10, 16, 22, 23, 29]


def messe(s0a, w):
    env = dict(os.environ, LC_ALL='C.UTF-8', KETTE_S0A=str(s0a))
    r = subprocess.run(['bash', 'Assembler/asm_und_test.sh', 'BIS-Bausteine/Bst4.4/kette520', 'kette520'], cwd=ROOT, env=env, capture_output=True, text=True)
    if r.returncode != 0:
        return None, 'asm_und_test rc %d' % r.returncode
    trom = os.path.join(w, 'trommel_%d.txt' % s0a)
    subprocess.run([sys.executable, '-I', 'testscripte/erzeuge_leere_trommel.py', '--kep', '--aus', trom], cwd=ROOT, env=env, capture_output=True, check=True)
    r = subprocess.run([sys.executable, '-I', 'c8205_interp.py', '--MODUS=TEST', '--LOADONLY', '--trommel', trom,
                        'Assembler/BIS-Bausteine/Bst4.4/kette520/kette520.test'], cwd=ROOT, env=env, capture_output=True, text=True)
    takt = os.path.join(w, 'takt_%d.tsv' % s0a)
    r = subprocess.run([sys.executable, 'c8205_grafik.py', '--ohne-fenster', '--STUMM', '--trommelzeit', 'schnell', '--trommel', trom,
                        '--entwickler-tasten', 'H G R', '--taktprotokoll', takt, '--takt-max', '0'], cwd=ROOT, env=env, capture_output=True, text=True)
    if not os.path.exists(takt):
        return None, 'GRAFIK rc %d: %s' % (r.returncode, (r.stdout + r.stderr)[-300:])
    bef = befehle(takt)
    abst, letzte = [], None
    for b in bef:
        if b['op'] == '030' and b['br'] not in ('4500', '2720'):
            if letzte is not None: abst.append(b['vt3'] - letzte)
            letzte = b['vt3']
        elif b['op'] == '030' and b['br'] == '2720':
            letzte = None                                      # Zahl zu Ende: kein Abstand ueber die Zeilenschaltung
    return abst, ''


def main():
    ws = [int(a) for a in sys.argv[1:]] or ZULAESSIG
    w = tempfile.mkdtemp()
    for s0a in ws:
        abst, fehl = messe(s0a, w)
        if abst is None:
            print('S0A %2d: %s' % (s0a, fehl)); continue
        print('S0A %2d: %3d Abstaende Ziffer zu Ziffer, Mittel %5.1f, Median %5.1f, kleinster %3d, groesster %3d Wortzeiten (Grenze Stanzer 192)'
              % (s0a, len(abst), st.mean(abst), st.median(abst), min(abst), max(abst)))
    return 0


if __name__ == '__main__':
    sys.exit(main())
