#!/bin/bash
# einmal_vergleich.sh -- Beweist, dass das Makro GK_MATH (c82ass.makros) jeden Teil nur einmal erzeugt:
# Je Paar <n>.asm (mit Wiederholungsaufrufen) und <n>_ref.asm (ohne) muessen Objektdatei bitgleich und die
# Symboltabelle gleich (ohne die Kennung der internen ML-Labels) sein. Danach laufen die drei Tests <n> mit asm_und_test.sh (Rechenergebnisse und Halt).
# Aufruf (von ueberall): bash Assembler/Claude/gk_math_einmal/einmal_vergleich.sh ; Rueckgabecode 0 = alles in Ordnung.
export LC_ALL=C.UTF-8
hier="$(cd "$(dirname "$0")" && pwd)"
asm="$(cd "$hier/../.." && pwd)"
rc=0
cd "$asm" || exit 3
# Symbolvergleich ohne die 3-Buchstaben-Kennung der internen Makro-Labels (ML0001<xyz>): sie haengt von der Zahl der Makroaufrufe ab (jeder Aufruf erhaelt eigene Labels),
# nicht vom erzeugten Code; die Objektdateien muessen bitgleich sein, die uebrigen Symbole und die Adressen der ML-Symbole (sortiert) ebenfalls.
norm() { sed -E 's/^ML[0-9]{4}[A-Z]{3},/ML,/' "$1" | sort; }
for n in einmal_mix einmal_sub einmal_add; do
    for v in "$n" "${n}_ref"; do
        ./c82ass.sh -p Claude/gk_math_einmal -s "$v.asm" --no-color > "/tmp/$v.asslog" 2>&1 || { echo "FEHLER: $v.asm assembliert nicht (siehe /tmp/$v.asslog)"; rc=1; }
    done
    if cmp -s "$hier/$n.obj" "$hier/${n}_ref.obj" && [ "$(norm "$hier/$n.sym")" = "$(norm "$hier/${n}_ref.sym")" ]; then
        echo "OK:     $n  gleich $n""_ref (Objekt und Symbole): die Wiederholungen erzeugen nichts"
    else
        echo "ABWEICHUNG: $n unterscheidet sich von ${n}_ref (Code doppelt erzeugt?)"; rc=1
    fi
done
for n in einmal_mix einmal_sub einmal_add; do
    ./asm_und_test.sh Claude/gk_math_einmal "$n" 2>&1 | grep -E '^(Test wahr|Test falsch|Ende:)' | sed "s/^/$n: /"
    [ "${PIPESTATUS[0]}" -eq 0 ] || rc=1
done
exit $rc
