#!/bin/bash
# lochstreifen_basp_pruefen.sh -- prüft ein .obj-Band im BIS-Format unter den Bahnsperrenschaltern (TEST-Interpreter). Version 0.01-002
# Aufruf (von überall):
#   bash testscripte/lochstreifen_basp_pruefen.sh <band.obj> <leitadresse> <startadresse|-> [BETRIEB=<text>] [TASTEN=<folge>] [OPT=<argumente>] [BZ1=<oktal|->] [BZ=<oktal>] [AAAA=WERT ...]
#
#   <band.obj>      Band im BIS-Format (endet selbst mit /), z. B. Lochstreifen/im_BIS-Format/Sonstige/code_wdhl_bef.obj
#   <leitadresse>   vierstellig oktal (Vorspann 21 <LA> .); bei Bausteinen die Hauptleitadresse HLA
#   <startadresse>  Startadresse = Leitadresse + relative Startadresse (Startbefehl 10 <ST> 000 ./), oder - für keinen Start
#   BETRIEB=<text>  Bandtext (Umwandlung --ls-leser) für den Betrieb statt des Startbefehls, ohne / am Ende (z. B. BETRIEB='110341025.')
#   TASTEN=<folge>  Tastenfolge von Lauf 2 statt "H M+ E M- R" (z. B. "H SW=1 M+ E M- R", wenn das Programm die Schalterstellung SW=1 braucht)
#   OPT=<argumente> weitere Aufrufparameter des Interpreters nur für Lauf 2 (Leerzeichen trennen; z. B. "--k0 datei=Test-virtuelleGeraete/T-SW-Eingabe/gk_ausgabe.txt"
#                   für Eingabe vom Kanal K0; Pfade relativ zum Projektstamm)
#   BZ1=<wert>      erwarteter Befehlszähler nach dem LADEN (Vorgabe 1003 = Halt des Laders 1002 plus 1; - = nicht prüfen, z. B. wenn das
#                   Band ein POSTCOMMAND trägt und beim Laden selbst startet)
#   BZ=<wert>       erwarteter Befehlszähler nach dem BETRIEB (Halt-Befehl plus 1; ohne Angabe nur US=1 prüfen)
#   AAAA=WERT       erwartete Zelle nach dem Betrieb (Adresse 4, Wert 11 Oktalziffern, vorher von Hand herleiten)
#
# Festlegung des Inhabers (06.12.2026): Baender ab 02000 laufen unter 111111; Bausteine unter 02000: laden 100000, betreiben 111111.
# Der TEST-Interpreter kennt kein Umlegen der Schalter im Lauf (c8205_interp.py ab 0.95-023: --BASP gilt für den ganzen Lauf; Vorbelegung,
# #TROMMEL=... und --LOADONLY sind nie gesperrt). Darum zwei Läufe auf DERSELBEN Trommel (#TROMMEL=KEEP):
#   Lauf 1 LADEN:   Nulltrommel mit KEP, BIS (--LOADONLY), dann Vorspann + Band über das BIS; --BASP=100000 bei Leitadresse unter 2000
#                   (nur die Bahn 0000 bis 0037, das KEP, gesperrt), --BASP=111111 ab Leitadresse 2000 (dort wird nie gesperrt).
#   Lauf 2 BETRIEB: Vorspann + Startbefehl (oder BETRIEB-Text) über das BIS auf der geladenen Trommel; --BASP=111111.
# Ausgabegerät: Stanzer 1 geht je Lauf in <Temp-Ordner>/<lauf>.stanzer1 (Schreibwerk und Leser sind hier nicht beschaltet).
# Beide Läufe verlangen die Protokollzeile "gesperrte_schreibzugriffe: 0" (steht nach "Ende:"). Ein gesperrter Schreibzugriff wird wie am Gerät
# verworfen und gezählt; ein Baustein, der in sich selbst schreibt, fällt hier auf (Befehlsablauf bleibt aber unbeeinflusst).
# Ohne Start und ohne BETRIEB (startadresse -) gibt es nur Lauf 1.
# Die Spur-Prüfung der Bausteine selbst (Bahnen der eigenen Spuren) macht Assembler/BIS-Bausteine/Bst4.4/bst4_4_readonly.py; dieses Skript prüft
# nur die Bahnsperrenschalter des Interpreters (Bahn = Adresse / 040, Hauptschalter + Zusatzschalter 0040, 0100, 0200, 0400, 1000).
# Rückgabe: 0 beide Läufe in Ordnung; 10 gesperrter Schreibzugriff (oder Protokollzeile fehlt); sonst der Rückgabecode des Interpreters
#           (6 Test falsch, 8 Laufzeitfehler, 16 formale Prüfung negativ); 2 Aufruf falsch.
# Alles Zwischenergebnis liegt in einem Temp-Ordner (BAND_BEHALTEN=1 behält ihn und nennt ihn).
# Umgebung: LC_ALL=C.UTF-8; Python 3; kein Netz nötig. Vorlage: testscripte/bis_band_laden_und_starten.sh

export LC_ALL=C.UTF-8
BASIS="$(cd "$(dirname "${BASH_SOURCE[0]:-$0}")/.." && pwd)" || exit 2   # Projektstamm: eine Ebene über testscripte/

if [ $# -lt 3 ]; then
    sed -n '2,38p' "${BASH_SOURCE[0]:-$0}" | sed 's/^# \{0,1\}//'
    exit 2
fi
BAND="$(cd "$(dirname "$1")" && pwd)/$(basename "$1")"
LA="$2"
ST="$3"
shift 3
[ -f "$BAND" ] || { echo "Fehler: Band $BAND fehlt."; exit 2; }
case "$LA" in *[!0-7]*) echo "Fehler: Leitadresse nur oktal (0 bis 7)."; exit 2;; esac
[ ${#LA} -eq 4 ] || { echo "Fehler: Leitadresse vierstellig angeben (z. B. 2000)."; exit 2; }
if [ "$ST" != "-" ]; then
    case "$ST" in *[!0-7]*) echo "Fehler: Startadresse nur oktal oder -."; exit 2;; esac
    [ ${#ST} -eq 4 ] || { echo "Fehler: Startadresse vierstellig angeben (z. B. 4000) oder -."; exit 2; }
fi

BZ1="1003"
TASTEN2="H M+ E M- R"
OPT2=""
BZSOLL=""
BETRIEB=""
ZELLEN=()
for a in "$@"; do
    case "$a" in
        BETRIEB=*) BETRIEB="${a#BETRIEB=}";;
        TASTEN=*) TASTEN2="${a#TASTEN=}";;
        OPT=*) OPT2="${a#OPT=}";;
        BZ1=*) BZ1="${a#BZ1=}";;
        BZ=*) BZSOLL="${a#BZ=}";;
        [0-7][0-7][0-7][0-7]=*) ZELLEN+=("$a");;
        *) echo "Fehler: Argument '$a' nicht verstanden (BETRIEB=TEXT, TASTEN=FOLGE, OPT=ARGUMENTE, BZ1=WERT, BZ=WERT oder AAAA=WERT)."; exit 2;;
    esac
done

# Schalterstellung beim Laden: unter 02000 nur das KEP sperren, ab 02000 wird nie gesperrt (dort gilt 111111 ohne Wirkung auf das Laden)
if [ $((8#$LA)) -lt $((8#2000)) ]; then BASP_LADEN="100000"; else BASP_LADEN="111111"; fi
BASP_BETRIEB="111111"

T="$(mktemp -d)" || exit 2
if [ -z "$BAND_BEHALTEN" ]; then trap 'rm -rf "$T"' EXIT; fi

# 1. BIS-Minimalprogramm in einem Temp-Ordner assemblieren (die Quelle im Projekt bleibt unberührt)
mkdir "$T/bis" && cp "$BASIS/Assembler/Claude/BIS-Minimalprogramm/BIS-Minimalprogramm.asm" "$T/bis/" || exit 2
( cd "$BASIS/Assembler" && ./c82ass.sh -p "$T/bis" -s BIS-Minimalprogramm.asm --no-color -t "$T/bis.test" >"$T/asm.log" 2>&1 ) \
    || { echo "Fehler: BIS-Minimalprogramm nicht assemblierbar, siehe $T/asm.log"; BAND_BEHALTEN=1; exit 2; }

# 2. Nulltrommel mit KEP, darauf das BIS (nur laden, nicht ausführen)
python3 -I "$BASIS/testscripte/erzeuge_leere_trommel.py" --kep --aus "$T/trommel.txt" >/dev/null || exit 2
( cd "$BASIS" && python3 -I c8205_interp.py --MODUS=TEST --LOADONLY --trommel "$T/trommel.txt" "$T/bis.test" >"$T/load.log" 2>&1 ) \
    || { echo "Fehler: BIS nicht ladbar, siehe $T/load.log"; BAND_BEHALTEN=1; exit 2; }

# 3. Bänder: Lauf 1 = Vorspann + Band (mit seinem /), Lauf 2 = Vorspann + Startbefehl oder BETRIEB-Text, mit /
UM="$BASIS/Hilfsprogramme/c8205_lochstreifen_umwandlung.py"
printf '21%s.' "$LA" > "$T/pre.text"
python3 -I "$UM" --ls-leser "$T/pre.text" --ls-stanzer "$T/pre.txt" --in-bin >/dev/null || exit 2
cat "$T/pre.txt" "$BAND" > "$T/band1.txt"
if [ "$ST" != "-" ] || [ -n "$BETRIEB" ]; then
    if [ -n "$BETRIEB" ]; then printf '%s/' "$BETRIEB" > "$T/post.text"; else printf '10%s000./' "$ST" > "$T/post.text"; fi
    python3 -I "$UM" --ls-leser "$T/post.text" --ls-stanzer "$T/post.txt" --in-bin >/dev/null || exit 2
    cat "$T/pre.txt" "$T/post.txt" > "$T/band2.txt"
fi

# 4. Ein Lauf: Testdatei mit dem Lader bei 1000 (wie bis_band_laden_und_starten.sh), Protokoll auswerten
lauf() {   # $1 Name, $2 Band, $3 BASP, $4 BZ-Soll ("" oder "-" = keiner), $5 Tastenfolge, $6 weitere Interpreter-Argumente, restliche Argumente: Zellen
    local name="$1" band="$2" basp="$3" bz="$4" tasten="$5" opt="$6"; shift 6
    {
        echo "Trommeldatei:"
        echo "#TROMMEL=KEEP"
        echo "#BZ=0777                      # Start bei 1000: die Tastenfolge H M+ E M- R zählt BZ um 1 weiter"
        echo "--leser1 $band"
        echo "1000: 00004600030 # 030 04600 ; K1 anwählen"
        echo "1001: 00000263025 # 025 kz_eingabe ; BIS: Wörter bis zum / lesen, der Startbefehl verlässt das BIS"
        echo "1002: 00000000020 # 020 0 ; Halt, falls kein Start erfolgte"
        echo "Tastenfolge:"
        echo "$tasten"
        echo "Prüfungen:"
        if [ -n "$bz" ] && [ "$bz" != "-" ]; then echo "BZ=$bz US=1"; else echo "US=1"; fi
        for z in "$@"; do echo "${z%%=*}: ${z#*=}   # erwartet"; done
    } > "$T/$name.test"
    ( cd "$BASIS" && python3 -I c8205_interp.py --MODUS=TEST --trommel "$T/trommel.txt" "$T/$name.test" --BASP="$basp" --stanzer1 "$T/$name.stanzer1" $opt >"$T/$name.log" 2>&1 )
    local rc=$?
    local n
    n="$(grep -o 'gesperrte_schreibzugriffe: *[0-9]*' "$T/$name.log" | tail -n 1 | grep -o '[0-9]*$')"
    echo "$name: --BASP=$basp, Interpreter rc=$rc, gesperrte_schreibzugriffe: ${n:-FEHLT}"
    if [ "$rc" -ne 0 ] || [ "${n:-x}" != "0" ]; then
        grep -E 'Bahnsperre|^Ende:|Test (wahr|falsch)|Pruefung|Prüfung|abweich' "$T/$name.log" | cut -c1-240 | head -n 8
    fi
    LAUF_RC=$rc
    LAUF_N="${n:-x}"
}

echo "Band: $(basename "$BAND"), Leitadresse $LA, Start ${ST}; Laden unter --BASP=$BASP_LADEN, Betrieb unter --BASP=$BASP_BETRIEB"
RC=0
lauf lauf1_laden "$T/band1.txt" "$BASP_LADEN" "$BZ1" "H M+ E M- R" ""
[ "$LAUF_RC" -ne 0 ] && RC="$LAUF_RC"
[ "$RC" -eq 0 ] && [ "$LAUF_N" != "0" ] && RC=10

if [ -f "$T/band2.txt" ]; then
    lauf lauf2_betrieb "$T/band2.txt" "$BASP_BETRIEB" "$BZSOLL" "$TASTEN2" "$OPT2" "${ZELLEN[@]}"
    [ "$LAUF_RC" -ne 0 ] && [ "$RC" -eq 0 ] && RC="$LAUF_RC"
    [ "$RC" -eq 0 ] && [ "$LAUF_N" != "0" ] && RC=10
else
    echo "Kein Start und kein BETRIEB angegeben: nur Lauf 1 (Laden)."
fi

if [ "$RC" -eq 0 ]; then echo "lochstreifen_basp_pruefen: in Ordnung (kein gesperrter Schreibzugriff)"; else echo "lochstreifen_basp_pruefen: ABWEICHUNG (rc $RC)"; fi
[ -n "$BAND_BEHALTEN" ] && echo "Temp-Ordner behalten: $T"
exit "$RC"
