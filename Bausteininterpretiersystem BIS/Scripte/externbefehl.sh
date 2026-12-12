#!/usr/bin/env bash
# externbefehl.sh - Externbefehlserfassung (BIS) von ueberall starten
#
# Aufruf (aus jedem Verzeichnis):
#   externbefehl.sh [-e|-c] [<Projekt> [<Quelle>]]
#   externbefehl.sh [-e|-c] -p <Projekt> [-s <Quelle>]        (wie bei den Python-Skripten)
#
#   -e, --erfassen   Fenster-Editor externbefehlserfassung.py (Vorgabe)
#   -c, --pruefen, --COMPILE
#                    kein Fenster: externbefehlspruefung.py prueft und schreibt .obj und .lst
#   -p <Projekt>     wie <Projekt>; Schalter und Optionen duerfen in beliebiger Reihenfolge stehen
#   -s <Quelle>      wie <Quelle>
#   <Projekt>        Projektname (Ordner unter Externprogramme/Projekte/), Pfad zu einem Projektordner oder zu einer
#                    Quelldatei darin (.ext/.obj/.lst/.soll; dann ist <Quelle> ueberfluessig)
#   <Quelle>         Quellprogramm im Projektordner, Vorgabe: Name des Projekts (Endung .ext darf fehlen;
#                    .obj / .lst / .soll gleichen Namens werden auf das .ext zurueckgefuehrt)
#
# Ohne <Projekt>: steht das Terminal in einem Projektordner unter Externprogramme/Projekte/, gilt dieser.
# Fuer Midnight Commander passen die Argumente "%d" "%f" (Ordner, Datei unter dem Cursor).
#
# Das Skript darf kopiert oder gelinkt werden (z. B. ~/bin/ebf). Den Projektordner mit Externprogramme/Scripte/
# findet es der Reihe nach: ueber den eigenen Ort, aufwaerts vom angegebenen Projektordner und vom aktuellen
# Verzeichnis, ueber die Umgebungsvariable C8205_WURZEL, zuletzt unter /home/shared_folder_1/scan/fertig/neu.
# Rueckgabecode: der des aufgerufenen Programms (0 ok, 16 Fehler im Quellprogramm, 2 Aufruf falsch).

SELF="$(readlink -f "${BASH_SOURCE[0]}")"
PYTHON="${PYTHON:-python3}"
PRUEF="Externprogramme/Scripte/externbefehlspruefung.py"

hilfe() { awk 'NR>=2 { if ($0 !~ /^#/) exit; print }' "$SELF" | sed 's/^# \{0,1\}//'; exit "${1:-0}"; }

modus=erfassung
projekt=""
quelle=""
pos=()
while [ $# -gt 0 ]; do
    case "$1" in
        -e|--erfassen) modus=erfassung ;;
        -c|--pruefen|--COMPILE|--compile) modus=pruefung ;;
        -h|--help)     hilfe 0 ;;
        -p|-s)
            if [ $# -lt 2 ]; then echo "Schalter $1 braucht ein Argument." >&2; exit 2; fi
            if [ "$1" = "-p" ]; then projekt="$2"; else quelle="$2"; fi
            shift ;;
        --)            shift; pos+=("$@"); break ;;
        -*)            echo "Unbekannter Schalter: $1" >&2; exit 2 ;;
        *)             pos+=("$1") ;;
    esac
    shift
done
# freie Argumente: erstes = Projekt, zweites = Quelle (soweit nicht mit -p / -s gegeben)
for arg in "${pos[@]}"; do
    if   [ -z "$projekt" ]; then projekt="$arg"
    elif [ -z "$quelle"  ]; then quelle="$arg"
    else echo "Zu viele Argumente: $arg" >&2; exit 2
    fi
done

# Pfad zu einer vorhandenen Datei statt zu einem Projektordner: Ordner und Quelle daraus ableiten
if [ -n "$projekt" ] && [ -f "$projekt" ]; then
    [ -n "$quelle" ] || quelle="$(basename "$projekt")"
    projekt="$(dirname "$projekt")"
fi

# --- Projektwurzel (Ordner, der Externprogramme/ enthaelt) suchen
hat_wurzel() { [ -f "$1/$PRUEF" ]; }
aufwaerts() {   # $1 = Ordner; gibt die erste Wurzel aufwaerts aus
    local d="$1"
    while [ -n "$d" ] && [ "$d" != "/" ]; do
        if hat_wurzel "$d"; then echo "$d"; return 0; fi
        d="$(dirname "$d")"
    done
    return 1
}
suche_wurzel() {
    local w
    aufwaerts "$(dirname "$SELF")" && return   # wie externbefehl.py: aufwaerts vom eigenen Ort (Skript liegt unter dem Stamm)
    if [ -n "$projekt" ] && [ -d "$projekt" ]; then
        aufwaerts "$(readlink -f "$projekt")" && return
    fi
    aufwaerts "$PWD" && return
    for w in "$C8205_WURZEL" /home/shared_folder_1/scan/fertig/neu; do
        [ -n "$w" ] && hat_wurzel "$w" && { echo "$w"; return; }
    done
    return 1
}
WURZEL="$(suche_wurzel)"
if [ -z "$WURZEL" ]; then
    echo "Projektwurzel nicht gefunden (Externprogramme/Scripte/externbefehlspruefung.py)." >&2
    echo "Aus einem Ordner unter dem Projekt starten oder C8205_WURZEL setzen." >&2
    exit 2
fi
SCRIPTE="$WURZEL/Externprogramme/Scripte"
PROJEKTE="$WURZEL/Externprogramme/Projekte"

if [ -z "$projekt" ]; then
    if [ "$(dirname "$PWD")" = "$PROJEKTE" ]; then
        projekt="$PWD"
    else
        hilfe 2
    fi
fi

# --- Projektordner: vorhandener Pfad, sonst Name unter Projekte/, sonst neues Projekt (nur Erfassung)
if [ -d "$projekt" ]; then
    projekt="$(readlink -f "$projekt")"
elif [ -d "$PROJEKTE/$projekt" ]; then
    projekt="$PROJEKTE/$projekt"
elif [ "$modus" = pruefung ]; then
    echo "Projekt nicht gefunden: $projekt (gesucht in $PROJEKTE)" >&2
    exit 2
fi

# --- Quelle: Vorgabe Projektname; .obj/.lst/.soll -> Name ohne Endung (.ext wird gefunden)
[ -n "$quelle" ] || quelle="$(basename "$projekt")"
case "$quelle" in
    *.obj|*.lst|*.soll) quelle="${quelle%.*}" ;;
esac

programm="$SCRIPTE/externbefehls${modus}.py"
if [ ! -f "$programm" ]; then
    echo "Programm fehlt: $programm" >&2
    exit 2
fi
exec "$PYTHON" "$programm" -p "$projekt" -s "$quelle"
