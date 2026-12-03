#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
erzeuge_leere_trommel.py -- erzeugt eine Trommeldatei mit 4096 Zeilen,
alle Zellen auf 00000000000.

Format je Zeile: 'aaaa: ttttttttttt\n' (4 Oktalziffern Adresse, ': ', 11 Oktalziffern Wert).

Aufruf:
    python3 testscripte/erzeuge_leere_trommel.py
    python3 testscripte/erzeuge_leere_trommel.py --aus Trommel/trommel.txt
    python3 testscripte/erzeuge_leere_trommel.py --kep --aus <datei>      # Nulltrommel mit geladenem KEP

Mit --kep sind die Zellen 0002 bis 0037 (das KEP) aus Trommel/Trommelvorlagen/KEP.txt belegt, alle uebrigen Zellen 0.
Das ist die Nulltrommel fuer alles, was das BIS-Minimalprogramm laden oder benutzen soll: das BIS liest die KEP-Zellen
0020, 0025 (01000) und 0035 (016000); auf einer Trommel ohne KEP rueckt RA nie vor (Festlegung des Inhabers 27.11.2026:
die Nulltrommel des Testinterpreters geht davon aus, dass das KEP geladen ist). Ohne --kep bleibt alles 0 (compute_all_tests.sh).

Ohne Schalter gilt die Vorgabe:
    --aus Trommel/trommel.txt   (im Projektverzeichnis, eine Ebene ueber testscripte/)
"""
import argparse
import os


ADR_MAX = 0o7777          # letzte Adresse (4095 dezimal); 4096 Zellen insgesamt


def main():
    here = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))   # Projektverzeichnis; das Skript liegt in testscripte/
    ap = argparse.ArgumentParser(description='Trommeldatei mit Nullen erzeugen (4096 Zeilen).')
    ap.add_argument('--aus', default=os.path.join(here, 'Trommel', 'trommel.txt'),
                    help='Zieldatei; Vorgabe: Trommel/trommel.txt im Projektverzeichnis')
    ap.add_argument('--kep', action='store_true',
                    help='Zellen 0002 bis 0037 (KEP) aus Trommel/Trommelvorlagen/KEP.txt uebernehmen, sonst alles 0')
    args = ap.parse_args()

    kep = {}
    if args.kep:
        vorlage = os.path.join(here, 'Trommel', 'Trommelvorlagen', 'KEP.txt')
        try:
            with open(vorlage, encoding='utf-8') as fh:
                for zeile in fh:
                    adr, _, wert = zeile.rstrip('\n').partition(': ')
                    if 0o2 <= int(adr, 8) <= 0o37:
                        kep[int(adr, 8)] = wert
        except (OSError, ValueError) as e:
            print(f'Fehler: KEP-Vorlage {vorlage} nicht lesbar ({e}).')
            raise SystemExit(2)
        if len(kep) != 0o36:
            print(f'Fehler: KEP-Vorlage {vorlage} hat {len(kep)} statt 30 Zellen 0002 bis 0037.')
            raise SystemExit(2)

    zielordner = os.path.dirname(os.path.abspath(args.aus))
    if zielordner:
        os.makedirs(zielordner, exist_ok=True)

    # newline='' : '\n' bleibt unter Windows ein einzelnes LF (sonst CRLF = 19 statt 18 Byte je Zeile)
    with open(args.aus, 'w', encoding='utf-8', newline='') as fh:
        for adr in range(ADR_MAX + 1):
            fh.write(f'{adr:04o}: {kep.get(adr, "00000000000")}\n')

#    print(f'{ADR_MAX + 1} Zeilen geschrieben nach: {args.aus}')
#    print(f'Alle Zellen auf 00000000000 (Adressen 0000 bis {ADR_MAX:04o}).')


if __name__ == '__main__':
    main()
