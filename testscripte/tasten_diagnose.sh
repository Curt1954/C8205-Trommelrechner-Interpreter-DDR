#!/bin/bash
# tasten_diagnose.sh - Messhilfe zum Befund "nach mt-0001 gehen im Terminal keine Tasten mehr" (Linux, X11). Nur lesend, aendert nichts.
#
# Zweck: Im Zustand mit toten Tasten (nach dem Lauf, Terminal A reagiert nicht) aus einem ZWEITEN, funktionierenden Terminal B aufrufen:
#     bash testscripte/tasten_diagnose.sh            # schreibt auch nach tasten_diagnose_<Zeit>.txt im aktuellen Ordner
# Der Bericht zeigt, wo die Tasten haengenbleiben: Terminalmodus und Vordergrundgruppe von Terminal A (Pseudoterminals /dev/pts/N), Prozesse, die
# dort noch leben, Eingabefokus und gedrueckt gehaltene Tasten im X-Server, Eingabemethode (IBus), uebrig gebliebene Fenster von GRAFIK/Commander.
# Dazu die Datei an den Entwickler zurueckgeben, zusammen mit der Angabe: Terminal-Programm, und ob die Tasten auch in einem ANDEREN Programm
# (Browser, Editor) tot waren.
# Jedes Kommando ist freiwillig: fehlt ein Werkzeug (xdotool, xprop, xinput, xset, ibus), steht "nicht vorhanden"; kein Kommando laeuft laenger als 5 s.
# Rueckgabecode immer 0.
export LC_ALL=C.UTF-8
AUS="tasten_diagnose_$(date +%Y%m%d-%H%M%S).txt"

kopf() { printf '\n### %s\n' "$*"; }
ausf() {                        # ausf <Kommando ...>: Kopfzeile und Ausgabe, falls das Programm da ist
    kopf "$*"
    if command -v "$1" >/dev/null 2>&1; then
        timeout 5 "$@" 2>&1 </dev/null | head -n 60
    else
        echo "(nicht vorhanden)"
    fi
}

{
echo "tasten_diagnose.sh $(date '+%d.%m.%Y %H:%M:%S')   Benutzer $(id -un)   Rechner $(hostname)"
kopf "Umgebung"
for n in XDG_SESSION_TYPE XDG_CURRENT_DESKTOP DISPLAY WAYLAND_DISPLAY XMODIFIERS GTK_IM_MODULE QT_IM_MODULE TERM; do
    printf '%-20s %s\n' "$n" "${!n:-(nicht gesetzt)}"
done

kopf "Prozesse (Projekt, Abspieler, Eingabemethode): pid ppid pgid sid stat tty wchan alter args"
ps -eo pid,ppid,pgid,sid,stat,tty,wchan:14,etime,args 2>/dev/null \
  | grep -E 'PID|c8205|bedien_commander|mt_lauf|start\.sh|pw-cat|paplay|aplay|ffplay|xclip|xsel|ibus|fcitx|python3' | grep -v -E 'grep -E|tasten_diagnose' | cut -c1-200 | head -n 60

kopf "Pseudoterminals: Modus (stty), Vordergrundgruppe (tpgid), Prozesse je Terminal"
for t in /dev/pts/[0-9]*; do
    [ -e "$t" ] || continue
    n="${t#/dev/pts/}"
    echo "--- pts/$n"
    timeout 5 stty -F "$t" -a 2>&1 </dev/null | head -n 12
    ps -t "pts/$n" -o pid,ppid,pgid,sid,tpgid,stat,wchan:14,etime,args 2>/dev/null | cut -c1-200 | head -n 20
done

kopf "X11-Eingabefokus"
if command -v xdotool >/dev/null 2>&1; then
    id="$(timeout 5 xdotool getwindowfocus 2>&1 </dev/null)"
    echo "xdotool getwindowfocus: $id"
    [ -n "$id" ] && timeout 5 xdotool getwindowname "$id" 2>&1 </dev/null
    [ -n "$id" ] && timeout 5 xdotool getwindowpid "$id" 2>&1 </dev/null
else
    echo "xdotool: nicht vorhanden"
fi
ausf xprop -root _NET_ACTIVE_WINDOW
ausf xset q

kopf "X11-Fenster, die zu GRAFIK oder Commander gehoeren (uebrig gebliebene Fenster?)"
if command -v xwininfo >/dev/null 2>&1; then
    timeout 5 xwininfo -root -tree 2>&1 </dev/null | grep -i -E 'Pult|Bedienpult|SW Ausgabe|Schreibwerk|HW-Check|Bedien-Commander|C 8205|tasten_tk_probe' | head -n 20
    echo "(Ende der Fensterliste)"
else
    echo "xwininfo: nicht vorhanden"
fi

kopf "Gedrueckt gehaltene Tasten im X-Server (haengende Taste oder Modifikator?)"
if command -v xinput >/dev/null 2>&1; then
    timeout 5 xinput list --short 2>&1 </dev/null | head -n 30
    for dev in "Virtual core keyboard" "Virtual core XTEST keyboard"; do
        echo "--- $dev"
        timeout 5 xinput query-state "$dev" 2>&1 </dev/null | grep -E 'key\[[0-9]+\]=down|Class|error|not' | head -n 20
    done
    kopf "Sieht der X-Server die Tasten? 4 s lang irgendeine Taste tippen (Zeilen mit RawKeyPress/KeyPress = ja, keine Zeile = nein)"
    timeout 4 xinput test-xi2 --root 2>&1 </dev/null | grep -E 'KeyPress|KeyRelease' | head -n 10
    echo "(Ende des Tastentests)"
else
    echo "xinput: nicht vorhanden"
fi

kopf "Eingabemethode"
ausf ibus engine
ausf ibus version
if command -v pgrep >/dev/null 2>&1; then pgrep -a -f 'ibus|fcitx' 2>/dev/null | cut -c1-160 | head -n 10; fi
} 2>&1 | tee "$AUS"

echo
echo "Bericht: $PWD/$AUS"
exit 0
