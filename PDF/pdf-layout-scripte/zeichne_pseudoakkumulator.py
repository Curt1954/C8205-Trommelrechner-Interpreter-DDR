#!/usr/bin/env python3
# Zeichnet die Abbildung "Pseudoakkumulator AC" (Zellen 7607, 7612, 7610) in Halbwort-Einteilung.
# Aufruf:  python3 PDF/pdf-layout-scripte/zeichne_pseudoakkumulator.py
# Ausgabe: markdown-dateien/abbildungen/C8205-Abb-Format_Pseudoakkumulator.svg und .png (PNG 288 dpi, nur mit rsvg-convert)
# Quelle: Eingabeprogramm, Abschnitt "Dezimalzahlen" und Abb. 2; Farben wie die Abbildungen der Zahlenformate.
import os, shutil, subprocess, sys

ZIEL = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "markdown-dateien", "abbildungen")
NAME = "C8205-Abb-Format_Pseudoakkumulator"
FONT = "DejaVu Sans"
INK, GRAU = "#1F2937", "#6B7280"
FARBE = {  # (Fuellung, Rand)
    "vz": ("#FDE6C8", "#D97706"),
    "fuell": ("#E6DCFB", "#7C3AED"),
    "normal": ("#DCE8FF", "#2563EB"),
    "mini": ("#D5F2E3", "#059669"),
    "leer": ("url(#schraffur)", "#6B7280"),
}

W, X0 = 535.28, 84.0
VZ, H = 38.0, 137.0   # Breite Vorzeichenfeld, Breite einer Halbzelle
out = []


def t(x, y, s, size=7.5, fill=INK, bold=False, anchor="start"):
    out.append(f'<text x="{x:.2f}" y="{y:.2f}" font-family="{FONT}" font-size="{size}" fill="{fill}"'
               f'{" font-weight=\"bold\"" if bold else ""} text-anchor="{anchor}">{s}</text>')


def box(x, y, w, h, art, text=None, size=7.0, sw=1.2, text2=None):
    f, r = FARBE[art]
    out.append(f'<rect x="{x:.2f}" y="{y:.2f}" width="{w:.2f}" height="{h:.2f}" fill="{f}" stroke="{r}" stroke-width="{sw}"/>')
    if text:
        ym = y + h / 2 + (-1.5 if text2 else 2.6)
        t(x + w / 2, ym, text, size, INK, True, "middle")
        if text2:
            t(x + w / 2, ym + 9.5, text2, 6.3, GRAU, False, "middle")


def klammer(x1, x2, y, art, text, unten=True):
    r = FARBE[art][1]
    d = 4.0 if unten else -4.0
    out.append(f'<path d="M{x1+1:.2f},{y:.2f} L{x1+1:.2f},{y+d:.2f} L{x2-1:.2f},{y+d:.2f} L{x2-1:.2f},{y:.2f}" fill="none" stroke="{r}" stroke-width="1.4"/>')
    t((x1 + x2) / 2, y + (d + 9.5 if unten else d - 3.5), text, 7.2, r, True, "middle")


# Spalten des AC (zusammenhängend, von hoch nach niedrig)
xv = X0
xf = xv + VZ
xn1 = xf + H
xn2 = xn1 + H
xend = xn2 + H

hoehe = 288.0
out.append(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W:.2f}pt" height="{hoehe:.2f}pt" viewBox="0 0 {W:.2f} {hoehe:.2f}">')
out.append('<title>Pseudoakkumulator AC: Füllwort, Miniwort und Normalwort in Halbwort-Einteilung</title>')
out.append('<desc>Die Zellen 7607 (Vorzeichen), 7612 (höherwertiger Teil) und 7610 (32 Bit) als zusammenhängender Akkumulator; jede Zelle in zwei Halbworte geteilt</desc>')
out.append('<defs><pattern id="schraffur" width="4" height="4" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">'
           '<rect width="4" height="4" fill="#F3F4F6"/><line x1="0" y1="0" x2="0" y2="4" stroke="#D1D5DB" stroke-width="1"/></pattern></defs>')
out.append(f'<rect width="{W:.2f}" height="{hoehe:.2f}" fill="#FFFFFF"/>')
t(0, 10.5, "Pseudoakkumulator AC: Füllwort, Miniwort und Normalwort in Halbwort-Einteilung", 9.5, INK, True)
t(0, 21.0, "Zellen 7607, 7612 und 7610 bilden zusammen den AC; jede Zelle hat ein oberes (Füllwort-)Halbwort und ein unteres (Miniwort-)Halbwort", 6.8, GRAU)

# ---- Zeile 1: Hauptspeicherzelle (zum Vergleich) ----
y1 = 46.0
t(0, y1 + 11.5, "Hauptspeicher", 8.0, INK, True)
t(0, y1 + 21.5, "eine Zelle", 6.8, GRAU)
box(xv, y1, VZ, 22, "vz", "Vz")
box(xf, y1, H, 22, "fuell", "Füllwort")
box(xn1, y1, H, 22, "mini", "Miniwort (mit Vz)")
t(xn1, y1 + 33, "Normalwort der Zelle = beide Halbworte (Vz in z₀)", 6.8, GRAU)

# ---- Zeile 2: AC zusammenhängend ----
y2 = 130.0
# Zellenkopf über dem AC
t(0, y2 + 15.5, "Pseudo-", 8.0, INK, True)
t(0, y2 + 25.5, "akkumulator AC", 8.0, INK, True)
t(xv + VZ / 2, y2 - 14, "7607", 7.6, INK, True, "middle")
t(xv + VZ / 2, y2 - 5, "nur z₀", 6.4, GRAU, False, "middle")
out.append(f'<line x1="{xv:.2f}" y1="{y2-1:.2f}" x2="{xv+VZ:.2f}" y2="{y2-1:.2f}" stroke="{GRAU}" stroke-width="0.8"/>')
t((xf + H / 2), y2 - 14, "7612", 7.6, INK, True, "middle")
t((xf + H / 2), y2 - 5, "höherwertige Bit", 6.4, GRAU, False, "middle")
out.append(f'<line x1="{xf:.2f}" y1="{y2-1:.2f}" x2="{xf+H:.2f}" y2="{y2-1:.2f}" stroke="{GRAU}" stroke-width="0.8"/>')
t(xn1 + H, y2 - 14, "7610", 7.6, INK, True, "middle")
t(xn1 + H, y2 - 5, "32 Bit", 6.4, GRAU, False, "middle")
out.append(f'<line x1="{xn1:.2f}" y1="{y2-1:.2f}" x2="{xend:.2f}" y2="{y2-1:.2f}" stroke="{GRAU}" stroke-width="0.8"/>')

box(xv, y2, VZ, 30, "vz", "Vz")
box(xf, y2, H, 30, "fuell", "Füllwort", 7.0, 1.2, "Gewicht 2⁴³ … 2³²")
box(xn1, y2, H, 30, "normal", "obere Hälfte", 7.0, 1.2, "Gewicht 2³¹ … 2²⁰")
box(xn2, y2, H, 30, "normal", "untere Hälfte (Miniwort)", 7.0, 1.2, "Gewicht 2¹⁹ … 2⁰")

# Klammern: Rolle der Teile
yk = y2 + 30
klammer(xv, xv + VZ, yk, "vz", "Vz")
klammer(xf, xf + H, yk, "fuell", "Füllwort")
klammer(xn2, xend, yk, "mini", "Miniwort")
klammer(xn1, xend, yk + 26, "normal", "Normalwort (7610, 32 Bit)")
klammer(xf, xend, yk + 52, "fuell", "Doppelwort = Füllwort · 2³² + Normalwort (44 Bit)")

# Notiz
N = [
    "Das Vorzeichen des AC steht in z₀ von 7607 (sonst ist 7607 nicht belegt); das Füllwort hat kein Vorzeichen (nur positiv).",
    "Das Miniwort ist das untere Halbwort von 7610; das Normalwort umfasst beide Halbworte von 7610. Das untere Halbwort von 7612",
    "gehört nicht zum AC (in der Quelle nicht beschrieben). Die Gewichte stehen nur zur Orientierung, die Einteilung ist halbwortweise.",
]
for i, z in enumerate(N):
    t(0, 252 + 10 * i, z, 6.8, INK)
out.append('</svg>')

os.makedirs(ZIEL, exist_ok=True)
svg = os.path.join(ZIEL, NAME + ".svg")
png = os.path.join(ZIEL, NAME + ".png")
with open(svg, "w", encoding="utf-8") as f:
    f.write("\n".join(out) + "\n")
print("geschrieben:", svg)
if shutil.which("rsvg-convert"):
    subprocess.run(["rsvg-convert", "-d", "288", "-p", "288", "-o", png, svg], check=True)
    try:  # Aufloesung 288 dpi in den Kopf schreiben (pdflib.bild rechnet daraus die Druckgroesse)
        from PIL import Image
        Image.open(png).save(png, dpi=(288, 288))
    except ImportError:
        pass
    print("geschrieben:", png)
else:
    print("rsvg-convert fehlt: PNG nicht erzeugt (SVG ist maßgeblich)", file=sys.stderr)
    sys.exit(1)
