# -*- coding: utf-8 -*-
"""Zeichnet die Zahlen- und Datenformate des C 8205 auf den 33 Bit des Maschinenworts: je Format eine Abbildung (ganz und gebrochen sind Lesarten desselben Formats).

Quelle der Formate:  markdown-dateien/C8205-Interpreter-Datenstruktur_und_Verarbeitungseinheiten.md
                     (Abschnitt "Uebersicht der Zahlendarstellungen" und die Abschnitte der einzelnen Formate)
Ausgabe:             markdown-dateien/abbildungen/C8205-Abb-Format_<Name>.svg und .png
Aufruf:              python3 zeichne_zahlenformate.py [--ziel ORDNER] [--dpi 288]

Jede Abbildung ist 535,28 pt breit (Satzspiegelbreite, PDF.md 3a) und wird von md2pdf 1:1 gesetzt: Das PNG hat die
vierfache Pixelzahl und die Aufloesung 288 dpi im Kopf (pdflib.bild rechnet daraus die Druckgroesse), die kleinste
Schrift ist 6 pt. Farben: Tinte, Grau, Linie wie PDF.md 4.1; Vorzeichen orange, Ziffern und Wertstellen blau,
Exponent gruen, nicht benutzte Stellen grau schraffiert (die Bedeutung steht in jeder Abbildung am Feld).
Eine 1 im Beispielwort ist ein ausgefuelltes Feld, eine 0 ein helles Feld. Unter jeder Beispielzeile stehen die
Oktalziffern (Triaden z0-z2, z3-z5, ...), so wie sie die Dokumentation schreibt.

Die Beispielwoerter werden hier aus dem Wert berechnet und gegen die in der Datenstruktur-Datei genannten Oktalwoerter
geprueft; stimmt eines nicht, bricht das Skript ab. Das PNG erzeugt rsvg-convert (Linux; librsvg).
Nicht abgebildet: die externe Gleitkommadarstellung (Dezimaltext, kein
Wortformat) und die Assembler-Textkodes kat4 bis kat6 (Assemblerdokumentation 3.3.18 bis 3.3.20).
"""
import os
import sys
import shutil
import argparse
import subprocess
from xml.sax.saxutils import escape

HIER = os.path.dirname(os.path.abspath(__file__))

# ------------------------------------------------------------------ Farben (PDF.md 4.1 und 5) und Mass
INK, MUTED, RULE, CODE_BG, HEAD_BG = '#1F2937', '#6B7280', '#D1D5DB', '#F3F4F6', '#374151'
WHITE = '#FFFFFF'
FARBEN = {      # Art: (Rahmen, Hell, Voll fuer gesetzte Bits)
    'vz':    ('#D97706', '#FDE6C8', '#B45309'),
    'wert':  ('#2563EB', '#DCE8FF', '#2563EB'),
    'wert2': ('#2563EB', '#BDD3FF', '#2563EB'),      # zweite Tonstufe fuer benachbarte Gruppen
    'exp':   ('#15803D', '#D5EEDD', '#15803D'),
    'fuell': ('#7C3AED', '#E9DDFD', '#7C3AED'),
    'frei':  (MUTED, CODE_BG, HEAD_BG),
}
W = 535.28                    # Breite der Abbildung = Satzspiegelbreite
FD = '/usr/share/fonts/truetype/dejavu/'
SANS, MONO = 'DejaVu Sans', 'DejaVu Sans Mono'

_SUB = str.maketrans('0123456789', '₀₁₂₃₄₅₆₇₈₉')
_SUP = str.maketrans('0123456789-+', '⁰¹²³⁴⁵⁶⁷⁸⁹⁻⁺')


def tief(n):
    return str(n).translate(_SUB)


def hoch(n):
    return str(n).translate(_SUP)


def z(n):
    return 'z' + tief(n)


# ------------------------------------------------------------------ Textbreite (fuer Passprobe und Umbruch)
_FONT = {}


def textw(s, size, bold=False, mono=False):
    try:
        from PIL import ImageFont
        key = (bold, mono)
        if key not in _FONT:
            name = ('DejaVuSansMono-Bold.ttf' if bold else 'DejaVuSansMono.ttf') if mono else \
                   ('DejaVuSans-Bold.ttf' if bold else 'DejaVuSans.ttf')
            _FONT[key] = ImageFont.truetype(FD + name, 100)
        return _FONT[key].getlength(s) * size / 100.0
    except Exception:
        return len(s) * size * (0.60 if mono else 0.58)


def umbrechen(text, size, breite, bold=False):
    zeilen, cur = [], ''
    for wort in text.split(' '):
        probe = (cur + ' ' + wort) if cur else wort
        if textw(probe, size, bold) <= breite or not cur:
            cur = probe
        else:
            zeilen.append(cur)
            cur = wort
    zeilen.append(cur)
    return zeilen


# ------------------------------------------------------------------ kleiner SVG-Schreiber
class Svg:
    def __init__(self):
        self.teile = []

    def rect(self, x, y, w, h, fill='none', stroke=None, sw=0.5, dash=None):
        a = 'x="%.2f" y="%.2f" width="%.2f" height="%.2f" fill="%s"' % (x, y, w, h, fill)
        if stroke:
            a += ' stroke="%s" stroke-width="%.2f"' % (stroke, sw)
        if dash:
            a += ' stroke-dasharray="%s"' % dash
        self.teile.append('<rect %s/>' % a)

    def linie(self, x1, y1, x2, y2, stroke=MUTED, sw=0.5, dash=None):
        a = 'x1="%.2f" y1="%.2f" x2="%.2f" y2="%.2f" stroke="%s" stroke-width="%.2f"' % (x1, y1, x2, y2, stroke, sw)
        if dash:
            a += ' stroke-dasharray="%s"' % dash
        self.teile.append('<line %s/>' % a)

    def pfad(self, punkte, stroke=MUTED, sw=0.7, fill='none', schliessen=False):
        d = 'M ' + ' L '.join('%.2f %.2f' % p for p in punkte) + (' Z' if schliessen else '')
        self.teile.append('<path d="%s" fill="%s" stroke="%s" stroke-width="%.2f"/>' % (d, fill, stroke if stroke else 'none', sw))

    def text(self, x, y, s, size=7, fill=INK, bold=False, italic=False, mono=False, anchor='start'):
        a = 'x="%.2f" y="%.2f" font-family="%s" font-size="%s" fill="%s"' % (x, y, MONO if mono else SANS, size, fill)
        if bold:
            a += ' font-weight="bold"'
        if italic:
            a += ' font-style="italic"'
        if anchor != 'start':
            a += ' text-anchor="%s"' % anchor
        self.teile.append('<text %s>%s</text>' % (a, escape(s)))

    def abschluss(self, h, titel, beschreibung):
        kopf = ('<svg xmlns="http://www.w3.org/2000/svg" width="%.2fpt" height="%.2fpt" viewBox="0 0 %.2f %.2f">\n'
                '<title>%s</title>\n<desc>%s</desc>\n'
                '<defs><pattern id="schraffur" width="4" height="4" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">'
                '<rect width="4" height="4" fill="%s"/><line x1="0" y1="0" x2="0" y2="4" stroke="%s" stroke-width="1"/></pattern></defs>\n'
                '<rect width="%.2f" height="%.2f" fill="#FFFFFF"/>\n') % (W, h, W, h, escape(titel), escape(beschreibung),
                                                                        CODE_BG, RULE, W, h)
        return kopf + '\n'.join(self.teile) + '\n</svg>\n'


def passt(label, breite, size, bold=True, mono=False):
    if textw(label, size, bold, mono) > breite - 2.0:
        raise SystemExit('FEHLER: Beschriftung %r passt nicht in %.1f pt (Schrift %s pt)' % (label, breite, size))


# ------------------------------------------------------------------ Beispielwoerter
def okt(w):
    return '%011o' % w


def bits(w):
    return format(w, '033b')


def zweierkomplement(neg_betrag_wort):
    return ((1 << 33) - neg_betrag_wort) & ((1 << 33) - 1)


def wort_gleitkomma(vorzeichen, e_strich, mantisse_halb_vielfache):
    """Mantisse m = mantisse_halb_vielfache / 2**26 (ganzzahlig, 2**25 <= . < 2**26)."""
    return (vorzeichen << 32) | (e_strich << 26) | mantisse_halb_vielfache


def wort_tetraden(ziffern):
    w = 0
    for d in ziffern:
        w = (w << 4) | int(d)
    return w << 1


def wort_text(t10, schluessel):
    w = t10
    for k in schluessel:
        w = (w << 6) | k
    return w


def pruefe(wort, soll, was):
    if okt(wort) != soll:
        raise SystemExit('FEHLER: %s: berechnet %s, Datenstruktur-Datei nennt %s' % (was, okt(wort), soll))


# ------------------------------------------------------------------ Einzelabbildung
def zeichne_detail(fig):
    """fig: titel, untertitel, felder [(von, bis, art, text)], gewichte (33 Texte) und gewicht_name, komma (Stelle p:
    Komma zwischen z(p-1) und z(p); 33 = hinter z32), komma_text, beispiele [(name, wort)], zusatz [(name, [(von, bis, text, mono)])],
    notizen [Text]."""
    X0, CW = 72.0, 13.9
    s = Svg()

    def cx(i):
        return X0 + CW * i

    y = 10.5
    s.text(0, y, fig['titel'], 9.5, bold=True)
    for ln in umbrechen(fig['untertitel'], 7.5, W):
        y += 10.5
        s.text(0, y, ln, 7.5, MUTED)
    y_bar = y + (21.0 if (fig.get('komma') or fig.get('komma2')) else 10.0)
    BAR_H = 17.0

    # Feldleiste
    for von, bis, art, text in fig['felder']:
        rahmen, hell, voll = FARBEN[art]
        x, b = cx(von), CW * (bis - von + 1)
        s.rect(x, y_bar, b, BAR_H, hell, rahmen, 1.2) if art != 'frei' else \
            s.rect(x, y_bar, b, BAR_H, 'url(#schraffur)', rahmen, 1.2)
        if text:
            passt(text, b, 7.0, True)
            if art == 'frei':          # Beschriftung auf weissem Grund, damit sie auf der Schraffur lesbar bleibt
                tw = textw(text, 7.0, True)
                s.rect(x + b / 2 - tw / 2 - 1.5, y_bar + 3.5, tw + 3, 10, WHITE)
            s.text(x + b / 2, y_bar + 11.9, text, 7.0, INK, bold=True, anchor='middle')

    # Stellenzahlen und Gewichte
    y_idx = y_bar + BAR_H + 2
    s.text(0, y_idx + 7.5, 'Stelle z', 6.8, MUTED)
    for i in range(33):
        s.text(cx(i) + CW / 2, y_idx + 7.5, str(i), 6.5, MUTED, anchor='middle')
    y_cell = y_idx + 11.0
    if fig.get('gewichte'):
        s.text(0, y_cell + 7.5, fig.get('gewicht_name', 'Gewicht 2ᵏ'), 6.8, MUTED)
        for i, g in enumerate(fig['gewichte']):
            if g:
                s.text(cx(i) + CW / 2, y_cell + 7.5, g, 6.0, MUTED, anchor='middle')
        y_cell += 11.0
    if fig.get('gewichte2'):
        s.text(0, y_cell + 7.5, fig.get('gewicht2_name', 'Gewicht 2ᵏ'), 6.8, MUTED)
        for i, g in enumerate(fig['gewichte2']):
            if g:
                s.text(cx(i) + CW / 2, y_cell + 7.5, g, 6.0, MUTED, anchor='middle')
        y_cell += 11.0

    # Beispielzeilen: Bits, darunter Oktalziffern
    art_von_stelle = {}
    for von, bis, art, text in fig['felder']:
        for i in range(von, bis + 1):
            art_von_stelle[i] = art
    CELL_H = 19.0
    y_letzte_bits = y_cell
    bitzeilen = []
    for name, wort in fig['beispiele']:
        b = bits(wort)
        s.text(0, y_cell + 13.2, name, 9, INK, bold=True)
        for i in range(33):
            rahmen, hell, voll = FARBEN[art_von_stelle[i]]
            eins = b[i] == '1'
            if art_von_stelle[i] == 'frei':
                s.rect(cx(i), y_cell, CW, CELL_H, 'url(#schraffur)', WHITE, 0.8)
            else:
                s.rect(cx(i), y_cell, CW, CELL_H, voll if eins else hell, WHITE, 0.8)
            s.text(cx(i) + CW / 2, y_cell + 13.2, b[i], 8.5, WHITE if eins else MUTED, bold=eins, mono=True, anchor='middle')
        for von, bis, art, text in fig['felder']:           # Rahmen der Felder ueber die Zellen
            s.rect(cx(von), y_cell, CW * (bis - von + 1), CELL_H, 'none', FARBEN[art][0], 1.2)
        y_letzte_bits = y_cell + CELL_H
        bitzeilen.append((y_cell, y_cell + CELL_H))
        y_okt = y_cell + CELL_H
        o = okt(wort)
        s.text(0, y_okt + 14.0, 'oktal', 6.8, MUTED)
        for j in range(11):
            xl, xr = cx(3 * j) + 1.5, cx(3 * j + 3) - 1.5
            s.pfad([(xl, y_okt + 0.8), (xl, y_okt + 3.8), (xr, y_okt + 3.8), (xr, y_okt + 0.8)], MUTED, 0.7)
            s.text((xl + xr) / 2, y_okt + 15.0, o[j], 9.5, INK, bold=True, mono=True, anchor='middle')
        y_cell = y_okt + 20.0 + 5.0
    y_ende = y_cell - 5.0

    # Zusatzzeilen (Schluesselnummer, Zeichen)
    for name, eintraege in fig.get('zusatz', []):
        s.text(0, y_ende + 11.0, name, 6.8, MUTED)
        for von, bis, text, mono in eintraege:
            passt(text, CW * (bis - von + 1), 9, True, mono)
            s.text(cx(von) + CW * (bis - von + 1) / 2, y_ende + 11.5, text, 9, INK, bold=True, mono=mono, anchor='middle')
        y_ende += 15.0

    # Komma
    if fig.get('komma'):
        xc = cx(fig['komma'])
        for k, (yo, yu) in enumerate(bitzeilen):          # Kommalinie nur durch Kopf und Bitzeilen, nicht durch die Oktalzeilen
            s.linie(xc, (y_bar - 3) if k == 0 else yo, xc, yu, INK, 1.4)
        s.pfad([(xc - 3.2, y_bar - 8.5), (xc + 3.2, y_bar - 8.5), (xc, y_bar - 3.2)], None, 0, INK, True)
        t = fig.get('komma_text', 'Komma')
        tw = textw(t, 6.8, True)
        if xc + tw / 2 > W:
            s.text(W - 0.5, y_bar - 10.5, t, 6.8, INK, bold=True, anchor='end')
        elif xc - tw / 2 < 0:
            s.text(xc - 3.0, y_bar - 10.5, t, 6.8, INK, bold=True)
        else:
            s.text(xc, y_bar - 10.5, t, 6.8, INK, bold=True, anchor='middle')

    if fig.get('komma2'):                                  # zweites, nur gedachtes Komma: gestrichelt
        p2, t2 = fig['komma2']
        xc = cx(p2)
        for k, (yo, yu) in enumerate(bitzeilen):
            s.linie(xc, (y_bar - 3) if k == 0 else yo, xc, yu, INK, 1.4, '2.5 1.8')
        s.pfad([(xc - 3.2, y_bar - 8.5), (xc + 3.2, y_bar - 8.5), (xc, y_bar - 3.2)], None, 0, INK, True)
        s.text(xc - 3.0, y_bar - 10.5, t2, 6.8, INK, bold=True)

    # Notizen
    y_n = y_ende + 9.0
    for n in fig['notizen']:
        zeilen = umbrechen(n, 7.2, W - 9)
        s.text(0, y_n + 7.2, '•', 7.2, MUTED)
        for ln in zeilen:
            s.text(9, y_n + 7.2, ln, 7.2, INK)
            y_n += 9.8
        y_n += 2.0
    return s.abschluss(y_n + 3.0, fig['titel'], fig['untertitel']), fig


# ------------------------------------------------------------------ Uebersicht
def zeichne_uebersicht():
    LX, CW = 124.0, 12.4
    s = Svg()

    def cx(i):
        return LX + CW * i

    y = 10.5
    titel = 'Zahlenformate auf den 33 Bit des Maschinenworts'
    s.text(0, y, titel, 9.5, bold=True)
    untertitel = ('Stelle z₀ links bis z₃₂ rechts; die Einzelabbildungen Z2 bis Z9 zeigen je ein Format mit Gewichten, '
                  'Beispielwort und Oktalziffern.')
    for ln in umbrechen(untertitel, 7.5, W):
        y += 10.5
        s.text(0, y, ln, 7.5, MUTED)
    y += 13.0
    # Triaden und Stellen
    s.text(0, y + 6.5, 'Oktalziffer (Triade)', 6.8, MUTED)
    for j in range(11):
        s.text(cx(3 * j) + 1.5 * CW, y + 6.5, 't' + tief(10 - j), 6.5, MUTED, anchor='middle')
        s.linie(cx(3 * j) + 1.2, y + 9.0, cx(3 * j + 3) - 1.2, y + 9.0, MUTED, 0.7)
    y += 12.0
    s.text(0, y + 6.5, 'Stelle z', 6.8, MUTED)
    for i in range(33):
        s.text(cx(i) + CW / 2, y + 6.5, str(i), 6.0, MUTED, anchor='middle')
    y_strip = y + 12.0

    streifen = [
        ('Maschinenwort-Festkomma', 'Komma hinter z₃₂ oder nach z₀', (33, 1),
         [(0, 0, 'vz', 'Vz'), (1, 32, 'wert', 'Ziffern z₁ … z₃₂ (Gewicht 2³¹ … 2⁰ oder 2⁻¹ … 2⁻³²)')]),
        ('FIPS-Festkomma', 'Komma hinter z₃₁ oder nach z₀', (32, 1),
         [(0, 0, 'vz', 'Vz'), (1, 31, 'wert', 'Ziffern z₁ … z₃₁ (Gewicht 2³⁰ … 2⁰ oder 2⁻¹ … 2⁻³¹)'), (32, 32, 'frei', '*')]),
        ('FIPS-V Normalwort', 'Betrag getrennt vom Vorzeichen', None,
         [(0, 0, 'vz', 'Vz'), (1, 32, 'wert', 'Betrag z₁ … z₃₂ (Gewicht 2³¹ … 2⁰)')]),
        ('FIPS-V Mini-/Füllwort', 'eine Zelle, Doppelwort: Z6', None,
         [(0, 0, 'vz', 'Vz'), (1, 12, 'fuell', 'Füllwort z₁ … z₁₂'), (13, 32, 'wert', 'Miniwort, Betrag z₁₃ … z₃₂')]),
        ('Gleitkomma, intern', 'z = ± m · 2ᵉ · Basis 2', 7,
         [(0, 0, 'vz', 'Vz'), (1, 6, 'exp', 'Exponent e′'), (7, 32, 'wert', 'Mantissenbetrag m₁ … m₂₆')]),
        ('Tetraden', 'nur Ein- und Ausgabe', None,
         [(4 * k, 4 * k + 3, 'wert' if k % 2 == 0 else 'wert2', 't' + tief(7 - k)) for k in range(8)] + [(32, 32, 'frei', '*')]),
        ('Text, FIPS', 'Schlüsselnummer 77 = Textende', None,
         [(0, 2, 'frei', 'bel.')] + [(3 + 6 * k, 8 + 6 * k, 'wert' if k % 2 == 0 else 'wert2', '%d. Zeichen' % (k + 1)) for k in range(5)]),
    ]
    PITCH, SH = 27.0, 18.0
    # Raster der Triaden hinter den Streifen
    for j in range(12):
        s.linie(cx(3 * j), y_strip - 2, cx(3 * j), y_strip + PITCH * len(streifen) - 7, RULE, 0.5, '1.5 2')
    for k, (name, sub, komma, felder) in enumerate(streifen):
        ys = y_strip + k * PITCH
        passt(name, LX - 4, 7.0, True)
        passt(sub, LX - 2, 6.3, False)
        s.text(0, ys + 7.7, name, 7.0, INK, bold=True)
        s.text(0, ys + 15.7, sub, 6.3, MUTED)
        for von, bis, art, text in felder:
            rahmen, hell, voll = FARBEN[art]
            x, b = cx(von), CW * (bis - von + 1)
            s.rect(x, ys, b, SH, 'url(#schraffur)' if art == 'frei' else hell, rahmen, 1.2)
            if text:
                passt(text, b, 6.6, True)
                if art == 'frei':
                    tw = textw(text, 6.6, True)
                    s.rect(x + b / 2 - tw / 2 - 1.2, ys + 4.2, tw + 2.4, 9.6, WHITE)
                s.text(x + b / 2, ys + 11.9, text, 6.6, INK, bold=True, anchor='middle')
        if komma:
            ks = komma if isinstance(komma, tuple) else (komma,)
            for n, kk in enumerate(ks):
                xc = cx(kk) if kk < 33 else cx(33) - 0.7
                s.linie(xc, ys - 3, xc, ys + SH + 3, INK, 1.6, '3 2' if n else None)
    # Legende
    yl = y_strip + PITCH * len(streifen) - 3
    x = 0.0
    legende = [('vz', 'Vorzeichen (0 = +, 1 = −)'), ('wert', 'Ziffern, Wertstellen'), ('exp', 'Exponent'), ('fuell', 'Füllwort (FIPS-V)'),
               ('frei', 'nicht benutzt (*) oder beliebig')]
    for art, text in legende:
        if x + 15 + textw(text, 6.8) > W:
            x, yl = 0.0, yl + 12.0
        rahmen, hell, voll = FARBEN[art]
        s.rect(x, yl, 11, 8, 'url(#schraffur)' if art == 'frei' else hell, rahmen, 1.0)
        s.text(x + 15, yl + 7.0, text, 6.8, INK)
        x += 15 + textw(text, 6.8) + 14
    if x + 9 + textw('Komma (gedacht)', 6.8) > W:
        x, yl = 0.0, yl + 12.0
    s.linie(x + 3, yl - 1.5, x + 3, yl + 9.5, INK, 1.6)
    s.text(x + 9, yl + 7.0, 'Komma (gedacht)', 6.8, INK)
    yl += 17.0
    for ln in umbrechen('Strichlinie: zweite Lesart (gebrochen, Komma nach z₀). Das FIPS-V-Doppelwort (zwei Zellen) zeigt Z6. Nicht abgebildet: die externe Gleitkommadarstellung '
                        '(Dezimaltext, kein Wortformat) und die Assembler-Textkodes kat4 bis kat6.', 6.5, W):
        s.text(0, yl + 6.5, ln, 6.5, MUTED)
        yl += 9.0
    return s.abschluss(yl + 4.0, titel, untertitel), dict(titel=titel)


# ------------------------------------------------------------------ Beschreibung der Abbildungen
def abbildungen():
    out = []

    # --- Maschinenwort-Festkomma
    w1, w2 = 302, (1 << 33) - 14
    pruefe(w1, '00000000456', 'MW 302')
    pruefe(w2, '77777777762', 'MW −14')
    out.append(('MW_Festkomma', dict(
        titel='Maschinenwort-Festkomma (alle 33 Stellen)',
        untertitel='ganz: Komma hinter z₃₂, Wort = Wert · gebrochen: Komma gedacht nach z₀, Wort = x · 2³² · negative Zahlen im Zweierkomplement',
        felder=[(0, 0, 'vz', 'Vz'), (1, 32, 'wert', 'Ziffern z₁ … z₃₂, z₃₂ = 2⁰')],
        gewichte=[''] + [str(32 - i) for i in range(1, 33)], komma=33, komma_text='Komma hinter z₃₂ (ganz)',
        komma2=(1, 'Komma nach z₀ (gebrochen)'),
        gewichte2=[''] + ['−%d' % i for i in range(1, 33)], gewicht2_name='Gewicht (gebr.)',
        beispiele=[('302', w1), ('−14', w2)],
        notizen=['Positive Zahl: z = Σ zᵢ · 2³²⁻ⁱ (i = 1 … 32), z₀ = 0. Negative Zahl: Zweierkomplement z̃ = 2³³ − z, z₀ = 1. '
                 'Die Null gilt als positiv; die kleinste positive Zahl ist die Eins (Wort 00000000001).',
                 'Zahlenbereich −2³² ≤ z ≤ 2³² − 1 (Maschinenwort; die Eingabe unter BIS ist enger). Assembler: dw 302.',
                 'Dasselbe Wort, gebrochen gelesen (Komma gedacht nach z₀): Wort = x · 2³², Zweierkomplement z̃ = 2 − z; '
                 'das Wort 20000000000 ist ½. Kein eigenes Format: gleiche Befehle, nur die Deutung ändert sich.'])))

    # --- FIPS-Festkomma, ganz
    w1, w2 = 604, (1 << 33) - 28
    pruefe(w1, '00000001134', 'FIPS 302')
    pruefe(w2, '77777777744', 'FIPS −14')
    out.append(('FIPS_Festkomma_ganz', dict(
        titel='FIPS-Festkomma (z₃₂ bleibt frei)',
        untertitel='ganz („Komma hinten“): Komma hinter z₃₁, Wort = 2 · Wert · gebrochen: Komma gedacht nach z₀, Wort = 2 · gerundet(x · 2³¹)',
        felder=[(0, 0, 'vz', 'Vz'), (1, 31, 'wert', 'Ziffern z₁ … z₃₁, z₃₁ = 2⁰'), (32, 32, 'frei', '*')],
        gewichte=[''] + [str(31 - i) for i in range(1, 32)] + ['*'], komma=32, komma_text='Komma hinter z₃₁ (ganz)',
        komma2=(1, 'Komma nach z₀ (gebrochen)'),
        gewichte2=[''] + ['−%d' % i for i in range(1, 32)] + ['*'], gewicht2_name='Gewicht (gebr.)',
        beispiele=[('302', w1), ('−14', w2)],
        notizen=['Positive Zahl: Z = Σ zᵢ · 2³¹⁻ⁱ (i = 1 … 31), z₀ = 0. Das Maschinenwort ist das Doppelte des FIPS-Zahlenwertes: '
                 'dasselbe Wort 00000001134 ist als ganze Zahl im Maschinenwort 604.',
                 'z₃₂ (*) ist kein Stellenwert der Zahl: Kommastelle bei der Division, wird beim Rechnen mitgenommen und erst bei der '
                 'Ausgabe zum Runden benutzt. Bereich |Z| ≤ 2³¹ − 1 = 2 147 483 647. Assembler: dw 604 (doppelter Wert).',
                 'Dasselbe Wort, gebrochen gelesen (Komma gedacht nach z₀): Wort = 2 · gerundet(x · 2³¹), Bereich −1 ≤ x ≤ 1 − 2⁻³¹, z₃₂ immer 0; '
                 'das Wort 20000000000 ist ½. Kein eigenes Format: nur die Deutung ändert sich (Assembler: dwf 0.5).'])))

    # --- Gleitkomma, intern
    m_halb = 1 << 25                       # Mantisse 0,5 = 2**25 / 2**26
    w1, w2 = wort_gleitkomma(0, 37, m_halb), wort_gleitkomma(1, 37, m_halb)
    pruefe(w1, '22600000000', 'Gleitkomma +16')
    pruefe(w2, '62600000000', 'Gleitkomma −16')
    out.append(('Gleitkomma_intern', dict(
        titel='Gleitkomma, intern (Basis 2)',
        untertitel='z = ± m · 2ᵉ · normalisiert 0,5 ≤ |m| < 1 · Vorzeichen und Betrag getrennt gespeichert (kein Zweierkomplement)',
        felder=[(0, 0, 'vz', 'Vz'), (1, 6, 'exp', 'Exponent e′'),
                (7, 32, 'wert', 'Mantissenbetrag m₁ … m₂₆, m₁ = 1 (normalisiert)')],
        gewichte=[''] + [str(6 - i) for i in range(1, 7)] + ['−%d' % i for i in range(1, 27)], komma=7,
        komma_text='Komma der Mantisse (0, m₁ m₂ …)',
        beispiele=[('+16', w1), ('−16', w2)],
        notizen=['Maschinenexponent e′ = e + 32 (0 ≤ e′ ≤ 63, also −32 ≤ e ≤ 31). Beispiel: 16 = 0,5 · 2⁵, e = 5, e′ = 37 = 100101₂, '
                 'm = 0,5 = 0,1₂. Vz = 0: positiv, Vz = 1: negativ.',
                 'Null: das Wort 00000000000 (alle Stellen 0); „negative Null“ (z₀ = 1, Rest 0) ist keine gültige Darstellung. '
                 'Bereich 2⁻³³ ≤ |z| ≤ 2³¹ − 2⁵. Assembler: dwg -16. Die externe Darstellung (Basis 10) ist Text der Ein- und Ausgabe.'])))

    # --- Tetraden
    ziffern = '28136905'
    w = wort_tetraden(ziffern)
    pruefe(w, '12011551012', 'Tetraden 28136905')
    felder = [(4 * k, 4 * k + 3, 'wert' if k % 2 == 0 else 'wert2', 't%s = %s' % (tief(7 - k), ziffern[k])) for k in range(8)]
    felder.append((32, 32, 'frei', '*'))
    gew = []
    for k in range(8):
        gew += ['8', '4', '2', '1']
    gew.append('*')
    out.append(('Tetraden', dict(
        titel='Tetraden (BIS: nur Ein- und Ausgabe, keine Rechnung)',
        untertitel='8 Dezimalziffern ohne Vorzeichen, je Ziffer eine Tetrade (4 Bit) · linksbündig z₀ … z₃₁ · z₃₂ bleibt frei',
        felder=felder, gewichte=gew, gewicht_name='Gewicht', komma=None,
        beispiele=[('28136905', w)],
        notizen=['Jede Dezimalziffer 0 … 9 steht als vierstellige Dualzahl in ihrer Tetrade (2 = 0010, 8 = 1000, 1 = 0001, 3 = 0011, '
                 '6 = 0110, 9 = 1001, 0 = 0000, 5 = 0101). Zahlenbereich 0 … 10⁸ − 1 = 99 999 999. Assembler: dw 012011551012.',
                 'Nicht verwechseln: Tetraden t₇ … t₀ (4 Bit, hier die Ziffern) und Oktal-Triaden t₁₀ … t₀ (3 Bit, die Oktalziffern '
                 'darunter) liegen im Wort nicht deckungsgleich.'])))

    # --- Text, FIPS
    schl = [0o37, 0o24, 0o57, 0o04, 0o21]
    w = wort_text(0, schl)
    pruefe(w, '03724570421', 'Text D4a')
    felder = [(0, 2, 'frei', 't₁₀ bel.')] + \
             [(3 + 6 * k, 8 + 6 * k, 'wert' if k % 2 == 0 else 'wert2', '%d. Zeichen' % (k + 1)) for k in range(5)]
    zusatz = [('Schlüsselnr.', [(3 + 6 * k, 8 + 6 * k, '%02o' % schl[k], True) for k in range(5)]),
              ('Zeichen', [(3 + 6 * k, 8 + 6 * k, ['GB', 'D', 'KB', '4', 'a'][k], False) for k in range(5)])]
    out.append(('Text_FIPS', dict(
        titel='Text, FIPS (5 Zeichen je Wort)',
        untertitel='je Zeichen eine Schlüsselnummer zu 6 Bit (2 Oktalziffern) · erstes Zeichen links · z₃₂ gehört zum 5. Zeichen',
        felder=felder, gewichte=None, komma=None,
        beispiele=[('D4a', w)], zusatz=zusatz,
        notizen=['Schlüsselnummer 77 = Ende des Textes (kein Schreibzeichen). 37 schaltet auf Großbuchstaben (GB), 57 auf Kleinbuchstaben '
                 '(KB); dieselbe Schlüsselnummer ergibt je nach Lage ein anderes Zeichen. Kodes: C8205-Interpreter-Kodetabellen.md.',
                 'Beispiel der Quelle: Wort 03724570421 = „D4a“ (D in Großbuchstabenlage, nach der Umschaltung auf KB die Zeichen 4 und a). '
                 't₁₀ (z₀ … z₂) ist beliebig, meist 0. Assembler: dw 003724570421.'])))
    return out



# ------------------------------------------------------------------ Abbildung mit mehreren Zellen (FIPS-V)
def zeichne_bloecke(fig):
    """fig: titel, untertitel, bloecke [dict(name, felder, gewichte, beispiele [(name, wort)])], notizen.
    Jeder Block ist eine Speicherzelle mit eigener Feldleiste, Stellen- und Gewichtszeile und Beispielzeilen."""
    X0, CW = 72.0, 13.9
    s = Svg()

    def cx(i):
        return X0 + CW * i

    y = 10.5
    s.text(0, y, fig['titel'], 9.5, bold=True)
    for ln in umbrechen(fig['untertitel'], 7.5, W):
        y += 10.5
        s.text(0, y, ln, 7.5, MUTED)
    y_bar = y + 11.0
    BAR_H, CELL_H = 17.0, 19.0
    for bl in fig['bloecke']:
        for von, bis, art, text in bl['felder']:
            rahmen, hell, voll = FARBEN[art]
            x, b = cx(von), CW * (bis - von + 1)
            s.rect(x, y_bar, b, BAR_H, 'url(#schraffur)' if art == 'frei' else hell, rahmen, 1.2)
            if text:
                passt(text, b, 7.0, True)
                if art == 'frei':
                    tw = textw(text, 7.0, True)
                    s.rect(x + b / 2 - tw / 2 - 1.5, y_bar + 3.5, tw + 3, 10, WHITE)
                s.text(x + b / 2, y_bar + 11.9, text, 7.0, INK, bold=True, anchor='middle')
        s.text(0, y_bar + 11.9, bl['name'], 8.0, INK, bold=True)
        y_idx = y_bar + BAR_H + 2
        s.text(0, y_idx + 7.5, 'Stelle z', 6.8, MUTED)
        for i in range(33):
            s.text(cx(i) + CW / 2, y_idx + 7.5, str(i), 6.5, MUTED, anchor='middle')
        y_cell = y_idx + 11.0
        s.text(0, y_cell + 7.5, 'Gewicht 2ᵏ', 6.8, MUTED)
        for i, g in enumerate(bl['gewichte']):
            if g:
                s.text(cx(i) + CW / 2, y_cell + 7.5, g, 6.0, MUTED, anchor='middle')
        y_cell += 11.0
        art_von_stelle = {}
        for von, bis, art, text in bl['felder']:
            for i in range(von, bis + 1):
                art_von_stelle[i] = art
        for name, wort in bl['beispiele']:
            b = bits(wort)
            size = 9.0
            while textw(name, size, True) > X0 - 4 and size > 5.5:
                size -= 0.5
            s.text(0, y_cell + 13.2, name, size, INK, bold=True)
            for i in range(33):
                rahmen, hell, voll = FARBEN[art_von_stelle[i]]
                eins = b[i] == '1'
                if art_von_stelle[i] == 'frei':
                    s.rect(cx(i), y_cell, CW, CELL_H, 'url(#schraffur)', WHITE, 0.8)
                else:
                    s.rect(cx(i), y_cell, CW, CELL_H, voll if eins else hell, WHITE, 0.8)
                s.text(cx(i) + CW / 2, y_cell + 13.2, b[i], 8.5, WHITE if eins else MUTED, bold=eins, mono=True, anchor='middle')
            for von, bis, art, text in bl['felder']:
                s.rect(cx(von), y_cell, CW * (bis - von + 1), CELL_H, 'none', FARBEN[art][0], 1.2)
            y_okt = y_cell + CELL_H
            o = okt(wort)
            s.text(0, y_okt + 14.0, 'oktal', 6.8, MUTED)
            for j in range(11):
                xl, xr = cx(3 * j) + 1.5, cx(3 * j + 3) - 1.5
                s.pfad([(xl, y_okt + 0.8), (xl, y_okt + 3.8), (xr, y_okt + 3.8), (xr, y_okt + 0.8)], MUTED, 0.7)
                s.text((xl + xr) / 2, y_okt + 15.0, o[j], 9.5, INK, bold=True, mono=True, anchor='middle')
            y_cell = y_okt + 25.0
        y_bar = y_cell + 3.0
    y_n = y_bar + 2.0
    for n in fig['notizen']:
        zeilen = umbrechen(n, 7.2, W - 22)
        s.text(0, y_n + 7.2, '•', 7.2, MUTED)
        for ln in zeilen:
            s.text(9, y_n + 7.2, ln, 7.2, INK)
            y_n += 9.8
        y_n += 2.0
    return s.abschluss(y_n + 3.0, fig['titel'], fig['untertitel']), fig


def zelle(vz, fuell, rest):
    """Zellenwort: z0 = Vz, z1..z12 = Fuellwort (12 Bit), z13..z32 = Rest (20 Bit)."""
    assert 0 <= fuell < 1 << 12 and 0 <= rest < 1 << 20
    return (vz << 32) | (fuell << 20) | rest


def fipsv_abbildungen():
    out = []
    # --- Normalwort
    w1 = 302
    w2 = (1 << 32) | 14
    pruefe(w1, '00000000456', 'FIPS-V Normalwort 302')
    pruefe(w2, '40000000016', 'FIPS-V Normalwort -14')
    felder = [(0, 0, 'vz', 'Vz'), (1, 32, 'wert', 'Betrag z₁ … z₃₂ (z₃₂ = 2⁰)')]
    out.append(('FIPSV_Normalwort', dict(
        titel='FIPS-V: Normalwort (eine Zelle, 32 Bit Betrag)',
        untertitel='Betrag in z₁ … z₃₂, Vorzeichen in z₀ · Betragsdarstellung: Vorzeichen und Betrag getrennt, kein Zweierkomplement',
        bloecke=[dict(name='Zelle a', felder=felder, gewichte=[''] + [str(32 - i) for i in range(1, 33)],
                      beispiele=[('+302', w1), ('−14', w2)])],
        notizen=['Betrag z = Σ zᵢ · 2³²⁻ⁱ (i = 1 … 32), Vorzeichen z₀ (0 = +, 1 = −). Wertebereich |z| ≤ 2³² − 1 = 4 294 967 295. '
                 'Das Komma wird bei der Eingabe weder ausgewertet noch abgespeichert; der Programmierer muss die Kommastellung kennen.',
                 'Wegen der Betragsdarstellung ist −14 hier das Wort 40000000016, im Maschinenwort-Festkomma dagegen 77777777762. '
                 'Addition und Subtraktion durch die Maschinenbefehle sind bei negativen Werten nicht möglich. Assembler: dw 040000000016.'])))
    # --- Miniwort und Fuellwort
    w1 = zelle(0, 0, 1000)
    w2 = zelle(1, 100, 5)
    assert (w1 & 0xFFFFF, w1 >> 32) == (1000, 0) and (w2 & 0xFFFFF, (w2 >> 20) & 0xFFF, w2 >> 32) == (5, 100, 1)
    pruefe(w1, '00000001750', 'FIPS-V Miniwort +1000')
    pruefe(w2, '40620000005', 'FIPS-V Fuellwort 100, Miniwort -5')
    felder = [(0, 0, 'vz', 'Vz'), (1, 12, 'fuell', 'Füllwort z₁ … z₁₂'), (13, 32, 'wert', 'Miniwort, Betrag z₁₃ … z₃₂')]
    gew = [''] + [str(12 - i) for i in range(1, 13)] + [str(32 - i) for i in range(13, 33)]
    out.append(('FIPSV_Miniwort', dict(
        titel='FIPS-V: Miniwort und Füllwort (eine Zelle, 20 + 12 Bit)',
        untertitel='Miniwort: Betrag in z₁₃ … z₃₂, Vorzeichen in z₀ · Füllwort: z₁ … z₁₂, nur positiv, ohne Vorzeichen · beide können in derselben Zelle stehen',
        bloecke=[dict(name='Zelle a', felder=felder, gewichte=[g if i else '' for i, g in enumerate(
                      ['', '11', '10', '9', '8', '7', '6', '5', '4', '3', '2', '1', '0'] + [str(19 - k) for k in range(20)])],
                      beispiele=[('M = +1000', w1), ('F = 100, M = −5', w2)])],
        notizen=['Miniwort (wie das Normalwort): Vorzeichen in z₀, |m| ≤ 2²⁰ − 1 = 1 048 575. Füllwort: nur positiv, hat kein Vorzeichen, 0 ≤ f ≤ 2¹² − 1 = 4095; das Vz in z₀ gehört nicht zu ihm. '
                 'Ein Miniwort belegt z₁₃ … z₃₂ und kann zusammen mit einem Füllwort (z₁ … z₁₂) in einer Zelle stehen.',
                 'Zweite Zeile: Füllwort 100 (z₁ … z₁₂ = 000001100100) und Miniwort −5 (Vz = 1, Betrag 5) in einer Zelle, Wort 40620000005.'])))
    # --- Doppelwort
    def doppel(wert):
        betrag = abs(wert)
        assert betrag < 1 << 44
        hoch, tief_ = betrag >> 32, betrag & 0xFFFFFFFF
        return zelle(1 if wert < 0 else 0, 0, 0) | tief_, zelle(0, hoch, 0), hoch, tief_

    bsp = []
    for wert, name in ((100000000000, '+10¹¹'), (-1000000000000, '−10¹²')):
        a, a1, hoch, tief_ = doppel(wert)
        assert ((a1 >> 20) & 0xFFF) * (1 << 32) + (a & 0xFFFFFFFF) == abs(wert)       # Rueckrechnung
        bsp.append((name, a, a1))
    pruefe(bsp[0][1], '11035564000', 'Doppelwort 10^11 Zelle a')
    pruefe(bsp[0][2], '00134000000', 'Doppelwort 10^11 Zelle a+1')
    pruefe(bsp[1][1], '72451210000', 'Doppelwort -10^12 Zelle a')
    pruefe(bsp[1][2], '01640000000', 'Doppelwort -10^12 Zelle a+1')
    fa = [(0, 0, 'vz', 'Vz'), (1, 32, 'wert', 'Normalwort: Betrag z₁ … z₃₂ (2³¹ … 2⁰)')]
    fb = [(0, 0, 'frei', ''), (1, 12, 'fuell', 'Füllwort z₁ … z₁₂'), (13, 32, 'frei', 'frei oder zusätzliches Miniwort')]
    out.append(('FIPSV_Doppelwort', dict(
        titel='FIPS-V: Doppelwort (zwei aufeinanderfolgende Zellen, 44 Bit Betrag)',
        untertitel='Normalwort der Zelle a (2³¹ … 2⁰) plus Füllwort der Zelle a + 1, mit dem Faktor 2³² bewertet (2⁴³ … 2³²) · Vorzeichen in z₀ der Zelle a',
        bloecke=[dict(name='Zelle a', felder=fa, gewichte=[''] + [str(32 - i) for i in range(1, 33)],
                      beispiele=[(n + ' niederw.', a) for n, a, a1 in bsp]),
                 dict(name='Zelle a + 1', felder=fb, gewichte=[''] + [str(44 - i) for i in range(1, 13)] + [''] * 20,
                      beispiele=[(n + ' höherw.', a1) for n, a, a1 in bsp])],
        notizen=['Betrag = Füllwort · 2³² + Normalwort, Wertebereich |z| ≤ 2⁴⁴ − 1 = 17 592 186 044 415; das Vorzeichen steht in z₀ der Zelle a. '
                 'Beispiel +10¹¹ = 23 · 2³² + 1 215 752 192 (Füllwort 23, Normalwort 1 215 752 192); −10¹² = −(232 · 2³² + 3 567 587 328).',
                 'Das Füllwort hat kein Vorzeichen (nur positiv). Die Stellen z₀ und z₁₃ … z₃₂ der Zelle a + 1 gehören nicht zum Doppelwort und können durch ein zusätzliches Miniwort (mit eigenem Vorzeichen in z₀) belegt werden (im Beispiel 0). '
                 'Nach „Eingabe Dezimalwort“ steht der Betrag in den Zellen 7610 (32 Bit) und 7612 (höherwertige Bit), ein negatives Vorzeichen in z₀ der Zelle 7607.'])))
    return out


# ------------------------------------------------------------------ Ausgabe
def schreibe(ziel, name, svg_text, dpi):
    svg = os.path.join(ziel, 'C8205-Abb-Format_%s.svg' % name)
    png = os.path.join(ziel, 'C8205-Abb-Format_%s.png' % name)
    with open(svg, 'w', encoding='utf-8', newline='\n') as f:
        f.write(svg_text)
    exe = shutil.which('rsvg-convert')
    if exe:
        subprocess.run([exe, '-d', str(dpi), '-p', str(dpi), '-f', 'png', '-o', png, svg], check=True)
    else:       # Notbehelf ohne librsvg (z. B. Claude-Sitzung): svg_nach_png.py, Darstellung leicht abweichend
        sys.path.insert(0, HIER)
        import svg_nach_png
        svg_nach_png.render(svg, png, dpi)
        print('HINWEIS: rsvg-convert fehlt, PNG mit svg_nach_png.py (PIL) erzeugt; zum Endstand mit librsvg neu erzeugen.')
    from PIL import Image
    with Image.open(png) as im:
        im.load()
        px = im.size
        im.save(png, dpi=(dpi, dpi), optimize=True)       # Aufloesung sicher im Kopf (pdflib.bild liest sie)
    print('%-28s %4d x %4d px  = %.1f x %.1f pt  %s' % (name, px[0], px[1], px[0] * 72.0 / dpi, px[1] * 72.0 / dpi,
                                                      os.path.basename(png)))


def finde_ziel():
    d = HIER
    while True:
        p = os.path.join(d, 'markdown-dateien', 'abbildungen')
        if os.path.isdir(p):
            return p
        q = os.path.dirname(d)
        if q == d:
            sys.exit('markdown-dateien/abbildungen oberhalb von %s nicht gefunden (Schalter --ziel verwenden).' % HIER)
        d = q


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('--ziel', default=None, help='Vorgabe: markdown-dateien/abbildungen oberhalb dieses Skripts')
    ap.add_argument('--dpi', type=int, default=288, help='Aufloesung des PNG (288 = vierfache Pixelzahl; Druckgroesse bleibt 1:1)')
    a = ap.parse_args()
    ziel = a.ziel or finde_ziel()
    os.makedirs(ziel, exist_ok=True)
    svg, _ = zeichne_uebersicht()
    schreibe(ziel, 'Uebersicht', svg, a.dpi)
    for name, fig in abbildungen() + fipsv_abbildungen():
        svg, _ = (zeichne_bloecke if 'bloecke' in fig else zeichne_detail)(fig)
        schreibe(ziel, name, svg, a.dpi)


if __name__ == '__main__':
    main()
