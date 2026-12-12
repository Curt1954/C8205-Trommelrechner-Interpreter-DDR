#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
c8205_basp_setzen.py -- Hilfsprogramm zum C8205-Simulator (c8205_interp.py, c8205_grafik.py)

Setzt die sechs Bahnsperrenschalter der Magnettrommel und sonst nichts: Die Stellung wird in die
Schalterdatei neben der Trommel geschrieben (eine Zeile mit sechs Ziffern, Zeilenende LF). Ohne --TROMMEL ist das die
Schalterdatei der gemeinsamen Trommel (Trommel/trommel.basp), mit --TROMMEL die zu der genannten Trommeldatei. Eine
LAUFENDE GRAFIK (ab G5-004) beobachtet die Schalterdatei und uebernimmt eine neue Stellung nach etwa 0,1 s, ohne Neustart und
ohne Netz-Aus/Netz-Ein (wie das Umlegen der Schalter am echten Geraet; die Maschine soll so selten wie moeglich eingeschaltet
werden). Ein Interpreter ohne GRAFIK uebernimmt sie beim Start. Die Trommeldatei und alles andere bleiben unberuehrt; der Ordner
Trommel/ wird nicht angelegt.

Aufruf:
    python3 c8205_basp_setzen.py --BASP=xxxxxx [--TROMMEL=<trommeldatei>]    (auch --BASP xxxxxx und --basp)

    --BASP=xxxxxx   Pflicht. Genau sechs Ziffern 0 oder 1 (1 = EIN, 0 = AUS), in dieser Reihenfolge
                    (wie --BASP des Interpreters und von GRAFIK):
                      1. Stelle  Hauptschalter (EIN-AUS, Kennzeichnung 0001)
                      2. bis 6. Stelle  Zusatzschalter 0040, 0100, 0200, 0400, 1000
                    Beispiele: 000000 = alle AUS (alle Spuren offen), 111100 = Hauptschalter und
                    0040, 0100, 0200 EIN (Zellen 0000 bis 0377 gesperrt).
    --TROMMEL=datei Wahlfrei. Trommeldatei, zu der die Schalterdatei gesetzt wird (Endung des letzten Pfadteils durch .basp ersetzt,
                    wie im C-Modul; Beispiel: Arbeit/b22/trommel.txt -> Arbeit/b22/trommel.basp). Die Trommeldatei muss
                    nicht vorhanden sein, ihr Ordner schon. Ohne --TROMMEL: Trommel/trommel.basp im Projektstamm.
    --version       Programmversion

Die Schalterdatei liegt ohne --TROMMEL im Projektstamm unter Trommel/trommel.basp; der Projektstamm ist der Ordner ueber
dem Ordner, in dem dieses Programm liegt (Hilfsprogramme/..).

Nur Python-3-Standardbibliothek; laeuft unter Linux, macOS und Windows.
Rueckgabewert: 0 = Stellung geschrieben, 2 = Aufruf- oder Schreibfehler (dann bleibt die Datei unveraendert,
soweit das Betriebssystem es zulaesst).
"""

import argparse
import os
import re
import sys

VERSION = '1.1'

# Schalterdatei: <Projektstamm>/Trommel/trommel.basp; Projektstamm = Ordner ueber diesem Programm
PROJEKTSTAMM = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASP_DATEI = os.path.join(PROJEKTSTAMM, 'Trommel', 'trommel.basp')


def schalterdatei_zu(trommelpfad):
    """Schalterdatei zu einer Trommeldatei, Regel wie bahnsperre_dateiname im C-Modul: Endung des letzten Pfadteils durch .basp ersetzt."""
    n = len(trommelpfad)
    basis = n
    for i in range(n, 0, -1):
        z = trommelpfad[i - 1]
        if z in '/\\':
            break
        if z == '.':
            if i - 1 > 0 and trommelpfad[i - 2] not in '/\\':
                basis = i - 1
            break
    return trommelpfad[:basis] + '.basp'


def main(argv=None):
    ap = argparse.ArgumentParser(
        prog='c8205_basp_setzen.py', allow_abbrev=False,
        description='Setzt die sechs Bahnsperrenschalter (Trommel/trommel.basp) und sonst nichts.')
    ap.add_argument('--BASP', '--basp', metavar='xxxxxx', dest='basp', required=True,
                    help='sechs Ziffern 0/1: Hauptschalter, dann Zusatzschalter 0040, 0100, 0200, 0400, 1000 '
                         '(1 = EIN, 0 = AUS), z. B. --BASP=111100')
    ap.add_argument('--TROMMEL', '--trommel', metavar='datei', dest='trommel', default=None,
                    help='Trommeldatei, zu der die Schalterdatei gesetzt wird (Endung durch .basp ersetzt); ohne: Trommel/trommel.basp')
    ap.add_argument('--version', action='version', version=f'%(prog)s {VERSION}')
    args = ap.parse_args(argv)
    basp_datei = schalterdatei_zu(args.trommel) if args.trommel else BASP_DATEI

    if not re.fullmatch(r'[01]{6}', args.basp):
        ap.error("--BASP: sechs Ziffern 0/1 erwartet (z. B. --BASP=111100), erhalten: %r" % args.basp)

    try:
        # wie bahnsperre.c: sechs Ziffern und LF, binaer geschrieben (kein CR LF unter Windows)
        with open(basp_datei, 'wb') as f:
            f.write(args.basp.encode('ascii') + b'\n')
    except OSError as e:
        print(f'FEHLER: Schalterdatei nicht zu schreiben: {basp_datei} ({e.strerror or e})', file=sys.stderr)
        return 2

    print(f'Bahnsperrenschalter gesetzt: {args.basp} ({basp_datei})')
    return 0


if __name__ == '__main__':
    sys.exit(main())
