#!/usr/bin/env bash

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

echo
echo "Zeitmessung: gk_ausgabe.obj mittels BIS laden (Trommelzeit schnell: gleiche Zahl, rund 4mal schneller)"
echo

cd "$BASIS" || exit 1

cp Lochstreifen/im_BIS-Format/Selbststartprogramme/geschwindigkeitstest.obj  ./virtuelle_Geraete/Leser1/
python3 testscripte/bis_lesegeschwindigkeit.py ./virtuelle_Geraete/Leser1/geschwindigkeitstest.obj --trommel Trommel/trommel.txt --trommelzeit schnell --info

cp Lochstreifen/im_BIS-Format/Unterprogramme/gk_ausgabe.obj  ./virtuelle_Geraete/Leser1/
python3 testscripte/bis_lesegeschwindigkeit.py ./virtuelle_Geraete/Leser1/gk_ausgabe.obj --trommel Trommel/trommel.txt --trommelzeit schnell --info


