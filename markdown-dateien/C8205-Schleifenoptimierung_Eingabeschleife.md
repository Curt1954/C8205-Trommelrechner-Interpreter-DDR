** Schleifenoptimierung der Ziffern-Eingabeschleife (Lage auf der Trommel) **

Version: 0.01-004

Stand 24.11.2026. Gehört zum Taktprotokoll (`C8205-Interpreter-GRAFIK_Beschreibung.md` §7.11) und zum Auswertungsskript
`testscripte/grafik_takt_schleife.py`. Das Dokument beschreibt das Verfahren, mit dem die Lage der Ziffernschleife des BIS-Minimalprogramms
(`Assembler/Claude/BIS-Minimalprogramm/BIS-Minimalprogramm.asm`) auf der Trommel untersucht wird, und zeigt es an einer Beispielrechnung.
**Stand der Messung:** Für das heutige BIS-Minimalprogramm ist die Ziffernschleife noch **nicht** gemessen. Die Zahlen in den Abschnitten 1, 3 und 4
stammen von einer früheren Fassung der Schleife (Anker 0064, Befehle auf 0064 bis 0076, Arbeitszellen 7634 bis 7636) und gelten für das
heutige Programm nicht; der Abschnitt 2 (Zeitmodell) gilt unverändert. Es wurde kein Programm geändert.

## 1 Ausgangslage der Beispielrechnung

Messwert aus `taktfile.log` (FS751, `--trommelzeit schnell`, Anker 0064): Die Ziffernvariante V1 (11 Befehle) braucht in
allen 2391 Durchläufen genau **352 Takte**. Davon sind 76 Takte feste Phasenzeiten, **276 Takte Wartezeit** auf die Trommel.
Das Protokoll hat insgesamt 1 325 855 Takte (ab Start gerechnet).

## 2 Zeitmodell (aus `grafik_trommel.py` und dem Protokoll abgelesen)

- Zeit in Wortzeiten (Takten, 104 µs). Jede Phase kostet 1 Takt. Ein Trommelzugriff wartet, bis der Sektor der Adresse
  (untere 5 Bit) unter dem Kopf liegt; der Zugriff selbst kostet nichts. Sektorfolge `PERM` (physisch, oktal):
  `00 15 32 07 24 01 16 33 10 25 02 17 34 11 26 03 20 35 12 27 04 21 36 13 30 05 22 37 14 31 06 23`.
  **Aufeinanderfolgende Adressen liegen 5 Takte auseinander**, physisch benachbarte Sektoren 1 Takt.
- Ablauf je Befehlsart (aus den Zeilen des Protokolls): Laden, Speichern, Addieren, `011`: Holen (Wartezeit), III 1, IV 1,
  Operandzugriff (Wartezeit), I 1, II 1. `616` (Schieben über `nz_3`): wie vorher, dazu 2 Takte für die weiteren
  Schiebeschritte (Wartezeit 1 je Schritt auf den Folgesektor). `311`: III 1, erster Zugriff, IV 1, zweiter Zugriff auf
  dieselbe Zelle (dafür immer **31 Takte Wartezeit**, weil ein Takt vergangen ist), I 1, II 1. `170` nicht genommen:
  III 1, I 1, II 1. Sprung (`004`, `000`): III 1, IV 1, Knoten 63 1, II 1 (4 Takte, Phase I entfällt).
- **Prüfung des Modells:** Das Nachspiel aller 247 770 Zeilen des Protokolls mit diesen Regeln und der Sektorfolge ergibt
  an jeder Zeile genau die protokollierte Zeit (0 Abweichungen); der V1-Durchlauf ergibt 352.

## 3 Was verschiebbar ist (Beispielrechnung)

Fest sind die Operanden der Befehle, die auf feste Tabellen und Schiebeketten zugreifen (im Beispiel der Operand von `011` auf Sektor 00 und der von
`616` auf Sektor 031), und die Zeit des Befehls `311` (31 Takte für den zweiten Zugriff auf dieselbe Zelle). Frei wählbar sind die Sektoren der
Befehle (nur aufeinanderfolgend, solange kein Sprung dazwischen liegt) und die Arbeitszellen der Schleife. Ein eingefügter Sprung (`000`, 4 Takte) macht
die Folgeadresse frei. Alle Zugriffe der anderen Varianten (V2 bis V12) wurden in die Bewertung einbezogen (Gesamtzeit des Protokolls nachgespielt).

## 4 Ergebnis der Beispielrechnung

| Lage | V1 je Durchlauf | Protokoll gesamt | Änderung |
|---|---|---|---|
| Ausgangslage (Befehle 0064 bis 0076, Arbeitszellen 7634 bis 7636) | 352 | 1 325 855 | – |
| **A** Befehle bleiben, nur drei Arbeitszellen versetzt | **256** | 1 079 072 | −18,6 % |
| **B** Befehle umgelagert, kein Sprung | 224 | 1 056 192 | −20,3 % |
| **C** Befehle umgelagert, ein Sprung hinter dem zweiten Befehl | 160 | 900 384 | −32,1 % |

Mehr als ein eingefügter Sprung bringt in der Rechnung nichts. Lage A fasst keine fremden Zellen an und ist der erste Schritt; nach der Rechnung bleiben von den
352 Takten 256 (76 feste Takte, 180 Wartetakte). B und C brauchen neun bis zwölf zusammenhängende Zellen auf bestimmten Sektoren; das erfordert, anderen Code zu verschieben oder eine freie Spur zu benutzen,
und ist eine Entscheidung des Inhabers.

**Gegenprobe der Lage A mit `--taktprotokoll`** (GRAFIK, `--trommelzeit schnell`, gleiches Lochband: `0 0` und acht Ziffern `1 2 3 4 5 6 7 0`, `.`, `:`;
Auswertung `grafik_takt_schleife.py --befehl 0064 --takte`): 352 Takte je Ziffernzyklus vor dem Umbau, **256** danach (8 Zyklen); je Ziffer 96 Takte weniger (−27 %).
Die Rechnung für Lage A ist damit bestätigt. Die Zahl −18,6 % bezieht sich auf das gesamte Protokoll `taktfile.log`, nicht auf die einzelne Ziffer.

## 5 Vorgehen für das BIS-Minimalprogramm (noch nicht durchgeführt)

1. `BIS-Minimalprogramm.asm` assemblieren (`Assembler/asm_und_test.sh`), aus der `.dmp` den ersten Befehl der Ziffernschleife (Anker) und die freien Zellen ablesen.
2. Das BIS-Minimalprogramm wie am Gerät auf die Trommel bringen (`testscripte/bis_ueber_kep_laden.sh`) und mit GRAFIK (`--trommelzeit schnell --taktprotokoll DATEI`) ein Lochband mit Ziffern eingeben lassen (Anhang A, Beschreibung §7.11).
3. `grafik_takt_schleife.py --befehl <Anker> --takte` auswerten: Takte je Ziffernzyklus, Varianten, Wartezeiten.
4. Das Zeitmodell aus Abschnitt 2 an den Zeilen des Protokolls nachspielen (Soll: 0 Abweichungen) und damit Lagen der Arbeitszellen und Befehle bewerten.
5. Den Umbau mit `asm_und_test.sh` und den Tests des BIS-Minimalprogramms prüfen und die Gegenprobe mit demselben Lochband wiederholen.

## 6 Grenzen

- Das Ergebnis gilt für die Eingabe des Lochbands, mit dem gemessen wurde (FS751, schnell). Die Wartezeit auf das Zeichen im Eingabe-Halt ist nicht enthalten (virtuelle Zeit steht dort still).
- Frei in der `.dmp` heißt nicht frei auf der Trommel: Lücken (`spa`, `equ`) lassen den Trommelinhalt unberührt; ob geladene Bausteine dort Daten haben, ist zu prüfen (Abschnitt „Freie Zellen“ in `C8205-Interpreter-BIS.md`).
- Nicht untersucht: ein anderer Befehl statt `311` mit `170` (er kostet allein mindestens 35 Takte). Nicht auf Windows geprüft.
