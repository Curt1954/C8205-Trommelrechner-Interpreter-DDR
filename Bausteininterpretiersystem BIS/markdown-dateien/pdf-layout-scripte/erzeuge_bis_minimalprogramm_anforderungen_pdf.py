# -*- coding: utf-8 -*-
"""Erzeugt "Bausteininterpretiersystem BIS"/markdown-dateien/C8205-BIS_Minimalprogramm_Anforderungen_A4.pdf
nach C8205-Interpreter-PDF.md (4.6, 6a, 3a).

Quelle:  Bausteininterpretiersystem BIS/markdown-dateien/Aufgabenstellung_BIS-Minimalprogramm.md   (Wortlaut-PDF, Abschnitt 6a)
Aufruf:  python3 erzeuge_bis_minimalprogramm_anforderungen_pdf.py [--stand TT.MM.JJJJ] [--quelle PFAD] [--ziel PFAD]
         oder ueber ./make_pdf.sh erzeuge_bis_minimalprogramm_anforderungen_pdf.py   (alle PDFs: ./make_all_pdf.sh)

Das Skript legt die Deckblattdaten aus PDF.md 4.6 fest (Titel, Untertitel, Art, Bereich) und ruft
md2pdf.convert() auf; Schriften, Kopf-/Fusszeile, Deckblatt und Tabellenstil kommen aus pdflib.py.
Version der Quelle (Zeile "Version: y.xx-zzz") und Stand (Erzeugungsdatum) werden beim Erzeugen gelesen,
nicht von Hand gesetzt; fehlt die Versionszeile, bricht die Erzeugung ab (PDF.md 4.3).
Der Skriptname erscheint auf dem Deckblatt in der Zeile "Erzeugt mit" (PDF.md 4.2).

Das PDF liegt, wie die Quelle, in "Bausteininterpretiersystem BIS/markdown-dateien/" (C8205-Projektstruktur.md,
Abschnitt 3a). Die Quelle ist die Aufgabenstellung des Projektinhabers fuer das BIS-Minimalprogramm; sie beschreibt den
Stand des Quelltextes (Assembler/Claude/BIS-Minimalprogramm/BIS-Minimalprogramm.asm), bei Abweichung gilt der Code.
Die Quelle enthaelt keine c82ass-Versionshinweise und keine Lieferungsnummern im Sinne von ohne_versionshinweise.py
(Pruefung am Stand 0.01-008: der Filter aendert den Text nicht); das PDF gibt sie deshalb ungefiltert im Wortlaut wieder
(Hauptpunkte nicht auf neuer Seite, Kopfzeile 2 mit der Quellenangabe: Vorgabe von md2pdf.py).
Nur das Layout der Kopfzeilen der Quelle wird angepasst: Die Zeilen "Version:" und "Status:" stehen in der .md ohne Leerzeile
untereinander und wuerden von md2pdf.py zu EINEM Absatz zusammengefuehrt; das Skript setzt dazu in einer temporaeren Kopie
neben der Quelle eine Leerzeile davor (die Kopie wird nach dem Lauf geloescht, die .md bleibt unveraendert).

Deckblattdaten fuer PDF.md 4.6 (Zeile fuer die Tabelle, vor dem ersten Erzeugen dort zu ergaenzen):
| `C8205-BIS_Minimalprogramm_Anforderungen_A4.pdf` | BIS-Minimalprogramm: Anforderungen | Festlegungen, Belegung, Unterprogramme, Kennzeichen, Eingabe und Zeichentabellen des Minimalprogramms | REFERENZ | BIS |
"""
import os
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
QUELLE_NAME = 'Aufgabenstellung_BIS-Minimalprogramm.md'
QUELLE_ORDNER = os.path.join('Bausteininterpretiersystem BIS', 'markdown-dateien')
PDF_NAME = 'C8205-BIS_Minimalprogramm_Anforderungen_A4.pdf'
TITEL = 'BIS-Minimalprogramm: Anforderungen'
UNTERTITEL = 'Festlegungen, Belegung, Unterprogramme, Kennzeichen, Eingabe und Zeichentabellen des Minimalprogramms'
ART = 'REFERENZ'
BEREICH = 'BIS'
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


def _mit_getrennter_statuszeile(text):
    """Leerzeile vor die Zeile "Status:" im Kopf (erste 12 Zeilen), damit sie ein eigener Absatz wird."""
    zeilen = text.split('\n')
    for i in range(min(12, len(zeilen))):
        if zeilen[i].startswith('Status:'):
            if i > 0 and zeilen[i - 1].strip():
                zeilen.insert(i, '')
            break
    return '\n'.join(zeilen)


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
        text = _mit_getrennter_statuszeile(f.read().replace('\r\n', '\n'))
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
