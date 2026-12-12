#!/bin/bash
# bis_messen.sh - misst das BIS-Minimalprogramm (Stand im Arbeitsbereich) auf der Nulltrommel mit KEP und dem Band geschwindigkeitstest.obj
# Version: BM-002 (09.12.2026; Messband liegt in Selbststartprogramme/, vorher Testbaender/). Dauer rund 18 s. Aufruf (aus dem Projektstamm oder von ueberall): bash testscripte/bis_messen.sh [--behalten]
# Ausgabe: Zeichen, Wortzeiten, Zeichen je Sekunde; mit --behalten steht der Ordner mit takt.tsv am Ende (fuer bis_takt_profil.py, bis_takt_nachspiel.py).
export LC_ALL=C.UTF-8
cd "$(dirname "$0")/.." || exit 2
(cd Assembler && ./c82ass.sh -p Claude/BIS-Minimalprogramm -s BIS-Minimalprogramm.asm --WARN=ALLE --no-color > /tmp/bis_messen_asm.log 2>&1) || { tail -n 20 /tmp/bis_messen_asm.log; exit 16; }
python3 -I testscripte/erzeuge_leere_trommel.py --kep --aus /tmp/bis_messen_T.txt > /dev/null
python3 -I c8205_interp.py --MODUS=TEST --LOADONLY --trommel /tmp/bis_messen_T.txt Assembler/Claude/BIS-Minimalprogramm/BIS-Minimalprogramm.test 2>&1 | tail -n 1
python3 testscripte/bis_lesegeschwindigkeit.py Lochstreifen/im_BIS-Format/Selbststartprogramme/geschwindigkeitstest.obj --trommel /tmp/bis_messen_T.txt --trommelzeit schnell --info --timeout 250 "$@" 2>&1 | tail -n 4
