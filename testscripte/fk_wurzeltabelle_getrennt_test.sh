#!/bin/bash
# fk_wurzeltabelle_getrennt_test.sh -- Testzweck: zeigt, dass das Hauptprogramm fk_wurzeltabelle_haupt das UP fk_heron (mit fk_add, fk_sub, fk_mul, fk_div) aus dem eigenen Band ueber die 2. Leitadresse aufruft und dieselbe Wurzeltabelle druckt wie die Soll-Datei.
# Aufruf (von ueberall): bash testscripte/fk_wurzeltabelle_getrennt_test.sh          Rueckgabe wie der Interpreter: 0 = Test wahr
# Ablauf: UP (fk_heron.asm, erzeugt fk_heron.sym) und Hauptprogramm (fk_wurzeltabelle_haupt.asm, ;#SYMFILE2=fk_heron.sym) assemblieren (Reihenfolge wichtig),
#         dann beide Baender ueber das BIS laden: Testtrommel mit B 4.4 (Assembler/Claude/bst4_4_test/trommel_mp_b44.txt), UP ab 3000 (21 3000 .), Hauptprogramm ab 2000
#         (21 2000 . 22 3000 .), Start 10 2000 000 ., Vergleich der SW-Ausgabe mit Test-Ergebnisvergleiche/fk_wurzeltabelle-sw-ausgabe.txt, Halt bei Rel 0315 (BZ 2316).
#         Der Lader folgt bis_zwei_baender_laden_und_starten.sh, nur mit der Trommel, die B 4.4 schon traegt (B 4.4 wird hier nicht ueber das Band geladen).
# Knotenlimit: Die Tabelle rechnet Bit fuer Bit (80 Divisionen), das Standardlimit des Interpreters reicht nicht; MAXKNOTEN=<n> aendert die Obergrenze (Vorgabe 2000000000).
# Bahnsperre: BASP=<schalter> (z. B. BASP=111111) laesst den ganzen Lauf (Laden beider Baender und Betrieb) unter diesem Bahnsperrenschalter laufen
#         (Festlegung des Inhabers: Baender ab 02000 laden und laufen unter 111111) und verlangt die Protokollzeile gesperrte_schreibzugriffe: 0 (sonst rc 10).
#         Der Lader liegt dann nur bei 5000 (Start mit #BZ=4777), Zelle 1000 von B 4.4 bleibt unberuehrt (ein Schreiben dorthin waere selbst gesperrt).
# Umgebung: LC_ALL=C.UTF-8; Python 3; kein Netz noetig. BAND_BEHALTEN=1 behaelt den Temp-Ordner.

export LC_ALL=C.UTF-8
BASIS="$(cd "$(dirname "${BASH_SOURCE[0]:-$0}")/.." && pwd)" || exit 2   # Projektstamm
if [ "$1" = "-h" ] || [ "$1" = "--help" ]; then sed -n '2,11p' "${BASH_SOURCE[0]:-$0}" | sed 's/^# \{0,1\}//'; exit 0; fi

BZSOLL="${BZSOLL:-2316}"       # Halt .STOP bei Rel 0315 ab 2000 (ende), BZ dahinter
ULA="${ULA:-3000}"; HLA="${HLA:-2000}"; REL=0000   # Lage UP und Hauptprogramm (oktal), mit ULA=… überschreibbar
SOLL="Test-Ergebnisvergleiche/fk_wurzeltabelle-sw-ausgabe.txt"

T="$(mktemp -d)" || exit 2          # Temp-Ordner: der Projektordner bleibt frei von .obj, .sym, .test und .dmp
if [ -z "$BAND_BEHALTEN" ]; then trap 'rm -rf "$T"' EXIT; fi
mkdir -p "$T/Projekt_Festkomma" "$T/BIS-Bausteine" || exit 2          # gleiche Ordnernamen wie im Projekt: die Makrodatei steht relativ ../BIS-Bausteine
cp "$BASIS/Assembler/Projekt_Festkomma/fk_heron.asm" "$BASIS/Assembler/Projekt_Festkomma/fk_wurzeltabelle_haupt.asm" "$T/Projekt_Festkomma/" || exit 2
cp "$BASIS/Assembler/BIS-Bausteine/macro_bis_bausteine.macro" "$T/BIS-Bausteine/" || exit 2
P="$T/Projekt_Festkomma"
for n in fk_heron fk_wurzeltabelle_haupt; do     # erst das UP (erzeugt fk_heron.sym), dann das Hauptprogramm (liest ;#SYMFILE2=fk_heron.sym aus demselben Ordner)
    ( cd "$BASIS/Assembler" && ./c82ass.sh -p "$P" -s "$n.asm" --no-color -t "$P/$n.test" >"$P/$n.asm.log" 2>&1 ) \
        || { echo "Fehler: $n.asm nicht assemblierbar (rc 16), siehe $P/$n.asm.log"; BAND_BEHALTEN=1; exit 2; }
done

# Trommel mit BIS und B 4.4 (Kopie der Testtrommel)
cp "$BASIS/Assembler/Claude/bst4_4_test/trommel_mp_b44.txt" "$T/trommel.txt" || exit 2

# Band: Vorspann UP + UP-Band (mit /) + Vorspann Haupt (1. und 2. Leitadresse) + Hauptband ohne das abschliessende / + Startbefehl mit /
UM="$BASIS/Hilfsprogramme/c8205_lochstreifen_umwandlung.py"
ST="$(printf '%04o' $((8#$HLA + 8#$REL)))"
printf '21%s.' "$ULA" > "$T/pre1.text"
printf '21%s.22%s.' "$HLA" "$ULA" > "$T/pre2.text"
printf '10%s000./' "$ST" > "$T/post.text"
for t in pre1 pre2 post; do
    python3 -I "$UM" --ls-leser "$T/$t.text" --ls-stanzer "$T/$t.txt" --in-bin >/dev/null || exit 2
done
if [ "$(tail -n 1 "$P/fk_wurzeltabelle_haupt.obj")" = "01100001" ]; then     # 01100001 ist das Zeichen /
    head -n -1 "$P/fk_wurzeltabelle_haupt.obj" > "$T/haupt.txt"
else
    cp "$P/fk_wurzeltabelle_haupt.obj" "$T/haupt.txt"
fi
cat "$T/pre1.txt" "$P/fk_heron.obj" "$T/pre2.txt" "$T/haupt.txt" "$T/post.txt" > "$T/band.txt"

# Zelle 1000 der Testtrommel: Die Taste E startet immer bei 1000, dort liegt aber Code von B 4.4; der Lader springt sofort nach 5000 und stellt die Zelle wieder her
ORIG1000="$(awk -F'[: ]+' '$1=="1000" {print $2; exit}' "$T/trommel.txt")"
[ -n "$ORIG1000" ] || { echo "Fehler: Zelle 1000 in der Testtrommel nicht gefunden"; exit 2; }
# Testdatei: ohne BASP Einsprung bei 1000, Lader bei 5000 (zwei Aufrufe von kz_eingabe); mit BASP Einsprung direkt bei 5000
{
    echo "Trommeldatei:"
    echo "#TROMMEL=KEEP"
    if [ -n "$BASP" ]; then
    echo "#BZ=4777                      # Start bei 5000: die Tastenfolge H M+ E M- R zaehlt BZ um 1 weiter; Zelle 1000 (B 4.4) bleibt unberuehrt"
    else
    echo "#BZ=0777                      # Start bei 1000: die Tastenfolge H M+ E M- R zaehlt BZ um 1 weiter"
    fi
    echo "--leser1 $T/band.txt"
    echo "--sw-ausgabe $T/sw_ausgabe"
    if [ -z "$BASP" ]; then
    echo "1000: 00005000000 # 000 5000 ; Start bei 1000 (feste Taste E): sofort weiter zum eigentlichen Lader; Zelle 1000 gehoert sonst zu B 4.4 und wird in 5000 wiederhergestellt"
    echo "5000: 00005010211 # 211 5010 ; AC := urspruengliches Wort der Zelle 1000 (Code von B 4.4)"
    echo "5001: 00001000240 # 240 1000 ; Zelle 1000 wiederherstellen (B 4.4 springt zur Laufzeit dorthin)"
    else
    echo "5000: 00005002000 # 000 5002 ; mit BASP: Zelle 1000 ist nicht beruehrt, gleich zur Kanalanwahl"
    echo "5001: 00000000000 # unbenutzt"
    fi
    echo "5002: 00004600030 # 030 04600 ; K1 anwaehlen"
    echo "5003: 00000263025 # 025 kz_eingabe ; BIS: UP-Band lesen, das / am Bandende kehrt zurueck"
    echo "5004: 00000263025 # 025 kz_eingabe ; BIS: Hauptband lesen, der Startbefehl verlaesst das BIS"
    echo "5005: 00000000020 # 020 0 ; Halt, falls kein Start erfolgte"
    echo "5010: $ORIG1000 # urspruengliches Wort der Zelle 1000 aus der Testtrommel"
    echo "Tastenfolge:"
    echo "H M+ E M- R"
    echo "Pruefungen:"
    echo "BZ=$BZSOLL US=1"
    echo "--pruefe-sw-ausgabe $SOLL"
} > "$T/lader.test"

echo "Baender: 21$ULA. + fk_heron.obj + 21$HLA. 22$ULA. + fk_wurzeltabelle_haupt.obj + Start 10${ST}000./"
BASPOPT=""; [ -n "$BASP" ] && BASPOPT="--BASP=$BASP"
( cd "$BASIS" && python3 -I c8205_interp.py --MODUS=TEST --max-knoten "${MAXKNOTEN:-2000000000}" --trommel "$T/trommel.txt" "$T/lader.test" $BASPOPT > "$T/lauf.log" 2>&1 )
RC=$?
tail -n 12 "$T/lauf.log"
if [ -n "$BASP" ]; then
    n="$(grep -o 'gesperrte_schreibzugriffe: *[0-9]*' "$T/lauf.log" | tail -n 1 | grep -o '[0-9]*$')"
    echo "Bahnsperre --BASP=$BASP (Laden beider Baender und Betrieb): gesperrte_schreibzugriffe: ${n:-FEHLT}"
    case "$BASP" in *1*) [ "$RC" -eq 0 ] && [ "${n:-x}" != "0" ] && RC=10;; esac     # ohne gesetzten Schalter schreibt der Interpreter die Zeile nicht
fi
[ -n "$BAND_BEHALTEN" ] && echo "Temp-Ordner behalten: $T"
exit "$RC"
