#!/bin/bash
# bis_zwei_baender_laden_und_starten.sh -- laedt ein UP-Band und ein Hauptband, das die UP ueber die 2. Leitadresse aufruft, ueber das BIS-Minimalprogramm und startet das Hauptband (TEST-Modus).
# Testzweck: zeigt, dass ein Hauptprogramm mit Vorsatz 2 (Kennzeichen K1K2=02) beim Laden die 2. Leitadresse des UP-Bandes bekommt und die UP richtig anspringt.
# Aufruf (von ueberall):
#   bash testscripte/bis_zwei_baender_laden_und_starten.sh <up.obj> <up_la> <haupt.obj> <haupt_la> <relstart> [BZ=WERT] [K0=datei] [SWSOLL=datei] [TASTEN="..."] [AAAA=WERT ...]
#
#   <up.obj>        Band der UP (endet selbst mit /; dieses / bleibt: es beendet das erste Lesen)
#   <up_la>         Lage der UP, vierstellig oktal, z. B. 3000 (Vorspann 21 3000 .); wird fuer das Hauptband die 2. Leitadresse (22 3000 .)
#   <haupt.obj>     Band des Hauptprogramms (mit ;#SYMFILE2=<UP>.sym und Vorsatz 2 assembliert; das abschliessende / wird entfernt)
#   <haupt_la>      Lage des Hauptprogramms, vierstellig oktal, z. B. 2000 (Vorspann 21 2000 .)
#   <relstart>      relative Startadresse im Hauptband, oktal (z. B. 0000); Startbefehl 1 0 <haupt_la + relstart> 000 .
#   BZ=WERT         erwarteter Befehlszaehler am Ende (oktal; Halt-Befehl plus 1), Vorgabe: nur US=1 pruefen
#   K0=datei        K0-Eingabedatei (ein Zeichen je Zeile, Pfad ab Projektstamm), Tastenfolge dann mit SW=1
#   SWSOLL=datei    Sollausgabe des Schreibwerks (Vergleich mit --pruefe-sw-ausgabe, Pfad ab Projektstamm)
#   TASTEN="..."    Tastenfolge nach dem Laden, Vorgabe "H M+ E M- R" (mit K0=: "H SW=1 M+ E M- R")
#   AAAA=WERT       erwartete Zelle, Adresse 4 und Wert 11 Oktalziffern (vorher von Hand herleiten)
#
# Ablauf: wie bis_band_laden_und_starten.sh (Nulltrommel mit KEP, BIS laden), dann Band = 21<up_la>. + UP-Band mit / + 21<haupt_la>. 22<up_la>. + Hauptband ohne /
#         + Startbefehl mit /; der Lader bei 1000 ruft kz_eingabe zweimal (030 4600, 025 0263, 025 0263, 020 0): das erste Lesen endet am / des UP-Bandes.
# Alles Zwischenergebnis liegt in einem Temp-Ordner (BAND_BEHALTEN=1 behaelt ihn und nennt ihn).
# Rueckgabe: wie der Interpreter (0 Test wahr, 6 falsch, 8 Laufzeitfehler, 2 Aufruf falsch).
# Umgebung: LC_ALL=C.UTF-8; Python 3; kein Netz noetig.

export LC_ALL=C.UTF-8
BASIS="$(cd "$(dirname "${BASH_SOURCE[0]:-$0}")/.." && pwd)" || exit 2   # Projektstamm: eine Ebene ueber testscripte/

if [ $# -lt 5 ]; then
    sed -n '2,23p' "${BASH_SOURCE[0]:-$0}" | sed 's/^# \{0,1\}//'
    exit 2
fi
UP="$(cd "$(dirname "$1")" && pwd)/$(basename "$1")"
ULA="$2"
HAUPT="$(cd "$(dirname "$3")" && pwd)/$(basename "$3")"
HLA="$4"
REL="$5"
shift 5
[ -f "$UP" ] || { echo "Fehler: UP-Band $UP fehlt."; exit 2; }
[ -f "$HAUPT" ] || { echo "Fehler: Hauptband $HAUPT fehlt."; exit 2; }
case "$ULA$HLA$REL" in *[!0-7]*) echo "Fehler: Adressen nur oktal (0 bis 7)."; exit 2;; esac
[ ${#ULA} -eq 4 ] && [ ${#HLA} -eq 4 ] || { echo "Fehler: Leitadressen vierstellig angeben (z. B. 3000, 2000)."; exit 2; }
ST="$(printf '%04o' $((8#$HLA + 8#$REL)))"

BZSOLL=""; K0=""; SWSOLL=""; TASTEN=""
ZELLEN=()
for a in "$@"; do
    case "$a" in
        BZ=*) BZSOLL="${a#BZ=}";;
        K0=*) K0="${a#K0=}";;
        SWSOLL=*) SWSOLL="${a#SWSOLL=}";;
        TASTEN=*) TASTEN="${a#TASTEN=}";;
        [0-7][0-7][0-7][0-7]=*) ZELLEN+=("$a");;
        *) echo "Fehler: Argument '$a' nicht verstanden (BZ=, K0=, SWSOLL=, TASTEN= oder AAAA=WERT)."; exit 2;;
    esac
done
[ -z "$TASTEN" ] && { if [ -n "$K0" ]; then TASTEN="H SW=1 M+ E M- R"; else TASTEN="H M+ E M- R"; fi; }

T="$(mktemp -d)" || exit 2
if [ -z "$BAND_BEHALTEN" ]; then trap 'rm -rf "$T"' EXIT; fi

# 1. BIS-Minimalprogramm in einem Temp-Ordner assemblieren (die Quelle im Projekt bleibt unberuehrt)
mkdir "$T/bis" && cp "$BASIS/Assembler/Claude/BIS-Minimalprogramm/BIS-Minimalprogramm.asm" "$T/bis/" || exit 2
( cd "$BASIS/Assembler" && ./c82ass.sh -p "$T/bis" -s BIS-Minimalprogramm.asm --no-color -t "$T/bis.test" >"$T/asm.log" 2>&1 ) \
    || { echo "Fehler: BIS-Minimalprogramm nicht assemblierbar, siehe $T/asm.log"; BAND_BEHALTEN=1; exit 2; }

# 2. Nulltrommel, darauf das BIS (nur laden, nicht ausfuehren)
python3 -I "$BASIS/testscripte/erzeuge_leere_trommel.py" --kep --aus "$T/trommel.txt" >/dev/null || exit 2
( cd "$BASIS" && python3 -I c8205_interp.py --MODUS=TEST --LOADONLY --trommel "$T/trommel.txt" "$T/bis.test" >"$T/load.log" 2>&1 ) \
    || { echo "Fehler: BIS nicht ladbar, siehe $T/load.log"; BAND_BEHALTEN=1; exit 2; }

# 3. Band: Vorspann UP + UP-Band (mit /) + Vorspann Haupt (1. und 2. Leitadresse) + Hauptband ohne das abschliessende / + Startbefehl mit /
UM="$BASIS/Hilfsprogramme/c8205_lochstreifen_umwandlung.py"
printf '21%s.' "$ULA" > "$T/pre1.text"
printf '21%s.22%s.' "$HLA" "$ULA" > "$T/pre2.text"
printf '10%s000./' "$ST" > "$T/post.text"
for t in pre1 pre2 post; do
    python3 -I "$UM" --ls-leser "$T/$t.text" --ls-stanzer "$T/$t.txt" --in-bin >/dev/null || exit 2
done
if [ "$(tail -n 1 "$HAUPT")" = "01100001" ]; then     # 01100001 ist das Zeichen /
    head -n -1 "$HAUPT" > "$T/haupt.txt"
else
    cp "$HAUPT" "$T/haupt.txt"
fi
cat "$T/pre1.txt" "$UP" "$T/pre2.txt" "$T/haupt.txt" "$T/post.txt" > "$T/band.txt"

# 4. Testdatei mit dem Lader bei 1000 (zwei Aufrufe von kz_eingabe)
{
    echo "Trommeldatei:"
    echo "#TROMMEL=KEEP"
    echo "#BZ=0777                      # Start bei 1000: die Tastenfolge H M+ E M- R zaehlt BZ um 1 weiter"
    echo "--leser1 $T/band.txt"
    [ -n "$K0" ] && echo "--k0 datei=$K0"
    [ -n "$K0" ] && echo "--sw-ausgabe $T/sw_ausgabe"
    echo "1000: 00004600030 # 030 04600 ; K1 anwaehlen"
    echo "1001: 00000263025 # 025 kz_eingabe ; BIS: UP-Band lesen, das / am Bandende kehrt zurueck"
    echo "1002: 00000263025 # 025 kz_eingabe ; BIS: Hauptband lesen, der Startbefehl verlaesst das BIS"
    echo "1003: 00000000020 # 020 0 ; Halt, falls kein Start erfolgte"
    echo "Tastenfolge:"
    echo "$TASTEN"
    echo "Pruefungen:"
    echo "${BZSOLL:+BZ=$BZSOLL }US=1"
    for z in "${ZELLEN[@]}"; do echo "${z%%=*}: ${z#*=}   # erwartet"; done
    [ -n "$SWSOLL" ] && echo "--pruefe-sw-ausgabe $SWSOLL"
} > "$T/lader.test"

echo "Baender: 21$ULA. + $(basename "$UP") + 21$HLA. 22$ULA. + $(basename "$HAUPT") + Start 10${ST}000./"
( cd "$BASIS" && python3 -I c8205_interp.py --MODUS=TEST --trommel "$T/trommel.txt" "$T/lader.test" 2>&1 | tail -n 12 )
RC=${PIPESTATUS[0]}
[ -n "$BAND_BEHALTEN" ] && echo "Temp-Ordner behalten: $T"
exit "$RC"
