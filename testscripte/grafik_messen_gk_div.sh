#!/bin/bash
# grafik_messen_gk_div.sh - misst die Divisionsschleife von GK_MATH (gk_div) im GRAFIK-Interpreter mit Taktprotokoll.
# Aufruf (aus dem Projektstamm): bash testscripte/grafik_messen_gk_div.sh
# Schritte: gk_zeit_mess assemblieren und testen (Assembler/asm_und_test.sh), auf eine Nulltrommel laden, mit GRAFIK (ohne Fenster, Takte
#   "schnell") ab Zelle 0 laufen lassen, Schleife gkm_dv_l bis gkm_dv_fin mit testscripte/gk_div_takte.py auswerten (Takte je Durchlauf).
# Arbeitsordner: /tmp/gk_div_mess (Trommelkopie, Protokoll takt.tsv). Trommel/trommel.txt bleibt unberuehrt.
set -e
export LC_ALL=C.UTF-8
W=/tmp/gk_div_mess; rm -rf $W; mkdir -p $W/l1 $W/l2
bash Assembler/asm_und_test.sh Projekt_Gleitkomma gk_zeit_mess 2>&1 | grep -E '^Test (wahr|falsch)'
python3 - <<PY
with open('$W/tr.txt','w') as f:
    for a in range(4096): f.write(f'{a:04o}: 00000000000\n')
PY
python3 -I c8205_interp.py --MODUS=TEST --LOADONLY --trommel $W/tr.txt Assembler/Projekt_Gleitkomma/gk_zeit_mess.test > /dev/null 2>&1
SYM=Assembler/Projekt_Gleitkomma/gk_zeit_mess.sym
ZAEHL=$(grep '^gkm_dv_l,' $SYM | cut -d, -f2)
VON=$(grep '^gkm_dvw,' $SYM | cut -d, -f2)   # Fensterlage (GK_MATH_DIV); ohne Fenster die Schleife ab gkm_dv_l
[ -n "$VON" ] || VON=$ZAEHL
FIN=$(grep '^gkm_dv_fin,' $SYM | cut -d, -f2)
BIS=$(printf '%04o' $((8#$FIN - 1)))   # letzte Zelle vor gkm_dv_fin
PK_VOR=$(python3 testscripte/papierkorb_sauber.py vor)
timeout 300 python3 c8205_grafik.py --ohne-fenster --STUMM --trommelzeit schnell --trommel $W/tr.txt --leser1 $W/l1 --leser2 $W/l2 \
  --entwickler-tasten "H G R" --taktprotokoll $W/takt.tsv | grep -E '^Ende' || true
python3 testscripte/papierkorb_sauber.py nach "$PK_VOR"
python3 testscripte/gk_div_takte.py $W/takt.tsv $VON $BIS --zaehl=$ZAEHL "$@"
