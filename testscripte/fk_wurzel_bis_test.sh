#!/bin/bash
# fk_wurzel_bis_test.sh -- Testzweck: zeigt, dass die Bausteine B 5.4 und B 5.5 zusammen mit B 4.4 aus dem Programm fk_wurzel_bis_haupt die Wurzeltabelle fuer n = 1 bis 5 wie in der Soll-Datei drucken.
# Aufruf (von ueberall): bash testscripte/fk_wurzel_bis_test.sh [--band-ablegen]      Rueckgabe: 0 = alles wahr, 1 = Pruefung falsch, 2 = Umgebung
#   Umgebung: MAXK=<n> Knotenlimit des Laufs haupt (Vorgabe 2000000000), BEHALTEN=1 Arbeitsordner (Logs, Schreibwerkausgabe sw_haupt) nicht loeschen.
#   --band-ablegen: das frisch assemblierte Band nach Lochstreifen/im_BIS-Format/Testbaender/ legen (sonst muss es der Ablage gleichen).
# Ablauf: Trommel mit BIS-Minimalprogramm, dann B 4.4 (0400), B 5.4 (1640) und B 5.5 (2500) ueber das BIS laden (BASP 100000), dann das Hauptprogramm (3340) laden;
#         die Leitadressen sind Vielfache von 040 und die Baender ueberlappen sich nicht (Spannen aus den Assemblerlisten: B 4.4 bis Rel 1233, B 5.4 und B 5.5 je bis Rel 0607);
#         es startet selbst und laeuft unter BASP 111111. Die Soll-Datei ist mit exakter Ganzzahlrechnung ausserhalb des Programms bestimmt.
export LC_ALL=C.UTF-8
BASIS="$(cd "$(dirname "${BASH_SOURCE[0]:-$0}")/.." && pwd)" || exit 2
if [ "$1" = "-h" ] || [ "$1" = "--help" ]; then sed -n '2,7p' "${BASH_SOURCE[0]:-$0}" | sed 's/^# \{0,1\}//'; exit 0; fi
cd "$BASIS" || exit 2
SOLL="Test-Ergebnisvergleiche/fk_wurzel_bis-sw-ausgabe.txt"
ABLAGE="Lochstreifen/im_BIS-Format/Testbaender/fk_wurzel_bis_haupt.obj"
BB="Lochstreifen/im_BIS-Format/BIS-Bausteine"
T="$(mktemp -d)" || exit 2
if [ -n "$BEHALTEN" ]; then echo "fk_wurzel_bis_test: Arbeitsordner bleibt: $T"; else trap 'rm -rf "$T"' EXIT; fi
mkdir -p "$T/Projekt_Festkomma" "$T/BIS-Bausteine"
cp Assembler/Projekt_Festkomma/fk_wurzel_bis_haupt.asm "$T/Projekt_Festkomma/" || exit 2
cp Assembler/BIS-Bausteine/macro_bis_bausteine.macro "$T/BIS-Bausteine/" || exit 2
P="$T/Projekt_Festkomma"
( cd Assembler && ./c82ass.sh -p "$P" -s fk_wurzel_bis_haupt.asm --no-color -t "$P/x.test" > "$P/asm.log" 2>&1 ) || { tail -n 8 "$P/asm.log"; exit 2; }
if [ "$1" = "--band-ablegen" ]; then cp "$P/fk_wurzel_bis_haupt.obj" "$ABLAGE" || exit 2
elif ! cmp -s "$P/fk_wurzel_bis_haupt.obj" "$ABLAGE"; then echo "fk_wurzel_bis_test: Band weicht von der Ablage $ABLAGE ab"; exit 1; fi
ENDE="$(sed -n 's/^ende,\([0-7]*\)$/\1/p' "$P/fk_wurzel_bis_haupt.sym")"
[ -n "$ENDE" ] || { echo "fk_wurzel_bis_test: Symbol ende fehlt"; exit 2; }
python3 testscripte/erzeuge_leere_trommel.py --aus "$T/trommel.txt" > /dev/null || exit 2
bash testscripte/bis_ueber_kep_laden.sh --trommel "$T/trommel.txt" > "$T/mp.log" 2>&1 || { tail -n 5 "$T/mp.log"; exit 2; }

laden() {   # laden <name> <leitadresse> <band> <basp> <erwarteter BZ> [<SW-Soll>]
    printf '21%s.' "$2" > "$T/pre.text"
    python3 -I Hilfsprogramme/c8205_lochstreifen_umwandlung.py --LS-LESER "$T/pre.text" --LS-STANZER "$T/pre.bin" --IN-BIN > /dev/null || exit 2
    cat "$T/pre.bin" "$3" > "$T/$1.band"
    {
        echo "Trommeldatei:"
        echo "#TROMMEL=KEEP"
        echo "#PROT STUFE=0"   # kein Knotenprotokoll: der Lauf haupt braucht sonst mehr Speicher als die Sitzung hat
        echo "#BZ=4777"
        echo "--leser1 $T/$1.band"
        echo "--sw-ausgabe $T/sw_$1"
        echo "5000: 00004600030 # 030 04600 ; K1 anwaehlen"
        echo "5001: 00000263025 # 025 0263 ; BIS: Band lesen"
        echo "5002: 00000000020 # 020 0 ; Halt, falls das Band zurueckkehrt"
        echo "Tastenfolge:"
        echo "H M+ E M- R"
        echo "Pruefungen:"
        echo "BZ=$5 US=1"
        [ -n "$6" ] && echo "--pruefe-sw-ausgabe $6"
    } > "$T/$1.test"
    python3 -I c8205_interp.py --MODUS=TEST --max-knoten "${MAXK:-2000000000}" --trommel "$T/trommel.txt" "$T/$1.test" "--BASP=$4" > "$T/$1.log" 2>&1
    rc=$?
    n="$(grep -o 'gesperrte_schreibzugriffe: *[0-9]*' "$T/$1.log" | tail -n 1 | grep -o '[0-9]*$')"
    echo "fk_wurzel_bis_test: $1: rc $rc, gesperrte Schreibzugriffe ${n:-FEHLT}"
    if [ $rc -ne 0 ] || [ "${n:-x}" != 0 ]; then tail -n 15 "$T/$1.log"; exit 1; fi
}
laden bst4_4 0400 "$BB/bst4_4.obj" 100000 0041
laden bst5_4 1640 "$BB/bst5_4.obj" 100000 0041
laden bst5_5 2500 "$BB/bst5_5.obj" 100000 0041
laden haupt 3340 "$ABLAGE" 111111 "$(printf '%04o' $((8#3340 + 8#$ENDE + 1)))" "$SOLL"
grep -E '^Ende:' "$T/haupt.log"
echo "fk_wurzel_bis_test: alles in Ordnung"
