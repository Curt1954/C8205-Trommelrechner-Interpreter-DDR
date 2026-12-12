#!/bin/bash
# gk_ausgabe_getrennt_test.sh -- Testzweck: zeigt, dass das Hauptprogramm gk_ausgabe_haupt die UP aus gk_ausgabe.asm ueber die 2. Leitadresse aufruft und dieselben 11 Zahlen druckt wie das Kombi-Band gk_ausgabe_test.
# Aufruf (von ueberall): bash testscripte/gk_ausgabe_getrennt_test.sh          Rueckgabe wie der Interpreter: 0 = Test wahr
# Ablauf: UP (gk_ausgabe.asm) und Hauptprogramm (gk_ausgabe_haupt.asm, ;#SYMFILE2=gk_ausgabe.sym) assemblieren (Reihenfolge wichtig), dann beide Baender ueber das BIS laden:
#         UP ab 3000 (21 3000 .), Hauptprogramm ab 2000 (21 2000 . 22 3000 .), Start 10 2000 000 ., K0-Eingabe und Sollausgabe wie Tests/gk_ausgabe_test.test.
# Umgebung: LC_ALL=C.UTF-8; Python 3.

export LC_ALL=C.UTF-8
BASIS="$(cd "$(dirname "${BASH_SOURCE[0]:-$0}")/.." && pwd)" || exit 2   # Projektstamm
if [ "$1" = "-h" ] || [ "$1" = "--help" ]; then sed -n '2,6p' "${BASH_SOURCE[0]:-$0}" | sed 's/^# \{0,1\}//'; exit 0; fi

P="$BASIS/Assembler/Projekt_Gleitkomma"
T="$(mktemp -d)" || exit 2          # Temp-Ordner: der Projektordner bleibt frei von .obj, .sym, .test und .dmp
if [ -z "$BAND_BEHALTEN" ]; then trap 'rm -rf "$T"' EXIT; fi
cp "$P/gk_ausgabe.asm" "$P/gk_ausgabe_haupt.asm" "$T/" || exit 2
for n in gk_ausgabe gk_ausgabe_haupt; do     # erst die UP (erzeugt gk_ausgabe.sym), dann das Hauptprogramm (liest ;#SYMFILE2=gk_ausgabe.sym aus demselben Ordner)
    ( cd "$BASIS/Assembler" && ./c82ass.sh -p "$T" -s "$n.asm" --no-color -t "$T/$n.test" >"$T/$n.asm.log" 2>&1 ) \
        || { echo "Fehler: $n.asm nicht assemblierbar (rc 16), siehe $T/$n.asm.log"; BAND_BEHALTEN=1; exit 2; }
done
bash "$BASIS/testscripte/bis_zwei_baender_laden_und_starten.sh" \
    "$T/gk_ausgabe.obj" 3000 "$T/gk_ausgabe_haupt.obj" 2000 0000 \
    K0=Test-virtuelleGeraete/T-SW-Eingabe/gk_ausgabe.txt SWSOLL=Test-Ergebnisvergleiche/gk_ausgabe-sw-ausgabe.txt
RC=$?
[ -n "$BAND_BEHALTEN" ] && echo "Temp-Ordner behalten: $T"
exit "$RC"
