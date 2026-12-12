#!/bin/bash
# fk_div_messen.sh -- Testzweck: zeigt, wie viele Takte ein Durchlauf der Bitschleife von fk_div im GRAFIK-Interpreter braucht.
# Aufruf (von ueberall): bash testscripte/fk_div_messen.sh      Misst Assembler/Claude/fk_div_zeit (assembliert und prueft die Quotienten zuerst).
# Trommel/trommel.txt bleibt unberuehrt (eigene Nulltrommel in /tmp/fk_div_mess).
export LC_ALL=C.UTF-8
cd "$(dirname "$0")/.." || exit 2
W=/tmp/fk_div_mess; rm -rf $W; mkdir -p $W/l1 $W/l2
D=Assembler/Claude/fk_div_zeit
bash Assembler/asm_und_test.sh Claude/fk_div_zeit fk_div_zeit 2>&1 | grep -E '^Test (wahr|falsch)|FEHLER' | head -n 5
python3 -c "open('$W/tr.txt','w').write(''.join('%04o: 00000000000\n'%a for a in range(4096)))"
python3 -I c8205_interp.py --MODUS=TEST --LOADONLY --trommel $W/tr.txt $D/fk_div_zeit.test >/dev/null 2>&1
sym() { grep "^$1," $D/fk_div_zeit.sym | cut -d, -f2; }
ZAEHL=$(sym fkm_dl); VON=$(sym fkm_dvw); [ -n "$VON" ] || VON=$ZAEHL
BIS=$(printf '%04o' $((8#$VON + 8#176)))   # letzte Zelle des Fensters
PK=$(python3 testscripte/papierkorb_sauber.py vor)
timeout 250 python3 c8205_grafik.py --ohne-fenster --STUMM --trommelzeit schnell --trommel $W/tr.txt --leser1 $W/l1 --leser2 $W/l2 \
  --entwickler-tasten "H G R" --taktprotokoll $W/takt.tsv | grep -E '^Ende'
python3 testscripte/papierkorb_sauber.py nach "$PK"
# Lueckenfueller, die jede Division nach der Schleife durchlaeuft (fkm_fin 6 Zellen, fkm_ng 2 Zellen), zaehlen nicht zur Schleife
ber() { local a=$((8#$(sym $1))); printf '%04o-%04o' $a $((a + $2 - 1)); }
python3 testscripte/gk_div_takte.py $W/takt.tsv $VON $BIS --zaehl=$ZAEHL --ohne=$(ber fkm_fin 6),$(ber fkm_ng 2)
