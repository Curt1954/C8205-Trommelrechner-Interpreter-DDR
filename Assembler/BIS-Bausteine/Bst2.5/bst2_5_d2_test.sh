#!/bin/bash
# bst2_5_d2_test.sh - Ablauftest "D2 in B 2.5 ruft B 4.4 mit V = 10, N = 0" im TEST-Interpreter, Version 0.01-009
#
# Aufruf (von überall):  bash Assembler/BIS-Bausteine/Bst2.5/bst2_5_d2_test.sh
#   D2_ARBEIT=<Ordner>  behält Trommeln, Bänder und Testdateien dort (sonst temporär, am Ende gelöscht)
#   D2_HLA44=<oktal>    Hauptleitadresse von B 4.4 (Vorgabe 0700, Vielfaches von 0100 hinter B 2.5 = 0400 bis 0617; gemessen in Ordnung: 0700, 1000, 1100, 1200, 1300, 1400, 1600; ungerade Vielfache von 040 gehen nicht)
#   D2_KANAL=<1|2>      Kanal für Testband und Band d2 (Vorgabe 2 = Leser 2 und Stanzer 1; 1 = Leser 1)
#   D2_BASP4=<abcdef>   Bahnsperrenschalter fuer Schritt 4 (Band d2; Vorgabe 111111 = Betrieb, Regel des Inhabers; seit 06.12.2026 liegen die Ausfuehrungszelle ausf und das Rueckkehrwort rs_bd von B 2.5 im Arbeitsbereich 7751/7752, vorher haengte Schritt 4 unter 111111)
#   D2_ZEIT=<Sekunden>  Zeitgrenze je Interpreterlauf (Vorgabe 100; bei Ablauf rc 124 = hängt, Abbruch mit Meldung)
#   D2_STA=<oktal>      Lage des Starters (3 Zellen, Vorgabe 4000; NICHT in B 2.5 und B 4.4: bei HLA 0640 bis 1605 ueberschrieb der Starter 1000 bis 1002 Zellen von B 4.4, Ursache des Druckfehlers "123-" statt "1234-" und der Haenger bei HLA 0640, 0740, 1000)
#   D2_LA=<oktal>       Leitadresse des Testbandes (Vorgabe 5000, seit 0.01-008: B 4.4 belegt relativ 0 bis 1177, der Hilfscode init_44 bis 1273 (bei HLA 1000 also bis 2273); das Testband darf nicht in diesem Bereich liegen, bei LA 2100 zerstoerte es die Nullspur von B 4.4 (relativ 1100) bei HLA 1000 bis 1600)
# Rückgabecode: 0 alles in Ordnung, 1 Abweichung, 3 Umgebungsfehler.
#
# Ablauf: 1. Trommel mit BIS-Minimalprogramm (testscripte/bis_ueber_kep_laden.sh). 2. Band B 2.5 (Lochstreifen/im_BIS-Format/BIS-Bausteine/bst2_5.obj, enthält 210000.).
#   3. Band B 4.4 = 21<HLA44>. + bst4_4.obj. 4. Testband = 21<LA>. + bst2_5_d2_test.obj (Externbefehle, ohne das letzte /) + 11 0000 000 . (Start bei LA) + /;
#   Halt "Stopp 1234". 5. Band "d2" (D2: Druck von 7777 mit V = 10, N = 0). Stanzer 1 wird gegen die Soll-Datei Zeile für Zeile verglichen
#   (Lochbilder in --pruefe-stanzer1-Form; Soll aus dem Kopf von Externprogramme/Projekte/bst2_5_d2_test/bst2_5_d2_test.ext von Hand hergeleitet).
set -u
export LC_ALL=C.UTF-8
HLA44=${D2_HLA44:-0700}
LA=${D2_LA:-5000}
STA=${D2_STA:-4000}; STA1=$(printf '%04o' $((8#$STA + 1))); STA2=$(printf '%04o' $((8#$STA + 2))); STA3=$(printf '%04o' $((8#$STA + 3)))
ZEIT=${D2_ZEIT:-100}
ORT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT="$(cd "$ORT/../../.." && pwd)"
cd "$ROOT" || exit 3
EXT="Externprogramme/Projekte/bst2_5_d2_test"
for f in c8205_interp.py Hilfsprogramme/c8205_lochstreifen_umwandlung.py testscripte/erzeuge_leere_trommel.py testscripte/bis_ueber_kep_laden.sh "$EXT/bst2_5_d2_test.soll" \
         Lochstreifen/im_BIS-Format/BIS-Bausteine/bst2_5.obj Lochstreifen/im_BIS-Format/BIS-Bausteine/bst4_4.obj "$EXT/bst2_5_d2_test.obj"; do
    [ -e "$f" ] || { echo "bst2_5_d2_test: Datei fehlt: $f" >&2; exit 3; }
done
if [ -n "${D2_ARBEIT:-}" ]; then W="$(mkdir -p "$D2_ARBEIT" && cd "$D2_ARBEIT" && pwd)"; else W="$(mktemp -d)"; trap 'rm -rf "$W"' EXIT; fi
fehler=0
meld() { echo "bst2_5_d2_test: $*"; }
bin() { python3 -I Hilfsprogramme/c8205_lochstreifen_umwandlung.py --LS-LESER "$1" --LS-STANZER "$2" --IN-BIN > "$W/umwandlung.log" 2>&1 || { cat "$W/umwandlung.log" >&2; exit 3; }; }
zelle() { printf '%s: 0000%s%s # %s\n' "$1" "$2" "$3" "$4"; }
OBJ25="Lochstreifen/im_BIS-Format/BIS-Bausteine/bst2_5.obj"
OBJ44="Lochstreifen/im_BIS-Format/BIS-Bausteine/bst4_4.obj"
lauf() {   # lauf <name> <bandbin> <basp> <kanal 1|2> <pruefzeilen...>: Starter 1000 bis 1002 (K1 oder K2 anwählen, B 1.1 Band laden, Stopp), Trommel bleibt (KEEP), BASP wie im Betrieb
    # Kanal 2 = Leser 2 und Stanzer 1 (Festlegung des Inhabers 06.12.2026: Leser und Stanzer gleichzeitig -> K2 mit Leser 2)
    local n="$1" band="$2" basp="$3" kan="$4"; shift 4
    local sel=4600 lsr=--leser1; [ "$kan" = 2 ] && { sel=4500; lsr=--leser2; }
    rm -f "$W/stanzer1_$n.txt"
    {
        echo "Trommeldatei:"; echo "#DOK-0001 B 2.5 / B 4.4 D2-Ablauf, Schritt $n"; echo "#PROT STUFE=2"; echo "#TROMMEL=KEEP"; echo "#STARTE $STA"
        echo "$lsr $band"; echo "--stanzer1 $W/stanzer1_$n.txt"; echo "--sw-ausgabe $W/sw_$n.txt"
        zelle $STA $sel 030 "030 0$sel ; Kanal $kan anwählen (Starter)"
        zelle $STA1 0263 025 "025 0263 ; B 1.1: Band laden"
        zelle $STA2 0000 020 "020 0 ; Stopp"
        echo; echo "Prüfungen:"; printf '%s\n' "$@"
    } > "$W/schritt_$n.test"
    timeout "$ZEIT" python3 -I -u c8205_interp.py --MODUS=TEST --BASP "$basp" --trommel "$W/trommel.txt" "$W/schritt_$n.test" > "$W/$n.ausgabe" 2>&1
    local rc=$?
    if [ $rc -eq 0 ]; then meld "Schritt $n: Test wahr (rc 0)"; else [ $rc -eq 124 ] && meld "Schritt $n: Zeitgrenze $ZEIT s erreicht (Lauf haengt)"; meld "Schritt $n: rc $rc (Auszug):"; tail -n 14 "$W/$n.ausgabe"; fehler=1; fi
    return $rc
}

python3 testscripte/erzeuge_leere_trommel.py --aus "$W/trommel.txt" > /dev/null || exit 3
bash testscripte/bis_ueber_kep_laden.sh --trommel "$W/trommel.txt" > "$W/mp.ausgabe" 2>&1 || { tail -n 5 "$W/mp.ausgabe"; exit 3; }
cp "$OBJ25" "$W/band25.bin"
lauf 1_b25 "$W/band25.bin" 100000 1 "BZ=0041 US=1   # B 2.5 geladen (init_25 kehrt in den Stopp sx des BIS zurück)" || exit 1
printf '21%s.' "$HLA44" > "$W/v44.txt"; bin "$W/v44.txt" "$W/v44.bin"; cat "$W/v44.bin" "$OBJ44" > "$W/band44.bin"
lauf 2_b44 "$W/band44.bin" 100000 1 "BZ=0041 US=1   # B 4.4 geladen (init_44)" || exit 1
# Testband: Vorspann 21<LA>. + .obj ohne das letzte / + Startbefehl 11 0000 000 . (K2 = 1: Start bei LA) und /
printf '21%s.' "$LA" > "$W/vt.txt"; bin "$W/vt.txt" "$W/vt.bin"
python3 -I - "$EXT/bst2_5_d2_test.soll" "$W/obj_ohne_ende.txt" <<'PYEOF'
import sys
t = open(sys.argv[1], encoding='utf-8').read().strip()
assert t.endswith('/'), 'Soll-Band endet nicht mit /'
open(sys.argv[2], 'w', encoding='utf-8').write(t[:-1] + '110000000./')
PYEOF
bin "$W/obj_ohne_ende.txt" "$W/obj_ohne_ende.bin"
cat "$W/vt.bin" "$W/obj_ohne_ende.bin" > "$W/bandtest.bin"
# Soll Schreibwerk (x = Leerschritt; von Hand hergeleitet: Z1 = 123456 mit V = 8, N = 2 = d9 bis d0 0000123456, Komma nach 8 Stellen; Z2 = -1234 mit V = 9, N = 0; d2: V = 10)
printf '    1234,56 \n      123-\n' > "$W/soll_3.txt"
printf '      1234-\n' > "$W/soll_4.txt"
STOPP=$(printf '%04o' $((8#$LA + 8#11 + 1)))
lauf 3_test "$W/bandtest.bin" 111111 "${D2_KANAL:-2}" "BZ=$STOPP US=1   # Testband hält im Stopp 1234 (Zelle LA + 11), BZ = Zelle + 1" "--pruefe-sw-ausgabe $W/soll_3.txt" || fehler=1
# d2: Band "d2/" (Kennzeichen d2, b und d immer klein; das / am Ende bringt das BIS nach dem Rückkehren von D2 zum Starter zurück, Stopp 1002)
printf '%s' 'd2/' > "$W/d2.txt"; bin "$W/d2.txt" "$W/d2.bin"
lauf 4_d2 "$W/d2.bin" "${D2_BASP4:-111111}" "${D2_KANAL:-2}" "BZ=$STA3 US=1   # d2 kehrt zum BIS zurück (Stopp $STA2 + 1)" "--pruefe-sw-ausgabe $W/soll_4.txt" || fehler=1
[ "${D2_BASP4:-111111}" = 111111 ] || meld "HINWEIS: Schritt 4 lief mit --BASP ${D2_BASP4:-111111}, nicht 111111 (Betrieb nach Regel des Inhabers)"
echo "--- Stanzer 1 nach Schritt 3 und 4 (Rohdatei):"
cat "$W/stanzer1_3_test.txt" 2>/dev/null | head -n 60
echo "--- Stanzer 1 nach Schritt 4:"
cat "$W/stanzer1_4_d2.txt" 2>/dev/null | head -n 60
[ $fehler -eq 0 ] && meld "Abläufe in Ordnung (Stanzer-Vergleich siehe unten)" || meld "FEHLER"
exit $fehler
