#!/usr/bin/env python3
"""gk_div_folge.py - zeigt die ausgefuehrte Befehlsfolge einer Division (ohne Schleifendurchlaeufe) aus dem Taktprotokoll.
Zweck: Eingabe fuer die Lagesuche des Vor- und Nachlaufs von GK_MATH div (je Befehl Adresse, Operationscode, Operandadresse BR).
Aufruf: python3 testscripte/gk_div_folge.py <takt.tsv> <einsprung_adresse> <schleife_von> <schleife_bis> [<nr=2>]
  einsprung: Adresse des ersten Befehls von gk_div (oktal, 0001); nr: wievielte Division (Standard 2); die Folge endet beim Wechsel auf eine Adresse
  ab 02000 (Messprogramm). Schleifendurchlaeufe zwischen schleife_von und schleife_bis erscheinen als eine Zeile.
Standardaufruf nach grafik_messen_gk_div.sh: python3 testscripte/gk_div_folge.py /tmp/gk_div_mess/takt.tsv 0001 0100 0167"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gk_div_takte import lies

def main():
    a = sys.argv[1:]
    if len(a) not in (4, 5):
        print(__doc__)
        return 2
    ein, von, bis = int(a[1], 8), int(a[2], 8), int(a[3], 8)
    nr = int(a[4]) if len(a) == 5 else 2
    fo = lies(a[0])
    idx = [i for i, x in enumerate(fo) if x[0] == ein]
    if len(idx) < nr:
        print('zu wenige Aufrufe im Protokoll')
        return 1
    i = idx[nr - 1]
    inloop = False
    n = 0
    while i < len(fo):
        ad, orr, br, vt = fo[i]
        if ad >= 0o2000 and n > 3:
            break
        if von <= ad <= bis:
            if not inloop:
                print('  ... Schleife ...')
            inloop = True
        else:
            inloop = False
            print(f'{ad:04o} OR={orr} BR={br} Takt {vt}')
            n += 1
        i += 1
    return 0

if __name__ == '__main__':
    sys.exit(main())
