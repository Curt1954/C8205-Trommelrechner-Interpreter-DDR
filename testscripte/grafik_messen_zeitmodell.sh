#!/bin/bash
# grafik_messen_zeitmodell.sh - misst mit GRAFIK (Taktprotokoll) die Takte je Einzelbefehl 211 in aufsteigender Adressfolge in Abhaengigkeit vom Operandsektor.
# Zweck: das Zeitmodell (Befehl auf Sektor s kostet 5 Takte bei Operand auf s+26 oder s+7, sonst 37) an Code nachmessen, bevor Vor- und Nachlauf der Division danach gelegt werden.
# Aufruf (aus dem Projektstamm): bash testscripte/grafik_messen_zeitmodell.sh   Programm: Assembler/Claude/zeitmodell_sektor/zeitmodell_sektor.asm
# Arbeitsordner: /tmp/zeitmodell_mess (Trommelkopie, Protokoll takt.tsv). Trommel/trommel.txt bleibt unberuehrt.
set -e
export LC_ALL=C.UTF-8
W=/tmp/zeitmodell_mess; rm -rf $W; mkdir -p $W/l1 $W/l2
bash Assembler/asm_und_test.sh Claude/zeitmodell_sektor zeitmodell_sektor 2>&1 | grep -E '^Test (wahr|falsch)'
python3 - <<PY
with open('$W/tr.txt','w') as f:
    for a in range(4096): f.write(f'{a:04o}: 00000000000\n')
PY
python3 -I c8205_interp.py --MODUS=TEST --LOADONLY --trommel $W/tr.txt Assembler/Claude/zeitmodell_sektor/zeitmodell_sektor.test > /dev/null 2>&1
PK_VOR=$(python3 testscripte/papierkorb_sauber.py vor)
timeout 120 python3 c8205_grafik.py --ohne-fenster --STUMM --trommelzeit schnell --trommel $W/tr.txt --leser1 $W/l1 --leser2 $W/l2 \
  --entwickler-tasten "H G R" --taktprotokoll $W/takt.tsv | grep -E '^Ende' || true
python3 testscripte/papierkorb_sauber.py nach "$PK_VOR"
python3 - <<PY
import sys
sys.path.insert(0, 'testscripte')
from gk_div_takte import lies
fo = lies('$W/takt.tsv')
for i in range(len(fo) - 1):
    a = fo[i][0]
    if 0o100 <= a <= 0o127:
        print(f'{a:04o} Sektor {a % 32:02d}  Takte {fo[i + 1][3] - fo[i][3]}')
PY
