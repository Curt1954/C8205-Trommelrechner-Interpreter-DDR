#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
bis_doku_karte.py - erzeugt und pflegt zwei Lesehilfen in der BIS-Dokumentation
`Bausteininterpretiersystem BIS/markdown-dateien/C8205-Interpreter-BIS.md`:

  (1) die "Karte für Claude" (Abschnitt, Zeilenbereich, Wortzahl, Inhalt) hinter dem Vorwort, vor Abschnitt 1
      (Reihenfolge: Titel, Version, Vorwort, Karte; im PDF steht das Vorwort vor der Karte, die auf eigener Seite beginnt),
  (2) den "Index der Externbefehle des FIPS" (Code, Name, Eingabebild, Zeilenbereich) am Anfang von Abschnitt 2.5.

Die Zeilennummern stehen in der Datei selbst und veralten bei jeder Aenderung des Textes davor. Dieses Skript rechnet sie neu.
Die Texte der Karte (Inhalt, Gebrauch) stehen unten in SEKTIONEN; sie werden dort gepflegt, nicht in der .md.

Aufruf (aus dem Projektstamm):
  python3 testscripte/bis_doku_karte.py             schreibt die Datei neu (nur wenn sich etwas aendert)
  python3 testscripte/bis_doku_karte.py --pruefen   aendert nichts; Rueckgabecode 0 = Zeilennummern stimmen, 1 = veraltet, 2 = Fehler
  python3 testscripte/bis_doku_karte.py <Datei>     andere Datei statt der Standarddatei
Nach jeder Aenderung am Text der BIS-Dokumentation einmal ohne Schalter aufrufen, danach den Build der .md (Version:) um 1 erhoehen.
"""
import os
import re
import sys

PROJEKT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STANDARD = os.path.join(PROJEKT, 'Bausteininterpretiersystem BIS', 'markdown-dateien', 'C8205-Interpreter-BIS.md')
DATEIPFAD_ANZEIGE = 'Bausteininterpretiersystem BIS/markdown-dateien/C8205-Interpreter-BIS.md'

KARTE_KOPF = '## Karte für Claude (Lesehilfe, nicht Teil der Originaldokumentation)'
INDEX_KOPF = '**Index der Externbefehle des FIPS (Lesehilfe, nicht Teil der Quelle)**'
VORWORT = '**Vorwort**'
ANKER = '## 1 Bausteininterpretiersystem BIS'      # erste Hauptueberschrift; die Karte steht unmittelbar davor
BEFEHL = re.compile(r'^\*\*S₁S₂ = (\d\d): (.+)\*\*\s*$')

# (Schluessel, Regex der Startzeile, Inhalt, Gebrauch). Ein Abschnitt reicht bis vor den Start des naechsten.
PROG = 'Programmieren am BIS'
NACH = 'Nachschlagen'
SEKTIONEN = [
    ('Vorwort', r'^\*\*Vorwort\*\*', 'Herkunft; Lücken der Quellen; das Minimalprogramm ist nachprogrammiert', 'einmal lesen'),
    ('1.1', r'^## 1 Bausteininterpretiersystem BIS', 'Wesen des BIS: offenes Unterprogrammsystem, zeitoptimale Bausteine', 'Überblick'),
    ('1.2', r'^### 1\.2 ', 'Datenformate: Maschinenwort, FIPS, FIPS-V, Gleitkomma, Tetraden, Text (10 Bilder)', PROG + ', bei Zahlenformaten'),
    ('1.3', r'^### 1\.3 ', 'Anschlusszellen: wie ein Programm die Bausteine findet (zentrales Prinzip)', PROG + ', vor jedem Baustein-Aufruf'),
    ('1.4', r'^### 1\.4 ', 'Abgrenzung zu Interpreter und Assembler', 'Überblick'),
    ('1.5', r'^### 1\.5 ', 'Minimalprogramm: Aufgabe und Überblick', PROG),
    ('1.5.1', r'^#### 1\.5\.1 ', 'Kleines Eingabeprogramm (KEP) auf Spur 0, Voraussetzung des BIS', PROG),
    ('1.5.2', r'^#### 1\.5\.2 ', 'BIS-Minimalprogramm: Eingaberegeln, Kennzeichen K₁ und K₂ (Tabellen 2 und 3), Verhalten bei der Eingabe', PROG),
    ('1.5.2.1', r'^##### 1\.5\.2\.1 ', 'Eingabeunterprogramme des Minimalprogramms', PROG),
    ('1.5.2.2', r'^##### 1\.5\.2\.2 ', 'Ausgabeunterprogramme des Minimalprogramms (Triaden-, Adreß-, Befehlsdruck)', PROG),
    ('1.5.2.3', r'^##### 1\.5\.2\.3 ', 'Programme laden', PROG),
    ('1.5.2.4', r'^##### 1\.5\.2\.4 ', 'Tastenkombinationen', PROG),
    ('1.5.2.5', r'^##### 1\.5\.2\.5 ', 'Aufbau, Belegung, Arbeitszellen und Test von `BIS-Minimalprogramm.asm`', PROG),
    ('1.6.1', r'^### 1\.6 ', 'Übersicht der Bausteine und Speicherbedarf', PROG),
    ('1.6.2', r'^#### 1\.6\.2 ', 'Unterprogramme des BIS: Eingabe-, Rechen-, Ausgabeunterprogramme (1.6.2.1 bis 1.6.2.3)', PROG),
    ('1.6.2.4', r'^##### 1\.6\.2\.4 ', 'Wirkungsweise der Rechenunterprogramme: Register R1 bis R3, Ansprungzellen, Überlauf, Rücksprungzellen; Gk- und Fk-Rechnung (Handbuch 3)', PROG),
    ('1.6.2.5', r'^##### 1\.6\.2\.5 ', 'Wirkungsweise der Ausgabeunterprogramme: Gk-, Fk-, Tetraden-, Triadenausgabe, Parameter, „zg“ (Handbuch 4.2, 4.3)', PROG),
    ('1.6.3', r'^#### 1\.6\.3 ', 'Ansprungzellen und Anschlussbedingungen (Tabellen 26 bis 28)', PROG + ', Adressen der Anschlusszellen'),
    ('1.6.4', r'^#### 1\.6\.4 ', 'Benutzung der Bausteine: Anschlusszellen der Serviceprogramme (Spur 400) und der Spur 7540, Verwendung (Vergleicher), Programmeingabe mit Unterprogrammen, Zelle drucken, Bereichsausschreiben, Korrektur', PROG + ', Bedienung'),
    ('1.6.5', r'^#### 1\.6\.5 ', 'Serviceprogramme (Beschreibung der Quelle): Zweck, Druck von ⟨7777⟩ (D0 bis D2), Bereichsausschreiben D3 bis D5, Protokollprogramm D6/D7 mit Eingabebild und Ausdruck, Bereichsausstanzen D8, Vergleichsprogramm B0', PROG + ', Bedienung, Testen'),
    ('2.1', r'^## 2 FIPS\s*$', 'FIPS: notwendige Teilprogramme und benutzte Bausteine', NACH + ' (FIPS-Programme)'),
    ('2.2', r'^### 2\.2 ', 'Kennzeichen K₁ des FIPS (Eingabekennzeichen und ihre Formate)', NACH + ' (FIPS-Programme)'),
    ('2.3', r'^### 2\.3 ', 'Externbefehle des FIPS: Überblick', NACH + ' (FIPS-Programme)'),
    ('2.4', r'^### 2\.4 ', 'Indexregister und Indexmodifikation', NACH + ' (FIPS-Programme)'),
    ('2.5', r'^### 2\.5 ', 'Erläuterung der 53 Externbefehle des FIPS, mit Index (Code, Name, Zeilen) am Anfang', NACH + ' (FIPS-Programme)'),
    ('2.6', r'^### 2\.6 ', 'Erläuterung der Unterprogramme des FIPS', NACH + ' (FIPS-Programme)'),
    ('3', r'^## 3 FIPS-V', 'FIPS-V: eigener Pseudobefehlssatz', NACH + ' (FIPS-V-Programme)'),
    ('4', r'^## 4 GIPS', 'GIPS (Gleitkomma, lückenhafte Unterlagen): 4.1 Teilprogramme, 4.2 Pseudobefehl, 4.3 Befehlsgruppen, 4.4 Beispiele', NACH + ' (GIPS-Programme)'),
    ('5.1', r'^## 5 Externbefehle der Interpretiersysteme', 'Externbefehle der Interpretiersysteme: allgemein', NACH),
    ('5.2', r'^### 5\.2 ', 'Externbefehle des BIS (Baustein B 2.5, Eingabe mit K₁ = +)', NACH + ', bei Externbefehlen'),
    ('5.3', r'^### 5\.3 ', 'Beispiele zu Externbefehlen und Gleitkommaunterprogrammen', NACH),
]


def worte(zeilen):
    return sum(len(z.split()) for z in zeilen)


def ohne_bloecke(L):
    """Entfernt Karte und Index (falls vorhanden)."""
    L = list(L)
    if KARTE_KOPF in L:
        a = L.index(KARTE_KOPF)
        v = L.index(VORWORT)
        b = v if v > a else L.index(ANKER)           # alte Fassung (Karte vor dem Vorwort) wird dabei umgestellt
        del L[a:b]
    if INDEX_KOPF in L:
        a = L.index(INDEX_KOPF)
        b = next(i for i in range(a, len(L)) if BEFEHL.match(L[i]))
        del L[a:b]
    return L


def finde_start(L, rx, ab=0):
    for i in range(ab, len(L)):
        if re.search(rx, L[i]):
            return i
    raise ValueError(f'Startzeile nicht gefunden: {rx}')


def letzte_zeile(L):
    n = len(L)
    while n > 0 and not L[n - 1].strip():
        n -= 1
    return n          # 1-basiert: Zeile n ist die letzte nichtleere


def bereiche(L):
    """Je Eintrag aus SEKTIONEN (Zeile von, Zeile bis), 1-basiert, ohne Leerzeilen am Ende."""
    starts = []
    ab = 0
    for _, rx, _, _ in SEKTIONEN:
        i = finde_start(L, rx, ab)
        starts.append(i)
        ab = i + 1
    karte = L.index(KARTE_KOPF) if KARTE_KOPF in L else None          # die Karte gehoert nicht zum Vorwort
    erg = []
    for k, s0 in enumerate(starts):
        bis = starts[k + 1] if k + 1 < len(starts) else letzte_zeile(L)
        if karte is not None and s0 < karte < bis:
            bis = karte      # 0-basierter Start des naechsten = 1-basiert letzte Zeile davor
        while bis > s0 + 1 and not L[bis - 1].strip():
            bis -= 1
        erg.append((s0 + 1, bis))
    return erg


def baue_karte(L):
    sektionen = bereiche(L)
    gesamt = worte(ohne_bloecke(L))
    kopf = [
        KARTE_KOPF,
        '',
        f'Die Datei hat rund {round(gesamt, -2):,} Wörter und sollte nie ganz gelesen werden. Zeilennummern gelten für diese Fassung; '.replace(',', '.')
        + 'sie werden mit `python3 testscripte/bis_doku_karte.py` neu berechnet (`--pruefen` meldet, ob sie noch stimmen).',
        '',
        f'- **Abschnitt lesen:** `sed -n \'<von>,<bis>p\' "{DATEIPFAD_ANZEIGE}"` mit den Zeilen aus der Tabelle.',
        '- **Suchen:** Die Indexziffern und Klammern des Textes sind Sonderzeichen (K₁, S₁S₂, ⟨R⟩). Zum Suchen mit ASCII-Schreibweise vorher umsetzen; die Zeilennummern bleiben gleich: '
        f'`sed \'y/₀₁₂₃₄₅₆₇₈₉⟨⟩/0123456789<>/\' "{DATEIPFAD_ANZEIGE}" | grep -n \'K1 = 3\'`.',
        '- **Schreibweise:** „Anschlusszelle“ und „Anschlußzelle“ kommen beide vor, ebenso „Anschlussbedingung“ und „Anschlußbedingung“: mit `grep -nE \'Anschlu(ss|ß)\'` suchen.',
        '- **Tabellen:** Die Beschriftung (`*Tabelle n*`) steht vor der Tabelle.',
        '- **Quelle oder Deutung:** Absätze mit „Anmerkung (…)“ sind Lesehilfe oder Deutung des Projekts und nicht Wortlaut der Quelle (`grep -n \'Anmerkung (\'`).',
        '- **Fehlende Werte:** Wo ein Wert in dieser Dokumentation fehlt, steht „(Wert fehlt in dieser Dokumentation)“. Sonst ist „…“ eine Auslassung (z. B. `t₁₀ … t₀`).',
        '- **Externbefehle des FIPS:** Den Befehl im Index am Anfang von 2.5 suchen und nur seine Zeilen lesen (53 Befehle, rund 11.000 Wörter).',
        '- **Gebrauch:** FIPS, FIPS-V und GIPS (Abschnitte 2 bis 4, mehr als die Hälfte der Datei) braucht man nur für Programme dieser Interpretiersysteme. '
        'Für das Programmieren am BIS (Minimalprogramm, Anschlusszellen, Bausteine) genügen 1.2, 1.3, 1.5 und 1.6. Das ist eine Einschätzung nach `CLAUDE.md` und nicht Teil der Quelle.',
        '- **Zweite Quelle:** `markdown-dateien/C8205-Programmierhandbuch-Anhang_B_BIS_Anschluss.md` beschreibt feste Zellen, Anschlusszellen und das Laden einer `.obj` aus Sicht des Simulators. '
        'Widersprechen sich beide Dateien, nicht selbst entscheiden, sondern den Inhaber fragen.',
        '',
        '| Abschnitt | Zeilen | Wörter | Inhalt | Gebrauch |',
        '|---|---|---|---|---|',
    ]
    for (schl, _, inhalt, gebrauch), (v, b) in zip(SEKTIONEN, sektionen):
        kopf.append(f'| {schl} | {v}-{b} | {worte(L[v - 1:b])} | {inhalt} | {gebrauch} |')
    kopf.append('')
    return kopf


def baue_index(L):
    a = next(i for i, l in enumerate(L) if l.startswith('### 2.5 '))
    b = next(i for i, l in enumerate(L) if l.startswith('### 2.6 '))
    treffer = [i for i in range(a, b) if BEFEHL.match(L[i])]
    zeilen = []
    for k, i in enumerate(treffer):
        ende = (treffer[k + 1] if k + 1 < len(treffer) else b)        # 0-basierter Start des naechsten = 1-basiert letzte Zeile davor
        while ende > i + 1 and not L[ende - 1].strip():
            ende -= 1
        m = BEFEHL.match(L[i])
        eb = next((x for x in L[i + 1:i + 6] if x.startswith('Eingabebild:')), None)
        assert eb is not None, f'Eingabebild fehlt bei {m.group(1)}'
        eb = eb[len('Eingabebild:'):].strip()
        assert '|' not in eb
        zeilen.append((m.group(1), m.group(2).strip(), eb, i + 1, ende))
    zeilen.sort(key=lambda z: z[0])
    out = [
        INDEX_KOPF,
        '',
        f'{len(zeilen)} Externbefehle, nach Code geordnet (S₁S₂ = zweistelliger Code im Eingabebild). Die Zeilen gelten für diese Fassung '
        '(Karte am Dateianfang; `bis_doku_karte.py` rechnet sie neu). Suche nach dem Code: `grep -n \'^\\*\\*S₁S₂ = 25\'`.',
        '',
        '| Code | Befehl | Eingabebild | Zeilen |',
        '|---|---|---|---|',
    ]
    for code, name, eb, v, e in zeilen:
        out.append(f'| {code} | {name} | {eb} | {v}-{e} |')
    out.append('')
    return out


def einsetzen(stand, karte, index):
    mit = list(stand)
    a = mit.index(ANKER)
    mit[a:a] = karte
    k = next(i for i, l in enumerate(mit) if BEFEHL.match(l))
    mit[k:k] = index
    return mit


def erzeuge(L):
    """Karte und Index neu bauen; die Zeilennummern haengen von der Groesse der Bloecke ab, daher wiederholen bis nichts mehr wechselt."""
    stand = ohne_bloecke(L)
    cur = einsetzen(stand, baue_karte(stand), baue_index(stand))
    for _ in range(8):
        neu = einsetzen(stand, baue_karte(cur), baue_index(cur))
        if neu == cur:
            return cur
        cur = neu
    raise RuntimeError('Zeilennummern konvergieren nicht')


def main(argv):
    pruefen = '--pruefen' in argv
    rest = [a for a in argv if not a.startswith('--')]
    pfad = rest[0] if rest else STANDARD
    try:
        with open(pfad, encoding='utf-8') as f:
            text = f.read()
        L = text.split('\n')
        neu = erzeuge(L)
    except Exception as e:                                   # noqa: BLE001
        print(f'FEHLER: {e}', file=sys.stderr)
        return 2
    neutext = '\n'.join(neu)
    if neutext == text:
        print('bis_doku_karte: Zeilennummern stimmen.')
        return 0
    if pruefen:
        print('bis_doku_karte: Zeilennummern in Karte oder Index sind veraltet; ohne --pruefen aufrufen.')
        return 1
    with open(pfad, 'w', encoding='utf-8') as f:
        f.write(neutext)
    print('bis_doku_karte: Karte und Index geschrieben. Build der .md (Zeile Version:) um 1 erhoehen, falls noch nicht geschehen.')
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
