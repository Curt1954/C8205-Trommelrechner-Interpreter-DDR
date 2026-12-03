#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
c8205_basp_setzen.py -- Hilfsprogramm zum C8205-Simulator (c8205_interp.py, c8205_grafik.py)

Setzt die sechs Bahnsperrenschalter der Magnettrommel und sonst nichts: Die Stellung wird in die
Schalterdatei neben der gemeinsamen Trommel geschrieben (Trommel/trommel.basp, eine Zeile mit sechs
Ziffern, Zeilenende LF). GRAFIK uebernimmt die Stellung beim naechsten Start der Trommel. Die Trommeldatei
(trommel.txt) und alles andere bleiben unberuehrt; der Ordner Trommel/ wird nicht angelegt.

Aufruf:
    python3 c8205_basp_setzen.py --BASP=xxxxxx          (auch --BASP xxxxxx und --basp)

    --BASP=xxxxxx   Pflicht. Genau sechs Ziffern 0 oder 1 (1 = EIN, 0 = AUS), in dieser Reihenfolge
                    (wie --BASP des Interpreters und von GRAFIK):
                      1. Stelle  Hauptschalter (EIN-AUS, Kennzeichnung 0001)
                      2. bis 6. Stelle  Zusatzschalter 0040, 0100, 0200, 0400, 1000
                    Beispiele: 000000 = alle AUS (alle Spuren offen), 111100 = Hauptschalter und
                    0040, 0100, 0200 EIN (Zellen 0000 bis 0377 gesperrt).
    --version       Programmversion

Die Schalterdatei liegt im Projektstamm unter Trommel/trommel.basp; der Projektstamm ist der Ordner ueber
dem Ordner, in dem dieses Programm liegt (Hilfsprogramme/..).

Nur Python-3-Standardbibliothek; laeuft unter Linux, macOS und Windows.
Rueckgabewert: 0 = Stellung geschrieben, 2 = Aufruf- oder Schreibfehler (dann bleibt die Datei unveraendert,
soweit das Betriebssystem es zulaesst).
"""

import argparse
import os
import re
import sys

VERSION = '1.0'

# Schalterdatei: <Projektstamm>/Trommel/trommel.basp; Projektstamm = Ordner ueber diesem Programm
PROJEKTSTAMM = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASP_DATEI = os.path.join(PROJEKTSTAMM, 'Trommel', 'trommel.basp')


def main(argv=None):
    ap = argparse.ArgumentParser(
        prog='c8205_basp_setzen.py', allow_abbrev=False,
        description='Setzt die sechs Bahnsperrenschalter (Trommel/trommel.basp) und sonst nichts.')
    ap.add_argument('--BASP', '--basp', metavar='xxxxxx', dest='basp', required=True,
                    help='sechs Ziffern 0/1: Hauptschalter, dann Zusatzschalter 0040, 0100, 0200, 0400, 1000 '
                         '(1 = EIN, 0 = AUS), z. B. --BASP=111100')
    ap.add_argument('--version', action='version', version=f'%(prog)s {VERSION}')
    args = ap.parse_args(argv)

    if not re.fullmatch(r'[01]{6}', args.basp):
        ap.error("--BASP: sechs Ziffern 0/1 erwartet (z. B. --BASP=111100), erhalten: %r" % args.basp)

    try:
        # wie bahnsperre.c: sechs Ziffern und LF, binaer geschrieben (kein CR LF unter Windows)
        with open(BASP_DATEI, 'wb') as f:
            f.write(args.basp.encode('ascii') + b'\n')
    except OSError as e:
        print(f'FEHLER: Schalterdatei nicht zu schreiben: {BASP_DATEI} ({e.strerror or e})', file=sys.stderr)
        return 2

    print(f'Bahnsperrenschalter gesetzt: {args.basp} ({BASP_DATEI})')
    return 0


if __name__ == '__main__':
    sys.exit(main())
