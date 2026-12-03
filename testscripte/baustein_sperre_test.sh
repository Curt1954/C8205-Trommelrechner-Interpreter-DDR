#!/bin/bash
# baustein_sperre_test.sh - Version 0.01-001
# Prueft den Assembler-Schalter --BAUSTEIN (c82ass ab 1.04-022, Assemblerdokumentation 3.1g): Sperrlistenpruefung
# fuer BIS-Bausteine. Die Proben liegen in testscripte/baustein_sperre/. Aufruf (von ueberall): bash testscripte/baustein_sperre_test.sh
# Rueckgabe: 0 = alle Proben wie erwartet, 1 = Abweichung, 2 = Assembler-Binary fehlt.
HIER=$(cd "$(dirname "$0")" && pwd); ROOT=$(cd "$HIER/.." && pwd)
BIN="$ROOT/Assembler/_Linux/c82ass"
[ -x "$BIN" ] || { echo "Assembler-Binary fehlt: $BIN" >&2; exit 2; }
export LC_ALL=C.UTF-8
TMP=$(mktemp -d); trap 'rm -rf "$TMP"' EXIT
cp "$HIER"/baustein_sperre/* "$TMP/"; cp "$ROOT/Assembler/Sourcecode/c82ass.opsym" "$TMP/" 2>/dev/null
fehl=0
# probe <asm> <erwarteter rc> <Muster in der Ausgabe oder -> <Schalter...>
probe() {
    local asm=$1 rc=$2 muster=$3; shift 3
    ( cd "$ROOT/Assembler" && "$BIN" -p "$TMP" -s "$asm" --no-color "$@" ) > "$TMP/aus.txt" 2>&1; local r=$?
    local ok=1
    [ "$r" = "$rc" ] || ok=0
    if [ "$muster" != "-" ] && ! grep -q -- "$muster" "$TMP/aus.txt"; then ok=0; fi
    if [ "$ok" = 1 ]; then echo "OK    $asm $* (rc $r)"; else echo "FEHLER $asm $* : rc $r statt $rc, Muster '$muster'"; fehl=1; fi
}
probe bst_schreib.asm   0  -                                   # ohne Schalter: keine Pruefung
probe bst_schreib.asm  16 "beschreibt die gesperrte Zelle 7717 (RA)"  --BAUSTEIN
probe bst_lesen.asm     0  -                                   --BAUSTEIN   # Lesen und freie Zelle schreiben
probe bst_lesen.asm    16 "gesperrte Zelle 7731"               --BAUSTEIN="$TMP/sperre_7731.txt"
probe bst_schreib.asm   0  -                                   --BAUSTEIN="$TMP/sperre_0017.txt"   # RA nicht in dieser Liste
probe bst_belegung.asm  0  -                                   --BAUSTEIN   # Zelle 0017 gehoert nicht zur eingebauten Liste
probe bst_belegung.asm 16 "belegt die gesperrte Zelle 0017"    --BAUSTEIN="$TMP/sperre_0017.txt"
probe bst_lesen.asm    16 "nicht lesbar"                       --BAUSTEIN=/gibt/es/nicht.txt
[ $fehl = 0 ] && echo "baustein_sperre_test: alle Proben wie erwartet" || echo "baustein_sperre_test: ABWEICHUNG"
exit $fehl
