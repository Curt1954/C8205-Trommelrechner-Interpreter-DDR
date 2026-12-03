#!/usr/bin/env bash
# Trommel leeren, KEP laden, 
# Pfade kommen aus pfade.include (BASIS, TROMMEL, LESER1, LOCHSTREIFEN).

# pfade.include liegt neben diesem Skript (Benutzer-Scripte/), ersatzweise eine Ebene darüber.
# Sie setzt BASIS, TROMMEL, LESER1, LOCHSTREIFEN.
SKRIPTDIR=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
if [ -f "$SKRIPTDIR/pfade.include" ]; then
    . "$SKRIPTDIR/pfade.include"
elif [ -f "$SKRIPTDIR/../pfade.include" ]; then
    . "$SKRIPTDIR/../pfade.include"
else
    echo "Fehler: pfade.include nicht gefunden (gesucht in $SKRIPTDIR und darüber)."
    exit 1
fi

# Name des Programms (Quelle: Lochstreifen/im_KEP-Format/BIS-Minimalprogramm/<name>.kep)
PROGRAMM=KEP-Kleines Eingabeprogramm


echo
echo "Automatik:  KEP laden mit TEST-Interpreter"
echo

echo
echo "Achtung: Trommel wird gelöscht."
echo "Fortsetzen [y/N]?"
read -r _frage

if [ "$_frage" != "y" ]; then
    echo "Abgebrochen."
    exit 0
fi

rm  "$LESER1"/*.obj  "$LESER1"/*.kep 

# Leertrommel bereitstellen
if [ ! -f "$TROMMEL/Trommelvorlagen/Leertrommel.txt" ]; then
    echo "Fehler: Trommelvorlagen/Leertrommel.txt fehlt."
    exit 1
fi

cp "$TROMMEL/Trommelvorlagen/Leertrommel.txt" "$TROMMEL/trommel.txt" || exit 1
echo
echo "Trommel LEER"
head -n1 "$TROMMEL/trommel.txt"


# KEP Laden
KEPTEST="$LOCHSTREIFEN/das_KEP_im_TEST-Format/bsp_5_18_kep.test"
cd "$BASIS" || exit 1
./c8205_interpreter.sh "$KEPTEST"
echo
echo "Trommel KEP"
head -n1 "$TROMMEL/trommel.txt"
exit $rc
