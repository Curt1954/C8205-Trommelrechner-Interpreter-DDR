#!/usr/bin/env python3
# zeichne_gips_ablauf.py - zeichnet die Abbildung G1 (Abarbeitung von GIPS-I-Programmen,
# Bild 8 der Quelle) als SVG und PNG nach markdown-dateien/abbildungen/.
# Aufruf ohne Schalter aus dem Projektstamm. Das PNG zeichnet PIL (Notbehelf ohne rsvg-convert);
# das SVG ist maßgeblich. Eine Zeichenbeschreibung (BOXEN, TEXTE, PFEILE) speist beide Ausgaben.
import math, os, sys
W, H = 780, 560
BOXEN = [(35, 70, 305, 235), (425, 30, 765, 495), (35, 345, 305, 500), (87, 450, 205, 478)]
# (x, y, Text, Größe, fett, unterstrichen)
TEXTE = [
 (60, 108, "GIPS I-Programm", 17, True, True), (75, 150, "Externbefehle", 17, False, False),
 (75, 183, "Datenspeicherbereich", 17, False, False),
 (460, 70, "GIPS I-System", 17, True, True),
 (460, 120, "Aufruf des Externbefehls", 16, False, False),
 (460, 175, "Interpretierende Abarbeitung", 16, False, False),
 (460, 200, "durch entsprechendes", 16, False, False), (460, 225, "Unterprogramm", 16, False, False),
 (460, 280, "Parameterentnahme (Programm-", 16, False, False),
 (460, 305, "konstante und -variable)", 16, False, False),
 (460, 360, "Rückgabe der Ergebnisse", 16, False, False),
 (460, 385, "auf vom Externprogramm", 16, False, False),
 (460, 410, "vorgegebenen Speicherplatz", 16, False, False),
 (65, 385, "Pseudobefehlszähler", 17, False, False), (125, 470, "+ 1°", 17, False, False),
]
# Linienzug mit Pfeilspitze am Ende
PFEILE = [
 [(305, 110), (425, 110)],
 [(425, 405), (360, 405), (360, 200), (305, 200)],
 [(425, 465), (305, 465)],
 [(97, 345), (97, 235)], [(247, 345), (247, 235)],
 [(97, 400), (97, 450)], [(195, 450), (195, 400)],
]
def kopf(p, q, l=11, b=5):
    a = math.atan2(q[1]-p[1], q[0]-p[0]); x, y = q
    return [(x, y), (x-l*math.cos(a)+b*math.sin(a), y-l*math.sin(a)-b*math.cos(a)),
            (x-l*math.cos(a)-b*math.sin(a), y-l*math.sin(a)+b*math.cos(a))]
def svg():
    o = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %d" width="%d" height="%d" font-family="DejaVu Sans, Arial, sans-serif">' % (W, H, W, H),
         '<rect width="100%" height="100%" fill="#ffffff"/>']
    for x0, y0, x1, y1 in BOXEN:
        o.append('<rect x="%d" y="%d" width="%d" height="%d" fill="none" stroke="#000" stroke-width="2.5"/>' % (x0, y0, x1-x0, y1-y0))
    for x, y, t, s, f, u in TEXTE:
        o.append('<text x="%d" y="%d" font-size="%d" font-style="italic"%s%s>%s</text>' % (x, y, s, ' font-weight="bold"' if f else '', ' text-decoration="underline"' if u else '', t))
    for pf in PFEILE:
        o.append('<polyline points="%s" fill="none" stroke="#000" stroke-width="2"/>' % ' '.join('%g,%g' % p for p in pf))
        o.append('<polygon points="%s" fill="#000"/>' % ' '.join('%.1f,%.1f' % p for p in kopf(pf[-2], pf[-1])))
    o.append('</svg>')
    return '\n'.join(o)
def png(pfad, m=2):
    from PIL import Image, ImageDraw, ImageFont
    im = Image.new('RGB', (W*m, H*m), 'white'); d = ImageDraw.Draw(im)
    fd = '/usr/share/fonts/truetype/dejavu/DejaVuSans-%s.ttf'
    for x0, y0, x1, y1 in BOXEN:
        d.rectangle([x0*m, y0*m, x1*m, y1*m], outline='black', width=int(2.5*m))
    for x, y, t, s, f, u in TEXTE:
        fo = ImageFont.truetype(fd % ('BoldOblique' if f else 'Oblique'), s*m)
        d.text((x*m, y*m), t, font=fo, fill='black', anchor='ls')
        if u:
            b = d.textbbox((x*m, y*m), t, font=fo, anchor='ls'); d.line([b[0], y*m+3*m, b[2], y*m+3*m], fill='black', width=m)
    for pf in PFEILE:
        d.line([(a*m, b*m) for a, b in pf], fill='black', width=2*m, joint='curve')
        d.polygon([(a*m, b*m) for a, b in kopf(pf[-2], pf[-1])], fill='black')
    im.save(pfad, dpi=(144, 144))
if __name__ == '__main__':
    ziel = os.path.join('markdown-dateien', 'abbildungen'); os.makedirs(ziel, exist_ok=True)
    name = os.path.join(ziel, 'C8205-Abb-GIPS_Ablauf')
    open(name + '.svg', 'w', encoding='utf-8', newline='\n').write(svg())
    png(name + '.png'); print('geschrieben:', name + '.svg', name + '.png')
