#!/bin/bash
# probe520_test.sh - Probe des GX-Befehls 520 (Ziffernauswahl fuer B 4.4), Version 0.01-001
# Aufruf (von ueberall):  bash Assembler/BIS-Bausteine/Bst4.4/probe520_test.sh
# Ablauf: gen/probe520_gen.py erzeugt probe520_0.asm bis probe520_9.asm, asm_und_test.sh assembliert und testet jede Ziffer d (Rueckgabecode 0 = alle zehn wahr).
ORT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"; ROOT="$(cd "$ORT/../../.." && pwd)"
export LC_ALL=C.UTF-8; python3 -I "$ORT/probe520/gen/probe520_gen.py" > /dev/null || exit 3
fehler=0
for d in 0 1 2 3 4 5 6 7 8 9; do
    "$ROOT/Assembler/asm_und_test.sh" BIS-Bausteine/Bst4.4/probe520 probe520_$d > /tmp/probe520_$d.log 2>&1; rc=$?
    if [ $rc -eq 0 ]; then echo "probe520_test: d=$d Test wahr"; else echo "probe520_test: d=$d rc=$rc"; tail -n 8 /tmp/probe520_$d.log; fehler=1; fi
done
exit $fehler
