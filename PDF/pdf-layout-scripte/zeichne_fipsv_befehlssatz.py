#!/usr/bin/env python3
# Zeichnet das Befehlsformat des FIPS-V-Pseudobefehlssatzes (Standardbefehle, Summenbefehle, Sonderbefehle) als Tabellen.
# Aufruf:  python3 PDF/pdf-layout-scripte/zeichne_fipsv_befehlssatz.py
# Ausgabe: markdown-dateien/abbildungen/C8205-Abb-FIPSV_Befehlssatz.svg und .png (PNG 288 dpi, nur mit rsvg-convert)
# Quelle:  Seitenabbild "I. Standardbefehle, II. Summenbefehle, III. Sonderbefehle (Auswahl)" (BIS-Dokument, Abschnitt 5).
# Der Text steht im SVG als Text und ist damit les- und durchsuchbar.
import os, shutil, subprocess, sys

ZIEL = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "markdown-dateien", "abbildungen")
NAME = "C8205-Abb-FIPSV_Befehlssatz"
FONT = "DejaVu Sans"
INK, GRAU, LINIE = "#1F2937", "#6B7280", "#9CA3AF"
KOPF, KOPFTEXT = "#2B3445", "#FFFFFF"
W = 535.28
SPALTEN = [("V", 24), ("S", 30), ("M", 24), ("I", 24), ("Adresse", 66), ("W", 24), ("T", 24), ("Op", 24)]
BED = W - sum(b for _, b in SPALTEN)
RH = 13.0
out = []


def t(x, y, s, size=7.0, fill=INK, bold=False, anchor="start"):
    s = s.replace("&", "&amp;").replace("<", "&lt;")
    out.append(f'<text x="{x:.2f}" y="{y:.2f}" font-family="{FONT}" font-size="{size}" fill="{fill}"'
               f'{" font-weight=\"bold\"" if bold else ""} text-anchor="{anchor}">{s}</text>')


def rect(x, y, w, h, fill="none", stroke=LINIE, sw=0.6):
    out.append(f'<rect x="{x:.2f}" y="{y:.2f}" width="{w:.2f}" height="{h:.2f}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>')


def tabelle(y0, titel, spaltenkopf, spalten, zeilen):
    """zeilen: Liste von Zeilen; Zelle = Text, (Text, Zeilenspanne) oder None (von darueberliegender Zelle ueberdeckt)."""
    t(0, y0 + 8.5, titel, 8.5, INK, True)
    y = y0 + 14
    xs = [0]
    for _, b in spalten:
        xs.append(xs[-1] + b)
    for i, (name, b) in enumerate(spalten):
        rect(xs[i], y, b, RH, KOPF, KOPF)
        t(xs[i] + b / 2, y + 9.2, spaltenkopf[i], 6.8, KOPFTEXT, True, "middle")
    y += RH
    for r, zeile in enumerate(zeilen):
        for c, z in enumerate(zeile):
            if z is None:
                continue
            text, span = z if isinstance(z, tuple) else (z, 1)
            links = c == len(spalten) - 1
            rect(xs[c], y + r * 0 + 0, spalten[c][1], RH * span, "#FFFFFF" if r % 2 == 0 else "#F3F4F6")
            if text:
                t(xs[c] + (3 if links else spalten[c][1] / 2), y + RH * span / 2 + 2.4, text, 6.8, INK, False,
                  "start" if links else "middle")
        y += RH
    return y


def kopf(spalten_namen):
    return spalten_namen


sp = [(n, b) for n, b in SPALTEN] + [("Befehl", BED)]
kopfI = ["V", "S", "M", "I", "Adresse", "W", "T", "Op", "Befehl"]

I = [
    ["", "", "", "", "", "", "", "0", "Leerbefehl"],
    ["", "", "", "", "", "", "", "1", "Addition"],
    ["", "", "", "", "", "", "", "2", "Subtraktion"],
    ["", "", "", "", "", "", "", "3", "Multiplikation"],
    ["", "", "", "", "", "", "", "4", "Division"],
    ["0", ("AW", 3), "", "", "", "", "T⁺", "5", "Eingabe Wort"],
    ["1", None, "", "", "", "2", "4", "5", "Eingabe Satz 1"],
    ["3", None, "", "", "", "2", "4", "5", "Eingabe Satz 3"],
    ["0", "", "", "", "", "W", "D", "6", "Ausgabe Wort"],
    ["1", "", "", "", "", "2", "D", "6", "Ausgabe Satz 1"],
    ["3", "", "", "", "", "2", "D", "6", "Ausgabe Satz 3"],
    ["2", "", "", "", "", "0", "0", "6", "Ausgabe Text"],
    ["H", "0", "", "", "", "A", "B", "7", "Sprung"],
]
II = [
    ["4", "0", "M⁺", "I", "Adresse", "2", "4", "1", "Summenbefehl Addition"],
    ["4", "0", "M⁺", "I", "Adresse", "2", "4", "2", "Summenbefehl Subtraktion"],
]
III = [
    ["0", "0", "M", "I", "Markierung", "4", "2", "0", "Stopp unbedingt"],
    ["0", "0", "M", "I", "Markierung", "4", "6", "0", "Stopp bedingt"],
    ["0", "0", "M", "I", "Adresse", "5", "4", "0", "Löschen Zelle"],
    ["0", "0", "M", "I", "Adresse", "7", "4", "0", "Löschen Spur"],
    ["0", "0", "M", "I", "Adresse", "4", "0", "7", "Sprung im Maschinenprogramm"],
    ["0", "0", "M", "I", "Adresse", "4", "2", "7", "UP-Sprung im Maschinenprogramm"],
    ["0", "0", "M", "I", "Schl.-Nr.", "4", "3", "6", "Ausgabe Zeichen"],
    ["2", "I⁺", "M", "I", "Adresse", "5", "1", "1", "⟨I⁺⟩ := ⟨a⟩"],
    ["2", "I⁺", "M", "I", "Adresse", "5", "4", "0", "⟨a⟩ := ⟨I⁺⟩"],
    ["2", "I⁺", "M", "I", "Adresse", "7", "1", "1", "⟨I⁺⟩ := Summe Spur"],
    ["2", "I⁺", "M", "I", "Adresse", "7", "1", "0", "⟨I⁺⟩ := Summe Spur + ⟨I⁺⟩"],
]

hoehe = 30 + (14 + RH * (1 + len(I))) + 14 + (14 + RH * (1 + len(II))) + 14 + (14 + RH * (1 + len(III))) + 40
out.append(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W:.2f}pt" height="{hoehe:.2f}pt" viewBox="0 0 {W:.2f} {hoehe:.2f}">')
out.append('<title>FIPS-V: Pseudobefehlssatz, Standardbefehle, Summenbefehle, Sonderbefehle (Auswahl)</title>')
out.append('<desc>Befehlsformat V S M I Adresse W T Op; Standardbefehle, Summenbefehle und Sonderbefehle (Auswahl) des FIPS-V</desc>')
out.append(f'<rect width="{W:.2f}" height="{hoehe:.2f}" fill="#FFFFFF"/>')
t(0, 10.5, "FIPS-V: Pseudobefehlssatz", 9.5, INK, True)
t(0, 21.0, "Befehlsformat V S M I Adresse W T Op; die Bedeutung der Teile steht in den Tabellen zu den Befehlsteilen", 6.8, GRAU)
y = 30.0
y = tabelle(y, "I. Standardbefehle", kopfI, sp, I) + 14
y = tabelle(y, "II. Summenbefehle", kopfI, sp, II) + 14
y = tabelle(y, "III. Sonderbefehle (Auswahl)", kopfI, sp, III) + 10
t(0, y + 6, "Leere Felder: nicht festgelegt bzw. aus den Befehlsteilen zu bilden. AW: Anwahl vor Eingabe und Ausgabe (gilt für die drei Eingabezeilen).", 6.5, GRAU)
out.append('</svg>')

os.makedirs(ZIEL, exist_ok=True)
svg = os.path.join(ZIEL, NAME + ".svg")
png = os.path.join(ZIEL, NAME + ".png")
with open(svg, "w", encoding="utf-8") as f:
    f.write("\n".join(out) + "\n")
print("geschrieben:", svg)
if shutil.which("rsvg-convert"):
    subprocess.run(["rsvg-convert", "-d", "288", "-p", "288", "-o", png, svg], check=True)
    try:
        from PIL import Image
        Image.open(png).save(png, dpi=(288, 288))
    except ImportError:
        pass
    print("geschrieben:", png)
else:
    print("rsvg-convert fehlt: PNG nicht erzeugt (SVG ist maßgeblich)", file=sys.stderr)
    sys.exit(1)
