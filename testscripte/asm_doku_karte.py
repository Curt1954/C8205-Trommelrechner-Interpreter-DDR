#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
asm_doku_karte.py - Version 0.01-001 - erzeugt und pflegt die "Karte für Claude" in der Assemblerdokumentation
`Assembler/Dokumentation/C8205_Assembler_Dokumentation.md` (Vorbild: bis_doku_karte.py).

Die Karte steht hinter dem Kopf der Datei (Titel, Version, Einleitung) und vor Abschnitt 1. Sie enthaelt Leseregeln
und eine Tabelle aller Ueberschriften der Ebenen 2 bis 4 mit Zeilenbereich, Woerterzahl und Titel. Anders als bei der
BIS-Dokumentation gibt es keine feste Liste: die Tabelle wird aus den Ueberschriften der Datei gebaut (Codebloecke
zaehlen nicht), neue Unterabschnitte erscheinen also von selbst.

Zeilen und Woerter einer Zeile der Tabelle gelten fuer den ganzen Abschnitt einschliesslich seiner Unterabschnitte
(bis vor die naechste Ueberschrift gleicher oder hoeherer Ebene). Die Zeilennummern stehen in der Datei selbst und
veralten bei jeder Aenderung des Textes davor; dieses Skript rechnet sie neu.

Aufruf (aus dem Projektstamm):
  python3 testscripte/asm_doku_karte.py             schreibt die Datei neu (nur wenn sich etwas aendert)
  python3 testscripte/asm_doku_karte.py --pruefen   aendert nichts; Rueckgabecode 0 = Karte stimmt, 1 = veraltet, 2 = Fehler
  python3 testscripte/asm_doku_karte.py <Datei>     andere Datei statt der Standarddatei
Nach jeder Aenderung am Text der Assemblerdokumentation einmal ohne Schalter aufrufen. Das Skript aendert die Zeile
"Version:" nicht; den Build erhoeht, wer den Text aendert (einmal je Lieferung).
"""
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from asm_doku_umbruch import umbrechen, BREITE      # dieselbe Umbruchregel wie fuer den Text, damit beide Skripte stabil bleiben

PROJEKT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STANDARD = os.path.join(PROJEKT, 'Assembler', 'Dokumentation', 'C8205_Assembler_Dokumentation.md')
DATEIPFAD_ANZEIGE = 'Assembler/Dokumentation/C8205_Assembler_Dokumentation.md'

KARTE_KOPF = '## Karte für Claude (Lesehilfe, nicht Teil der Originaldokumentation)'
ANKER = re.compile(r'^## 1\. ')          # erste Hauptueberschrift; die Karte steht unmittelbar davor
NUMMER = re.compile(r'^(\d+(?:\.\d+)*[a-z]?(?:\.\d+)*)\.?\s+(.*\S)\s*$')


def worte(zeilen):
    return sum(len(z.split()) for z in zeilen)


def ohne_karte(L):
    """Entfernt die Karte (falls vorhanden)."""
    L = list(L)
    if KARTE_KOPF in L:
        a = L.index(KARTE_KOPF)
        b = next(i for i in range(a + 1, len(L)) if ANKER.match(L[i]))
        del L[a:b]
    return L


def ueberschriften(L):
    """Ueberschriften der Ebenen 2 bis 4 ausserhalb von Codebloecken: (Index 0-basiert, Ebene, Nummer, Titel)."""
    erg = []
    code = False
    for i, z in enumerate(L):
        vorher = code
        code = (z.strip() != '```') if code else bool(re.match(r'^\s*```', z))      # Regel von md2pdf.py: nur eine Zeile ``` schliesst
        if vorher or code:
            continue
        m = re.match(r'^(#{2,4}) (.*\S)\s*$', z)
        if not m or z == KARTE_KOPF:
            continue
        ebene = len(m.group(1))
        n = NUMMER.match(m.group(2))
        if n:
            nummer, titel = n.group(1), n.group(2)
        else:
            nummer, titel = '', m.group(2)
        erg.append((i, ebene, nummer, titel))
    return erg


def letzte_zeile(L):
    n = len(L)
    while n > 0 and not L[n - 1].strip():
        n -= 1
    return n          # 1-basiert: Zeile n ist die letzte nichtleere


def bereiche(L, heads):
    """Je Ueberschrift (Zeile von, Zeile bis), 1-basiert, bis vor die naechste Ueberschrift gleicher oder hoeherer Ebene."""
    ende_datei = letzte_zeile(L)
    erg = []
    for k, (i, ebene, _, _) in enumerate(heads):
        bis = ende_datei
        for (j, e2, _, _) in heads[k + 1:]:
            if e2 <= ebene:
                bis = j                                   # 0-basierter Start des naechsten = 1-basiert letzte Zeile davor
                break
        while bis > i + 1 and not L[bis - 1].strip():
            bis -= 1
        erg.append((i + 1, bis))
    return erg


def luecken(heads):
    """Fehlende laufende Nummern der Ebene 3 (z. B. 4.16 zwischen 4.15 und 4.17); Hauptabschnitte 1. bis 6. und Zusaetze wie 3.1a zaehlen nicht."""
    gesehen = {}
    for _, ebene, nummer, _ in heads:
        m = re.fullmatch(r'(\d+)\.(\d+)', nummer)
        if ebene == 3 and m:
            gesehen.setdefault(int(m.group(1)), set()).add(int(m.group(2)))
    fehlt = []
    for kap, s in sorted(gesehen.items()):
        for k in range(1, max(s)):
            if k not in s:
                fehlt.append('%d.%d' % (kap, k))
    return fehlt


def baue_karte(L):
    heads = ueberschriften(L)
    ber = bereiche(L, heads)
    gesamt = worte(L)
    fehlt = luecken(heads)
    kopf = [
        KARTE_KOPF,
        '',
        f'Die Datei hat rund {round(gesamt, -3):,} Wörter und sollte nie ganz gelesen werden. Zeilennummern gelten für diese Fassung; '.replace(',', '.')
        + 'sie werden mit `python3 testscripte/asm_doku_karte.py` neu berechnet (`--pruefen` meldet, ob sie noch stimmen).',
        '',
        f'- **Abschnitt lesen:** `sed -n \'<von>,<bis>p\' "{DATEIPFAD_ANZEIGE}"` mit den Zeilen aus der Tabelle. '
        'Zeilen und Wörter gelten für den ganzen Abschnitt einschließlich seiner Unterabschnitte; für einen Teil dessen Zeile nehmen (z. B. 4.23.7 statt 4.23).',
        '- **Suchen:** `grep -n \'<Begriff>\' "' + DATEIPFAD_ANZEIGE + '"` liefert Zeilennummern; den Abschnitt dazu in der Tabelle ablesen. '
        'Lange Absätze und Listenpunkte sind auf mehrere Zeilen umbrochen (Tabellen und Codeblöcke nicht); ein Begriff kann deshalb an einem Zeilenumbruch geteilt sein: '
        'mit einem kurzen Teil des Begriffs suchen.',
        '- **Absatzanfänge:** In Abschnitt 4 beginnen die Absätze meist mit einem Schlagwort (`Zweck:`, `Form:`, `Beispiel n:`, `Festlegungen`, `Stand der Prüfung`, `Grenzen:`); '
        'mit `grep -n \'^Beispiel \'` oder `grep -n \'^Festlegungen\'` findet man sie.',
        '- **Überschriften:** Nur die Ebenen 2 bis 4 stehen in der Tabelle; Überschriften in Codeblöcken (Kommentare der Beispiele) sind keine.',
        '- **Wegweiser:** Schalter und Aufruf von c82ass: 3.1 bis 3.1f · Sprache des Quelltextes: 3.2 · Anweisungen (`db`, `dw`, `dt`, `dz`, `equ`, `abs`, `begin`, `kat4`, `opsym` …): 3.3 mit 3.3.1 bis 3.3.23 · '
        'Makros: 4.1 (Grundform), 4.2 bis 4.32 (je ein Merkmal, Titel in der Tabelle) · Optimierer: 5 · Beispiel mit Lauf: 6.',
        '- **Maßgeblich:** Diese Datei ist die einzige und maßgebliche Assemblerdokumentation (`CLAUDE.md`); die Karte ist eine Lesehilfe und nicht Teil der Dokumentation.',
    ]
    if fehlt:
        kopf.append('- **Lücke in der Nummernfolge:** ' + ', '.join(fehlt)
                    + ' (Abschnittsnummer ohne Überschrift in der Datei). Verweise im Text auf diese Nummer führen deshalb ins Leere.')
    kopf = [teil for z in kopf for teil in umbrechen(z, BREITE)]
    kopf += [
        '',
        '| Abschnitt | Zeilen | Wörter | Überschrift |',
        '|---|---|---|---|',
    ]
    for (i, ebene, nummer, titel), (v, b) in zip(heads, ber):
        pfx = '' if ebene <= 3 else '↳ '
        kopf.append(f'| {nummer or "–"} | {v}-{b} | {worte(L[v - 1:b])} | {pfx}{titel.replace("|", chr(92) + "|")} |')
    kopf.append('')
    return kopf


def einsetzen(stand, karte):
    mit = list(stand)
    a = next(i for i, l in enumerate(mit) if ANKER.match(l))
    mit[a:a] = karte
    return mit


def erzeuge(L):
    """Karte neu bauen; die Zeilennummern haengen von der Groesse der Karte ab, daher wiederholen bis nichts mehr wechselt."""
    stand = ohne_karte(L)
    cur = einsetzen(stand, baue_karte(stand))
    for _ in range(8):
        neu = einsetzen(stand, baue_karte_mit(stand, cur))
        if neu == cur:
            return cur
        cur = neu
    raise RuntimeError('Zeilennummern konvergieren nicht')


def baue_karte_mit(stand, cur):
    """Karte aus dem Text mit eingesetzter Karte (cur): Zeilennummern zaehlen die Karte mit, Woerter nicht."""
    heads = ueberschriften(cur)
    ber = bereiche(cur, heads)
    karte = baue_karte(stand)                      # Kopf und Woerterzahl der Datei ohne Karte
    k0 = karte.index('| Abschnitt | Zeilen | Wörter | Überschrift |')
    kopf = karte[:k0 + 2]
    # Woerter je Abschnitt ohne die Karte selbst: die Karte liegt vor Abschnitt 1, also in keinem Abschnitt
    for (i, ebene, nummer, titel), (v, b) in zip(heads, ber):
        pfx = '' if ebene <= 3 else '↳ '
        kopf.append(f'| {nummer or "–"} | {v}-{b} | {worte(cur[v - 1:b])} | {pfx}{titel.replace("|", chr(92) + "|")} |')
    kopf.append('')
    return kopf


def main(argv):
    pruefen = '--pruefen' in argv
    rest = [a for a in argv if not a.startswith('--')]
    pfad = rest[0] if rest else STANDARD
    try:
        with open(pfad, encoding='utf-8', newline='') as f:
            text = f.read()
        L = text.split('\n')
        neu = erzeuge(L)
    except Exception as e:                                   # noqa: BLE001
        print(f'FEHLER: {e}', file=sys.stderr)
        return 2
    neutext = '\n'.join(neu)
    if neutext == text:
        print('asm_doku_karte: Zeilennummern stimmen.')
        return 0
    if pruefen:
        print('asm_doku_karte: Zeilennummern in der Karte sind veraltet; ohne --pruefen aufrufen.')
        return 1
    with open(pfad, 'w', encoding='utf-8', newline='') as f:
        f.write(neutext)
    print('asm_doku_karte: Karte geschrieben. Build der .md (Zeile Version:) um 1 erhöhen, falls noch nicht geschehen.')
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
