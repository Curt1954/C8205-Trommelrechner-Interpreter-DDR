#!/bin/bash
# Version 1.00-041
# Vollstaendige Pruefung des Assemblers c82ass fuer Entwickler und CI (aus beliebigem Verzeichnis aufrufbar):
#   1. Uebersetzen mit -Wall -Wextra -Wshadow -Werror: der Quelltext muss ohne Warnung uebersetzen.
#   2. Regressionstest (alle nicht ausgenommenen Programme gegen Referenz und alle Negativtests; die aktuellen Zahlen stehen im neuesten Eintrag des Aenderungsprotokolls in LIESMICH.md) mit dem normalen Binary.
#   3. Dasselbe Binary-Paar mit AddressSanitizer + UBSan (inkl. Leak-Pruefung); jede Meldung ist ein Fehler.
#   4. Quellliste: testscripte/qliste_pruefen.sh --alle (Option --QLISTE: das Speicherbild der .qlst, mit --no-opt assembliert, muss dem des Originals
#      gleichen; rund 15 s ohne, mit Sanitizer-Binary laenger). Der Schritt nimmt das Sanitizer-Binary aus Schritt 3, wenn es gebaut wurde, sonst das normale;
#      Programme, die schon ohne --QLISTE mit Rueckgabecode 16 abbrechen, werden nur gezaehlt. Er arbeitet in einem temporaeren Verzeichnis.
#   5. Quellliste, Proben: Regressionstest/qliste_proben.sh (Proben in Regressionstest/qliste/, Sollwerte in qliste/erwartung.txt) mit demselben Binary wie
#      Schritt 4. Die Proben stellen die Fehlerfaelle B1 bis B6 der .qlst nach (start-Operand, LEITADRESSE, Zaehlerstand bei end, da auf die end-Marke,
#      Zeilenlaenge) und je eine Probe zu langem dt-Text und zu Marke JMP neben .JMP; im Bestand aus Schritt 4 kommen diese Faelle nicht vor.
#      B7 (keine .qlst nach einem Fehler in Pass 3) prueft der Negativtest negativ/qliste_fehler_pass3 in Schritt 2 und 3.
#
#   Regressionstest/pruefe_alles.sh            alles
#   Regressionstest/pruefe_alles.sh --ohne-asan   ohne Schritt 3 (z. B. wenn libasan fehlt)
#
# Rueckgabe: 0 = alles in Ordnung, sonst die Nummer des fehlgeschlagenen Schritts (1, 2, 3, 4, 5).
# Es entstehen nur Dateien in einem temporaeren Verzeichnis; im Projekt bleibt nichts liegen.

HIER=$(cd "$(dirname "$0")" && pwd)
ASM=$(cd "$HIER/.." && pwd)
SRC="$ASM/Sourcecode/ca82_protokoll.c $ASM/Sourcecode/ca82_standards.c $ASM/Sourcecode/ca82_symbole.c $ASM/Sourcecode/ca82_berichte.c $ASM/Sourcecode/ca82_makros.c $ASM/Sourcecode/ca82_zustand.c $ASM/Sourcecode/ca82_hilfen.c $ASM/Sourcecode/ca82_fehler.c $ASM/Sourcecode/ca82_quelle.c $ASM/Sourcecode/ca82_listing.c $ASM/Sourcecode/ca82_pass0.c $ASM/Sourcecode/ca82_pass1.c $ASM/Sourcecode/ca82_pass2.c $ASM/Sourcecode/ca82_opt.c $ASM/Sourcecode/ca82_ausdruck.c $ASM/Sourcecode/ca82_codierung.c $ASM/Sourcecode/ca82_pass3.c $ASM/Sourcecode/ca82_fluss.c $ASM/Sourcecode/ca82_testdatei.c $ASM/Sourcecode/ca82_qliste.c $ASM/Sourcecode/ca82_opsym.c $ASM/Sourcecode/ca82_main.c"
TMP=$(mktemp -d) || exit 1
trap 'rm -rf "$TMP"' EXIT
ASAN=1; [ "$1" = "--ohne-asan" ] && ASAN=0

echo "== 1. Uebersetzen mit -Werror"
gcc -O2 -Wall -Wextra -Wshadow -Werror -o "$TMP/c82ass" $SRC || { echo "FEHLER: Uebersetzung mit Warnungen oder Fehlern"; exit 1; }

echo "== 2. Regressionstest (normales Binary)"
"$HIER/regressionstest.sh" --binary "$TMP/c82ass" || { echo "FEHLER: Regressionstest"; exit 2; }

if [ $ASAN = 1 ]; then
    echo "== 3. Regressionstest unter AddressSanitizer/UBSan"
    gcc -O1 -g -fsanitize=address,undefined -fno-sanitize-recover=undefined -fno-omit-frame-pointer \
        -o "$TMP/c82ass_asan" $SRC || { echo "FEHLER: Uebersetzung mit Sanitizern"; exit 3; }
    ASAN_OPTIONS=detect_leaks=1:abort_on_error=0 "$HIER/regressionstest.sh" --binary "$TMP/c82ass_asan" \
        || { echo "FEHLER: Regressionstest unter Sanitizern"; exit 3; }
fi

QLISTE_PRUEFER="$ASM/../testscripte/qliste_pruefen.sh"
QBIN="$TMP/c82ass"; [ $ASAN = 1 ] && QBIN="$TMP/c82ass_asan"
echo "== 4. Quellliste (--QLISTE): Speicherbild der .qlst gegen das Original ($(basename "$QBIN"))"
[ -f "$QLISTE_PRUEFER" ] || { echo "FEHLER: $QLISTE_PRUEFER fehlt"; exit 4; }
ASAN_OPTIONS=detect_leaks=1:abort_on_error=0 bash "$QLISTE_PRUEFER" --binary "$QBIN" --alle \
    || { echo "FEHLER: Selbstpruefung der Quellliste"; exit 4; }

echo "== 5. Quellliste (--QLISTE): Proben zu den Fehlerfaellen B1 bis B6 ($(basename "$QBIN"))"
[ -f "$HIER/qliste_proben.sh" ] || { echo "FEHLER: $HIER/qliste_proben.sh fehlt"; exit 5; }
ASAN_OPTIONS=detect_leaks=1:abort_on_error=0 bash "$HIER/qliste_proben.sh" --binary "$QBIN" \
    || { echo "FEHLER: Proben der Quellliste"; exit 5; }
echo "ALLES IN ORDNUNG"
