#!/usr/bin/env python3
"""makro_freie_zellen.py - listet die freien Zellen im Fenster eines optimierten Makros, relativ zum Anfang des Fensters.

Zweck: Ein zeitoptimiertes Makro (z. B. GK_MATH_DIV, Fenster ab gkm_dvw) legt seine Zellen auf feste Versaetze; die Luecken dazwischen
bleiben leer, weil sonst die Sektorlage und damit die Laufzeit verloren ginge. Wer das Makro benutzt, kann diese Luecken mit eigenen Zellen
belegen (Daten, Konstanten, kurzer Code), ohne das Makro langsamer zu machen. Das Skript nennt dazu die freien Versaetze.

Eingabe: die vom Assembler erzeugten Dateien <n>.dmp und <n>.sym eines Programms, das das Makro enthaelt (zuerst
Assembler/asm_und_test.sh <ordner> <n> aufrufen; beide Dateien liegen dann neben dem .asm). Die freien Zellen gelten fuer dieses
Programm; bei einem Makro mit fester Lage (equ100 * und spa je Zelle, Assemblerdokumentation 3.3.14) sind sie in jedem Programm gleich, sofern die Ladeadresse
0 oder ein Vielfaches von 040 ist. Der Optimierer fuellt freie Zellen des Fensters mit Literalen des Programms: die Liste der freien Zellen des Makros
gewinnt man deshalb mit einer Assemblierung ohne Optimierer (c82ass ... --no-opt); mit Optimierer zeigt sie, was nach den Literalen frei blieb.

Aufruf:
  python3 testscripte/makro_freie_zellen.py <n>.dmp <n>.sym <anfangsmarke> <ende>   Fenster ab Marke; <ende> = Laenge oktal (Zellen) oder Endmarke
  python3 testscripte/makro_freie_zellen.py <n>.dmp <n>.sym --makro GK_MATH_DIV     bekanntes Makro (Tabelle FENSTER im Skript)
Schalter:
  --asm       je freie Zelle die Zeile  equ $CALCO(adr(<anfangsmarke>)+<versatz>)  ausgeben (zum Einfuegen vor eigenen Zeilen)
  --pruefe    zusaetzlich pruefen, dass keine belegte Zelle ausserhalb des Fensters liegt, die ein Makrosymbol traegt (Warnung)
Rueckgabecode: 0 Liste ausgegeben, 2 Aufruf oder Eingabe falsch, 3 Fenster ohne freie Zelle (nichts zu belegen).
Ausgabe: Zellenzahl des Fensters, belegt, frei; die freien Versaetze als Laeufe (von-bis, Anzahl, Sektor von-bis; Sektor = Adresse mod 040);
  die Zahlen aendern sich mit der Makrolage und stehen deshalb nicht in der Dokumentation, sondern kommen aus diesem Skript."""
import re
import sys

# bekannte Makros mit fester Lage: Name -> (Anfangsmarke, Laenge des Fensters oktal). Die Laenge ist der Versatz der Marke hinter dem Fenster
# (Makrotext c82ass.makros, Zeile 'hinter das Fenster').
FENSTER = {
    'GK_MATH_DIV': ('gkm_dvw', 0o254),
    'FK_MATH': ('fkm_dvw', 0o177),
}

ZELLE = re.compile(r'^([0-7]{4}):')


def lies_dmp(pfad):
    """Menge der belegten Adressen aus der .dmp (Zeilen, die mit vier Oktalziffern und ':' beginnen)."""
    belegt = set()
    with open(pfad, encoding='utf-8', errors='replace') as f:
        for zeile in f:
            m = ZELLE.match(zeile)
            if m:
                belegt.add(int(m.group(1), 8))
    return belegt


def lies_sym(pfad):
    """Symbol -> Adresse aus der .sym (Zeilen 'name,aaaa', Adresse oktal)."""
    sym = {}
    with open(pfad, encoding='utf-8', errors='replace') as f:
        for zeile in f:
            teile = zeile.strip().split(',')
            if len(teile) == 2 and re.fullmatch(r'[0-7]+', teile[1]):
                sym[teile[0]] = int(teile[1], 8)
    return sym


def laeufe(frei):
    """Sortierte Liste freier Versaetze -> Liste (von, bis) zusammenhaengender Laeufe."""
    ergebnis = []
    for v in frei:
        if ergebnis and ergebnis[-1][1] == v - 1:
            ergebnis[-1][1] = v
        else:
            ergebnis.append([v, v])
    return ergebnis


def freie_versaetze(belegt, anfang, laenge):
    """Freie Versaetze (relativ zum Anfang) im Fenster [anfang, anfang+laenge)."""
    return [v for v in range(laenge) if (anfang + v) not in belegt]


def main(argv):
    asm_zeilen = '--asm' in argv
    pruefen = '--pruefe' in argv
    arg = [a for a in argv if not a.startswith('--')]
    makro = None
    if '--makro' in argv:
        i = argv.index('--makro')
        if i + 1 >= len(argv) or argv[i + 1] not in FENSTER:
            print('makro_freie_zellen: --makro <Name>; bekannt: ' + ', '.join(sorted(FENSTER)), file=sys.stderr)
            return 2
        makro = argv[i + 1]
        arg = [a for a in arg if a != makro]
        marke, laenge_arg = FENSTER[makro][0], FENSTER[makro][1]
        if len(arg) != 2:
            print(__doc__.split('Aufruf:')[1].split('Schalter:')[0], file=sys.stderr)
            return 2
        dmp, sym_pfad = arg
    else:
        if len(arg) != 4:
            print(__doc__.split('Aufruf:')[1].split('Schalter:')[0], file=sys.stderr)
            return 2
        dmp, sym_pfad, marke, laenge_arg = arg
    try:
        belegt = lies_dmp(dmp)
        sym = lies_sym(sym_pfad)
    except OSError as e:
        print('makro_freie_zellen: %s' % e, file=sys.stderr)
        return 2
    if marke not in sym:
        print('makro_freie_zellen: Marke %s nicht in %s' % (marke, sym_pfad), file=sys.stderr)
        return 2
    anfang = sym[marke]
    if isinstance(laenge_arg, int):
        laenge = laenge_arg
    elif re.fullmatch(r'[0-7]+', laenge_arg):
        laenge = int(laenge_arg, 8)
    elif laenge_arg in sym:
        laenge = sym[laenge_arg] - anfang
    else:
        print('makro_freie_zellen: Ende %s ist weder oktale Laenge noch Marke' % laenge_arg, file=sys.stderr)
        return 2
    if laenge <= 0:
        print('makro_freie_zellen: Fensterlaenge nicht positiv', file=sys.stderr)
        return 2
    frei = freie_versaetze(belegt, anfang, laenge)
    bel = laenge - len(frei)
    print('Fenster ab %s (abs %04o), Laenge %04o Zellen%s: belegt %04o, frei %04o'
          % (marke, anfang, laenge, (' (Makro %s)' % makro) if makro else '', bel, len(frei)))
    print('freie Versaetze relativ zu %s (Versatz oktal; Sektor = Adresse mod 040, Fenster auf 0100-Grenze: Sektor = Versatz mod 040):' % marke)
    for von, bis in laeufe(frei):
        n = bis - von + 1
        sek = ('%02o' % ((anfang + von) % 0o40)) if n == 1 else ('%02o..%02o' % ((anfang + von) % 0o40, (anfang + bis) % 0o40))
        ber = ('%04o' % von) if n == 1 else ('%04o..%04o' % (von, bis))
        print('  Versatz %-11s %3o Zelle%s  Sektor %s' % (ber, n, '' if n == 1 else 'n', sek))
    if asm_zeilen:
        print('; Einfuegezeilen (vor die eigene Zelle setzen):')
        for v in frei:
            print('                equ     $CALCO(adr(%s)+%04o)   ; frei: Versatz %04o' % (marke, v, v))
    if pruefen:
        aussen = sorted(a for a in belegt if not (anfang <= a < anfang + laenge))
        mit_sym = [(n, a) for n, a in sym.items() if a in aussen]
        print('Pruefung: %d belegte Zellen ausserhalb des Fensters (davon %d mit Symbol); Fensterzellen ohne Marke zaehlen als belegt.'
              % (len(aussen), len(mit_sym)))
    return 0 if frei else 3


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
