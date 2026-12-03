#!/bin/bash
# zt_tests.sh - Tests der Zusatztrommeln (Schalter --C8205Z) in C8205Z/Tests_Z/ ausfuehren.
# Aufruf: bash C8205Z/Tests_Z/zt_tests.sh        (laeuft von ueberall; wechselt in den Projektstamm)
# Erwartet: zt-001 und zt-002 rc 0 (Test wahr), zt-003 rc 8 (Stub: Ausgabe-Halt ohne Anwahl);
# zt-004 rc 0 (ZT-Zellen-Pruefung wahr, #ZTROMMEL=LEER), zt-005 rc 6 (eine ZT-Zelle falsch), zt-006 rc 16 (Formfehler in den ZT-Zeilen),
# zt-007 OHNE --C8205Z rc 0 (ZT-Marken und ZT-Zeilen, auch fehlerhafte, kommentarlos ignoriert).
# Danach zt_repo_test.py (Python-Hilfsprogramm zt_repo.py gegen das Format, rund 80 Pruefungen, Ausgabe "Test wahr", rc 0).
# Die ZT-Dateien liegen in einem Wegwerf-Ordner, nicht in Trommel/ZT/.
export LC_ALL=C.UTF-8
cd "$(dirname "${BASH_SOURCE[0]}")/../.." || exit 1
ZTV=$(mktemp -d)
fehler=0
for t in zt-001_hin_zurueck:0 zt-002_zwei_trommeln:0 zt-003_ohne_anwahl:8 zt-004_zt_zellenpruefung:0 zt-005_zt_zellenpruefung_falsch:6 zt-006_zt_zellenpruefung_form:16; do
    n=${t%%:*}; soll=${t##*:}
    python3 -I c8205_interp.py --MODUS=TEST --NO-TERMOUT --C8205Z="$ZTV" --out "$ZTV/prot" "C8205Z/Tests_Z/$n.test" >/dev/null 2>&1
    rc=$?
    if [ "$rc" -eq "$soll" ]; then echo "$n: rc=$rc ok"; else echo "$n: rc=$rc, erwartet $soll  FEHLER"; fehler=1; fi
done
python3 -I c8205_interp.py --MODUS=TEST --NO-TERMOUT --out "$ZTV/prot" "C8205Z/Tests_Z/zt-007_zt_ohne_schalter.test" >/dev/null 2>&1
rc=$?
if [ "$rc" -eq 0 ]; then echo "zt-007_zt_ohne_schalter: rc=$rc ok"; else echo "zt-007_zt_ohne_schalter: rc=$rc, erwartet 0  FEHLER"; fehler=1; fi
rm -rf "$ZTV"
python3 -I C8205Z/Tests_Z/zt_repo_test.py >"$ZTV.repo.log" 2>&1
rc=$?
if [ "$rc" -eq 0 ]; then echo "zt_repo_test: rc=0 ok ($(tail -2 "$ZTV.repo.log" | head -1))"; else echo "zt_repo_test: rc=$rc  FEHLER"; cat "$ZTV.repo.log"; fehler=1; fi
rm -f "$ZTV.repo.log"
exit $fehler
