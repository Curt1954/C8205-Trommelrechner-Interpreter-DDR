#!/bin/bash
# grafik_messen_pfad.sh - laedt ein assembliertes Programm auf eine Nulltrommel und misst einen Lauf im GRAFIK-Interpreter
# Aufruf (aus dem Projektverzeichnis, nach Assembler/asm_und_test.sh):
#   testscripte/grafik_messen_pfad.sh Claude/eingabeprogramm_wort2z eingabeprogramm_wort2z BANDDATEI [START_ADRESSE [SPRUNG]]
# BANDDATEI: Lochstreifen als Textdatei (eine Zeile je Lochzeile, 8 Bit), z. B. nur der gueltige Durchgang aus
#   Test-virtuelleGeraete/Leser1/eingabeprogramm_wort2z.txt (tail -n 18). Ausgabe: Takte je Befehl ab START_ADRESSE (Vorgabe 3006).
# SPRUNG (oktal, optional): fuer Programme, die nicht auf Zelle 0000 anlaufen (z. B. Testhauptprogramm auf 2000): in der MESSKOPIE der
#   Trommel wird Zelle 0000 := 000 SPRUNG gesetzt, dann startet "H G R" dort. Ohne SPRUNG bleibt Zelle 0000 wie assembliert.
# Die Dateien liegen in /tmp/pfadmessung; Protokoll: /tmp/pfadmessung/takt.tsv. Fuer Zweige und Schleifen mit Varianten danach:
#   python3 testscripte/grafik_takt_schleife.py /tmp/pfadmessung/takt.tsv --befehl <Ankeradresse> --takte --voll
set -e
export LC_ALL=C.UTF-8
O=$1; N=$2; BAND=$3; START=${4:-3006}
W=/tmp/pfadmessung; rm -rf $W; mkdir -p $W/l1 $W/l2
python3 - <<PY
with open('$W/tr.txt','w') as f:
    for a in range(4096): f.write(f'{a:04o}: 00000000000\n')
PY
python3 -I c8205_interp.py --MODUS=TEST --LOADONLY --trommel $W/tr.txt Assembler/$O/$N.test > /dev/null 2>&1
if [ -n "$5" ]; then   # Zelle 0000 der Messkopie := 000 SPRUNG (Wort = Adresse * 01000)
  printf -v WORT0 '%011o' $((8#$5 * 8#1000))
  sed -i "s/^0000: .*/0000: $WORT0/" $W/tr.txt
fi
cp "$BAND" $W/l1/band.txt
PK_VOR=$(python3 testscripte/papierkorb_sauber.py vor)    # Aufgabe 025 A6: GRAFIK legt eine Papierdatei an, nach dem Lauf wieder entfernen
timeout 120 python3 c8205_grafik.py --ohne-fenster --STUMM --trommelzeit schnell --trommel $W/tr.txt \
  --leser1 $W/l1 --leser2 $W/l2 --entwickler-tasten "H G K1 R" --taktprotokoll $W/takt.tsv | grep -E "^Ende" || true
python3 testscripte/papierkorb_sauber.py nach "$PK_VOR"
python3 testscripte/grafik_pfad_takte.py $W/takt.tsv $START
