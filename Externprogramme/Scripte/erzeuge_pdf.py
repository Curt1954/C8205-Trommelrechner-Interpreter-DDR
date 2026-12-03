#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Erzeugt aus der Beschreibung (.md) ein PDF - nur mit der Python-Standardbibliothek (kein reportlab).

Version: 0.02-001
Aufruf: python3 erzeuge_pdf.py [<md-Datei> [<pdf-Datei>]]
Ohne Argumente: Externprogramme/Dokumentation/C8205_Externbefehlserfassung_Dokumentation.md -> .pdf daneben.

Das PDF wird hier selbst geschrieben: Seitenumbruch, Zeilenumbruch nach den echten Zeichenbreiten, Tabellen,
Codebloecke, Fusszeile "Seite X / Y". Die Schrift (DejaVu Sans, Sans Bold, Sans Mono) wird aus den
vorhandenen TTF-Dateien gelesen und mit den benutzten Zeichen eingebettet (Teilmenge, daher kleine Datei).
Ohne DejaVu werden Arial / Courier New (Windows, macOS) versucht; sonst Hinweis mit den gesuchten Ordnern.

Unterstuetzt wird nur, was die Beschreibung braucht: Ueberschriften #/##/###, Absaetze, Listen (- und 1.),
Tabellen, Codebloecke, **fett**, `code`.
"""
import os
import re
import struct
import sys
import zlib

VERSION = '0.02-001'
TITEL = 'Externbefehlserfassung (BIS) \u2013 Beschreibung'

# ------------------------------------------------------------------ Seite und Schriftgroessen (Punkt)
MM = 72.0 / 25.4
SEITE_B, SEITE_H = 595.28, 841.89
RAND_L = RAND_R = 18 * MM
RAND_O, RAND_U = 16 * MM, 17 * MM
TEXT_B = SEITE_B - RAND_L - RAND_R
FUSS_Y = 10 * MM

BASIS = dict(size=9.0, lead=12.2, nach=4.0, vor=0.0, einzug=0.0, font='n')
H1 = dict(size=17.0, lead=21.0, nach=6.0, vor=0.0, einzug=0.0, font='b')
H2 = dict(size=12.5, lead=16.0, nach=4.0, vor=10.0, einzug=0.0, font='b')
H3 = dict(size=10.5, lead=14.0, nach=3.0, vor=6.0, einzug=0.0, font='b')
LI = dict(size=9.0, lead=12.2, nach=2.0, vor=0.0, einzug=14.0, font='n')
ZELLE = dict(size=7.6, lead=9.6, font='n')
ZELLE_K = dict(size=7.6, lead=9.6, font='b')
CODE_SIZE, CODE_LEAD = 6.9, 8.6
MONO_FAKTOR = 8.0 / 9.0  # `code` im Fliesstext: 8 pt bei 9 pt Text

# ------------------------------------------------------------------ Schriftdateien
SCHRIFT_ORDNER = [
    '/usr/share/fonts/truetype/dejavu', '/usr/share/fonts/dejavu', '/usr/share/fonts/TTF',
    '/usr/share/fonts/dejavu-sans-fonts', '/usr/share/fonts/truetype', '/usr/local/share/fonts',
    os.path.expanduser('~/.fonts'), os.path.expanduser('~/.local/share/fonts'),
    os.path.expanduser('~/Library/Fonts'), '/Library/Fonts', '/System/Library/Fonts/Supplemental',
    os.path.join(os.environ.get('WINDIR', 'C:\\Windows'), 'Fonts'),
    os.path.dirname(os.path.abspath(__file__)),
]
SCHRIFT_NAMEN = {          # je Schluessel die Dateinamen in Reihenfolge der Bevorzugung
    'n': ('DejaVuSans.ttf', 'Arial.ttf', 'arial.ttf'),
    'b': ('DejaVuSans-Bold.ttf', 'Arial Bold.ttf', 'arialbd.ttf'),
    'm': ('DejaVuSansMono.ttf', 'Courier New.ttf', 'cour.ttf'),
}


def finde_schrift(schluessel):
    for name in SCHRIFT_NAMEN[schluessel]:
        for ordner in SCHRIFT_ORDNER:
            p = os.path.join(ordner, name)
            if os.path.isfile(p):
                return p
    sys.exit('Schrift %s nicht gefunden. Gesucht in:\n  %s\nDejaVu Sans installieren (Linux: Paket fonts-dejavu-core) '
             'oder die .ttf-Dateien neben dieses Skript legen.'
             % (' / '.join(SCHRIFT_NAMEN[schluessel]), '\n  '.join(SCHRIFT_ORDNER)))


FEHLENDE = set()


# ------------------------------------------------------------------ TrueType lesen und Teilmenge bilden
class TTF:
    def __init__(self, pfad, tag):
        with open(pfad, 'rb') as f:
            self.d = d = f.read()
        self.tag = tag
        if d[:4] not in (b'\x00\x01\x00\x00', b'true'):
            sys.exit('%s: keine TrueType-Datei mit glyf-Umrissen (OpenType/CFF und .ttc werden nicht gelesen)' % pfad)
        n = struct.unpack('>H', d[4:6])[0]
        self.tab = {}
        for i in range(n):
            t, _, off, ln = struct.unpack('>4sIII', d[12 + 16 * i:28 + 16 * i])
            self.tab[t.decode('latin-1')] = (off, ln)
        for pflicht in ('head', 'hhea', 'maxp', 'hmtx', 'loca', 'glyf', 'cmap'):
            if pflicht not in self.tab:
                sys.exit('%s: Tabelle %s fehlt' % (pfad, pflicht))
        h = self.tabelle('head')
        self.upem = struct.unpack('>H', h[18:20])[0]
        self.bbox = struct.unpack('>4h', h[36:44])
        self.loca_format = struct.unpack('>h', h[50:52])[0]
        self.anzahl = struct.unpack('>H', self.tabelle('maxp')[4:6])[0]
        hh = self.tabelle('hhea')
        self.ascent, self.descent = struct.unpack('>2h', hh[4:8])
        self.n_hm = struct.unpack('>H', hh[34:36])[0]
        self.hmtx = self.tabelle('hmtx')
        loca = self.tabelle('loca')
        if self.loca_format == 0:
            self.loca = [2 * x for x in struct.unpack('>%dH' % (self.anzahl + 1), loca[:2 * (self.anzahl + 1)])]
        else:
            self.loca = list(struct.unpack('>%dI' % (self.anzahl + 1), loca[:4 * (self.anzahl + 1)]))
        self.glyf_off = self.tab['glyf'][0]
        self.cmap = self._lese_cmap()
        self.verwendet = {0}
        self.gid_zeichen = {}

    def tabelle(self, name):
        off, ln = self.tab[name]
        return self.d[off:off + ln]

    def _lese_cmap(self):
        off, _ = self.tab['cmap']
        d = self.d
        n = struct.unpack('>H', d[off + 2:off + 4])[0]
        wahl = None
        for i in range(n):
            pid, eid, so = struct.unpack('>HHI', d[off + 4 + 8 * i:off + 12 + 8 * i])
            fmt = struct.unpack('>H', d[off + so:off + so + 2])[0]
            rang = {(3, 10, 12): 0, (0, 4, 12): 1, (3, 1, 4): 2, (0, 3, 4): 3}.get((pid, eid, fmt))
            if rang is not None and (wahl is None or rang < wahl[0]):
                wahl = (rang, off + so, fmt)
        if wahl is None:
            sys.exit('cmap mit Unicode-Zuordnung fehlt')
        _, p, fmt = wahl
        m = {}
        if fmt == 12:
            ng = struct.unpack('>I', d[p + 12:p + 16])[0]
            for i in range(ng):
                s, e, g = struct.unpack('>III', d[p + 16 + 12 * i:p + 28 + 12 * i])
                for c in range(s, e + 1):
                    m[c] = g + c - s
        else:
            segx2 = struct.unpack('>H', d[p + 6:p + 8])[0]
            sc = segx2 // 2
            ends = struct.unpack('>%dH' % sc, d[p + 14:p + 14 + segx2])
            starts = struct.unpack('>%dH' % sc, d[p + 16 + segx2:p + 16 + 2 * segx2])
            deltas = struct.unpack('>%dh' % sc, d[p + 16 + 2 * segx2:p + 16 + 3 * segx2])
            ro_pos = p + 16 + 3 * segx2
            ros = struct.unpack('>%dH' % sc, d[ro_pos:ro_pos + segx2])
            for i in range(sc):
                for c in range(starts[i], ends[i] + 1):
                    if c == 0xFFFF:
                        continue
                    if ros[i] == 0:
                        g = (c + deltas[i]) & 0xFFFF
                    else:
                        gp = ro_pos + 2 * i + ros[i] + 2 * (c - starts[i])
                        g = struct.unpack('>H', d[gp:gp + 2])[0]
                        if g:
                            g = (g + deltas[i]) & 0xFFFF
                    if g:
                        m[c] = g
        return m

    def _gid(self, ch):
        g = self.cmap.get(ord(ch))
        if g is None:
            FEHLENDE.add((self.tag, ch))
            g = self.cmap.get(ord('?'), 0)
            ch = '?'
        return g, ch

    def breite_1000(self, gid):
        i = gid if gid < self.n_hm else self.n_hm - 1
        return struct.unpack('>H', self.hmtx[4 * i:4 * i + 2])[0] * 1000.0 / self.upem

    def text_breite(self, text, size):
        return sum(self.breite_1000(self._gid(ch)[0]) for ch in text) * size / 1000.0

    def kodiere(self, text):
        """Text -> Hex-Folge der Glyphennummern; benutzte Zeichen werden fuer die Teilmenge vermerkt."""
        aus = []
        for ch in text:
            g, ch2 = self._gid(ch)
            self.verwendet.add(g)
            self.gid_zeichen.setdefault(g, ord(ch2))
            aus.append('%04X' % g)
        return ''.join(aus)

    def _glyphe(self, g):
        return self.d[self.glyf_off + self.loca[g]:self.glyf_off + self.loca[g + 1]]

    def _bauteile(self, g):
        """Teile eines zusammengesetzten Glyphs (z. B. Umlaut = Buchstabe + Punkte)."""
        data = self._glyphe(g)
        if len(data) < 10 or struct.unpack('>h', data[:2])[0] >= 0:
            return []
        teile, p = [], 10
        while True:
            flags, gi = struct.unpack('>HH', data[p:p + 4])
            teile.append(gi)
            p += 8 if flags & 1 else 6
            if flags & 8:
                p += 2
            elif flags & 0x40:
                p += 4
            elif flags & 0x80:
                p += 8
            if not flags & 0x20:
                return teile

    def teilmenge(self):
        """Font-Datei mit den Umrissen der benutzten Glyphen; alle anderen Glyphen leer (Nummern bleiben gleich)."""
        noetig, offen = set(), list(self.verwendet)
        while offen:
            g = offen.pop()
            if g in noetig or g >= self.anzahl:
                continue
            noetig.add(g)
            offen.extend(self._bauteile(g))
        glyf, loca = bytearray(), []
        for g in range(self.anzahl):
            loca.append(len(glyf))
            if g in noetig:
                daten = self._glyphe(g)
                glyf += daten + b'\x00' * (-len(daten) % 4)
        loca.append(len(glyf))
        head = bytearray(self.tabelle('head'))
        head[8:12] = b'\x00\x00\x00\x00'            # checkSumAdjustment
        head[50:52] = struct.pack('>h', 1)            # Positionen mit 32 Bit
        tabellen = {'head': bytes(head), 'hhea': self.tabelle('hhea'), 'maxp': self.tabelle('maxp'),
                    'hmtx': self.hmtx, 'loca': struct.pack('>%dI' % len(loca), *loca), 'glyf': bytes(glyf)}
        for opt in ('cvt ', 'fpgm', 'prep'):
            if opt in self.tab:
                tabellen[opt] = self.tabelle(opt)
        n = len(tabellen)
        es = 1
        while es * 2 <= n:
            es *= 2
        kopf = struct.pack('>4sHHHH', b'\x00\x01\x00\x00', n, es * 16, es.bit_length() - 1, n * 16 - es * 16)
        pos = 12 + 16 * n
        verz, rumpf = b'', b''
        for name in sorted(tabellen):
            t = tabellen[name]
            t4 = t + b'\x00' * (-len(t) % 4)
            pruef = sum(struct.unpack('>%dI' % (len(t4) // 4), t4)) & 0xFFFFFFFF
            verz += struct.pack('>4sIII', name.encode('latin-1'), pruef, pos + len(rumpf), len(t))
            rumpf += t4
        return kopf + verz + rumpf


# ------------------------------------------------------------------ PDF schreiben
def pdf_text(s):
    return '<FEFF' + s.encode('utf-16-be').hex().upper() + '>'


class Pdf:
    def __init__(self):
        self.objekte = []

    def neu(self, inhalt=None):
        self.objekte.append(inhalt)
        return len(self.objekte)

    def setze(self, nr, inhalt):
        self.objekte[nr - 1] = inhalt

    @staticmethod
    def strom(woerterbuch, daten):
        z = zlib.compress(daten, 9)
        return ('<< %s /Filter /FlateDecode /Length %d >>\nstream\n' % (woerterbuch, len(z))).encode('latin-1') \
            + z + b'\nendstream'

    def schreibe(self, pfad, wurzel, info):
        aus = bytearray(b'%PDF-1.5\n%\xe2\xe3\xcf\xd3\n')
        offs = []
        for i, o in enumerate(self.objekte, 1):
            offs.append(len(aus))
            if isinstance(o, str):
                o = o.encode('latin-1')
            aus += ('%d 0 obj\n' % i).encode() + o + b'\nendobj\n'
        xref = len(aus)
        aus += ('xref\n0 %d\n0000000000 65535 f \n' % (len(offs) + 1)).encode()
        for o in offs:
            aus += ('%010d 00000 n \n' % o).encode()
        aus += ('trailer\n<< /Size %d /Root %d 0 R /Info %d 0 R >>\nstartxref\n%d\n%%%%EOF\n'
                % (len(offs) + 1, wurzel, info, xref)).encode()
        with open(pfad, 'wb') as f:
            f.write(aus)


def font_objekte(pdf, ttf, name, fest):
    """Schriftobjekte (Type0 / CIDFontType2, Identity-H); Rueckgabe: Nummer des Type0-Objekts."""
    daten = ttf.teilmenge()
    ff = pdf.neu(pdf.strom('/Length1 %d' % len(daten), daten))
    sk = 1000.0 / ttf.upem
    b = ttf.bbox
    desc = pdf.neu('<< /Type /FontDescriptor /FontName /%s /Flags %d /FontBBox [%d %d %d %d] /ItalicAngle 0 '
                   '/Ascent %d /Descent %d /CapHeight 729 /StemV 80 /FontFile2 %d 0 R >>'
                   % (name, 32 + (1 if fest else 0), b[0] * sk, b[1] * sk, b[2] * sk, b[3] * sk,
                      ttf.ascent * sk, ttf.descent * sk, ff))
    gids = sorted(ttf.verwendet)
    w = ' '.join('%d [%d]' % (g, round(ttf.breite_1000(g))) for g in gids)
    cid = pdf.neu('<< /Type /Font /Subtype /CIDFontType2 /BaseFont /%s /CIDSystemInfo << /Registry (Adobe) '
                  '/Ordering (Identity) /Supplement 0 >> /FontDescriptor %d 0 R /CIDToGIDMap /Identity '
                  '/DW 1000 /W [%s] >>' % (name, desc, w))
    paare = [(g, ttf.gid_zeichen[g]) for g in gids if g in ttf.gid_zeichen]
    teile = []
    for i in range(0, len(paare), 100):
        stueck = paare[i:i + 100]
        zeilen = []
        for g, u in stueck:
            if u < 0x10000:
                zeilen.append('<%04X> <%04X>' % (g, u))
            else:
                u -= 0x10000
                zeilen.append('<%04X> <%04X%04X>' % (g, 0xD800 + (u >> 10), 0xDC00 + (u & 0x3FF)))
        teile.append('%d beginbfchar\n%s\nendbfchar' % (len(stueck), '\n'.join(zeilen)))
    cmap = ('/CIDInit /ProcSet findresource begin 12 dict begin begincmap /CIDSystemInfo << /Registry (Adobe) '
            '/Ordering (UCS) /Supplement 0 >> def /CMapName /Adobe-Identity-UCS def /CMapType 2 def '
            '1 begincodespacerange <0000> <FFFF> endcodespacerange\n%s\nendcmap CMapName currentdict /CMap '
            'defineresource pop end end' % '\n'.join(teile))
    tu = pdf.neu(pdf.strom('', cmap.encode('latin-1')))
    return pdf.neu('<< /Type /Font /Subtype /Type0 /BaseFont /%s /Encoding /Identity-H '
                   '/DescendantFonts [%d 0 R] /ToUnicode %d 0 R >>' % (name, cid, tu))


# ------------------------------------------------------------------ Satz: Zeilenumbruch und Seiten
class Satz:
    def __init__(self, fonts):
        self.f = fonts          # 'n', 'b', 'm' -> TTF
        self.seiten = []
        self.ops = None
        self.y = 0.0
        self.neue_seite()

    def neue_seite(self):
        self.ops = []
        self.seiten.append(self.ops)
        self.y = SEITE_H - RAND_O

    def platz(self, hoehe):
        if self.y - hoehe < RAND_U:
            self.neue_seite()

    def rechteck(self, x, y, b, h, fuell=None, rand=None, strich=0.4):
        if fuell is not None:
            self.ops.append('%.3f g %.2f %.2f %.2f %.2f re f' % (fuell, x, y, b, h))
        if rand is not None:
            self.ops.append('%.3f G %.2f w %.2f %.2f %.2f %.2f re S' % (rand, strich, x, y, b, h))

    def text(self, x, y, stueck, grau=0.0):
        t, k, sz = stueck
        self.ops.append('BT %.2f g /%s %.2f Tf 1 0 0 1 %.2f %.2f Tm <%s> Tj ET'
                        % (grau, k, sz, x, y, self.f[k].kodiere(t)))

    @staticmethod
    def inline(text, grund):
        """-> Liste (Text, Schluessel): 'n' normal, 'b' fett, 'm' Code; 'grund' ersetzt 'n'."""
        aus = []
        for i, teil in enumerate(re.split(r'`([^`]+)`', text)):
            if i % 2:
                aus.append((teil, 'm'))
                continue
            for j, t2 in enumerate(re.split(r'\*\*([^*]+)\*\*', teil)):
                if t2:
                    aus.append((t2, 'b' if j % 2 else grund))
        return aus

    def laenge(self, t, k, sz):
        return self.f[k].text_breite(t, sz)

    def umbrechen(self, runs, size, breite):
        """runs: Liste (Text, Schluessel). Rueckgabe: Zeilen; Zeile = Liste (Text, Schluessel, Groesse)."""
        woerter = []                 # (Teile, Abstand davor)
        aktuell, abstand = [], 0.0
        for t, k in runs:
            sz = size * MONO_FAKTOR if k == 'm' else size
            for tok in re.findall(r'\s+|\S+', t.replace('\t', '    ')):
                if tok.isspace():
                    if aktuell:
                        woerter.append((aktuell, abstand))
                        aktuell = []
                    abstand = self.laenge(' ', k, sz)
                else:
                    if not aktuell and not woerter:
                        abstand = 0.0
                    aktuell.append((tok, k, sz))
        if aktuell:
            woerter.append((aktuell, abstand))
        # zu breite Woerter (lange Pfade) nach Zeichen trennen
        flach = []
        for teile, ab in woerter:
            w = sum(self.laenge(t, k, sz) for t, k, sz in teile)
            if w <= breite:
                flach.append((teile, ab, w))
                continue
            erste, cur, cw = True, [], 0.0
            for t, k, sz in teile:
                for ch in t:
                    cb = self.laenge(ch, k, sz)
                    if cur and cw + cb > breite:
                        flach.append((cur, ab if erste else 0.0, cw))
                        erste, cur, cw = False, [], 0.0
                    cur.append((ch, k, sz))
                    cw += cb
            if cur:
                flach.append((cur, ab if erste else 0.0, cw))
        zeilen, zeile, zb = [], [], 0.0
        for teile, ab, w in flach:
            if not zeile:
                ab = 0.0
            if zeile and zb + ab + w > breite:
                zeilen.append(zeile)
                zeile, zb, ab = [], 0.0, 0.0
            if ab and zeile:
                zeile.append((' ', zeile[-1][1], zeile[-1][2]))
            zeile.extend(teile)
            zb += ab + w
        if zeile:
            zeilen.append(zeile)
        return zeilen or [[]]

    def zeile_zeichnen(self, x, oben, zeile, lead, size):
        grund = oben - (lead - size) / 2 - size * 0.8
        for stueck in zeile:
            self.text(x, grund, stueck)
            x += self.laenge(*stueck)

    def absatz(self, text, st, aufzaehlung=None):
        k0 = st['font']
        zeilen = self.umbrechen(self.inline(text, k0), st['size'], TEXT_B - st['einzug'])
        if st['vor'] and self.y < SEITE_H - RAND_O:
            self.y -= st['vor']
        for i, z in enumerate(zeilen):
            self.platz(st['lead'])
            if i == 0 and aufzaehlung:
                self.text(RAND_L + 3, self.y - (st['lead'] - st['size']) / 2 - st['size'] * 0.8,
                          (aufzaehlung, k0, st['size']))
            self.zeile_zeichnen(RAND_L + st['einzug'], self.y, z, st['lead'], st['size'])
            self.y -= st['lead']
        self.y -= st['nach']

    def ueberschrift(self, text, st):
        # nicht allein am Seitenende: mindestens zwei Zeilen Text dahinter
        if self.y - (st['vor'] + st['lead'] + 2 * BASIS['lead']) < RAND_U:
            self.neue_seite()
        self.absatz(text, st)

    def code(self, zeilen):
        zeilen = [z.replace('\t', '    ').rstrip() for z in zeilen]
        # Schrift so weit verkleinern (bis 5,5 pt), dass auch die laengste Zeile des Blocks noch passt
        sz = max(5.5, min(CODE_SIZE, (TEXT_B - 6.5) / (0.602 * max([len(z) for z in zeilen] + [1]))))
        lead = CODE_LEAD * sz / CODE_SIZE
        max_z = int((TEXT_B - 6) / (sz * 0.602))
        self.y -= 3
        aus = []
        for z in zeilen:
            while len(z) > max_z:
                aus.append(z[:max_z])
                z = '    ' + z[max_z:]
            aus.append(z)
        for z in aus:
            self.platz(lead)
            self.rechteck(RAND_L, self.y - lead - 0.3, TEXT_B, lead + 0.6, fuell=0.95)
            if z:
                self.text(RAND_L + 3, self.y - (lead - sz) / 2 - sz * 0.8, (z, 'm', sz))
            self.y -= lead
        self.y -= 7

    def tabelle(self, zeilen):
        reihen = [[c.strip() for c in re.split(r'(?<!\\)\|', z.strip()[1:-1])] for z in zeilen]
        n = max(len(r) for r in reihen)
        reihen = [r + [''] * (n - len(r)) for r in reihen]
        maxlen = [max(min(len(r[j]), 60) for r in reihen) + 4 for j in range(n)]
        summe = float(sum(maxlen))
        bre = [TEXT_B * m / summe for m in maxlen]
        pad_x, pad_y = 3.0, 2.0
        zellen = []
        for i, r in enumerate(reihen):
            st = ZELLE_K if i == 0 else ZELLE
            zellen.append([self.umbrechen(self.inline(c.replace('\\|', '|'), st['font']), st['size'],
                                          bre[j] - 2 * pad_x) for j, c in enumerate(r)])
        kopf = zellen[0]

        def hoehe(zl):
            return max(len(c) for c in zl) * ZELLE['lead'] + 2 * pad_y

        def reihe(zl, kopfzeile):
            st = ZELLE_K if kopfzeile else ZELLE
            h = hoehe(zl)
            if kopfzeile:
                self.rechteck(RAND_L, self.y - h, TEXT_B, h, fuell=0.92)
            x = RAND_L
            for j, c in enumerate(zl):
                self.rechteck(x, self.y - h, bre[j], h, rand=0.6)
                top = self.y - pad_y
                for z in c:
                    self.zeile_zeichnen(x + pad_x, top, z, st['lead'], st['size'])
                    top -= st['lead']
                x += bre[j]
            self.y -= h

        self.platz(hoehe(kopf) + (hoehe(zellen[1]) if len(zellen) > 1 else 0))
        reihe(kopf, True)
        for zl in zellen[1:]:
            if self.y - hoehe(zl) < RAND_U:
                self.neue_seite()
                reihe(kopf, True)      # Kopfzeile wiederholen
            reihe(zl, False)
        self.y -= 6

    def fusszeilen(self):
        n = len(self.seiten)
        sz = 7.5
        for i, ops in enumerate(self.seiten, 1):
            self.ops = ops
            self.text(RAND_L, FUSS_Y, (TITEL, 'n', sz), grau=0.5)
            rechts = 'Seite %d / %d' % (i, n)
            self.text(SEITE_B - RAND_R - self.laenge(rechts, 'n', sz), FUSS_Y, (rechts, 'n', sz), grau=0.5)


# ------------------------------------------------------------------ Markdown lesen und PDF schreiben
def erzeuge(md, pdf_pfad):
    fonts = {k: TTF(finde_schrift(k), k) for k in ('n', 'b', 'm')}
    satz = Satz(fonts)
    with open(md, encoding='utf-8') as f:
        zeilen = f.read().split('\n')
    i, absatz = 0, []

    def absatz_ende():
        if absatz:
            satz.absatz(' '.join(absatz), BASIS)
            absatz.clear()

    while i < len(zeilen):
        z = zeilen[i]
        if z.startswith('```'):
            absatz_ende()
            i += 1
            block = []
            while i < len(zeilen) and not zeilen[i].startswith('```'):
                block.append(zeilen[i])
                i += 1
            satz.code(block)
        elif z.startswith('|'):
            absatz_ende()
            blk = []
            while i < len(zeilen) and zeilen[i].startswith('|'):
                if not re.match(r'^\|[\s:|-]+\|$', zeilen[i]):
                    blk.append(zeilen[i])
                i += 1
            if blk:
                satz.tabelle(blk)
            continue
        elif z.startswith('# '):
            absatz_ende()
            satz.ueberschrift(z[2:], H1)
        elif z.startswith('## '):
            absatz_ende()
            satz.ueberschrift(z[3:], H2)
        elif z.startswith('### '):
            absatz_ende()
            satz.ueberschrift(z[4:], H3)
        elif re.match(r'^(- |\d+\. )', z):
            absatz_ende()
            m = re.match(r'^(- |(\d+)\. )(.*)$', z)
            text = [m.group(3)]
            while i + 1 < len(zeilen) and zeilen[i + 1].startswith('  ') and zeilen[i + 1].strip():
                i += 1
                text.append(zeilen[i].strip())
            satz.absatz(' '.join(text), LI, aufzaehlung='\u2022' if m.group(2) is None else m.group(2) + '.')
        elif not z.strip():
            absatz_ende()
        else:
            absatz.append(z.strip())
        i += 1
    absatz_ende()
    satz.fusszeilen()

    pdf = Pdf()
    katalog = pdf.neu()
    seiten_obj = pdf.neu()
    info = pdf.neu('<< /Title %s /Author %s /Creator %s >>' % (
        pdf_text(TITEL), pdf_text('Externprogramme'), pdf_text('erzeuge_pdf.py ' + VERSION)))
    namen = {'n': ('DejaVuSans', False), 'b': ('DejaVuSans-Bold', False), 'm': ('DejaVuSansMono', True)}
    fobj = {k: font_objekte(pdf, fonts[k], namen[k][0], namen[k][1]) for k in fonts}
    res = '<< /Font << %s >> >>' % ' '.join('/%s %d 0 R' % (k, fobj[k]) for k in fobj)
    kinder = []
    for ops in satz.seiten:
        inhalt = pdf.neu(pdf.strom('', '\n'.join(ops).encode('latin-1')))
        kinder.append(pdf.neu('<< /Type /Page /Parent %d 0 R /MediaBox [0 0 %.2f %.2f] /Resources %s '
                              '/Contents %d 0 R >>' % (seiten_obj, SEITE_B, SEITE_H, res, inhalt)))
    pdf.setze(seiten_obj, '<< /Type /Pages /Count %d /Kids [%s] >>'
              % (len(kinder), ' '.join('%d 0 R' % k for k in kinder)))
    pdf.setze(katalog, '<< /Type /Catalog /Pages %d 0 R >>' % seiten_obj)
    pdf.schreibe(pdf_pfad, katalog, info)
    return len(satz.seiten)


if __name__ == '__main__':
    hier = os.path.dirname(os.path.abspath(__file__))
    md = sys.argv[1] if len(sys.argv) > 1 else os.path.join(
        hier, '..', 'Dokumentation', 'C8205_Externbefehlserfassung_Dokumentation.md')
    pdf = sys.argv[2] if len(sys.argv) > 2 else os.path.splitext(md)[0] + '.pdf'
    seiten = erzeuge(md, pdf)
    for tag, ch in sorted(FEHLENDE):
        print('HINWEIS: Zeichen U+%04X fehlt in der Schrift (%s), ersetzt durch ?' % (ord(ch), tag), file=sys.stderr)
    print('geschrieben:', os.path.normpath(pdf), '(%d Seiten)' % seiten)
