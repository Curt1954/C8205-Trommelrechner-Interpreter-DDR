#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""bst4_4_anlauf_profil.py - Anlauf von B 4.4 je Befehl (Version 0.01-001, 06.12.2026)

Aufruf (von ueberall):  python3 Assembler/BIS-Bausteine/Bst4.4/bst4_4_anlauf_profil.py [--takt DATEI] [--aufruf N] [--liste]
  --takt DATEI  Taktprotokoll der Zeitmessung (Vorgabe: <Arbeitsordner>/mess/takt.tsv; erzeugt von bst4_4_zeitmessung.py --arbeit ORDNER --behalten,
                dazu --arbeit ORDNER angeben)
  --arbeit ORDNER  Arbeitsordner der Zeitmessung (Vorgabe /home/claude/zm)
  --aufruf N    Nummer des Aufrufs (0 = erster) fuer die Befehlsliste; --liste gibt sie aus (Adresse Operand, Operationscode, Wortzeiten bis zum naechsten Befehl)
Ausgabe: je Aufruf die Wortzeiten vom Aufruf (025 7557) bis zum ersten Ausgabebefehl 030 (Anlauf), Mittel in ms (Wortzeit 104 us), und eine Haeufigkeitstabelle
der Befehlskosten (5 = ideal, 37 = eine Umdrehung verloren). Aus dieser Tabelle liest man, wie viele Befehle des Anlaufs noch unplatziert sind.
Rueckgabecode 0, 3 bei fehlender Datei.
"""
import argparse, collections, importlib.util, os, statistics as st, sys

HIER = os.path.dirname(os.path.abspath(__file__))
WZ_MS = 0.104


def lade_zeitmessung():
    sp = importlib.util.spec_from_file_location('bst4_4_zeitmessung', os.path.join(HIER, 'bst4_4_zeitmessung.py'))
    mod = importlib.util.module_from_spec(sp)
    sp.loader.exec_module(mod)
    return mod


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--arbeit', default='/home/claude/zm')
    ap.add_argument('--takt')
    ap.add_argument('--aufruf', type=int, default=0)
    ap.add_argument('--liste', action='store_true')
    a = ap.parse_args()
    takt = a.takt or os.path.join(a.arbeit, 'mess', 'takt.tsv')
    if not os.path.exists(takt):
        print('bst4_4_anlauf_profil: Taktprotokoll fehlt: %s (erst bst4_4_zeitmessung.py --arbeit ORDNER --behalten)' % takt, file=sys.stderr)
        return 3
    bef = lade_zeitmessung().befehle(takt)
    aufrufe, i = [], 0
    while i < len(bef):
        if bef[i]['op'] == '025' and bef[i]['br'] == '7557':
            j = i + 1
            while j < len(bef) and bef[j]['op'] != '030':
                j += 1
            if j < len(bef):
                aufrufe.append((i, j))
            while j < len(bef) and not (bef[j]['op'] == '030' and bef[j]['br'] == '2720'):
                j += 1
            i = j
        i += 1
    if not aufrufe:
        print('bst4_4_anlauf_profil: keine Aufrufe von 7557 gefunden', file=sys.stderr)
        return 3
    kosten = collections.Counter()
    anlauf = []
    for k, (i, j) in enumerate(aufrufe):
        wz = bef[j]['vt3'] - bef[i]['vt3']
        anlauf.append(wz)
        for q in range(i, j):
            kosten[bef[q + 1]['vt3'] - bef[q]['vt3']] += 1
        print('Aufruf %2d: Anlauf %4d Wortzeiten = %5.1f ms, %d Befehle' % (k, wz, wz * WZ_MS, j - i))
    print('Anlauf Mittel %.0f Wortzeiten = %.0f ms, kleinster %d, groesster %d' % (st.mean(anlauf), st.mean(anlauf) * WZ_MS, min(anlauf), max(anlauf)))
    gesamt = sum(kosten.values())
    print('Befehlskosten (Wortzeiten: Anzahl, alle Aufrufe, %d Befehle):' % gesamt)
    for wz, n in sorted(kosten.items()):
        if n * 100 >= gesamt:
            print('  %3d WZ: %4d  (%.0f %%)' % (wz, n, 100 * n / gesamt))
    teuer = sum(n for wz, n in kosten.items() if wz >= 30)
    print('Befehle mit 30 Wortzeiten und mehr (eine Umdrehung verloren): %d von %d (%.0f %%)' % (teuer, gesamt, 100 * teuer / gesamt))
    if a.liste:
        i, j = aufrufe[min(a.aufruf, len(aufrufe) - 1)]
        print('Befehlsliste Aufruf %d:' % a.aufruf)
        for q in range(i, j + 1):
            d = bef[q + 1]['vt3'] - bef[q]['vt3'] if q + 1 < len(bef) else 0
            print('  %s %s +%d' % (bef[q]['br'], bef[q]['op'], d))
    return 0


if __name__ == '__main__':
    sys.exit(main())
