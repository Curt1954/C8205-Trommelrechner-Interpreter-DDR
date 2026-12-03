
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


PROGRAMM="BIS-Minimalprogramm"

clear
echo
echo "Automatik:  BIS mittels KEP laden"
echo

echo
echo "Achtung: Trommel wird gelöscht."
echo "Fortsetzen [y/N]?"
read -r _frage

if [ "$_frage" != "y" ]; then
    echo "Abgebrochen."
    exit 0
fi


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
echo
echo
echo "Starte Test-Interpreter -- KEP laden"
KEPTEST="$LOCHSTREIFEN"/das_KEP_im_TEST-Format/bsp_5_18_kep.test
cd "$BASIS" || exit 1
./c8205_interpreter.sh "$KEPTEST" >/dev/null
echo
echo "Trommel KEP"
head -n1 "$TROMMEL/trommel.txt"

rm -f "$LESER1"/*.obj "$LESER1"/*.kep


QUELLE="$LOCHSTREIFEN/im_KEP-Format/BIS-Minimalprogramm/$PROGRAMM.kep"
ZIEL="$LESER1/$PROGRAMM.kep"

# BIS Laden: fertigen Lochstreifen in Leser 1 legen, sonst neu assemblieren
cp "$QUELLE" "$ZIEL" 2>/dev/null
if [ ! -f "$ZIEL" ]; then
    # c82ass läuft nur aus Assembler/; --ABSPR schreibt <name>.kep in den mit -o genannten Ordner
    ( cd "$BASIS/Assembler" && \
      ./c82ass.sh -p Claude/BIS-Minimalprogramm -s "$PROGRAMM.asm" -o "$LESER1" --ABSPR 1>/dev/null) || {
        echo "Fehler: Assemblieren von $PROGRAMM.asm fehlgeschlagen."
        exit 1
    }
    echo "BIS neu assembliert"
    [ -f "$ZIEL" ] && cp "$ZIEL" "$QUELLE"
else
  echo "BIS-Minimalprogramm aus LOCHSTREIFEN wird verwendet."
fi

cd "$BASIS" || exit 1
if [ ! -f "$ZIEL" ]; then
    echo "Fehler: $ZIEL fehlt."
    exit 1
fi
echo "$ZIEL  vorhanden"
##"$BASIS"/Hilfsprogramme/c8205_lochstreifen_anzeige.py --text --LS-LESER "$BASIS"/virtuelle_Geraete/Leser1 | cut -c1-100 | head -n 10

echo
echo
echo "Starte Grafikinterpreter - BIS Laden"
echo "./c8205_grafik.sh --ohne-fenster --STUMM --entwickler-tasten \"H G M+ E E M- K1 R\" --trommelzeit schnell --LS-LESER-TYP=FS751"
echo
echo "Nach 15 s wird der Grafik-Interpreter automatisch beendet"
echo
# Grafikprogramm starten
./c8205_grafik.sh \
    --ohne-fenster \
    --STUMM \
    --entwickler-tasten "H G M+ E E M- K1 R" \
    --trommelzeit schnell \
    --LS-LESER-TYP=FS751 \
    --BASP 000000

#./c8205_grafik.sh --trommelzeit schnell --LS-LESER-TYP=FS751
rc=$?

echo
echo "Trommel BIS"
head -n1 "$TROMMEL/trommel.txt"
#exit $rc

rm -f "$LESER1"/*.obj "$LESER1"/*.kep



# BIS-Anschlusstest: immer frisch assemblieren (Ausgabe direkt nach Leser 1), damit keine veraltete .obj geladen wird.
# Der Anschlusstest ist ein Baustein: --BAUSTEIN prueft, dass er keine essentielle Zelle des Minimalprogramms beschreibt.
( cd "$BASIS/Assembler" && \
  ./c82ass.sh -p Claude/BIS-Anschlusstest -s BIS-Anschlusstest.asm -o "$LESER1" --BAUSTEIN 1>/dev/null) || {
    echo "Fehler: Assemblieren von BIS-Anschlusstest.asm fehlgeschlagen."
    exit 1
}
echo "BIS-Anschlusstest neu assembliert"
if [ ! -f "$LESER1/BIS-Anschlusstest.obj" ]; then
    echo "Fehler: $LESER1/BIS-Anschlusstest.obj fehlt."
    exit 1
fi

echo
echo
echo "Starte Anschlußtest"
echo
echo "Nach dem Einschalten wird mit H G K1 R der Lochstreifen (der Test-Baustein) eingelesen."
echo "Der Sofortbefehl am Bandende (Sprung, kein Stopp) richtet den Baustein ein: es erfolgt die Ausschrift  Kennzeichen 3 .. 9 oder + B D eintippen"
echo "Dann ist das Lochstreifenende erreicht und der Automat wartet auf eine Eingabe."
echo "Mit H G K0 SW R wird die Eingabe ueber das eingestellte SW ermoeglicht."
echo "Die Eingabe einer Vier:"
echo "4K1 = 4"
echo "zeigt das obige Druckbild."
echo "Danach geht das Programm zu einer neuen Eingabe eines 1.KZ ueber."
echo "Statt einer 4 koennen die anderen oben angegebenen Kennzeichen eingegeben werden."
echo "Mit / wird das Programm beendet."
echo
echo "Achtung: wegen der enthaltenen Kanalanwahl kann die Eingabe nur ueber K0 erfolgen !"
echo "Achtung: wegen der explizit programmierten Kanalanwahl funktioniert das Lochbandende / nach dem Laden des Programmes nicht,"
echo "         wenn man nicht nach der Eingabe von / im K0 mit Taste K1 auf den Lade-Lochband-Kanal zurueckschaltet"
echo
read _weiter


./c8205_grafik.sh --trommelzeit echt --HWCHECK  --BASP=100000

./Hilfsprogramme/c8205_basp_setzen.py --BASP=111100

