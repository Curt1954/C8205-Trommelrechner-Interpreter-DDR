#!/bin/bash
# Version 1.00-001
# qliste_proben.sh - Proben zur Quellliste (--QLISTE): die Fehlerfaelle B1 bis B6 und die Proben zu langem Text und Namenskollision.
#   Die Proben liegen in Regressionstest/qliste/ (je Probe <name>.asm), die Sollwerte in qliste/erwartung.txt.
#   B7 (keine .qlst nach einem Fehler in Pass 3) ist ein Negativtest: negativ/qliste_fehler_pass3.erwartet.
#
#   Regressionstest/qliste_proben.sh                  alle Proben pruefen
#   Regressionstest/qliste_proben.sh --binary PFAD    anderes Binary als _Linux/c82ass pruefen
#   Regressionstest/qliste_proben.sh -v               je Probe eine Zeile "OK <name> ..." ausgeben
#
# Je Probe: Original mit --QLISTE assemblieren (Rueckgabecode 0, .qlst vorhanden, keine .qlst-Zeile ueber 250 Bytes), die .qlst mit --no-opt
# assemblieren (Rueckgabecode 0), das Speicherbild beider Laeufe vergleichen und, wenn die Erwartung "speicher+obj" lautet, auch die .obj.
# Die Proben liegen im Bestand nicht vor (die Programme unter Assembler/ pruefen testscripte/qliste_pruefen.sh --alle und pruefe_alles.sh Schritt 4);
# ohne diese Proben bliebe ein erneuter Fehler der .qlst in den Faellen B1 bis B6 unbemerkt.
# Rueckgabe: 0 = alle Proben in Ordnung, 1 = Abweichung, 2 = Aufruf oder Umgebung falsch.
# Gearbeitet wird in einem temporaeren Verzeichnis; im Projekt entstehen keine Dateien.

export LC_ALL=C.UTF-8
HIER=$(cd "$(dirname "$0")" && pwd)
ASM=$(cd "$HIER/.." && pwd)
BIN="$ASM/_Linux/c82ass"
PROBEN="$HIER/qliste"
VERBOSE=0
while [ $# -gt 0 ]; do
    case "$1" in
        --binary) shift; [ -n "$1" ] || { echo "qliste_proben: --binary erwartet einen Pfad" >&2; exit 2; }
                  d=$(cd "$(dirname "$1")" 2>/dev/null && pwd) || { echo "qliste_proben: Verzeichnis von $1 fehlt" >&2; exit 2; }
                  BIN="$d/$(basename "$1")" ;;
        -v)       VERBOSE=1 ;;
        -h|--help) sed -n '2,16p' "$0"; exit 0 ;;
        *)        echo "Unbekannte Option: $1" >&2; exit 2 ;;
    esac
    shift
done
[ -x "$BIN" ] || { echo "qliste_proben: $BIN fehlt" >&2; exit 2; }
[ -f "$PROBEN/erwartung.txt" ] || { echo "qliste_proben: $PROBEN/erwartung.txt fehlt" >&2; exit 2; }
TMP=$(mktemp -d) || exit 2
trap 'rm -rf "$TMP"' EXIT
MAKROS="$ASM/c82ass.makros"; [ -f "$MAKROS" ] || MAKROS="$ASM/Sourcecode/c82ass.makros"
OPSYMTAB="$ASM/c82ass.opsym"; [ -f "$OPSYMTAB" ] || OPSYMTAB="$ASM/Sourcecode/c82ass.opsym"
cp "$MAKROS" "$TMP/" 2>/dev/null; cp "$OPSYMTAB" "$TMP/" 2>/dev/null

# Speicherbild einer .test-Datei: je Adresse "AAAA WERT", sortiert (wie testscripte/qliste_pruefen.sh)
speicherbild() { sed '/^Tastenfolge:/,$d' "$1" | grep -aE '^[0-7]{4}: [0-7]{11}' | sed -E 's/^([0-7]{4}): ([0-7]{11}).*/\1 \2/' | sort; }

n=0; bad=0
while read -r name erw rest; do
    case "$name" in ''|'#'*) continue ;; esac
    n=$((n+1))
    meld=""
    o="$TMP/o_$name"; q="$TMP/q_$name"; mkdir -p "$o" "$q"
    if [ ! -f "$PROBEN/$name.asm" ]; then
        echo "QLISTE-PROBE $name: $name.asm fehlt in qliste/"; bad=$((bad+1)); continue
    fi
    case "$erw" in speicher|speicher+obj) ;; *) echo "QLISTE-PROBE $name: unbekannte Erwartung '$erw' in erwartung.txt"; bad=$((bad+1)); continue ;; esac
    cp "$PROBEN/$name.asm" "$o/"
    ( cd "$TMP" && "$BIN" -p "o_$name" -s "$name.asm" --QLISTE --no-color > "$o/ausgabe.txt" 2>&1 < /dev/null ); rc1=$?
    if [ $rc1 -ne 0 ]; then
        meld="$meld Original mit --QLISTE: Rueckgabecode $rc1 statt 0;"
    elif [ ! -f "$o/$name.qlst" ]; then
        meld="$meld keine .qlst erzeugt;"
    else
        zl=$(LC_ALL=C awk 'length($0) > 250 { n++ } END { print n+0 }' "$o/$name.qlst")
        [ "$zl" -eq 0 ] || meld="$meld $zl Zeile(n) der .qlst laenger als 250 Bytes;"
        cp "$o/$name.qlst" "$q/q.asm"
        ( cd "$TMP" && "$BIN" -p "q_$name" -s q.asm --no-opt --no-color > "$q/ausgabe.txt" 2>&1 < /dev/null ); rc2=$?
        if [ $rc2 -ne 0 ]; then
            meld="$meld Neuassemblierung der .qlst: Rueckgabecode $rc2 statt 0;"
        else
            speicherbild "$o/$name.test" > "$o/s.txt"; speicherbild "$q/q.test" > "$q/s.txt"
            if [ ! -s "$o/s.txt" ]; then meld="$meld Speicherbild des Originals leer;"
            elif ! cmp -s "$o/s.txt" "$q/s.txt"; then
                meld="$meld Speicherbild verschieden ($(diff "$o/s.txt" "$q/s.txt" | grep -c '^[<>]') Zeilen);"
            fi
            if [ "$erw" = "speicher+obj" ] && ! cmp -s "$o/$name.obj" "$q/q.obj"; then
                meld="$meld .obj der .qlst nicht gleich der .obj des Originals;"
            fi
        fi
    fi
    if [ -n "$meld" ]; then echo "QLISTE-PROBE $name:$meld"; bad=$((bad+1))
    elif [ $VERBOSE = 1 ]; then echo "OK $name ($erw)"; fi
done < "$PROBEN/erwartung.txt"
# Proben ohne Sollwerte melden (sonst liefe eine neue Probe unbemerkt nie)
for f in "$PROBEN"/*.asm; do
    b=$(basename "$f" .asm)
    grep -qE "^$b[[:space:]]" "$PROBEN/erwartung.txt" || { echo "QLISTE-PROBE $b: keine Zeile in erwartung.txt"; bad=$((bad+1)); }
done
echo "qliste_proben: $n Proben geprueft, $bad mit Abweichung"
[ $bad -eq 0 ]
