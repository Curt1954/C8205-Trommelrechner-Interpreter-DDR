#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# asm_doku_umbruch.py -- Version 0.01-001
#
# Bereitet die Assemblerdokumentation zum Lesen mit `sed -n 'von,bisp'` vor. Zwei Arbeiten, beide ohne ein Wort
# des Textes zu aendern:
#
#   1. Umbruch langer Zeilen: Fliesstext-Absaetze und Listenpunkte, die laenger als die Breite sind (Vorgabe 150
#      Zeichen), werden an Leerzeichen auf mehrere Zeilen verteilt. Markdown und md2pdf.py fuehren solche weich
#      umbrochenen Zeilen wieder zu einem Absatz zusammen; das PDF aendert sich dadurch nicht. Nicht angefasst werden:
#      Codebloecke, Tabellenzeilen, Ueberschriften, Zitate (>), Bildzeilen, waagerechte Linien, Zeilen mit hartem
#      Umbruch und eingerueckter Code. Umbrochen wird nie innerhalb von `...` (Code im Text), nie in der Wortfolge
#      "C8205 Assembler C82aas Version x.xx-xxx" (die Versionspruefung liest sie zeilenweise) und nie so, dass die
#      Folgezeile wie ein Listenpunkt, eine Ueberschrift, eine Tabelle, ein Zitat oder eine Linie aussaehe.
#      Bevorzugt wird am Satzende umbrochen.
#
#   2. Gliederung von 4.23 (Attributabfragen) in 4.23.1 bis 4.23.11. Es kommen nur Ueberschriften hinzu.
#      Jede Stelle wird am Anfang des Absatzes gefunden, nicht an einer Zeilennummer.
#
# Das Skript ist wiederholbar: eine schon vorhandene Ueberschrift wird nicht noch einmal eingefuegt, eine schon
# kurze Zeile nicht noch einmal umbrochen. Hat sich etwas geaendert, steigt der Build in der Zeile "Version:" der
# .md um 1.
#
# Aufruf (von ueberall; das Skript liegt in testscripte/):
#   python3 testscripte/asm_doku_umbruch.py [--pruefen] [--breite N] [<Pfad zur .md>]
#   --pruefen   nur melden, was zu tun waere (Rueckgabecode 1, wenn etwas zu tun ist; 0, wenn alles in Ordnung)
#   --breite N  Umbruchbreite in Zeichen (Vorgabe 150, mindestens 80)
# Danach die Karte am Dateianfang neu rechnen: python3 testscripte/asm_doku_karte.py
# Rueckgabe: 0 in Ordnung bzw. geschrieben, 1 mit --pruefen: es ist etwas zu tun, 2 Aufruf falsch, Datei fehlt
#            oder ein Absatzanfang nicht gefunden (dann wird nichts geschrieben).

import os
import re
import sys

STAMM = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DOKU = os.path.join(STAMM, 'Assembler', 'Dokumentation', 'C8205_Assembler_Dokumentation.md')
BREITE = 150

# Gliederung 4.23: (neue Ueberschrift, Absatz beginnt mit). Die Reihenfolge entspricht dem Text.
PLAN_423 = ('### 4.23 ', [
    ('#### 4.23.1 Zweck und Funktionen def, art, zellen', 'Zweck: Ein Makro soll beim Erzeugen von Code fragen'),
    ('#### 4.23.2 Symbolname und Suchbasis', 'Das Argument ist ein Symbolname:'),
    ('#### 4.23.3 def(name) und art(name), Ketten und Zyklen', 'def(name) ergibt 1,'),
    ('#### 4.23.4 zellen(name): Zellenzahl einer Anweisung', 'zellen(name) ergibt die Zahl der Speicherzellen'),
    ('#### 4.23.5 zellen(von,bis): Zellenzahl eines Blocks', 'Zellenzahl eines Blocks:'),
    ('#### 4.23.6 Namenslänge, Parameter, Fehler und Grenzen', 'Namenslänge:'),
    ('#### 4.23.7 Beispiele 1 bis 4 (Prüfcode, Art und Größe, Schleife, Block)', 'Beispiel 1: Prüfcode nur auf Wunsch.'),
    ('#### 4.23.8 Festlegungen und Stand der Prüfung zu def, art und zellen', 'Festlegungen: Funktionen im Rechenausdruck'),
    ('#### 4.23.9 adr(name) und abstand(von,bis)', 'Adressen und Abstände (adr, abstand):'),
    ('#### 4.23.10 Probelauf erkennen ($PROBE)', 'Probelauf erkennen ($PROBE):'),
    ('#### 4.23.11 Festlegungen und Stand der Prüfung zu adr, abstand und $PROBE', 'Festlegungen zu adr und abstand:'),
])

# Wortfolgen, die nie getrennt werden (die Handliste der Versionstexte liest sie zeilenweise)
GESCHUETZT = [re.compile(r'C8205 Assembler C82aas Version \d\.\d\d-\d{3}')]
LISTE = re.compile(r'^(\s*)([-*+]|\d+[.)])(\s+)')
NICHT_ZEILENANFANG = re.compile(r'^([-+*#>|=~_]|\d+[.)](\s|$))')
VERSION = re.compile(r'^Version: (\d\.\d\d)-(\d{3})$')
FENCE = re.compile(r'^\s*```')


def im_code(z, code):
    """Neuer Zustand "innerhalb eines Codeblocks" nach Zeile z (Regel von md2pdf.py: geoeffnet von jeder Zeile mit ``` am Anfang
    (auch eingerueckt), geschlossen nur von einer Zeile, die genau ``` ist; eine eingerueckte Zeile mit ``` und Text im Block schliesst nicht)."""
    if code:
        return z.strip() != '```'
    return bool(FENCE.match(z))


def kandidaten(text):
    """Stellen (Index eines einzelnen Leerzeichens), an denen umbrochen werden darf."""
    sperr = [False] * (len(text) + 1)
    for rx in GESCHUETZT:
        for m in rx.finditer(text):
            for i in range(m.start(), m.end()):
                sperr[i] = True
    erg = []
    offen = False                               # innerhalb von `...`
    for i, c in enumerate(text):
        if c == '`':
            offen = not offen
        elif c == ' ' and not offen and not sperr[i]:
            if 0 < i < len(text) - 1 and text[i - 1] != ' ' and text[i + 1] != ' ':
                if not NICHT_ZEILENANFANG.match(text[i + 1:i + 12]):
                    erg.append(i)
    return erg


def umbrechen(zeile, breite):
    """Teilt eine lange Zeile; Rueckgabe: Liste von Zeilen (eine, wenn nichts zu tun ist)."""
    if len(zeile) <= breite:
        return [zeile]
    m = LISTE.match(zeile)
    if m:
        vorspann = len(m.group(0))
        folge = ' ' * vorspann
    else:
        folge = re.match(r'^\s*', zeile).group(0)
        vorspann = len(folge)
    cands = kandidaten(zeile)
    ausgabe = []
    anfang = 0                                  # Index im Originaltext, wo die aktuelle Zeile (ohne Einzug) beginnt
    pre = ''                                    # Einzug der aktuellen Zeile (erste Zeile: leer, der Vorspann steht im Text)
    while True:
        rest = zeile[anfang:]
        if len(pre) + len(rest) <= breite:
            ausgabe.append(pre + rest)
            break
        grenze = anfang + (breite - len(pre))   # letzter erlaubter Index fuer das Leerzeichen
        moegl = [c for c in cands if anfang < c <= grenze]
        if moegl:
            # Satzende bevorzugen, wenn die Zeile dann mindestens etwa 55 % der Breite hat
            satz = [c for c in moegl if zeile[c - 1] in '.:;!?”“)' and (len(pre) + c - anfang) >= breite * 0.55]
            wahl = max(satz) if satz else max(moegl)
        else:
            weiter = [c for c in cands if c > grenze]
            if not weiter:                      # kein erlaubter Umbruch mehr: Rest bleibt in einer Zeile
                ausgabe.append(pre + rest)
                break
            wahl = weiter[0]
        ausgabe.append(pre + zeile[anfang:wahl])
        anfang = wahl + 1
        pre = folge
    return ausgabe


def lange_zeilen(zeilen, breite):
    """Neue Zeilenliste mit umbrochenen langen Zeilen; Zaehler der geaenderten Zeilen."""
    neu = []
    geaendert = 0
    codeblock = False
    for z in zeilen:
        vorher = codeblock
        codeblock = im_code(z, codeblock)
        if vorher or codeblock:                 # Zeile im Codeblock oder Fence-Zeile selbst
            neu.append(z)
            continue
        ueberspringen = (
            codeblock or len(z) <= breite or not z.strip()
            or z.startswith('#') or z.startswith('|') or z.lstrip().startswith('>')
            or z.rstrip().endswith('\\') or z.endswith('  ')
            or z.strip().startswith('![') or re.match(r'^\s{0,3}(-{3,}|\*{3,}|_{3,})\s*$', z)
        )
        if not ueberspringen and not LISTE.match(z) and len(z) - len(z.lstrip(' ')) >= 4:
            ueberspringen = True                # eingerueckter Code, nicht Fliesstext
        if ueberspringen:
            neu.append(z)
            continue
        teile = umbrechen(z, breite)
        if len(teile) > 1:
            geaendert += 1
        neu.extend(teile)
    return neu, geaendert


def abschnitt(zeilen, kopf):
    """Index der Ueberschrift, die mit kopf beginnt, und der naechsten Ueberschrift der Ebene 1 bis 3 (ausserhalb von Codebloecken)."""
    von = None
    codeblock = False
    for i, z in enumerate(zeilen):
        vorher = codeblock
        codeblock = im_code(z, codeblock)
        if vorher or codeblock:
            continue
        if von is None:
            if z.startswith(kopf):
                von = i
        elif re.match(r'#{1,3} ', z):
            return von, i
    if von is None:
        return None, None
    return von, len(zeilen)


def gliedern(zeilen, plan):
    """Fuegt die Ueberschriften des Plans ein; Rueckgabe (Anzahl eingefuegt, Fehlermeldung oder None)."""
    kopf, stellen = plan
    neu = 0
    for ueberschrift, anfang in stellen:
        von, bis = abschnitt(zeilen, kopf)
        if von is None:
            return neu, 'Abschnitt "%s" nicht gefunden' % kopf.strip()
        if ueberschrift in zeilen[von:bis]:
            continue
        ziel = None
        codeblock = False
        for i in range(von + 1, bis):
            vorher = codeblock
            codeblock = im_code(zeilen[i], codeblock)
            if vorher or codeblock:
                continue
            if zeilen[i].startswith(anfang):
                ziel = i
                break
        if ziel is None:
            return neu, 'Absatzanfang nicht gefunden in %s: "%s"' % (kopf.strip(), anfang)
        print('einfuegen vor Zeile %d: %s' % (ziel + 1, ueberschrift))
        zeilen[ziel:ziel] = [ueberschrift, '']
        neu += 1
    return neu, None


def hilfe():
    with open(os.path.abspath(__file__), encoding='utf-8') as f:
        for z in f.read().split('\n')[1:]:
            if not z.startswith('#'):
                break
            print(z[2:] if z.startswith('# ') else z[1:])


def main():
    pruefen = False
    pfad = DOKU
    breite = BREITE
    args = sys.argv[1:]
    k = 0
    while k < len(args):
        a = args[k]
        if a == '--pruefen':
            pruefen = True
        elif a in ('-h', '--help'):
            hilfe()
            return 0
        elif a == '--breite':
            k += 1
            if k >= len(args) or not args[k].isdigit() or int(args[k]) < 80:
                print('asm_doku_umbruch: --breite braucht eine Zahl ab 80', file=sys.stderr)
                return 2
            breite = int(args[k])
        elif a.startswith('-'):
            print('asm_doku_umbruch: unbekannte Option %s (Hilfe: -h)' % a, file=sys.stderr)
            return 2
        else:
            pfad = a
        k += 1
    if not os.path.isfile(pfad):
        print('asm_doku_umbruch: Datei fehlt: %s' % pfad, file=sys.stderr)
        return 2
    with open(pfad, encoding='utf-8', newline='') as f:
        text = f.read()
    zeilen = text.split('\n')
    neu_ueb, fehler = gliedern(zeilen, PLAN_423)
    if fehler:
        print('asm_doku_umbruch: ' + fehler, file=sys.stderr)
        return 2
    zeilen, umbr = lange_zeilen(zeilen, breite)
    if neu_ueb == 0 and umbr == 0:
        print('asm_doku_umbruch: nichts zu tun (4.23 gegliedert, keine Zeile länger als %d)' % breite)
        return 0
    if pruefen:
        print('asm_doku_umbruch: es ist noch etwas zu tun (%d Überschriften, %d lange Zeilen)' % (neu_ueb, umbr))
        return 1
    for i, z in enumerate(zeilen):
        m = VERSION.match(z)
        if m:
            zeilen[i] = 'Version: %s-%03d' % (m.group(1), int(m.group(2)) + 1)
            print('Kopfzeile: %s -> %s' % (z, zeilen[i]))
            break
    with open(pfad, 'w', encoding='utf-8', newline='') as f:
        f.write('\n'.join(zeilen))
    print('asm_doku_umbruch: geschrieben (%d Überschriften, %d lange Zeilen umbrochen). Karte neu rechnen: '
          'python3 testscripte/asm_doku_karte.py' % (neu_ueb, umbr))
    return 0


if __name__ == '__main__':
    sys.exit(main())
