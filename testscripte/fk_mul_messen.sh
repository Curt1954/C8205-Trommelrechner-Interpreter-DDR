#!/bin/bash
# fk_mul_messen.sh -- Testzweck: zeigt, wie viele Takte die Multiplikationen von fk_mul im GRAFIK-Interpreter brauchen (Vergleich vor und nach einer Aenderung der Lage).
# Aufruf (von ueberall): bash testscripte/fk_mul_messen.sh      Misst den ganzen Lauf von Assembler/Claude/fk_mul_zeit (assembliert und prueft die Produkte zuerst).
# Trommel/trommel.txt bleibt unberuehrt (eigene Nulltrommel in /tmp/fk_mul_mess).
export LC_ALL=C.UTF-8
cd "$(dirname "$0")/.." || exit 2
case "$1" in -h|--help) sed -n '2,4p' "$0"; exit 0;; esac
W=/tmp/fk_mul_mess; rm -rf $W; mkdir -p $W/l1 $W/l2
D=Assembler/Claude/fk_mul_zeit
bash Assembler/asm_und_test.sh Claude/fk_mul_zeit fk_mul_zeit >$W/asm.log 2>&1 || { grep -E "FEHLER|Test falsch" $W/asm.log | head -n 5; exit 1; }   # ohne gueltigen Test nicht messen
echo "Test wahr"
python3 -c "open('$W/tr.txt','w').write(''.join('%04o: 00000000000\n'%a for a in range(4096)))"
python3 -I c8205_interp.py --MODUS=TEST --LOADONLY --trommel $W/tr.txt $D/fk_mul_zeit.test >/dev/null 2>&1
PK=$(python3 testscripte/papierkorb_sauber.py vor)
timeout 250 python3 c8205_grafik.py --ohne-fenster --STUMM --trommelzeit schnell --trommel $W/tr.txt --leser1 $W/l1 --leser2 $W/l2 \
  --entwickler-tasten "H G R" --taktprotokoll $W/takt.tsv | grep -E '^(Ende|Befehle)'
python3 testscripte/papierkorb_sauber.py nach "$PK"
python3 testscripte/gk_div_takte.py $W/takt.tsv 0000 0000 | head -n 1   # nur die Gesamtsumme
