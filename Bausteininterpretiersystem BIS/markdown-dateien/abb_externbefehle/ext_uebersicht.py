# -*- coding: utf-8 -*-
"""Zeichnet die Uebersichtsgraphik der Externbefehle +51, +52, +53 und +31, +32, +33 (Pillow, 300 dpi).

Quelle der Abbildung 1 in "Funktionale Nachprogrammierung BIS-Bausteine.md" (Abschnitt "Ablauf der Externbefehle").
Aufruf (Ordner egal):   python3 ext_uebersicht.py [ziel.png]      Vorgabe: ext_uebersicht.png neben diesem Skript
Voraussetzung: Python 3 mit Pillow und die Schrift DejaVu Sans (wie die PDF-Skripte).

Inhalt: Ein Externbefehl kommt zum B 1.1, der ueber die Anschlusszelle 0220 (K1 = +) in den Baustein B 2.5 springt;
B 2.5 erkennt KZ1 KZ2 und verzweigt (Zweige +51 ... +33). Jeder Zweig endet in einem Ausgangskonnektor A.., der mit dem
Eingangskonnektor E.. gleicher Nummer verbunden ist; hinter E.. steht das aufgerufene Unterprogramm im B 1.1 mit
Ansprungadresse, Aufruf, Uebergabeparameter, Voraussetzung und Ergebnis. Alle Angaben nach BIS-Dokumentation
Tabelle 8 (Minimalprogramm), Tabelle 21 (Eingabe-UP), Tabelle 24 (Ausgabe-UP) und Quelltext BIS-Minimalprogramm.asm.
Der untere Teil (E51 bis E33, Kaestchen mit Ansprungadresse, Uebergabe, Voraussetzung, Ergebnis) traegt die Ueberschrift
"Funktionen des Bausteins 1.1 fuer Externbefehle".
Zeichenmasse in Punkt (1 pt = 1/72 Zoll); die Datei traegt 300 dpi, so dass sie in der A4-Satzbreite (535 pt) 1:1 steht.
"""
import os
import sys
from PIL import Image, ImageDraw, ImageFont

DPI = 300
SS = 2                                   # Ueberabtastung: auf 2 x Aufloesung zeichnen, dann verkleinern (glatte Kanten)
S = DPI / 72.0 * SS                      # Pixel je Punkt auf der Zeichenflaeche
W_PT = 535.3                             # Breite = Satzspiegelbreite A4 (595,276 - 2 x 30 pt)

FONT_DIRS = ['/usr/share/fonts/truetype/dejavu/', '/usr/share/fonts/dejavu/', 'C:/Windows/Fonts/',
             os.path.join(os.path.dirname(os.path.abspath(__file__)), 'fonts') + os.sep]
FONT_FILES = {'r': ['DejaVuSansCondensed.ttf', 'DejaVuSans.ttf', 'dejavusanscondensed.ttf'],
              'b': ['DejaVuSansCondensed-Bold.ttf', 'DejaVuSans-Bold.ttf', 'dejavusanscondensed-bold.ttf'],
              'i': ['DejaVuSansCondensed-Oblique.ttf', 'DejaVuSans-Oblique.ttf']}
_fcache = {}


def font(stil, pt):
    key = (stil, pt)
    if key not in _fcache:
        for d in FONT_DIRS:
            for f in FONT_FILES[stil]:
                if os.path.isfile(d + f):
                    _fcache[key] = ImageFont.truetype(d + f, int(round(pt * S)))
                    return _fcache[key]
        sys.exit('FEHLER: Schrift DejaVu Sans nicht gefunden (Ordner: %s)' % ', '.join(FONT_DIRS))
    return _fcache[key]


# Farben (Zuordnung wie in der ersten Skizze: beige = Band, blau = B 1.1, gruen = B 2.5, orange = Zweig, grau = sonstige)
BEIGE = dict(fill='#F3F0E9', line='#8C8573', text='#3F3B33', sub='#6B665A')
BLAU = dict(fill='#E6F0FB', line='#2B6CB0', text='#0B3D7A', sub='#1F5FA6')
GRUEN = dict(fill='#E1F3EC', line='#2F855A', text='#0B4D3A', sub='#1D7A52')
ORANGE = dict(fill='#FCEBD3', line='#B45309', text='#5A2A00', sub='#8A4A0B')
GRAU = dict(fill='#F2F2F2', line='#7A7A7A', text='#3A3A3A', sub='#666666')
PFEIL = '#333333'
RAHMEN = '#B8B8B8'
MUTED = '#6B7280'

# ------------------------------------------------------------------ Zeichenhilfen (Koordinaten in pt)
_bild = None
_dr = None


def px(v):
    return int(round(v * S))


def start(h_pt):
    global _bild, _dr
    _bild = Image.new('RGB', (px(W_PT), px(h_pt)), 'white')
    _dr = ImageDraw.Draw(_bild)


def breite(text, stil, pt):
    return _dr.textlength(text, font=font(stil, pt)) / S


def text(x, y, t, stil, pt, farbe, anker='la'):
    """y = Oberkante der Zeile (Ankerpunkt 'la' = links/Ascender); anker 'ma' = waagerecht mittig."""
    _dr.text((px(x), px(y)), t, font=font(stil, pt), fill=farbe, anchor=anker)


def rbox(x, y, w, h, farbe, r=4.0, lw=0.9):
    _dr.rounded_rectangle([px(x), px(y), px(x + w), px(y + h)], radius=px(r), fill=farbe['fill'],
                          outline=farbe['line'], width=max(1, px(lw)))


def kreis(cx, cy, r, farbe, label, pt=8.5, lw=0.9):
    _dr.ellipse([px(cx - r), px(cy - r), px(cx + r), px(cy + r)], fill=farbe['fill'], outline=farbe['line'],
                width=max(1, px(lw)))
    _dr.text((px(cx), px(cy)), label, font=font('b', pt), fill=farbe['text'], anchor='mm')


def linie(pts, lw=0.9, farbe=PFEIL):
    _dr.line([(px(a), px(b)) for a, b in pts], fill=farbe, width=max(1, px(lw)), joint='curve')


def pfeil_ab(x, y1, y2, lw=0.9, farbe=PFEIL):
    """Senkrechter Pfeil von (x, y1) nach unten bis (x, y2) mit Spitze bei y2."""
    kopf, bre = 4.6, 2.2
    linie([(x, y1), (x, y2 - kopf + 0.6)], lw, farbe)
    _dr.polygon([(px(x), px(y2)), (px(x - bre), px(y2 - kopf)), (px(x + bre), px(y2 - kopf))], fill=farbe)


def textblock_rich(zeilen, breite_pt, pt, leading):
    """zeilen: Liste von Absaetzen; Absatz = Liste von (Text, Stil, Farbe). Bricht an Leerzeichen um.
    Rueckgabe: Liste von Zeilen, Zeile = Liste von (Text, Stil, Farbe)."""
    aus = []
    for absatz in zeilen:
        worte = []
        for t, stil, farbe in absatz:
            for i, w in enumerate(t.split(' ')):
                worte.append((w, stil, farbe))
        zeile, bz = [], 0.0
        for w, stil, farbe in worte:
            bw = breite(w, stil, pt)
            sp = breite(' ', 'r', pt) if zeile else 0.0
            if zeile and bz + sp + bw > breite_pt:
                aus.append(zeile)
                zeile, bz, sp = [], 0.0, 0.0
            zeile.append((w, stil, farbe, sp))
            bz += sp + bw
        if zeile:
            aus.append(zeile)
    return aus


def zeichne_rich(x, y, zeilen, pt, leading):
    for z in zeilen:
        cx = x
        for w, stil, farbe, sp in z:
            cx += sp
            text(cx, y, w, stil, pt, farbe)
            cx += breite(w, stil, pt)
        y += leading
    return y


# ------------------------------------------------------------------ Inhalt
# Zweige in der Reihenfolge der Skizze; (Zweig, Konnektor, Farbe)
ZWEIGE = [('+51', 'A51', ORANGE), ('+52', 'A52', ORANGE), ('+53', 'A53', ORANGE),
          ('+31', 'A31', ORANGE), ('+32', 'A32', ORANGE), ('+33', 'A33', ORANGE), ('weitere', 'A…', GRAU)]

# Kaestchen hinter den E-Konnektoren: (Nr, UP-Name, Adresse, Aufruf, Uebergabe, Voraussetzung, Ergebnis/Wirkung)
EINGABE = [
    ('51', 'E(Wort mit Kz)', '0262', '0262 025', 'keine', 'Eingabekanal angewählt',
     'Wort im AC; K₁ in z1, K₂ in z2, Wort in wort_erg'),
    ('52', 'E(Adresse)', '0316', '0316 025', 'keine', 'Leser angewählt',
     'Adresse × 01000 im AC; Wort auch in wort_erg'),
    ('53', 'E(Programmstück)', '0263', '0263 025', 'keine',
     'Kanal angewählt; RA und LA gesetzt (vom Aufrufer oder mit K₁ = 2 vom Band)',
     'speichert die Worte mit K₁ = 0 fortlaufend; endet bei K₁ = / mit Rücksprung hinter den Aufruf'),
]
AUSGABE = [
    ('31', 'Triadenausgabe', '0276', '0276 025', 'Wort in R1 (7773)', 'Schreibwerk als Kanal K₂ angewählt',
     'druckt alle 11 Oktalziffern in Gruppen zu 4; R1 bleibt unverändert'),
    ('32', 'Adressenausgabe', '0100', '0100 025', 'Wort in R1 (7773)', 'wie 0276',
     'druckt Ziffern 5 bis 8 (Adressteil, 4 Ziffern)'),
    ('33', 'Befehlsausgabe', '0053', '0053 025', 'Wort in R1 (7773)', 'wie 0276',
     'druckt Ziffern 5 bis 11 (Befehlsteil, 7 Ziffern, Gruppen 4 und 3)'),
]


def e_inhalt(e, breite_pt, pt, leading):
    """Zeilen des Kaestchens hinter einem E-Konnektor: (Kopf, Detailzeilen)."""
    nr, name, adr, aufruf, uebergabe, vorher, ergebnis = e
    d = BLAU['text']
    det = textblock_rich([
        [('Übergabe:', 'b', d), (uebergabe, 'b', '#8A1C1C' if uebergabe != 'keine' else d)],
        [('Voraussetzung:', 'b', d), (vorher, 'r', d)],
        [('Ergebnis:' if nr in ('51', '52') else 'Wirkung:', 'b', d), (ergebnis, 'r', d)]],
        breite_pt, pt, leading)
    return det


def zeichne(ziel):
    MX = 5.0
    # Hoehe wird zuerst grob angesetzt und am Ende zugeschnitten
    start(700)
    cx = W_PT / 2
    y = 6.0

    # --- obere drei Kaesten
    oben = [('Externbefehl +51 / +52 / +53 / +31 / +32 / +33', 'kommt zum B 1.1', BEIGE, 320),
            ('B 1.1 springt zu 0220', 'Anschlusszelle für K₁ = +', BLAU, 320),
            ('B 2.5 erkennt KZ₁ KZ₂ = 51 / 52 / 53 / 31 / 32 / 33', 'Verzweigung zum jeweiligen Zweig', GRUEN, 392)]
    h_k, luft = 31.0, 13.0
    unten_c = None
    for i, (t1, t2, f, bw) in enumerate(oben):
        rbox(cx - bw / 2, y, bw, h_k, f, r=5)
        text(cx, y + 6.0, t1, 'b', 9.2, f['text'], 'ma')
        text(cx, y + 18.2, t2, 'r', 7.8, f['sub'], 'ma')
        if i < 2:
            pfeil_ab(cx, y + h_k, y + h_k + luft)
            y += h_k + luft
        else:
            unten_c = y + h_k
            y += h_k
    # --- Sammelschiene zu den 7 Zweigen
    n = len(ZWEIGE)
    bw_z, h_z = 64.0, 21.0
    gap = (W_PT - 2 * MX - n * bw_z) / (n - 1)
    xs = [MX + bw_z / 2 + i * (bw_z + gap) for i in range(n)]
    y_bus = y + 14.0
    y_z = y_bus + 12.0
    linie([(cx, unten_c), (cx, y_bus)])
    linie([(xs[0], y_bus), (xs[-1], y_bus)])
    for x in xs:
        pfeil_ab(x, y_bus, y_z)
    # --- Zweige und A-Konnektoren
    for (zw, a, f), x in zip(ZWEIGE, xs):
        rbox(x - bw_z / 2, y_z, bw_z, h_z, f, r=4.5)
        text(x, y_z + 5.0, zw, 'b', 9.6, f['text'], 'ma')
    r_k = 11.5
    y_a = y_z + h_z + 11.0 + r_k
    for (zw, a, f), x in zip(ZWEIGE, xs):
        pfeil_ab(x, y_z + h_z, y_a - r_k)
        kreis(x, y_a, r_k, f, a)
    # Hinweis zu "weitere"
    text(xs[-1], y_a + r_k + 3.0, 'andere Bausteine,', 'i', 6.6, MUTED, 'ma')
    text(xs[-1], y_a + r_k + 11.0, 'hier nicht gezeichnet', 'i', 6.6, MUTED, 'ma')
    y = y_a + r_k + 24.0

    # --- Trennlinie "Konnektoren"
    t_konn = 'Konnektoren: A und E mit gleicher Nummer (A51 – E51 usw.) sind verbunden; kein eigener Ablaufschritt'
    bt = breite(t_konn, 'i', 7.2)
    linie([(MX, y + 4), (W_PT - MX, y + 4)], 0.6, '#9CA3AF')
    _dr.rectangle([px(cx - bt / 2 - 6), px(y - 1), px(cx + bt / 2 + 6), px(y + 9)], fill='white')
    text(cx, y, t_konn, 'i', 7.2, MUTED, 'ma')
    y += 18.0

    # --- Titel der Teilgraphik (unterer Teil): Funktionen des Bausteins 1.1 fuer Externbefehle
    text(MX, y, 'Funktionen des Bausteins 1.1 für Externbefehle', 'b', 10.0, BLAU['text'])
    linie([(MX, y + 14.0), (W_PT - MX, y + 14.0)], 0.9, BLAU['line'])
    y += 22.0

    # --- zwei Gruppen mit je drei E-Konnektoren und Kaesten
    pad, gx = 8.0, 10.0
    bw_e = (W_PT - 2 * MX - 2 * pad - 2 * gx) / 3
    pt_e, lead_e = 7.6, 9.4
    for titel, gruppe in (('Eingabeunterprogramme (Tabelle 21): kein Übergabeparameter', EINGABE),
                          ('Ausgabeunterprogramme (Tabelle 24): Übergabe im Register R1 = 7773', AUSGABE)):
        # Kastenhoehe: hoechster Inhalt der drei Kaesten
        inh = [e_inhalt(e, bw_e - 13, pt_e, lead_e) for e in gruppe]
        kopf_h = 11.0 + 11.0 + 9.0                      # UP-Name, Adresse, Aufruf (+ Trennlinie)
        h_e = 6 + kopf_h + max(len(d) for d in inh) * lead_e + 8
        y_g0 = y
        h_g = 17.0 + 2 * r_k + 10.0 + h_e + 9.0
        _dr.rounded_rectangle([px(MX), px(y_g0), px(W_PT - MX), px(y_g0 + h_g)], radius=px(5), outline=RAHMEN,
                              width=max(1, px(0.8)))
        text(MX + pad, y_g0 + 4.5, titel, 'b', 8.0, '#374151')
        y_c = y_g0 + 17.0 + r_k
        for j, e in enumerate(gruppe):
            x0 = MX + pad + j * (bw_e + gx)
            xm = x0 + bw_e / 2
            kreis(xm, y_c, r_k, ORANGE, 'E' + e[0])
            y_b = y_c + r_k + 10.0
            pfeil_ab(xm, y_c + r_k, y_b)
            rbox(x0, y_b, bw_e, h_e, BLAU, r=4.5)
            yy = y_b + 5.5
            text(x0 + 6, yy, e[1], 'i', 7.5, BLAU['sub'])
            text(x0 + 6, yy + 11.0, 'B 1.1 Adresse ' + e[2], 'b', 8.6, BLAU['text'])
            text(x0 + 6, yy + 22.0, 'Aufruf ' + e[3], 'r', 7.9, BLAU['text'])
            ytr = yy + 33.5
            linie([(x0 + 6, ytr), (x0 + bw_e - 6, ytr)], 0.5, BLAU['line'])
            zeichne_rich(x0 + 6, ytr + 3.5, inh[j], pt_e, lead_e)
        y = y_g0 + h_g + 8.0

    h_ges = y - 2.0
    img = _bild.crop((0, 0, px(W_PT), px(h_ges)))
    img = img.resize((img.width // SS, img.height // SS), Image.LANCZOS)
    img = img.quantize(colors=96, method=Image.MEDIANCUT, dither=Image.NONE)   # Palettenbild: etwa ein Viertel der Groesse
    img.save(ziel, dpi=(DPI, DPI), optimize=True)
    return img.size, h_ges


if __name__ == '__main__':
    ziel = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                                                'ext_uebersicht.png')
    (bx, by), h = zeichne(ziel)
    print('%s: %d x %d Pixel, %.0f x %.0f pt bei %d dpi' % (ziel, bx, by, W_PT, h, DPI))
