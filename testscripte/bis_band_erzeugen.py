#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
bis_band_erzeugen.py - setzt einen Text in einen Lochstreifen (Textdatei fuer --leser1) um.
Version: BE-002

Aufruf:
    python3 testscripte/bis_band_erzeugen.py "<text>" [-o DATEI]       Text als Argument
    python3 testscripte/bis_band_erzeugen.py -f EINGABEDATEI [-o DATEI]  Text aus Datei ('#' bis Zeilenende = Kommentar)
Ohne -o geht das Band nach stdout.

Zeichen im Text (Leerzeichen, Tabulator und Zeilenwechsel im Text werden ueberlesen, sie sind keine Bandzeichen):
    0 bis 9     Ziffern (Eingabecode 0 bis 011)
    .           Punkt 033        :  Doppelpunkt 015       ,  Komma 073
    +           020              /  Schraegstrich 061     B  b 022      D  d 024
    _           ZR (Zwischenraum) 012
    ^           Tabulator 075
    ~           Blockmarke BM 072 (Lochbild 11101010; ZV hat dieselbe Eingabeadresse mit 01111010 und ist hier nicht erzeugbar)
    Beispiel: "21 2000 ." ergibt die Zeilen fuer 2 1 2 0 0 0 .

Format einer Zeile (8 Ziffern 0/1, Spuren w v u p 8 4 2 1, Kodetabellen 1.4): w = 0, v = Bit 040 des Eingabecodes, u = Bit 020,
p = Pruefspur (ungerade Paritaet: die Zeile hat eine ungerade Zahl gelochter Spuren), 8 4 2 1 = Bits 010 bis 01 des Codes.
Pruefung gegen vorhandene Baender: '/' = 01100001, Ziffer 3 = 00010011.
Rueckgabecodes: 0 in Ordnung, 2 Aufruf oder Zeichen falsch.
"""
import argparse
import sys

CODES = {
    '0': 0o0, '1': 0o1, '2': 0o2, '3': 0o3, '4': 0o4, '5': 0o5, '6': 0o6, '7': 0o7, '8': 0o10, '9': 0o11,
    '.': 0o33, ':': 0o15, ',': 0o73, '+': 0o20, '/': 0o61, 'B': 0o22, 'D': 0o24,
    '_': 0o12, '^': 0o75, '~': 0o72,
}


def zeile(code):
    """Lochzeile als 8 Zeichen 0/1 (w v u p 8 4 2 1) mit ungerader Paritaet."""
    v = (code >> 5) & 1
    u = (code >> 4) & 1
    z = code & 0o17
    rest = (v << 6) | (u << 5) | z
    p = 0 if bin(rest).count('1') % 2 == 1 else 1
    return format(rest | (p << 4), '08b')


def umsetzen(text):
    zeilen = []
    for ch in text:
        if ch in ' \t\r\n':
            continue
        c = ch.upper() if ch in 'bd' else ch
        if c not in CODES:
            raise ValueError("Zeichen nicht zulaessig: %r" % ch)
        zeilen.append('11101010' if c == '~' else zeile(CODES[c]))  # BM hat die Spur w gelocht (BE-002), ZV nicht
    return zeilen


def main():
    ap = argparse.ArgumentParser(add_help=True)
    ap.add_argument('text', nargs='?', help='Text (Zeichen siehe Kopf)')
    ap.add_argument('-f', dest='datei', help='Text aus Datei lesen (# bis Zeilenende = Kommentar)')
    ap.add_argument('-o', dest='aus', help='Ausgabedatei (Vorgabe: stdout)')
    a = ap.parse_args()
    if a.datei:
        with open(a.datei, encoding='utf-8') as f:
            text = '\n'.join(z.split('#', 1)[0] for z in f.read().splitlines())
    elif a.text is not None:
        text = a.text
    else:
        ap.print_usage(sys.stderr)
        return 2
    try:
        z = umsetzen(text)
    except ValueError as e:
        print("Fehler: %s" % e, file=sys.stderr)
        return 2
    ausgabe = '\n'.join(z) + '\n'
    if a.aus:
        with open(a.aus, 'w', encoding='utf-8', newline='\n') as f:
            f.write(ausgabe)
    else:
        sys.stdout.write(ausgabe)
    return 0


if __name__ == '__main__':
    sys.exit(main())
