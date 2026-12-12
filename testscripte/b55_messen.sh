#!/bin/bash
# b55_messen.sh -- Testzweck: zeigt, wie viele Takte B 5.5 im Mittel je Aufruf braucht (90 Faelle des direkten Testrahmens, GRAFIK-Zeitmodell, Leitadresse 0).
# Aufruf (von ueberall): bash testscripte/b55_messen.sh [<asm-Datei des Bausteins, Vorgabe die Ablage>]
#   Baut aus dem Baustein den direkten Testrahmen (gen/b55_gen.py, Fall direkt), laesst ihn auf einer eigenen Nulltrommel in GRAFIK laufen
#   (--trommelzeit schnell, Taktprotokoll) und teilt die Takte durch die Zahl der Faelle (die Rahmenbefehle der Faelle sind klein gegen den Baustein).
#   Trommel/trommel.txt bleibt unberuehrt. Ausgabe: eine Zeile "b55_messen: <Takte gesamt> Takte, <Faelle> Faelle, je Aufruf <Takte>".
export LC_ALL=C.UTF-8
cd "$(dirname "$0")/.." || exit 2
BST=${1:-Assembler/BIS-Bausteine/Bst5.5/bst5_5.asm}
W=$(mktemp -d); trap 'rm -rf "$W"' EXIT
D=Assembler/BIS-Bausteine/Bst5.5/direkt
cp "$BST" "$W/bst5_5.asm"
# Rahmen aus dem Baustein im Arbeitsordner erzeugen (Generator liest ../../bst5_5.asm relativ zu sich)
mkdir -p "$W/Bst5.5/direkt/gen"; cp "$W/bst5_5.asm" "$W/Bst5.5/bst5_5.asm"
cp $D/gen/b55_gen.py $D/gen/direkt_gen.py "$W/Bst5.5/direkt/gen/"
python3 -I "$W/Bst5.5/direkt/gen/direkt_gen.py" > /dev/null || exit 2
( cd Assembler && ./c82ass.sh -p "$W/Bst5.5/direkt" -s direkt.asm --no-color -t "$W/Bst5.5/direkt/direkt.test" > "$W/asm.log" 2>&1 ) || { tail -n 8 "$W/asm.log"; exit 2; }
python3 -c "open('$W/tr.txt','w').write(''.join('%04o: 00000000000\n'%a for a in range(4096)))"
python3 -I c8205_interp.py --MODUS=TEST --LOADONLY --trommel $W/tr.txt "$W/Bst5.5/direkt/direkt.test" > /dev/null 2>&1
mkdir -p $W/l1 $W/l2
PK=$(python3 testscripte/papierkorb_sauber.py vor)
timeout 500 python3 c8205_grafik.py --ohne-fenster --STUMM --trommelzeit schnell --trommel $W/tr.txt --leser1 $W/l1 --leser2 $W/l2 \
  --entwickler-tasten "H G R" --taktprotokoll $W/takt.tsv > $W/grafik.log 2>&1
python3 testscripte/papierkorb_sauber.py nach "$PK"
FAELLE=$(grep -c -E "^ +211 +za[0-9]+ " "$W/Bst5.5/direkt/direkt.asm")
head -n 3 "$W/takt.tsv" > "$W/kopf.txt"; tail -n 1 "$W/takt.tsv" > "$W/fuss.txt"
python3 - "$W" "$FAELLE" <<'PY'
import sys
sys.path.insert(0, 'testscripte')
from gk_div_takte import lies
w, n = sys.argv[1], int(sys.argv[2])
fo = lies(w + '/takt.tsv')          # (adresse, op, br, vt Phase III) je Befehl
t = fo[-1][3] - fo[0][3]
print('b55_messen: %d Takte, %d Befehle, %d Faelle, je Aufruf %.0f Takte, %.1f Takte je Befehl' % (t, len(fo), n, t / n, t / len(fo)))
PY
