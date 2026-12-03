#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Erzeugt C8205-BIS_Bausteine_A4.pdf aus "Funktionale Nachprogrammierung BIS-Bausteine.md" (Wortlaut-PDF nach PDF.md 6a).

Aufruf (Ordner egal):
    python3 erzeuge_bis_bausteine_pdf.py [--stand TT.MM.JJJJ] [--ziel Datei.pdf] [--quelle Datei.md] [--mit-versionen]
    ./make_pdf.sh erzeuge_bis_bausteine_pdf.py [--stand 19.11.2026]          (im Projektstamm)
Vorgabe: Quelle = die .md im Ordner ueber diesem Skript (Bausteininterpretiersystem BIS/markdown-dateien/),
Ziel = C8205-BIS_Bausteine_A4.pdf im selben Ordner wie die Quelle, Stand = heutiges Datum.
Voraussetzung: Python 3, reportlab, Pillow und die Schrift DejaVu (Sans, Sans Condensed, Sans Mono).

Versionshinweise und Lieferungsnummern im Text ("ab c82ass 1.04-010", "seit ...", "bis ... galt ...", "Lieferung 030") lässt das PDF weg (Festlegung des Inhabers
23.11.2026; Filter: ohne_versionshinweise.py, Assembler/Dokumentation/pdf-layout-scripte/). Die .md bleibt unverändert, die
Kopfzeile "Version:" bleibt. --mit-versionen erzeugt das PDF wie früher.

NACHBAU (19.11.2026): Das fruehere Skript rief md2pdf.convert aus der Kopie von md2pdf.py in diesem Ordner auf. Weil weder
md2pdf.py noch pdflib.py im Claude-Zip liegen, ist dieses Skript eigenstaendig und setzt PDF.md (0.95-016) selbst um:
Deckblatt (4.2 bis 4.3, Werte 4.6: Titel "BIS-Bausteine", Art REFERENZ, Bereich BIS), Kopf- und Fusszeile ab Seite 2 (3, 3a.1),
Inhaltsverzeichnis (Ebene 1 = "## ", Ebene 2 = "### "), Textelemente (3a.2), Tabellen (3a.3), Hinweiskaesten (3a.4),
Codebloecke (3a.5), Seitenumbrueche (3a.6, Wortlaut-Werte 60/48/40 pt), Abbildungen (6a), weich umbrochene Zeilen zu Absaetzen
zusammengefuehrt (6a). Die Version steht beim Erzeugen aus der Zeile "Version: y.xx-zzz" der Quelle; fehlt sie, bricht das Skript ab.
Einzelfallentscheidung zur Tabelle (PDF.md 4.6): Zellen mit <br> werden aufgefaechert (je Zeile einer Zelle eine eigene Tabellenzeile,
Zellen ohne <br> werden ueber die Zeilen des Bausteins verbunden, Trennlinie je Baustein); solche Tabellen stehen in DejaVu Sans
Condensed 8,5 pt (Rueckfall DejaVu Sans mit Hinweis). Abbildungen aus eigenen Zeichenskripten (PNG mit 300 dpi) stehen 1:1, auch
wenn sie hoeher als 340 pt sind, solange sie in den Satzspiegel passen (PDF.md 6a: selbst gezeichnete Abbildungen 1:1).
"""
import argparse
import datetime
import os
import re
import sys
import tempfile

try:
    from reportlab.lib.colors import HexColor, white
    from reportlab.lib.utils import simpleSplit
    from reportlab.pdfbase import pdfmetrics
    from reportlab.pdfbase.ttfonts import TTFont
    from reportlab.platypus import (BaseDocTemplate, CondPageBreak, Flowable, Frame, HRFlowable, Image as RLImage,
                                    KeepTogether, NextPageTemplate, PageBreak, PageTemplate, Paragraph, Spacer, Table,
                                    TableStyle)
    from reportlab.lib.styles import ParagraphStyle
    from reportlab.lib.enums import TA_LEFT
    from PIL import Image as PILImage
except ImportError as e:
    sys.exit('FEHLER: %s. Benoetigt werden reportlab und Pillow (pip install reportlab pillow).' % e)

# ------------------------------------------------------------------ feste Angaben je PDF (PDF.md 4.6, Abschnitt 8)
PDF_NAME = 'C8205-BIS_Bausteine_A4.pdf'
TITEL = 'BIS-Bausteine'
UNTERTITEL = ('Funktionale Nachprogrammierung: Unterprogramme, Anschlusszellen, Kennzeichen und Externbefehle '
              'der 19 Bausteine')
ART = 'REFERENZ'
BEREICH = 'BIS'
QUELLE_NAME = 'Funktionale Nachprogrammierung BIS-Bausteine.md'
SKRIPT_NAME = 'erzeuge_bis_bausteine_pdf.py'
KURZ = ('Dieses PDF gibt die Quelle im Wortlaut wieder; Listen, Tabellen und Codeblöcke entsprechen der Quelle, '
        'weich umbrochene Zeilen sind zu Absätzen zusammengeführt.')
AKTUELL = ('Maßgeblich bleibt die Quelldatei. Dieses PDF wird nicht automatisch nachgeführt: Es ist aktuell, solange die '
           'Version oben mit der Versionszeile der Quelldatei übereinstimmt.')
PROJEKT = 'C8205-Interpreter-Projekt'
KOPF_TITEL = 'C 8205 – ' + TITEL

# ------------------------------------------------------------------ Maße und Farben (PDF.md 1, 3a, 4)
SEITE_B, SEITE_H = 595.28, 841.89
RAND = 30.0
TEXT_B = SEITE_B - 2 * RAND            # 535.28
SATZ_OBEN, SATZ_UNTEN = 56.0, 44.0
SATZ_H = SEITE_H - SATZ_OBEN - SATZ_UNTEN
TINTE, GRAU, LINIE = HexColor('#1F2937'), HexColor('#6B7280'), HexColor('#D1D5DB')
FLAECHE, DUNKEL = HexColor('#F3F4F6'), HexColor('#374151')
BLAU_BALKEN, BLAU_FLAECHE = HexColor('#2563EB'), HexColor('#EAF1FF')
ORANGE_BALKEN, ORANGE_FLAECHE = HexColor('#D97706'), HexColor('#FFF3E0')

# ------------------------------------------------------------------ Schriften
SCHRIFT_ORDNER = ['/usr/share/fonts/truetype/dejavu', '/usr/share/fonts/dejavu', '/usr/share/fonts/TTF',
                  '/usr/share/fonts/dejavu-sans-fonts', '/usr/share/fonts/truetype', '/usr/local/share/fonts',
                  os.path.expanduser('~/.fonts'), os.path.expanduser('~/.local/share/fonts'),
                  os.path.expanduser('~/Library/Fonts'), '/Library/Fonts', '/System/Library/Fonts/Supplemental',
                  os.path.join(os.environ.get('WINDIR', 'C:\\Windows'), 'Fonts'),
                  os.path.dirname(os.path.abspath(__file__))]
FAMILIEN = {  # Familie: (normal, fett, kursiv, fett-kursiv)
    'DV': ('DejaVuSans.ttf', 'DejaVuSans-Bold.ttf', 'DejaVuSans-Oblique.ttf', 'DejaVuSans-BoldOblique.ttf'),
    'DVC': ('DejaVuSansCondensed.ttf', 'DejaVuSansCondensed-Bold.ttf', 'DejaVuSansCondensed-Oblique.ttf',
            'DejaVuSansCondensed-BoldOblique.ttf'),
    'DVM': ('DejaVuSansMono.ttf', 'DejaVuSansMono-Bold.ttf', 'DejaVuSansMono-Oblique.ttf',
            'DejaVuSansMono-BoldOblique.ttf'),
}
HINWEISE = []


def finde(dateiname):
    for d in SCHRIFT_ORDNER:
        p = os.path.join(d, dateiname)
        if os.path.isfile(p):
            return p
    return None


def schriften_registrieren():
    from reportlab.pdfbase.pdfmetrics import registerFontFamily
    endungen = ['', '-B', '-I', '-BI']
    for fam in ('DV', 'DVM', 'DVC'):
        dateien = [finde(n) for n in FAMILIEN[fam]]
        if fam == 'DVC' and not all(dateien):
            HINWEISE.append('Hinweis: DejaVu Sans Condensed nicht gefunden, Tabellen stehen in DejaVu Sans.')
            dateien = [finde(n) for n in FAMILIEN['DV']]      # Rueckfall: gleiche Familie wie der Fliesstext
        if not all(dateien):
            sys.exit('FEHLER: Schrift %s nicht gefunden (gesucht in: %s)' % (FAMILIEN[fam][0],
                                                                           ', '.join(SCHRIFT_ORDNER)))
        stile = [fam + e for e in endungen]
        for st, pfad in zip(stile, dateien):
            pdfmetrics.registerFont(TTFont(st, pfad))
        registerFontFamily(fam, normal=stile[0], bold=stile[1], italic=stile[2], boldItalic=stile[3])


# ------------------------------------------------------------------ Absatzformate (PDF.md 3a.2, 3a.3)
def stil(name, **kw):
    kw.setdefault('fontName', 'DV')
    kw.setdefault('textColor', TINTE)
    kw.setdefault('alignment', TA_LEFT)
    kw.setdefault('allowWidows', 0)
    kw.setdefault('allowOrphans', 0)
    return ParagraphStyle(name, **kw)


S_TEXT = stil('text', fontSize=9.2, leading=12.6, spaceAfter=4.5)
S_LI = stil('li', fontSize=9.2, leading=12.6, spaceAfter=2.5, leftIndent=11, bulletIndent=0, bulletFontName='DV')
S_NR = stil('nr', fontSize=9.2, leading=12.6, spaceAfter=2.5, leftIndent=15, bulletIndent=0, bulletFontName='DV')
S_H = {1: stil('h1', fontName='DV-B', fontSize=12, leading=15, spaceBefore=11, spaceAfter=5, keepWithNext=1),
       2: stil('h2', fontName='DV-B', fontSize=10, leading=13, spaceBefore=7, spaceAfter=3.5, keepWithNext=1),
       3: stil('h3', fontName='DV-B', fontSize=9.2, leading=12, spaceBefore=5, spaceAfter=0, keepWithNext=1)}
S_HPLATZ = {1: 60, 2: 48, 3: 40}   # Platz unter der Ueberschrift, Wortlaut-PDF (3a.6)
S_CAP = stil('cap', fontSize=8, leading=10.4, textColor=GRAU, spaceBefore=2, spaceAfter=7)
S_KASTEN = stil('kasten', fontSize=8.8, leading=11.8)


def tab_stil(fam, kopf=False):
    return stil('tab' + fam + str(kopf), fontName=fam + ('-B' if kopf else ''), fontSize=8.5, leading=10.8,
                textColor=white if kopf else TINTE)


# ------------------------------------------------------------------ Inline-Markdown -> reportlab-Markup
_CODE = re.compile(r'`([^`]+)`')
_BR = re.compile(r'<br\s*/?>', re.I)


def esc(t):
    return t.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')


def inline(t, code_pt=8.0):
    """**fett**, *kursiv*, `code`, <br> -> Markup. code_pt = Schriftgroesse im Code (8 pt bei 9 pt Text)."""
    codes = []

    def merke(m):
        codes.append('<font name="DVM" size="%.1f">%s</font>' % (code_pt, esc(m.group(1)).replace(' ', '&nbsp;')
                                                              if len(m.group(1)) < 14 else esc(m.group(1))))
        return '\x00%d\x00' % (len(codes) - 1)
    t = _CODE.sub(merke, t)
    t = _BR.sub('\x01', t)
    t = re.sub(r'\[([^\]]+)\]\(([^)]+)\)', r'\1', t)           # Links: nur der Text
    t = esc(t)
    t = re.sub(r'\*\*(.+?)\*\*', r'<b>\1</b>', t)
    t = re.sub(r'(?<![\w*])\*(?!\s)(.+?)(?<!\s)\*(?![\w*])', r'<i>\1</i>', t)
    t = t.replace('\x01', '<br/>')
    t = re.sub('\x00(\\d+)\x00', lambda m: codes[int(m.group(1))], t)
    return t


def plain(t):
    t = _CODE.sub(r'\1', t)
    t = _BR.sub(' ', t)
    t = re.sub(r'\[([^\]]+)\]\(([^)]+)\)', r'\1', t)
    return t.replace('**', '').replace('*', '')


# ------------------------------------------------------------------ Quelle lesen und in Blöcke zerlegen
RE_LI = re.compile(r'^(\s*)([-*]|\d+\.)\s+(.*)$')
RE_H = re.compile(r'^(#{1,6})\s+(.*?)\s*#*\s*$')
RE_BILD = re.compile(r'^!\[(.*?)\]\((.*?)\)\s*$')
RE_SEP = re.compile(r'^\s*\|?\s*:?-{2,}:?\s*(\|\s*:?-{2,}:?\s*)*\|?\s*$')


def zellen(zeile):
    z = zeile.strip()
    if z.startswith('|'):
        z = z[1:]
    if z.endswith('|') and not z.endswith('\\|'):
        z = z[:-1]
    aus, cur, im_code, i = [], '', False, 0
    while i < len(z):
        c = z[i]
        if c == '\\' and i + 1 < len(z) and z[i + 1] == '|':
            cur += '|'
            i += 2
            continue
        if c == '`':
            im_code = not im_code
        if c == '|' and not im_code:
            aus.append(cur.strip())
            cur = ''
        else:
            cur += c
        i += 1
    aus.append(cur.strip())
    return aus


def lese_quelle(pfad):
    with open(pfad, encoding='utf-8-sig') as f:
        text = f.read()
    m = re.search(r'^Version:\s*(\d+\.\d+-\d+)\s*$', text, re.M)
    if not m:
        sys.exit('FEHLER: In %s fehlt die Zeile "Version: y.xx-zzz". Es wird kein Platzhalter gedruckt.' % pfad)
    version = m.group(1)
    zl = text.replace('\r\n', '\n').split('\n')
    bloecke, i, n, erste_h1 = [], 0, len(zl), True
    ist_block_start = lambda s: bool(RE_H.match(s) or RE_LI.match(s) or s.startswith('|') or s.startswith('```')
                                     or RE_BILD.match(s) or s.startswith('>') or re.match(r'^\s*(-{3,}|\*{3,})\s*$', s))
    while i < n:
        s = zl[i]
        if not s.strip() or s.strip().startswith('<!--'):
            i += 1
            continue
        if re.match(r'^Version:\s', s):
            i += 1
            continue
        if s.startswith('```'):
            j, code = i + 1, []
            while j < n and not zl[j].startswith('```'):
                code.append(zl[j])
                j += 1
            bloecke.append(('code', code))
            i = j + 1
            continue
        h = RE_H.match(s)
        if h:
            ebene = len(h.group(1))
            if ebene == 1 and erste_h1:
                erste_h1 = False
            else:
                bloecke.append(('h', max(1, ebene - 1), h.group(2)))
            i += 1
            continue
        if re.match(r'^\s*(-{3,}|\*{3,})\s*$', s):
            bloecke.append(('hr',))
            i += 1
            continue
        b = RE_BILD.match(s)
        if b:
            bloecke.append(('bild', b.group(1), b.group(2)))
            i += 1
            continue
        if s.startswith('|') and i + 1 < n and RE_SEP.match(zl[i + 1]):
            kopf = zellen(s)
            j, zeilen = i + 2, []
            while j < n and zl[j].startswith('|'):
                zeilen.append(zellen(zl[j]))
                j += 1
            bloecke.append(('tab', kopf, zeilen))
            i = j
            continue
        if s.startswith('>'):
            j, q = i, []
            while j < n and zl[j].startswith('>'):
                q.append(zl[j].lstrip('>').strip())
                j += 1
            bloecke.append(('kasten', ' '.join(x for x in q if x)))
            i = j
            continue
        li = RE_LI.match(s)
        if li:
            einzug = len(li.group(1).replace('\t', '    '))
            marke, txt = li.group(2), li.group(3)
            j = i + 1
            while j < n and zl[j].strip() and not RE_LI.match(zl[j]) and zl[j].startswith((' ', '\t')) \
                    and not zl[j].lstrip().startswith(('```', '|')):
                txt += ' ' + zl[j].strip()
                j += 1
            bloecke.append(('li', einzug // 2, marke, txt))
            i = j
            continue
        j, para = i, []
        while j < n and zl[j].strip() and (j == i or not ist_block_start(zl[j])):
            para.append(zl[j].rstrip('\n'))
            j += 1
        txt = ''
        for k, z in enumerate(para):
            hart = z.endswith('  ') or z.endswith('\\')
            z = z.strip().rstrip('\\')
            txt += z + (' <br> ' if hart and k < len(para) - 1 else ' ')
        bloecke.append(('p', txt.strip()))
        i = j
    return version, bloecke


# ------------------------------------------------------------------ Flowables
class Ueberschrift(Paragraph):
    def __init__(self, text, style, ebene, idx):
        Paragraph.__init__(self, inline(text, 8.6), style)
        self.ebene, self.idx, self.klar = ebene, idx, plain(text)


class Code(Flowable):
    """Codeblock nach 3a.5: Sans Mono 7,4/9 pt auf Fläche, Balken links in Grau."""
    PT, LEAD = 7.4, 9.0

    def __init__(self, zeilen):
        Flowable.__init__(self)
        self.z = zeilen
        self.h = len(zeilen) * self.LEAD + 8

    def wrap(self, aw, ah):
        self.w = aw
        self.h = len(self.z) * self.LEAD + 8
        return aw, self.h

    def split(self, aw, ah):
        maxn = min(int((ah - 8) // self.LEAD), 40)
        n = len(self.z)
        if maxn >= n:
            return []
        at = None
        for k in range(maxn, 5, -1):
            if k <= n - 4 and not self.z[k].strip():
                at = k
                break
        if at is not None:
            return [Code(self.z[:at]), Code(self.z[at + 1:])]
        if maxn >= 6 and n - maxn >= 4:
            return [Code(self.z[:maxn]), Code(self.z[maxn:])]
        return []

    def draw(self):
        c = self.canv
        c.setFillColor(FLAECHE)
        c.rect(0, 0, self.w, self.h, stroke=0, fill=1)
        c.setFillColor(GRAU)
        c.rect(0, 0, 3.2, self.h, stroke=0, fill=1)
        c.setFillColor(TINTE)
        c.setFont('DVM', self.PT)
        y = self.h - 4 - self.PT * 0.82
        for z in self.z:
            c.drawString(10, y, z)
            y -= self.LEAD


def code_umbrechen(zeilen):
    breite = TEXT_B - 15
    aus = []
    for z in zeilen:
        z = z.replace('\t', '    ')
        erste = True
        while pdfmetrics.stringWidth(z, 'DVM', Code.PT) > breite:
            k = len(z)
            while k > 1 and pdfmetrics.stringWidth(z[:k], 'DVM', Code.PT) > breite:
                k -= 1
            aus.append(z[:k] if erste else '    ' + z[:k])
            z = z[k:]
            erste = False
            if not z:
                break
        if z or erste:
            aus.append(z if erste else '    ' + z)
    return aus


class TocZeile(Flowable):
    def __init__(self, text, seite, ebene):
        Flowable.__init__(self)
        self.t, self.s, self.e = text, seite, ebene

    def wrap(self, aw, ah):
        self.w = aw
        self.h = 11.0 + 2.4 if self.e == 1 else 9.8
        self.vor = 2.4 if self.e == 1 else 0
        return aw, self.h

    def draw(self):
        c = self.canv
        pt, fn, ein = (9, 'DV-B', 0) if self.e == 1 else (8.4, 'DV', 14)
        y = 2.2 if self.e == 2 else 2.2
        c.setFillColor(TINTE)
        c.setFont(fn, pt)
        seite = str(self.s)
        sb = pdfmetrics.stringWidth(seite, fn, pt)
        text = self.t
        maxb = self.w - ein - sb - 18
        while pdfmetrics.stringWidth(text, fn, pt) > maxb and len(text) > 4:
            text = text[:-2] + '…' if not text.endswith('…') else text[:-2] + '…'
        c.drawString(ein, y, text)
        c.drawRightString(self.w, y, seite)
        c.setStrokeColor(LINIE)
        c.setDash(0.6, 2.2)
        c.setLineWidth(0.5)
        tb = pdfmetrics.stringWidth(text, fn, pt)
        if self.w - sb - 4 > ein + tb + 6:
            c.line(ein + tb + 4, y + 1.2, self.w - sb - 4, y + 1.2)
        c.setDash()


# ------------------------------------------------------------------ Tabellen (3a.3, Einzelfall 4.6)
def spaltenbreiten(daten, fam, avail):
    n = len(daten[0])
    pt = 8.5
    minb, gew = [], []
    for j in range(n):
        teile = []
        for i, r in enumerate(daten):
            for t in _BR.split(r[j]) if i > 0 else [r[j]]:
                teile.append(plain(t))
        wmax = 0
        for i, t in enumerate(teile):
            fn = fam + '-B' if i == 0 else fam
            for w in t.split():
                wmax = max(wmax, pdfmetrics.stringWidth(w, fn, pt))
        minb.append(max(30.0, wmax + 10.0))
        gew.append(max(4.0, sum(len(t) for t in teile) / max(1, len(teile))))
    fest = [False] * n
    breite = [0.0] * n
    while True:
        frei = [j for j in range(n) if not fest[j]]
        rest = avail - sum(minb[j] for j in range(n) if fest[j])
        sw = sum(gew[j] for j in frei)
        geaendert = False
        for j in frei:
            breite[j] = rest * gew[j] / sw
        for j in frei:
            if breite[j] < minb[j]:
                fest[j] = True
                breite[j] = minb[j]
                geaendert = True
        if not geaendert:
            break
    for j in range(n):
        if fest[j]:
            breite[j] = minb[j]
    s = sum(breite)
    return [b * avail / s for b in breite]


def baue_tabelle(kopf, zeilen):
    n = len(kopf)
    zeilen = [(r + [''] * n)[:n] for r in zeilen]
    mit_br = any(_BR.search(c) for r in zeilen for c in r)
    fam = 'DVC' if mit_br else 'DV'
    pt_code = 7.6
    daten = [kopf] + zeilen
    # Kommalisten ohne Leerzeichen (6a)
    daten = [daten[0]] + [[re.sub(r',(?=\S)', ', ', c) if re.fullmatch(r'[\w/.]+(,[\w/.]+)+', c) else c for c in r]
                          for r in daten[1:]]
    breiten = spaltenbreiten(daten, fam, TEXT_B)
    sk, sz = tab_stil(fam, True), tab_stil(fam)
    rows = [[Paragraph(inline(c, pt_code), sk) for c in kopf]]
    cmds = [('BACKGROUND', (0, 0), (-1, 0), DUNKEL), ('VALIGN', (0, 0), (-1, -1), 'TOP'),
            ('LEFTPADDING', (0, 0), (-1, -1), 4.5), ('RIGHTPADDING', (0, 0), (-1, -1), 4.5),
            ('TOPPADDING', (0, 0), (-1, -1), 3), ('BOTTOMPADDING', (0, 0), (-1, -1), 3),
            ('BOX', (0, 0), (-1, -1), 0.5, LINIE)]
    r = 1
    for zeile in zeilen:
        teile = [_BR.split(c) for c in zeile]
        k = max(len(t) for t in teile)
        for q in range(k):
            rows.append([Paragraph(inline((t[q] if q < len(t) else '').strip() if (len(t) > 1 or q == 0) else '',
                                          pt_code), sz) for t in teile])
        # 20.11.2026: Zellen ueber mehr als 8 Zeilen nicht verbinden (Hilfstabelle Formatdefinitionen): eine verbundene Zelle ist nicht
        # teilbar; ist der Block hoeher als die Seite, bricht reportlab mit "NoneType > float" ab. Ohne SPAN bleibt die Zelle in der
        # ersten Zeile des Blocks stehen, die uebrigen Zeilen bleiben leer, die Tabelle laesst sich zwischen den Zeilen umbrechen.
        if 1 < k <= 8:
            for j, t in enumerate(teile):
                if len(t) == 1:
                    cmds.append(('SPAN', (j, r), (j, r + k - 1)))
        cmds.append(('LINEBELOW', (0, r + k - 1), (-1, r + k - 1), 0.4, LINIE))
        r += k
    tb = Table(rows, colWidths=breiten, repeatRows=1, splitByRow=1)
    tb.setStyle(TableStyle(cmds))
    w, h = tb.wrap(TEXT_B, 10000)
    if len(rows) <= 11 and h <= 190:
        return KeepTogether([tb, Spacer(1, 6)])
    return [tb, Spacer(1, 6)]


def baue_kasten(text):
    schl = ORANGE_BALKEN if re.match(r'\*{0,2}Achtung', text) else BLAU_BALKEN
    fl = ORANGE_FLAECHE if schl == ORANGE_BALKEN else BLAU_FLAECHE
    p = Paragraph(inline(text, 8.0), S_KASTEN)
    t = Table([['', p]], colWidths=[3.2, TEXT_B - 3.2])
    t.setStyle(TableStyle([('BACKGROUND', (0, 0), (0, 0), schl), ('BACKGROUND', (1, 0), (1, 0), fl),
                           ('LEFTPADDING', (0, 0), (0, 0), 0), ('RIGHTPADDING', (0, 0), (0, 0), 0),
                           ('LEFTPADDING', (1, 0), (1, 0), 7), ('RIGHTPADDING', (1, 0), (1, 0), 6),
                           ('TOPPADDING', (0, 0), (-1, -1), 4.5), ('BOTTOMPADDING', (0, 0), (-1, -1), 4.5)]))
    return [t, Spacer(1, 6)]


def baue_bild(beschr, relpfad, md_ordner, folgetext):
    pfad = os.path.normpath(os.path.join(md_ordner, relpfad))
    if not os.path.isfile(pfad):
        sys.exit('FEHLER: Abbildung fehlt: %s (Quelle: ![%s](%s))' % (pfad, beschr, relpfad))
    with PILImage.open(pfad) as im:
        w, h = im.size
        dpi = im.info.get('dpi', (72, 72))[0] or 72
    bw, bh = w * 72.0 / dpi, h * 72.0 / dpi
    maxh = 340.0
    if bh > maxh and bw <= TEXT_B + 0.6 and bh <= SATZ_H - 40:
        maxh = bh                                       # selbst gezeichnet, 1:1 im Satzspiegel
    f = min(1.0, TEXT_B / bw, maxh / bh)
    img = RLImage(pfad, width=bw * f, height=bh * f, hAlign='LEFT')
    cap = Paragraph(inline(folgetext if folgetext else beschr, 7.4), S_CAP)
    return KeepTogether([img, cap])


# ------------------------------------------------------------------ Seiten
class Doku(BaseDocTemplate):
    def __init__(self, *a, **k):
        self.toc_seiten = {}
        BaseDocTemplate.__init__(self, *a, **k)

    def afterFlowable(self, fl):
        if isinstance(fl, Ueberschrift):
            self.toc_seiten[fl.idx] = self.page


def zeichne_deckblatt(c, ctx):
    c.saveState()
    R, B = 56.7, SEITE_B - 56.7
    sp = B - R
    # Zone A
    c.setFillColor(GRAU)
    c.setFont('DV', 9)
    c.drawString(R, SEITE_H - R - 7, 'C 8205 · Simulation eines DDR-Kleinrechners von 1968')
    etw = pdfmetrics.stringWidth(BEREICH, 'DV-B', 8) + 12
    c.setFillColor(DUNKEL)
    c.roundRect(B - etw, SEITE_H - R - 11, etw, 14, 2, stroke=0, fill=1)
    c.setFillColor(white)
    c.setFont('DV-B', 8)
    c.drawString(B - etw + 6, SEITE_H - R - 7, BEREICH.upper())
    c.setStrokeColor(DUNKEL)
    c.setLineWidth(2)
    c.line(R, SEITE_H - R - 22, B, SEITE_H - R - 22)
    # Zone B
    y = SEITE_H * (1 - 0.27)
    c.setFillColor(GRAU)
    t = c.beginText(R, y - 7)
    t.setFont('DV-B', 9)
    t.setCharSpace(1)
    t.textOut(ART.upper())
    t.setCharSpace(0)                                   # Zeichenabstand nur fuer die Ueberzeile
    c.drawText(t)
    y -= 9 + 8
    titel_pt = 26
    c.setFillColor(TINTE)
    c.setFont('DV-B', titel_pt)
    for z in simpleSplit(TITEL, 'DV-B', titel_pt, sp):
        c.drawString(R, y - 24, z)
        y -= 31
    y -= 10 - 5
    c.setFillColor(GRAU)
    c.setFont('DV', 12)
    for z in simpleSplit(UNTERTITEL, 'DV', 12, sp):
        c.drawString(R, y - 11, z)
        y -= 16
    # Zone C
    y -= 24 - 4
    c.setFillColor(TINTE)
    c.setFont('DV', 10)
    for z in simpleSplit(KURZ, 'DV', 10, sp):
        c.drawString(R, y - 10, z)
        y -= 14
    # Zone F (unten) und E, D (von unten nach oben)
    fy = 56.7
    c.setStrokeColor(LINIE)
    c.setLineWidth(0.5)
    c.line(R, fy + 12, B, fy + 12)
    c.setFillColor(GRAU)
    c.setFont('DV', 7.5)
    c.drawString(R, fy, PROJEKT)
    c.setFont('DVM', 7.5)
    c.drawRightString(B, fy, PDF_NAME)
    zl = simpleSplit(AKTUELL, 'DV', 8.5, sp - 8 - 11)
    eh = 8 + len(zl) * 11.5 + 8
    e_unten = fy + 12 + 24
    c.setFillColor(FLAECHE)
    c.rect(R, e_unten, sp, eh, stroke=0, fill=1)
    c.setFillColor(DUNKEL)
    c.rect(R, e_unten, 3, eh, stroke=0, fill=1)
    c.setFillColor(TINTE)
    c.setFont('DV', 8.5)
    yy = e_unten + eh - 8 - 8.5 * 0.8
    for z in zl:
        c.drawString(R + 11, yy, z)
        yy -= 11.5
    zeilen = [('Quelle', QUELLE_NAME, ctx['version']), ('Stand', ctx['stand'], None),
              ('Umfang', '%d Seiten, A4 hoch' % ctx['gesamt'], None), ('Erzeugt mit', SKRIPT_NAME, None)]
    dy = e_unten + eh + 14
    zh = 11 + 8
    for bez, wert, ver in reversed(zeilen):
        c.setStrokeColor(LINIE)
        c.setLineWidth(0.5)
        c.line(R, dy + zh, B, dy + zh)
        c.setFillColor(GRAU)
        c.setFont('DV', 8.5)
        c.drawString(R, dy + 4 + 2.2, bez)
        c.setFillColor(TINTE)
        mono = bez in ('Quelle', 'Erzeugt mit')
        c.setFont('DVM' if mono else 'DV', 8 if mono else 8.5)
        c.drawString(R + 90, dy + 4 + 2.2, wert)
        if ver:
            c.setFont('DV', 8.5)
            c.drawRightString(B, dy + 4 + 2.2, ver)
        dy += zh
    c.line(R, e_unten + eh + 14, B, e_unten + eh + 14)
    c.restoreState()


def kopf_fuss(c, doc, ctx):
    c.saveState()
    c.setFillColor(TINTE)
    c.setFont('DV-B', 11)
    c.drawString(RAND, SEITE_H - 38, KOPF_TITEL)
    c.setFillColor(GRAU)
    c.setFont('DV', 8)
    c.drawString(RAND, SEITE_H - 50, 'Quelle: %s · im Wortlaut der Quelle' % QUELLE_NAME)
    c.setStrokeColor(LINIE)
    c.setLineWidth(0.5)
    c.line(RAND, SEITE_H - 54.5, SEITE_B - RAND, SEITE_H - 54.5)
    c.line(RAND, 41, SEITE_B - RAND, 41)
    c.setFillColor(GRAU)
    c.setFont('DV', 7.5)
    c.drawString(RAND, 28, '%s · Stand %s' % (PROJEKT, ctx['stand']))
    c.drawRightString(SEITE_B - RAND, 28, 'Seite %d / %d' % (doc.page, ctx['gesamt']))
    c.restoreState()


def baue(ziel, version, bloecke, md_ordner, stand, gesamt, toc_seiten):
    ctx = dict(version=version, stand=stand, gesamt=gesamt)
    doc = Doku(ziel, pagesize=(SEITE_B, SEITE_H), title=KOPF_TITEL, author=PROJEKT,
               subject='%s · %s %s' % (ART.capitalize(), QUELLE_NAME, version), creator=SKRIPT_NAME,
               leftMargin=RAND, rightMargin=RAND, topMargin=SATZ_OBEN, bottomMargin=SATZ_UNTEN)
    leer = Frame(RAND, SATZ_UNTEN, TEXT_B, 10, id='leer', leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0)
    voll = Frame(RAND, SATZ_UNTEN, TEXT_B, SATZ_H, id='voll', leftPadding=0, rightPadding=0, topPadding=0,
                 bottomPadding=0)
    doc.addPageTemplates([
        PageTemplate(id='deck', frames=[leer], onPage=lambda c, d: zeichne_deckblatt(c, ctx)),
        PageTemplate(id='inhalt', frames=[voll], onPage=lambda c, d: kopf_fuss(c, d, ctx))])
    story = [NextPageTemplate('inhalt'), PageBreak()]
    # Inhaltsverzeichnis (Ebene 1 und 2)
    eintraege = [(i, b[1], b[2]) for i, b in enumerate(bloecke) if b[0] == 'h' and b[1] <= 2]
    if eintraege:
        story.append(Paragraph('Inhaltsverzeichnis', S_H[1]))
        for i, e, t in eintraege:
            story.append(TocZeile(plain(t), toc_seiten.get(i, 0), e))
        story.append(PageBreak())
    # Inhalt
    k = 0
    while k < len(bloecke):
        b = bloecke[k]
        art = b[0]
        if art == 'h':
            e = min(b[1], 3)
            # Wunsch des Inhabers (20.11.2026): jede Ablauftabelle (Ueberschrift "Bst. x.y") und "Anmerkungen und offene Punkte"
            # beginnt auf einer neuen Seite (kein Umbruch, wenn die Seite schon leer ist)
            if re.match(r'Bst\. \d', b[2]) or b[2].startswith('Anmerkungen und offene Punkte') \
                    or b[2].startswith('Hilfstabelle'):
                story.append(CondPageBreak(SATZ_H - 1))
            story.append(CondPageBreak(S_HPLATZ[e] + 16))
            story.append(Ueberschrift(b[2], S_H[e], e, k))
        elif art == 'p':
            absatz = Paragraph(inline(b[1]), S_TEXT)
            if b[1].rstrip().endswith(':') and k + 1 < len(bloecke) and bloecke[k + 1][0] == 'code' \
                    and len(code_umbrechen(bloecke[k + 1][1])) <= 12:
                story.append(KeepTogether([absatz, Code(code_umbrechen(bloecke[k + 1][1])), Spacer(1, 6)]))
                k += 1
            else:
                story.append(absatz)
        elif art == 'li':
            ebene, marke, txt = b[1], b[2], b[3]
            nummer = marke.endswith('.')
            st = ParagraphStyle('l', parent=S_NR if nummer else S_LI,
                                leftIndent=(15 if nummer else 11) + 11 * ebene, bulletIndent=11 * ebene)
            story.append(Paragraph(inline(txt), st, bulletText=marke if nummer else '•'))
        elif art == 'code':
            z = code_umbrechen(b[1])
            blk = Code(z)
            story.append(KeepTogether([blk, Spacer(1, 6)]) if len(z) <= 12 else blk)
            if len(z) > 12:
                story.append(Spacer(1, 6))
        elif art == 'tab':
            r = baue_tabelle(b[1], b[2])
            story.extend(r if isinstance(r, list) else [r])
        elif art == 'kasten':
            story.extend(baue_kasten(b[1]))
        elif art == 'hr':
            story.append(HRFlowable(width='100%', thickness=0.5, color=LINIE, spaceBefore=4, spaceAfter=6))
        elif art == 'bild':
            folge = None
            if k + 1 < len(bloecke) and bloecke[k + 1][0] == 'p' and re.fullmatch(r'\*[^*].*[^*]\*', bloecke[k + 1][1]):
                folge = bloecke[k + 1][1].strip('*')
                k += 1
            story.append(baue_bild(b[1], b[2], md_ordner, folge))
        k += 1
    doc.build(story)
    return doc.page, dict(doc.toc_seiten)


def _lade_filter(hier):
    """ohne_versionshinweise.py liegt in Assembler/Dokumentation/pdf-layout-scripte/ (oder neben diesem Skript)."""
    d = hier
    while True:
        for ordner in (d, os.path.join(d, 'Assembler', 'Dokumentation', 'pdf-layout-scripte')):
            if os.path.isfile(os.path.join(ordner, 'ohne_versionshinweise.py')):
                sys.path.insert(0, ordner)
                import ohne_versionshinweise
                return ohne_versionshinweise
        p = os.path.dirname(d)
        if p == d:
            sys.exit('FEHLER: ohne_versionshinweise.py oberhalb von %s nicht gefunden (erwartet in Assembler/Dokumentation/pdf-layout-scripte/; '
                     'Schalter --mit-versionen erzeugt das PDF ohne Filter).' % hier)
        d = p


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    ap = argparse.ArgumentParser(description='C8205-BIS_Bausteine_A4.pdf erzeugen')
    ap.add_argument('--quelle', default=os.path.join(os.path.dirname(here), QUELLE_NAME))
    ap.add_argument('--ziel', default=None)
    ap.add_argument('--mit-versionen', action='store_true', help='Versionshinweise und Lieferungsnummern im PDF belassen (Vorgabe: weglassen)')
    ap.add_argument('--stand', default=datetime.date.today().strftime('%d.%m.%Y'))
    a = ap.parse_args()
    if not re.fullmatch(r'\d\d\.\d\d\.\d{4}', a.stand):
        sys.exit('FEHLER: --stand erwartet TT.MM.JJJJ, gegeben: %s' % a.stand)
    if not os.path.isfile(a.quelle):
        sys.exit('FEHLER: Quelle nicht gefunden: %s' % a.quelle)
    ziel = a.ziel or os.path.join(os.path.dirname(os.path.abspath(a.quelle)), PDF_NAME)
    schriften_registrieren()
    tmp_md = None
    try:
        if a.mit_versionen:
            version, bloecke = lese_quelle(a.quelle)
        else:
            # bereinigte Kopie neben der Quelle (Bildpfade bleiben gültig), nach dem Lesen gelöscht
            OV = _lade_filter(here)
            tmp_md = os.path.join(os.path.dirname(os.path.abspath(a.quelle)), '_ohne_versionen_tmp.md')
            with open(a.quelle, encoding='utf-8-sig') as f:
                text = OV.verarbeite(f.read())
            with open(tmp_md, 'w', encoding='utf-8', newline='\n') as f:
                f.write(text)
            version, bloecke = lese_quelle(tmp_md)
    finally:
        if tmp_md and os.path.isfile(tmp_md):
            os.remove(tmp_md)
    md_ordner = os.path.dirname(os.path.abspath(a.quelle))
    gesamt, toc = 0, {}
    # Temporaere Datei im Zielordner: os.replace geht nicht ueber Laufwerksgrenzen (/tmp -> anderes Laufwerk, Errno 18)
    fd, tmp = tempfile.mkstemp(suffix='.pdf', dir=os.path.dirname(os.path.abspath(ziel)))
    os.close(fd)
    try:
        for durchlauf in range(5):                      # Seitenzahl und Inhaltsverzeichnis einpendeln lassen
            neu_gesamt, neu_toc = baue(tmp, version, bloecke, md_ordner, a.stand, gesamt, toc)
            if neu_gesamt == gesamt and neu_toc == toc:
                break
            gesamt, toc = neu_gesamt, neu_toc
        else:
            sys.exit('FEHLER: Seitenzahl wird nicht stabil.')
        os.chmod(tmp, 0o644)                            # mkstemp legt mit 0600 an
        os.replace(tmp, ziel)
    finally:
        if os.path.exists(tmp):
            os.remove(tmp)
    for h in HINWEISE:
        print(h)
    print('%s: %d Seiten, Quelle %s (Version %s), Stand %s' % (ziel, gesamt, QUELLE_NAME, version, a.stand))


if __name__ == '__main__':
    main()
