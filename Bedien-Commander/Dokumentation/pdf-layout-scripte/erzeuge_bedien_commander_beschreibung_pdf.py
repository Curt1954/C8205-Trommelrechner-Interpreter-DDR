# -*- coding: utf-8 -*-
"""Erzeugt Bedien-Commander/Dokumentation/C8205-Bedien-Commander_Beschreibung_A4.pdf
nach C8205-Interpreter-PDF.md (4.6, 3a).

Quelle:  Bedien-Commander/Dokumentation/C8205_Bedien-Commander_Beschreibung.md   (das Commander-Handbuch)
Aufruf:  python3 erzeuge_bedien_commander_beschreibung_pdf.py [--stand TT.MM.JJJJ] [--quelle PFAD] [--ziel PFAD]
         oder ueber ./make_pdf.sh erzeuge_bedien_commander_beschreibung_pdf.py   (alle PDFs: ./make_all_pdf.sh)

Das Skript legt die Deckblattdaten aus PDF.md 4.6 fest (Titel, Untertitel, Art, Bereich) und ruft
md2pdf.convert() auf; Schriften, Kopf-/Fusszeile, Deckblatt und Tabellenstil kommen aus pdflib.py.
Version der Quelle (Zeile "Version: y.xx-zzz") und Stand (Erzeugungsdatum) werden beim Erzeugen gelesen,
nicht von Hand gesetzt; fehlt die Versionszeile, bricht die Erzeugung ab (PDF.md 4.3).
Der Skriptname erscheint auf dem Deckblatt in der Zeile "Erzeugt mit" (PDF.md 4.2).

Das PDF liegt, wie die Quelle, in "Bedien-Commander/Dokumentation/" (C8205-Projektstruktur.md, Abschnitt 3a).
Die Quelle ist das Handbuch des Bedien-Commanders (was der Commander tut, Aufruf, Sprache des Scripts, Anweisungen,
Verbindung zum GRAFIK-Pult, Annahmen und Pruefung). Sie wird ungefiltert wiedergegeben: der Filter
ohne_versionshinweise.py (Assembler/Dokumentation/pdf-layout-scripte/) ist fuer c82ass-Versionshinweise der
Assemblerdokumentation gedacht und wuerde hier Festlegungen des Inhabers streichen.
Hauptpunkte nicht auf neuer Seite, Kopfzeile 2 mit der Quellenangabe: Vorgabe von md2pdf.py.
Nur das Layout des Kopfes der Quelle wird angepasst: Der Absatz "Stand ..." im Kopf der Quelle fuehrt alle Aenderungen
("Version 0.97-nnn: ...") als EINEN Absatz von rund einer Seite Laenge. Das Skript setzt in einer temporaeren Kopie neben
der Quelle vor jede Version einen Listenpunkt (der Teil "Gegenstand: ..." hinter der Liste wird wieder ein eigener Absatz)
und prueft danach, dass der Wortlaut unveraendert ist (Woerter und Reihenfolge, ohne Listenzeichen, Klammern und
Strichpunkte); sonst bricht es ab. Findet es den Absatz nicht (Aufbau der Quelle geaendert), setzt es den Kopf unveraendert
und meldet das. Die Kopie wird nach dem Lauf geloescht, die .md bleibt unveraendert.

Deckblattdaten fuer PDF.md 4.6 (Zeile fuer die Tabelle):
| `C8205-Bedien-Commander_Beschreibung_A4.pdf` | Bedien-Commander: Beschreibung | Aufruf, Sprache des Scripts, Anweisungen, Verbindung zum GRAFIK-Pult, Pult-Signalschnittstelle und Pruefung des Bedien-Commanders | HANDBUCH | INTERPRETER |
"""
import os
import re
import sys
import argparse
import inspect

HIER = os.path.dirname(os.path.abspath(__file__))


def _finde_md2pdf_ordner():
    """md2pdf.py liegt neben diesem Skript oder in PDF/pdf-layout-scripte/ und bringt pdflib.py eingebettet mit."""
    d = HIER
    while True:
        for ordner in (d, os.path.join(d, 'PDF', 'pdf-layout-scripte')):
            if os.path.isfile(os.path.join(ordner, 'md2pdf.py')):
                return ordner
        p = os.path.dirname(d)
        if p == d:
            sys.exit('md2pdf.py oberhalb von %s nicht gefunden (erwartet in PDF/pdf-layout-scripte/).' % HIER)
        d = p


sys.path.insert(0, _finde_md2pdf_ordner())
import md2pdf as M                             # zuerst: registriert das eingebettete pdflib
import pdflib as L

# Schutz: eine veraltete md2pdf.py (ohne die Parameter der neueren Fassung) wuerde ein PDF mit altem Kopf erzeugen.
_PARAM = inspect.signature(M.convert).parameters
if 'hauptpunkt_neue_seite' not in _PARAM or 'kopf_gliederungsnummer' not in _PARAM:
    sys.exit('FEHLER: veraltete md2pdf.py in %s (kennt hauptpunkt_neue_seite / kopf_gliederungsnummer nicht). '
             'Neue md2pdf.py nach PDF/pdf-layout-scripte/ kopieren und alte Kopien neben/ueber diesem Skript entfernen.'
             % os.path.abspath(M.__file__))
print('md2pdf.py:', os.path.abspath(M.__file__))

# ------------------------------------------------------------------ Deckblattdaten (PDF.md 4.6)
QUELLE_NAME = 'C8205_Bedien-Commander_Beschreibung.md'
QUELLE_ORDNER = os.path.join('Bedien-Commander', 'Dokumentation')
PDF_NAME = 'C8205-Bedien-Commander_Beschreibung_A4.pdf'
TITEL = 'Bedien-Commander: Beschreibung'
UNTERTITEL = ('Aufruf, Sprache des Scripts, Anweisungen, Verbindung zum GRAFIK-Pult, '
              'Pult-Signalschnittstelle und Pr\u00fcfung des Bedien-Commanders')
ART = 'HANDBUCH'
BEREICH = 'INTERPRETER'
SKRIPT = os.path.basename(__file__)

# ------------------------------------------------------------------ Deckblatt: Zeile "Erzeugt mit" (PDF.md 4.2)
_zeichne_deckblatt = L.zeichne_deckblatt


def _deckblatt_mit_skript(c, d, total):
    _zeichne_deckblatt(c, dict(d, erzeugt_mit=SKRIPT), total)


L.zeichne_deckblatt = _deckblatt_mit_skript


# ------------------------------------------------------------------ Quelle suchen
def finde_quelle():
    """Quelle: erster Ordner ueber diesem Skript, der <QUELLE_ORDNER>/<Quelle> enthaelt."""
    d = HIER
    while True:
        pfad = os.path.join(d, QUELLE_ORDNER, QUELLE_NAME)
        if os.path.isfile(pfad):
            return pfad
        p = os.path.dirname(d)
        if p == d:
            sys.exit('Quelle %s oberhalb von %s nicht gefunden (Schalter --quelle verwenden).'
                     % (os.path.join(QUELLE_ORDNER, QUELLE_NAME), HIER))
        d = p


# ------------------------------------------------------------------ Kopf der Quelle: Aenderungsliste als Listenpunkte
# Der Absatz lautet: "Stand: TT.MM.JJJJ (Version 0.97-022: ...; Version 0.97-021: ...; Version 0.97-001 fuer ...). Gegenstand: ..."
_ANFANG = ' (Version 0.97-'
_VERSION = re.compile(r'; (?=Version 0\.97-\d{3}\b)')
_ENDE = re.compile(r'\)(\.)? (?=Gegenstand:)')


def _wortlaut(text):
    """Text ohne Listenzeichen, Leerraum, Klammern und Strichpunkte: Grundlage der Wortlautpruefung."""
    return re.sub(r'[\s();]', '', re.sub(r'(?m)^- ', '', text))


def _mit_aenderungsliste(text):
    """Den Absatz "Stand ..." im Kopf (erste 14 Zeilen) in die Zeile "Stand: ..." und je einen Listenpunkt je Version teilen;
    steht hinter der Liste "Gegenstand: ...", wird das wieder ein eigener Absatz.
    Gibt (neuer Text, Anzahl der Listenpunkte) zurueck; Anzahl 0 heisst: Absatz nicht gefunden oder nicht teilbar, Text unveraendert."""
    zeilen = text.split('\n')
    for i in range(min(14, len(zeilen))):
        if zeilen[i].startswith('Stand '):
            z = zeilen[i]
            pos = z.find(_ANFANG)
            if pos < 0:
                return text, 0
            kopf, rest = z[:pos], z[pos + 2:]
            rest_ende = ''
            m = _ENDE.search(rest)
            if m:
                rest, rest_ende = rest[:m.start()] + (m.group(1) or ''), rest[m.end():]
            teile = _VERSION.split(rest)
            if len(teile) < 2:
                return text, 0
            neu = [kopf, ''] + ['- ' + x for x in teile]
            if rest_ende:
                neu += ['', rest_ende]
            ergebnis = '\n'.join(zeilen[:i] + neu + zeilen[i + 1:])
            if _wortlaut(ergebnis) != _wortlaut(text):                 # Wortlaut geaendert: nie ausgeben
                sys.exit('FEHLER: die Aufbereitung des Kopfes hat den Wortlaut der Quelle veraendert (Absatz "Stand ...").')
            return ergebnis, len(teile)
    return text, 0


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('--quelle', default=None, help='Vorgabe: %s/%s' % (QUELLE_ORDNER.replace(os.sep, '/'), QUELLE_NAME))
    ap.add_argument('--ziel', default=None, help='Vorgabe: neben der Quelle (%s)' % PDF_NAME)
    ap.add_argument('--stand', default=L.heute(), help='TT.MM.JJJJ; Vorgabe: Erzeugungsdatum')
    a = ap.parse_args()
    src = a.quelle or finde_quelle()
    if not os.path.isfile(src):
        sys.exit('Quelle nicht gefunden: %s' % src)
    ziel = a.ziel or os.path.join(os.path.dirname(os.path.abspath(src)), PDF_NAME)
    # temporaere Kopie neben der Quelle (Bildpfade bleiben gueltig), nach dem Lauf geloescht
    tmp = os.path.join(os.path.dirname(os.path.abspath(src)), '_layout_tmp.md')
    with open(src, encoding='utf-8') as f:
        text, k = _mit_aenderungsliste(f.read().replace('\r\n', '\n'))
    if k == 0:
        print('HINWEIS: Absatz "Stand ..." mit Versionsvermerken nicht gefunden; Kopf der Quelle unveraendert gesetzt.')
    else:
        print('Kopf: %d Versionsvermerke als Listenpunkte (Wortlaut geprueft)' % k)
    with open(tmp, 'w', encoding='utf-8', newline='\n') as f:
        f.write(text)
    try:
        n = M.convert(tmp, ziel, TITEL, UNTERTITEL, ART, BEREICH, a.stand, quelle_name=QUELLE_NAME)
    finally:
        if os.path.isfile(tmp):
            os.remove(tmp)
    print('Abschnitte:', n)
    for x in M.NOTES:
        print('HINWEIS:', x)
    print('geschrieben:', ziel)


if __name__ == '__main__':
    main()
