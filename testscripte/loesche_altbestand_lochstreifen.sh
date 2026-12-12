#!/bin/bash
# loesche_altbestand_lochstreifen.sh -- entfernt Dateien, die eine Lieferung nicht loeschen kann (Stand 09.12.2026).
# Aufruf (von ueberall; das Skript liegt in testscripte/):
#   bash testscripte/loesche_altbestand_lochstreifen.sh             nur anzeigen, was geloescht wuerde
#   bash testscripte/loesche_altbestand_lochstreifen.sh --loeschen  loeschen
# Geloescht werden: Tests/gk_ausgabe.test (nur, wenn Tests/gk_ausgabe_test.test da ist) und die veraltete Liste Assembler/Projekt_Gleitkomma/gk_ausgabe.qlst.
# Die Baender unter Sonstige/ stehen seit 09.12.2026 nicht mehr in der Liste (der Inhaber hat sie nach BIS-Bausteine/ und Selbststartprogramme/ verschoben).
# Rueckgabe: 0 in Ordnung, 2 Aufruf falsch.
BASIS="$(cd "$(dirname "${BASH_SOURCE[0]:-$0}")/.." && pwd)" || exit 2
LOESCHEN=0
case "$1" in "") ;; --loeschen) LOESCHEN=1;; *) sed -n '2,8p' "${BASH_SOURCE[0]:-$0}" | sed 's/^# \{0,1\}//'; exit 2;; esac
LISTE=(
  "Tests/gk_ausgabe.test"
  "Assembler/Projekt_Gleitkomma/gk_ausgabe.qlst"
)
for f in "${LISTE[@]}"; do
    [ -e "$BASIS/$f" ] || { echo "nicht vorhanden: $f"; continue; }
    if [ "$f" = "Tests/gk_ausgabe.test" ] && [ ! -e "$BASIS/Tests/gk_ausgabe_test.test" ]; then
        echo "uebersprungen (Tests/gk_ausgabe_test.test fehlt): $f"; continue
    fi
    if [ "$LOESCHEN" = 1 ]; then rm -f -- "$BASIS/$f" && echo "geloescht: $f"; else echo "wuerde loeschen: $f"; fi
done
[ "$LOESCHEN" = 1 ] || echo "(nur Anzeige; mit --loeschen wird geloescht)"
