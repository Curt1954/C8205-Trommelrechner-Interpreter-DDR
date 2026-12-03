# -*- coding: utf-8 -*-
"""Erzeugt Assembler/Dokumentation/C8205-Standardmakros_A4.pdf nach C8205-Interpreter-PDF.md (4.6, 6a, 3a).

Quelle:  Assembler/Dokumentation/C8205_Standardmakros_c82ass.md   (Wortlaut-PDF, Abschnitt 6a)
Aufruf:  python3 erzeuge_standardmakros_pdf.py [--stand TT.MM.JJJJ] [--quelle PFAD] [--ziel PFAD] [--mit-versionen]
         oder ueber ./make_pdf.sh erzeuge_standardmakros_pdf.py

Versionshinweise und Lieferungsnummern im Text ("ab c82ass 1.04-010", "seit ...", "bis ... galt ...", "Lieferung 030") lässt das PDF weg (Festlegung des
Inhabers 23.11.2026; Filter: ohne_versionshinweise.py, Assembler/Dokumentation/pdf-layout-scripte/). Die .md bleibt
unverändert, die Kopfzeile "Version:" bleibt. --mit-versionen erzeugt das PDF wie früher.

Das Skript legt die Deckblattdaten aus PDF.md 4.6 fest (Titel, Untertitel, Art, Bereich) und ruft
md2pdf.convert() auf; Schriften, Kopf-/Fusszeile, Deckblatt und Tabellenstil kommen aus pdflib.py.
Version der Quelle (Zeile "Version: y.xx-zzz") und Stand (Erzeugungsdatum) werden beim Erzeugen gelesen,
nicht von Hand gesetzt; fehlt die Versionszeile, bricht die Erzeugung ab (PDF.md 4.3).
Der Skriptname erscheint auf dem Deckblatt in der Zeile "Erzeugt mit" (PDF.md 4.2).

Das PDF liegt, wie die Quelle, in Assembler/Dokumentation/ (C8205-Projektstruktur.md, Abschnitt 3).
Die Quelle ist eine Uebersicht, abgeleitet aus den #-Kommentaren von Assembler/Sourcecode/c82ass.makros;
massgeblich fuer die Sprache bleibt die Assemblerdokumentation. Der Umbruch folgt unveraendert md2pdf.py.

Deckblattdaten fuer PDF.md 4.6 (Zeile fuer die Tabelle, vor dem ersten Erzeugen dort zu ergaenzen):
| `C8205-Standardmakros_A4.pdf` | Standardmakros | Makros aus c82ass.makros nach Themen: Aufrufparameter, Wirkung und Mehrfachaufruf | REFERENZ | ASSEMBLER |
"""
import os
import sys
import argparse

HIER = os.path.dirname(os.path.abspath(__file__))


def _finde_md2pdf_ordner():
    """md2pdf.py liegt in PDF/pdf-layout-scripte/ (oder neben diesem Skript) und bringt pdflib.py eingebettet mit."""
    d = HIER
    while True:
        for ordner in (d, os.path.join(d, 'PDF', 'pdf-layout-scripte')):
            if os.path.isfile(os.path.join(ordner, 'md2pdf.py')):
                return ordner
        p = os.path.dirname(d)
        if p == d:
            sys.exit('md2pdf.py oberhalb von %s nicht gefunden (erwartet in PDF/pdf-layout-scripte/).' % HIER)
        d = p


sys.path.insert(0, HIER)
sys.path.insert(0, _finde_md2pdf_ordner())
import ohne_versionshinweise as OV
import md2pdf as M                             # zuerst: registriert das eingebettete pdflib
import pdflib as L

# ------------------------------------------------------------------ Deckblattdaten (PDF.md 4.6)
QUELLE_NAME = 'C8205_Standardmakros_c82ass.md'
QUELLE_ORDNER = os.path.join('Assembler', 'Dokumentation')
PDF_NAME = 'C8205-Standardmakros_A4.pdf'
TITEL = 'Standardmakros'
UNTERTITEL = 'Makros aus c82ass.makros nach Themen: Aufrufparameter, Wirkung und Mehrfachaufruf'
ART = 'REFERENZ'
BEREICH = 'ASSEMBLER'
SKRIPT = os.path.basename(__file__)

# ------------------------------------------------------------------ Deckblatt: Zeile "Erzeugt mit" (PDF.md 4.2)
_zeichne_deckblatt = L.zeichne_deckblatt


def _deckblatt_mit_skript(c, d, total):
    _zeichne_deckblatt(c, dict(d, erzeugt_mit=SKRIPT), total)


L.zeichne_deckblatt = _deckblatt_mit_skript


# ------------------------------------------------------------------ Quelle suchen
def finde_quelle():
    """Quelle: erster Ordner ueber diesem Skript, der Assembler/Dokumentation/<Quelle> enthaelt."""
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


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('--quelle', default=None, help='Vorgabe: %s/%s' % (QUELLE_ORDNER.replace(os.sep, '/'), QUELLE_NAME))
    ap.add_argument('--ziel', default=None, help='Vorgabe: neben der Quelle (Assembler/Dokumentation/%s)' % PDF_NAME)
    ap.add_argument('--mit-versionen', action='store_true', help='Versionshinweise und Lieferungsnummern im PDF belassen (Vorgabe: weglassen)')
    ap.add_argument('--stand', default=L.heute(), help='TT.MM.JJJJ; Vorgabe: Erzeugungsdatum')
    a = ap.parse_args()
    src = a.quelle or finde_quelle()
    if not os.path.isfile(src):
        sys.exit('Quelle nicht gefunden: %s' % src)
    ziel = a.ziel or os.path.join(os.path.dirname(os.path.abspath(src)), PDF_NAME)
    tmp = None
    if not a.mit_versionen:
        # bereinigte Kopie neben der Quelle (Bildpfade bleiben gültig), nach dem Lauf gelöscht
        tmp = os.path.join(os.path.dirname(os.path.abspath(src)), '_ohne_versionen_tmp.md')
        with open(src, encoding='utf-8') as f:
            text = OV.verarbeite(f.read())
        with open(tmp, 'w', encoding='utf-8', newline='\n') as f:
            f.write(text)
    try:
        n = M.convert(tmp or src, ziel, TITEL, UNTERTITEL, ART, BEREICH, a.stand, quelle_name=QUELLE_NAME)
    finally:
        if tmp and os.path.isfile(tmp):
            os.remove(tmp)
    print('Abschnitte:', n)
    for x in M.NOTES:
        print('HINWEIS:', x)
    print('geschrieben:', ziel)


if __name__ == '__main__':
    main()
