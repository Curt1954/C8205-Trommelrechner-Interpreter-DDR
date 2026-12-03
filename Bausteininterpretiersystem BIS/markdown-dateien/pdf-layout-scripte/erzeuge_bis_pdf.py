# -*- coding: utf-8 -*-
"""Erzeugt "Bausteininterpretiersystem BIS"/markdown-dateien/C8205-BIS_A4.pdf nach C8205-Interpreter-PDF.md (4.6, 6a, 3a).

Quelle:  Bausteininterpretiersystem BIS/markdown-dateien/C8205-Interpreter-BIS.md   (Wortlaut-PDF, Abschnitt 6a)
Aufruf:  python3 erzeuge_bis_pdf.py [--stand TT.MM.JJJJ] [--quelle PFAD] [--ziel PFAD] [--mit-versionen]

Versionshinweise und Lieferungsnummern im Text ("ab c82ass 1.04-010", "seit ...", "bis ... galt ...", "Lieferung 030") lässt das PDF weg (Festlegung des
Inhabers 23.11.2026; Filter: ohne_versionshinweise.py, Assembler/Dokumentation/pdf-layout-scripte/). Die .md bleibt
unverändert, die Kopfzeile "Version:" bleibt. --mit-versionen erzeugt das PDF wie früher.

Das Skript legt die Deckblattdaten aus PDF.md 4.6 fest (Titel, Untertitel, Art, Bereich) und ruft
md2pdf.convert() auf; Schriften, Kopf-/Fusszeile, Deckblatt und Tabellenstil kommen aus pdflib.py.
Version der Quelle und Stand (Erzeugungsdatum) werden beim Erzeugen gelesen, nicht von Hand gesetzt.
Der Skriptname erscheint auf dem Deckblatt in der Zeile "Erzeugt mit" (PDF.md 4.2).

Das PDF liegt, wie die Quelle, in "Bausteininterpretiersystem BIS/markdown-dateien/" (C8205-Projektstruktur.md,
Abschnitt 3a). Die zweite Datei dieses Ordners, C8205-Interpreter-Objektdatei_Listing.md, bekommt kein eigenes
PDF (Entscheidung des Projektinhabers, 12.10.2026); sie ist nicht Quelle dieses Skripts.
Der Umbruch folgt unveraendert md2pdf.py.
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


sys.path.insert(0, _finde_md2pdf_ordner())
import md2pdf as M                             # zuerst: registriert das eingebettete pdflib
import pdflib as L
import inspect

# Schutz: eine veraltete md2pdf.py (ohne die Schalter fuer Hauptpunkt-Seitenumbruch und Kopf-Gliederungsnummer)
# wuerde ein PDF mit dem alten Kopf "Quelle: ... im Wortlaut der Quelle" und ohne Seitenumbrueche erzeugen.
_PARAM = inspect.signature(M.convert).parameters
if 'hauptpunkt_neue_seite' not in _PARAM or 'kopf_gliederungsnummer' not in _PARAM:
    sys.exit('FEHLER: veraltete md2pdf.py in %s (kennt hauptpunkt_neue_seite / kopf_gliederungsnummer nicht). '
             'Neue md2pdf.py nach PDF/pdf-layout-scripte/ kopieren und alte Kopien neben/ueber diesem Skript entfernen.'
             % os.path.abspath(M.__file__))
print('md2pdf.py:', os.path.abspath(M.__file__))

# ------------------------------------------------------------------ Deckblattdaten (PDF.md 4.6)
QUELLE_NAME = 'C8205-Interpreter-BIS.md'
QUELLE_ORDNER = os.path.join('Bausteininterpretiersystem BIS', 'markdown-dateien')
PDF_NAME = 'C8205-BIS_A4.pdf'
TITEL = 'Interpretiersysteme'
UNTERTITEL = 'BIS FIPS FIPS-v GIPS'
ART = ''                                       # Sonderfall des BIS-Deckblatts: keine Ueberzeile, keine Kurzbeschreibung
BEREICH = 'BIS'
SKRIPT = os.path.basename(__file__)

# ------------------------------------------------------------------ Deckblatt: Zeile "Erzeugt mit" (PDF.md 4.2)
_zeichne_deckblatt = L.zeichne_deckblatt


def _deckblatt_mit_skript(c, d, total):
    # Sonderfall: ohne Dokumentart (Ueberzeile) und ohne Kurzbeschreibung (Zone C); der Untertitel ist die graue Zeile
    _zeichne_deckblatt(c, dict(d, erzeugt_mit=SKRIPT, beschreibung=None), total)


L.zeichne_deckblatt = _deckblatt_mit_skript
L.ARTEN = tuple(L.ARTEN) + ('',)               # leere Dokumentart zulassen (nur in diesem Skript)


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


def _lade_filter():
    """ohne_versionshinweise.py liegt in Assembler/Dokumentation/pdf-layout-scripte/ (oder neben diesem Skript)."""
    d = HIER
    while True:
        for ordner in (d, os.path.join(d, 'Assembler', 'Dokumentation', 'pdf-layout-scripte')):
            if os.path.isfile(os.path.join(ordner, 'ohne_versionshinweise.py')):
                sys.path.insert(0, ordner)
                import ohne_versionshinweise
                return ohne_versionshinweise
        p = os.path.dirname(d)
        if p == d:
            sys.exit('ohne_versionshinweise.py oberhalb von %s nicht gefunden (erwartet in Assembler/Dokumentation/pdf-layout-scripte/; '
                     'Schalter --mit-versionen erzeugt das PDF ohne Filter).' % HIER)
        d = p


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('--quelle', default=None, help='Vorgabe: %s/%s' % (QUELLE_ORDNER.replace(os.sep, '/'), QUELLE_NAME))
    ap.add_argument('--ziel', default=None, help='Vorgabe: neben der Quelle (%s)' % PDF_NAME)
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
        OV = _lade_filter()
        tmp = os.path.join(os.path.dirname(os.path.abspath(src)), '_ohne_versionen_tmp.md')
        with open(src, encoding='utf-8') as f:
            text = OV.verarbeite(f.read())
        with open(tmp, 'w', encoding='utf-8', newline='\n') as f:
            f.write(text)
    try:
        n = M.convert(tmp or src, ziel, TITEL, UNTERTITEL, ART, BEREICH, a.stand, quelle_name=QUELLE_NAME,
                      hauptpunkt_neue_seite=True, kopf_gliederungsnummer=True)
    finally:
        if tmp and os.path.isfile(tmp):
            os.remove(tmp)
    print('Abschnitte:', n)
    for x in M.NOTES:
        print('HINWEIS:', x)
    print('geschrieben:', ziel)


if __name__ == '__main__':
    main()
