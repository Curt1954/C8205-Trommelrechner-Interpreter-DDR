#!/bin/bash
# bis_band_laden_und_starten.sh -- lädt ein .obj-Band über das BIS-Minimalprogramm und startet es (TEST-Modus).
# Aufruf (von überall):
#   bash testscripte/bis_band_laden_und_starten.sh <band.obj> <leitadresse> <startadresse> [BZ=WERT] [AAAA=WERT ...]
#
#   <band.obj>      Objektband des Assemblers (endet selbst mit /; dieses letzte / wird hier entfernt)
#   <leitadresse>   Lage des Programms, vierstellig oktal, z. B. 2000 (Vorspann 21 2000 .)
#   <startadresse>  Startadresse = Leitadresse + relative Adresse des Starts, oktal, z. B. 4000
#                   (Startbefehl 1 0 <Adresse> 000 . als letztes Wort vor dem /: 104000000./)
#   BZ=WERT         erwarteter Befehlszähler am Ende (oktal; Halt-Befehl plus 1), Vorgabe: nur US=1 prüfen
#   K0=<datei>      (ab 09.12.2026) Tastatureingabe aus Datei (ein Zeichen je Zeile, wie --k0 datei=), Wippe SW=1 wird gesetzt;
#                   Muster Test-virtuelleGeraete/T-SW-Eingabe/gk_ausgabe.txt (Pfad relativ zum Projektstamm oder absolut)
#   SWSOLL=<datei>  (ab 09.12.2026) Schreibwerk-Ausgabe mit dieser Datei vergleichen (--pruefe-sw-ausgabe); setzt K0=… nicht voraus,
#                   Muster Test-Ergebnisvergleiche/gk_ausgabe-sw-ausgabe.txt
#   AAAA=WERT       erwartete Zelle, Adresse 4 und Wert 11 Oktalziffern (vorher von Hand herleiten)
#
# Ablauf: Nulltrommel mit geladenem KEP (--kep: das BIS liest die KEP-Zellen 0020, 0025, 0035), BIS-Minimalprogramm mit --LOADONLY darauf laden, Lader aus drei Zellen bei 1000
#         (030 4600, 025 0263, 020 0), Band = Vorspann + .obj ohne letztes / + Startbefehl, TEST-Lauf.
# Alles Zwischenergebnis liegt in einem Temp-Ordner (BAND_BEHALTEN=1 behält ihn und nennt ihn).
# Achtung: Eine falsche Startadresse (z. B. die Leitadresse statt Leitadresse + Rel-Start) kann zu einem Lauf ohne Ende führen: dann mit Strg+C abbrechen.
# Rückgabe: wie der Interpreter (0 Test wahr, 6 falsch, 8 Laufzeitfehler, 2 Aufruf falsch).
# Umgebung: LC_ALL=C.UTF-8; Python 3; kein Netz nötig.

export LC_ALL=C.UTF-8
BASIS="$(cd "$(dirname "${BASH_SOURCE[0]:-$0}")/.." && pwd)" || exit 2   # Projektstamm: eine Ebene über testscripte/

if [ $# -lt 3 ]; then
    sed -n '2,20p' "${BASH_SOURCE[0]:-$0}" | sed 's/^# \{0,1\}//'
    exit 2
fi
BAND="$(cd "$(dirname "$1")" && pwd)/$(basename "$1")"
LA="$2"
ST="$3"
shift 3
[ -f "$BAND" ] || { echo "Fehler: Band $BAND fehlt."; exit 2; }
case "$LA$ST" in *[!0-7]*) echo "Fehler: Adressen nur oktal (0 bis 7)."; exit 2;; esac
[ ${#LA} -eq 4 ] && [ ${#ST} -eq 4 ] || { echo "Fehler: Adressen vierstellig angeben (z. B. 2000, 4000)."; exit 2; }

BZSOLL=""
K0DATEI=""
SWSOLL=""
ZELLEN=()
for a in "$@"; do
    case "$a" in
        BZ=*) BZSOLL="${a#BZ=}";;
        K0=*) K0DATEI="${a#K0=}"; case "$K0DATEI" in /*) ;; *) K0DATEI="$BASIS/$K0DATEI";; esac
              [ -f "$K0DATEI" ] || { echo "Fehler: K0-Datei $K0DATEI fehlt."; exit 2; };;
        SWSOLL=*) SWSOLL="${a#SWSOLL=}"; case "$SWSOLL" in /*) ;; *) SWSOLL="$BASIS/$SWSOLL";; esac
              [ -f "$SWSOLL" ] || { echo "Fehler: Soll-Datei $SWSOLL fehlt."; exit 2; };;
        [0-7][0-7][0-7][0-7]=*) ZELLEN+=("$a");;
        *) echo "Fehler: Argument '$a' nicht verstanden (BZ=WERT, K0=DATEI, SWSOLL=DATEI oder AAAA=WERT)."; exit 2;;
    esac
done

T="$(mktemp -d)" || exit 2
if [ -z "$BAND_BEHALTEN" ]; then trap 'rm -rf "$T"' EXIT; fi

# 1. BIS-Minimalprogramm in einem Temp-Ordner assemblieren (die Quelle im Projekt bleibt unberührt)
mkdir "$T/bis" && cp "$BASIS/Assembler/Claude/BIS-Minimalprogramm/BIS-Minimalprogramm.asm" "$T/bis/" || exit 2
( cd "$BASIS/Assembler" && ./c82ass.sh -p "$T/bis" -s BIS-Minimalprogramm.asm --no-color -t "$T/bis.test" >"$T/asm.log" 2>&1 ) \
    || { echo "Fehler: BIS-Minimalprogramm nicht assemblierbar, siehe $T/asm.log"; BAND_BEHALTEN=1; exit 2; }

# 2. Nulltrommel, darauf das BIS (nur laden, nicht ausführen)
python3 -I "$BASIS/testscripte/erzeuge_leere_trommel.py" --kep --aus "$T/trommel.txt" >/dev/null || exit 2
( cd "$BASIS" && python3 -I c8205_interp.py --MODUS=TEST --LOADONLY --trommel "$T/trommel.txt" "$T/bis.test" >"$T/load.log" 2>&1 ) \
    || { echo "Fehler: BIS nicht ladbar, siehe $T/load.log"; BAND_BEHALTEN=1; exit 2; }

# 3. Band: Vorspann + .obj ohne das abschließende / + Startbefehl mit /
UM="$BASIS/Hilfsprogramme/c8205_lochstreifen_umwandlung.py"
printf '21%s.' "$LA" > "$T/pre.text"
printf '10%s000./' "$ST" > "$T/post.text"
python3 -I "$UM" --ls-leser "$T/pre.text"  --ls-stanzer "$T/pre.txt"  --in-bin >/dev/null || exit 2
python3 -I "$UM" --ls-leser "$T/post.text" --ls-stanzer "$T/post.txt" --in-bin >/dev/null || exit 2
if [ "$(tail -n 1 "$BAND")" = "01100001" ]; then     # 01100001 ist das Zeichen /
    head -n -1 "$BAND" > "$T/obj.txt"
else
    cp "$BAND" "$T/obj.txt"
fi
cat "$T/pre.txt" "$T/obj.txt" "$T/post.txt" > "$T/band.txt"

# 4. Testdatei mit dem Lader bei 1000
{
    echo "Trommeldatei:"
    echo "#TROMMEL=KEEP"
    echo "#BZ=0777                      # Start bei 1000: die Tastenfolge H M+ E M- R zählt BZ um 1 weiter"
    echo "--leser1 $T/band.txt"
    [ -n "$K0DATEI" ] && echo "--k0 datei=$K0DATEI"
    [ -n "$SWSOLL" ] && echo "--sw-ausgabe $T/sw_ausgabe"
    echo "1000: 00004600030 # 030 04600 ; K1 anwählen"
    echo "1001: 00000263025 # 025 kz_eingabe ; BIS: Wörter bis zum / lesen, der Startbefehl verlässt das BIS"
    echo "1002: 00000000020 # 020 0 ; Halt, falls kein Start erfolgte"
    echo "Tastenfolge:"
    echo "H${K0DATEI:+ SW=1} M+ E M- R"
    echo "Prüfungen:"
    echo "${BZSOLL:+BZ=$BZSOLL }US=1"
    [ -n "$SWSOLL" ] && echo "--pruefe-sw-ausgabe $SWSOLL"
    for z in "${ZELLEN[@]}"; do echo "${z%%=*}: ${z#*=}   # erwartet"; done
} > "$T/lader.test"

echo "Band: Vorspann 21$LA. + $(basename "$BAND") + Start 10${ST}000./"
( cd "$BASIS" && python3 -I c8205_interp.py --MODUS=TEST --trommel "$T/trommel.txt" "$T/lader.test" 2>&1 | tail -n 12 )
RC=${PIPESTATUS[0]}
[ -n "$BAND_BEHALTEN" ] && echo "Temp-Ordner behalten: $T"
exit "$RC"
