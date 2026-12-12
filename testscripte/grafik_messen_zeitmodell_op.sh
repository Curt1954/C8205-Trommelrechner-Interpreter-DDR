#!/bin/bash
# grafik_messen_zeitmodell_op.sh <op> - misst mit GRAFIK (Taktprotokoll) die Dauer eines Befehls <op> (oktal, z. B. 311, 240, 330) in aufsteigender Adressfolge
# je nach Operandabstand d = 0..31 Sektoren (Befehl auf Sektor j, Operand auf Sektor 2j). Zweck: Zeitmodell fuer die Lagesuche (siehe grafik_messen_zeitmodell.sh).
# Aufruf (aus dem Projektstamm): bash testscripte/grafik_messen_zeitmodell_op.sh 311    Generator: Assembler/Claude/zeitmodell_op/gen/zeitmodell_op_gen.py
set -e
export LC_ALL=C.UTF-8
OP=${1:-311}
export ZEITMODELL_OP=$OP   # asm_und_test.sh ruft den Generator ohne Argument auf
python3 Assembler/Claude/zeitmodell_op/gen/zeitmodell_op_gen.py $OP
W=/tmp/zeitmodell_op_mess; rm -rf $W; mkdir -p $W/l1 $W/l2
bash Assembler/asm_und_test.sh Claude/zeitmodell_op zeitmodell_op 2>&1 | grep -E '^Test (wahr|falsch)'
python3 - <<PY
with open('$W/tr.txt','w') as f:
    for a in range(4096): f.write(f'{a:04o}: 00000000000\n')
PY
python3 -I c8205_interp.py --MODUS=TEST --LOADONLY --trommel $W/tr.txt Assembler/Claude/zeitmodell_op/zeitmodell_op.test > /dev/null 2>&1
PK_VOR=$(python3 testscripte/papierkorb_sauber.py vor)
timeout 120 python3 c8205_grafik.py --ohne-fenster --STUMM --trommelzeit schnell --trommel $W/tr.txt --leser1 $W/l1 --leser2 $W/l2 \
  --entwickler-tasten "H G R" --taktprotokoll $W/takt.tsv | grep -E '^Ende' || true
python3 testscripte/papierkorb_sauber.py nach "$PK_VOR"
python3 - <<PY
import sys
sys.path.insert(0, 'testscripte')
from gk_div_takte import lies
fo = lies('$W/takt.tsv')
z = []
for i in range(len(fo) - 1):
    a = fo[i][0]
    if 0o100 <= a <= 0o137:
        z.append(f'd={a % 32}:{fo[i + 1][3] - fo[i][3]}')
print('Befehl $OP, Dauer je Operandabstand d (Takte): ' + '  '.join(z))
PY
