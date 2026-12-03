#!/bin/bash
# qliste_pruefen.sh - Selbstpruefung der Quellliste (--QLISTE): Speicherbild des Originals gegen das der .qlst
# Aufruf: bash testscripte/qliste_pruefen.sh [--binary PFAD] [-v] <ordner_mit_asm> <name>   (Ordner relativ zu Assembler/ oder absolut; ohne .asm)
#   oder: bash testscripte/qliste_pruefen.sh [--binary PFAD] [-v] --alle                    (alle .asm unter Assembler/ ausser Regressionstest/, meldet nur Abweichungen)
#   --binary PFAD  anderes Binary als Assembler/_Linux/c82ass pruefen (so ruft pruefe_alles.sh es auf, auch mit dem Sanitizer-Binary)
#   -v             bei --alle auch die Programme nennen, die schon im Original abbrechen
# Ablauf: Original mit --QLISTE assemblieren, die .qlst mit --no-opt assemblieren und je Adresse den Wert aus beiden .test vergleichen
#         (Zeilen "AAAA: 11 Oktalziffern").
# Gearbeitet wird in einem temporaeren Verzeichnis (Programmordner mit Nachbardateien und alle *.macro, *.inc, *.opsym des Baums mit gleichem Pfad);
#         im Projekt entstehen keine Dateien, auch keine projekdetails.
# Ein Programm, das schon ohne --QLISTE mit Rueckgabecode 16 abbricht (Teildatei, beabsichtigtes Fehlerprogramm), gilt nicht als Abweichung;
#         es wird bei --alle nur gezaehlt. Bricht es nur mit --QLISTE ab oder mit einem anderen Rueckgabecode (Sanitizer-Meldung), ist das ein Fehler.
# Rueckgabe: 0 = alle gleich, 1 = Abweichung oder Abbruch der .qlst, 3 = Aufruf/Umgebung falsch.
export LC_ALL=C.UTF-8
WURZEL="$(cd "$(dirname "$0")/.." && pwd)"
BIN="$WURZEL/Assembler/_Linux/c82ass"
VERBOSE=0
ARGS=()
while [ $# -gt 0 ]; do
    case "$1" in
        --binary) shift; [ -n "$1" ] || { echo "qliste_pruefen: --binary erwartet einen Pfad"; exit 3; }
                  d="$(cd "$(dirname "$1")" 2>/dev/null && pwd)" || { echo "qliste_pruefen: Verzeichnis von $1 fehlt"; exit 3; }
                  BIN="$d/$(basename "$1")" ;;
        -v)       VERBOSE=1 ;;
        *)        ARGS+=("$1") ;;
    esac
    shift
done
set -- "${ARGS[@]}"
[ -x "$BIN" ] || { echo "qliste_pruefen: $BIN fehlt"; exit 3; }
TMP="$(mktemp -d)" || exit 3
trap 'rm -rf "$TMP"' EXIT
MAKROS="$WURZEL/Assembler/c82ass.makros"; [ -f "$MAKROS" ] || MAKROS="$WURZEL/Assembler/Sourcecode/c82ass.makros"
OPSYMTAB="$WURZEL/Assembler/c82ass.opsym"; [ -f "$OPSYMTAB" ] || OPSYMTAB="$WURZEL/Assembler/Sourcecode/c82ass.opsym"
cp "$MAKROS" "$TMP/" 2>/dev/null; cp "$OPSYMTAB" "$TMP/" 2>/dev/null
# projektspezifische Makro-, Include- und Namensdateien mit gleichem Pfad in den Arbeitsbaum (wie regressionstest.sh)
( cd "$WURZEL/Assembler" && find . \( -name '*.macro' -o -name '*.inc' -o -name '*.opsym' \) -not -path './Regressionstest/*' -not -path './Sourcecode/*' ) | sed 's#^\./##' | while read -r mf; do
    mkdir -p "$TMP/w/$(dirname "$mf")"; cp "$WURZEL/Assembler/$mf" "$TMP/w/$mf"
done
speicherbild() { sed '/^Tastenfolge:/,$d' "$1" | grep -aE '^[0-7]{4}: [0-7]{11}' | sed -E 's/^([0-7]{4}): ([0-7]{11}).*/\1 \2/' | sort; }
# eins <Ordner absolut> <Name>: 0 = gleich, 1 = Abweichung oder Abbruch der .qlst, 2 = bricht schon ohne --QLISTE mit Rueckgabecode 16 ab
eins() {
    local ord="$1" name="$2" rel w tmp rc
    case "$ord" in "$WURZEL/Assembler") rel=".";; "$WURZEL/Assembler/"*) rel="${ord#"$WURZEL/Assembler/"}";; *) rel="extern";; esac
    w="$TMP/w/$rel"; mkdir -p "$w"
    find "$ord" -maxdepth 1 -type f ! \( -name '*.obj' -o -name '*.mqo' -o -name '*.sym' -o -name '*.dmp' -o -name '*.test' -o -name '*.log' -o -name '*.qlst' -o -name '*.kep' -o -name '*.rc' \) -exec cp {} "$w/" \;
    ( cd "$TMP" && "$BIN" -p "w/$rel" -s "$name.asm" --QLISTE --no-color > "$TMP/o1.txt" 2>&1 < /dev/null ); rc=$?
    if [ $rc -ne 0 ]; then
        if [ $rc -eq 16 ]; then
            ( cd "$TMP" && "$BIN" -p "w/$rel" -s "$name.asm" --no-color > /dev/null 2>&1 < /dev/null )
            if [ $? -eq 16 ]; then echo "ABBRUCH(Original, auch ohne --QLISTE) $rel/$name"; return 2; fi
            echo "ABBRUCH nur mit --QLISTE $rel/$name"; return 1
        fi
        echo "ABBRUCH(Original mit --QLISTE, Rueckgabecode $rc) $rel/$name"; return 1
    fi
    [ -f "$w/$name.qlst" ] || { echo "KEINE .qlst $rel/$name"; return 1; }
    tmp="$(mktemp -d -p "$TMP")"
    cp "$w/$name.qlst" "$tmp/q.asm"
    speicherbild "$w/$name.test" > "$tmp/s1.txt"
    ( cd "$TMP" && "$BIN" -p "$tmp" -s q.asm --no-opt --no-color > "$tmp/o2.txt" 2>&1 < /dev/null ) || { echo "ABBRUCH(qlst) $rel/$name"; head -n 3 "$tmp/o2.txt" | tail -n 1; rm -rf "$tmp"; return 1; }
    speicherbild "$tmp/q.test" > "$tmp/s2.txt"
    if cmp -s "$tmp/s1.txt" "$tmp/s2.txt"; then rm -rf "$tmp"; return 0; fi
    echo "ABWEICHUNG $rel/$name ($(diff "$tmp/s1.txt" "$tmp/s2.txt" | grep -c '^[<>]') Zeilen)"; rm -rf "$tmp"; return 1
}
if [ "$1" = "--alle" ]; then
    n=0; bad=0; orig=0
    while IFS= read -r a; do
        d="$(dirname "$a")"; b="$(basename "$a" .asm)"
        n=$((n+1))
        if [ $VERBOSE = 1 ]; then eins "$d" "$b"; r=$?; else eins "$d" "$b" | grep -v '^ABBRUCH(Original, auch ohne --QLISTE)'; r=${PIPESTATUS[0]}; fi
        case $r in 0) ;; 2) orig=$((orig+1));; *) bad=$((bad+1));; esac
    done < <(find "$WURZEL/Assembler" -name '*.asm' -not -path '*/Regressionstest/*' | sort)
    echo "qliste_pruefen: $n Programme, $bad mit Abweichung oder Abbruch der .qlst, $orig mit Abbruch schon im Original (nicht gezaehlt)"
    [ $bad -eq 0 ]; exit $?
fi
[ -n "$2" ] || { echo "Aufruf: $0 [--binary PFAD] [-v] <ordner> <name> | --alle"; exit 3; }
case "$1" in /*) ORD="$1";; *) ORD="$WURZEL/Assembler/$1";; esac
ORD="$(cd "$ORD" 2>/dev/null && pwd)" || { echo "qliste_pruefen: Ordner $1 fehlt"; exit 3; }
[ -f "$ORD/$2.asm" ] || { echo "qliste_pruefen: $ORD/$2.asm fehlt"; exit 3; }
eins "$ORD" "$2"; r=$?
[ $r -eq 0 ] && echo "qliste_pruefen: $2 gleich"
exit $r
