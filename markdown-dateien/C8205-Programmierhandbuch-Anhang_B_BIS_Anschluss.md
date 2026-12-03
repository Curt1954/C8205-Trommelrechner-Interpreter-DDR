# C 8205 – Programmierhandbuch für Claude, Anhang B: Das BIS-Minimalprogramm

Version: 0.01-043

Gehört zu `C8205-Programmierhandbuch_fuer_Claude.md` (Wurzel des Projekts). Nur lesen, wenn ein Programm an das BIS-Minimalprogramm anschließt (laufende Arbeiten), wenn eine `.obj` über das BIS geladen oder nachgebildet werden soll (Abschnitt „Laden einer `.obj`“) oder wenn ein Baustein mit eigenem Kennzeichen geschrieben werden soll (dann `Funktionale Nachprogrammierung BIS-Bausteine.md`, Abschnitt „Bausteine schreiben“; hier nur der Verweis am Ende).

Quelle: Quelltext `Assembler/Claude/BIS-Minimalprogramm/BIS-Minimalprogramm.asm` (Code in 0040 bis 0377) und `Bausteininterpretiersystem BIS/markdown-dateien/C8205-Interpreter-BIS.md`. Die Ansprungzellen sind **fest**, der übrige Code darf verschoben werden. Es gibt **kein Hauptprogramm**; Zelle 0000 enthält den Sprung `000 0263` in UP-LPR (Pultstart `H G R`), die Zellen 0001 bis 0037 sind freigehalten (Spur 0 gehört dem KEP).

Adressen der Arbeitszellen des Minimalprogramms stehen in dieser Datei nicht (Festlegung des Inhabers, 01.12.2026): Maßgeblich ist die Sperrtabelle, BIS-Dokumentation 1.5.2.5, Tabelle 11, oder die `.sym`.

| Zelle | Bedeutung |
|---|---|
| 0053 / 0100 / 0276 | Druck, Aufruf `025 <Zelle>`, **Wort in R1 (7773)**, Schreibwerk als Kanal K2 vorher angewählt; R1 bleibt unverändert; Rückkehr über `pr`. Beispiel R1 = 07654321065: **0276** `triadendruck` druckt alle 11 Oktalziffern in Gruppen zu 4 (`0765 4321 065`); **0100** `adressdruck` die Ziffern 5 bis 8 (`4321`); **0053** `befehlsdruck` die Ziffern 5 bis 11 in Gruppen 4 und 3 (`4321 065`). Die drei Zellen liegen fest (feste Sprünge, keine Zeiger 025), der Code dahinter darf verschoben werden; Externbefehle +33 (0053), +32 (0100), +31 (0276) |
| 0262 | Eingabe eines Wortes mit Kennzeichen (Aufruf `025 0262`), Kanal vom Aufrufer angewählt; liefert das Wort im AC und speichert nicht; Rückkehr bei K1 = 0 oder `/` |
| 0263 | Eingabe eines Programmstückes (UP-LPR); endet nur bei `/` |
| 0316 | Adresseneingabe (`adr_eingab`); Ergebnis im AC (Adresse · 01000) |
| 0203 bis 0211, 0220, 0222, 0224 | Anschlusszellen der Kennzeichen K1 = 3 bis 9, `+`, `B`, `D` (0200 + Zeichencode, je mit Inhalt 0 reserviert) |
| Arbeitsbereich 7600 bis 7777 | Arbeitszellen des Minimalprogramms: `adr_rs`, `lak`, `zr_c`, `k2adr`, `ex`, `ex1`, `pr`, `PB`, `PB1`, `rueck_kz`, `LAC`, `PS`, `PS1`, `ende_c`, `kzz`, `PX`, `PX1`, `PA`, `PA1`, `pw`, `wort`, `k1h`, `pm`, `rueck_w`, `RA`, `LA1` bis `LA9` (34 Zellen). **Ihre Adressen stehen nur in der Sperrtabelle** (BIS-Dokumentation 1.5.2.5, Tabelle 11) und in der `.sym`, nicht hier; dort steht auch, welche Zellen für Bausteine gesperrt (essentiell) sind: `rueck_kz`, `PS`, `PS1`, `LAC`, `RA`, `LA1` bis `LA9`, `PA1`, `PB1`, `PX1` (17 Zellen). Alle anderen belegt das Minimalprogramm bei jedem Eintritt neu; ein Baustein darf sie verändern. Kurz: `PS`/`PS1` Leitbefehl `240` auf HLA + RA und Folgezelle `000 inc`; `PA`/`PA1`, `PB`/`PB1`, `PX`/`PX1` Ausführungszelle und Folgezelle der Anschlusszellen (K1 = 3 bis 9 und `+`, K1 = B, D, `/` und 2, K1 = 1); `RA` Relativadresse; `LA1` bis `LA9` Leitadressen (`LA1` ist die Hauptleitadresse); `LAC` = `LA1` + 0240; `rueck_kz` Rückkehr von UP-LPR (0263), `rueck_w` Rückkehr des Aufrufs 0262, `ende_c` Ziel von `/`, `kzz` Wortende bei K1 = 0, `k1h` Sprungziel des Wortendes; `ex`/`ex1`, `pm`, `pw`, `pr` Druck; `k2adr` Adresse von LAk, `lak`, `wort`, `adr_rs`, `zr_c` Zwischenwerte (Wort, Leitadresse, Rückkehr, ZR) |
| Nullspur 7640 bis 7677 | verkürzte Nullspur (für `616` und `641 nz_16`): die 16 Nullzellen der Lagen 16 bis 31 müssen 0 sein (Tabelle 11); die 16 übrigen Zellen trägt das Minimalprogramm für einige der Arbeitszellen oben, die es bei jedem Eintritt oder je Wort neu belegt; ein Baustein darf die Spur überschreiben |
| 7773 | R1: Übergabezelle der Druckprogramme |
| 7777 | Transportzelle für den AC (vom Minimalprogramm nicht benutzt) |
| 0400 bis 0477 | im Minimalprogramm frei (Anschlusszellen 403 bis 410, 430) |
| 7540 bis 7575 | Ansprungzellen Rechen-, Ausgabe- und Satzeingabeprogramme (Tabelle im BIS-Dokument) |

Die Zellen 7723 und 7724 benutzt das KEP als Leitbefehl und Hauptleitadresse; es läuft zeitlich vor dem Minimalprogramm und gibt alle Arbeitszellen frei, das Minimalprogramm darf sie belegen (Festlegung des Inhabers, 02.12.2026; welche Zellen es belegt, steht in Tabelle 11 der BIS-Dokumentation). Die Bausteine haben keine festen Ersatzzellen: Sie dürfen jede Arbeitszelle benutzen, die in der Sperrtabelle (BIS-Dokumentation Tabelle 11) nicht gesperrt ist, auch 7777 und R1 bis R3 (Funktionale Nachprogrammierung BIS-Bausteine, Tabelle 027).

**Anschlusszellen (203 bis 224, 403 bis 430, 7540 bis 7575): das zentrale Prinzip des BIS** (ausführlich im BIS-Dokument). Standalone-Programme und einfache Testprogramme brauchen nur ihren Assemblercode. Im Praxiseinsatz werden vorher ein oder mehrere Bausteine über das Minimalprogramm geladen, zuletzt das zu testende Programm; die Bausteine liegen in gewissen Grenzen frei im Speicher. Damit das Programm die Unterprogramme findet, ohne ihre Lage zu kennen, gibt es Anschlusszellen mit **festen, dauerhaft definierten Adressen** (sie gelten auch für Bausteine, die noch nicht programmiert sind):

- **Baustein:** schreibt beim Laden in seine Anschlusszelle einen Unterprogrammaufruf auf den Beginn seines Unterprogramms, z. B. `025 <UP-Beginn>`; das Minimalprogramm führt den Inhalt der Zelle aus (seit 18.11.2026). Das Rückkehrwort des Aufrufs (`000 PA1`, Folgezelle `PA1` der Ausführungszelle `PA`; die Adresse von `PA1` steht in der Sperrtabelle, Tabelle 11) führt nach `pa_ret`: Das Minimalprogramm speichert den AC als Wort und liest das nächste Kennzeichen (bei B und D: Rückkehrwort `000 PB1`, nichts wird gespeichert). Ein unbedingter Sprung `000 <UP-Beginn>` in der Zelle geht weiter, dann muss das Programm selbst zur Kennzeicheneingabe zurückkehren (z. B. nach 0262).
- **Programm:** ruft das Unterprogramm über die Anschlusszelle auf, `025 <Anschlusszelle>`, nie über die tatsächliche Lage des Bausteins.
- **Baustein nicht geladen:** Die Anschlusszelle ist undefiniert; das koordiniert der Bediener des Rechners, das Programm prüft es nicht.
- Die **Adresse** der Zelle ist fest, ihr **Inhalt** ist ein Eintrag, den der Baustein beim Laden schreibt. Die Belegung durch Minimalprogramm-Code ist deshalb kein Fehler, solange der Baustein nur den Eintrag überschreibt, der ihm gehört.
- Das Minimalprogramm selbst liegt fest und braucht keinen Eintrag: Seine sechs Ansprungzellen sind 0053, 0100, 0276, 0262, 0263 und 0316 (dort steht je ein unbedingter Sprung auf das Unterprogramm). Das KEP (Zellen 0002 bis 0037) bleibt unverändert: das Minimalprogramm ändert nur Zelle 0000 (und ggf. 0001) und liest aus dem KEP nur 0020, 0025 und 0035; in Tests liefert die Marke `;#TROMMEL=KEP` (Durchführung eines Tests 2g) das KEP.

Kennzeichen im BIS-Minimalprogramm: K1 = 0 Wort speichern · 1 Sofortbefehl (Start eines geladenen Programms: Sprungbefehl 000 mit der Startadresse, Tabelle unten) · 2 Hilfsadresse (`2 1 aaaa .` Hauptleitadresse, `2 0 aaaa .` Relativadresse) · ZR neues K1 · `/` Ende der Programmstückeingabe (ohne K2 und ohne Punkt) · K1 = 3 bis 9, `+`, `B`, `D` führen sofort nach K1 (ohne K2, ohne Ziffern) den Inhalt der Anschlusszelle 0200 + K1 aus (ein Unterprogrammaufruf, gelesen mit `251 0200`, ausgeführt auf `ae_ex` 0166); das dort angeschlossene Programm übernimmt alles Weitere (Eingabe, Eingabeende); die Rückkehr nach dem Aufruf führt zur Kennzeicheneingabe. Beim Pult sind `B` und `D` Tasten, nicht die Buchstaben des Schreibwerks.

## Laden einer `.obj` (BIS-Objektcode): der Ladealgorithmus des Minimalprogramms

Quelle: `Assembler/Claude/BIS-Minimalprogramm/BIS-Minimalprogramm.asm` (Zellen `lpr`, `up2`, `rs0`, `inc`) und `Bausteininterpretiersystem BIS/markdown-dateien/C8205-Interpreter-BIS.md` (Überschriften „Programmeingabe über das Minimalprogramm“ und „Laden eines Programms“). Gegenproben am Ende.

**Welcher Objektcode.** Der Assembler schreibt zwei Arten Lochstreifen. Der **BIS-Objektcode** (`.obj`, Kennzeichen K1 K2, vom Minimalprogramm gelesen) ist der übliche. Der **KEP-Objektcode** (`.kep`, Schalter `--ABSPR`, nur Dualziffern, absolut adressiert) ist selten und wird nicht verprobt. Dieser Abschnitt gilt nur für den BIS-Objektcode. Hinweis zum Quelltext: Für das KEP (`--ABSPR`) enthält er die drei Zeilen `;#; LEITADRESSE 00`, `beginn: 000 anfang` und `equ 02000`, jeweils mit der Kommentarzeile `;; nur für KEP` davor. Für das BIS dürfen diese Zeilen nicht darin stehen, weil das BIS relativ zu der beim Laden eingegebenen Leitadresse lädt (Beispiel für ein Programm ab 2000: Leitadresse `212000.`, Start `102000000.`). Ausführlich: Assemblerdokumentation, Abschnitt 3.1a.

**Programm mit Externbefehlen.** Wie ein Programm aus einer `.ext` (Externbefehlserfassung) mit Bausteinen, UP und Leitadressen (`214000. 224000.`, `215000. 235000.`, dann das Programm mit `213000.`) geladen und gestartet wird, steht in `Externprogramme/Dokumentation/C8205_Externbefehlserfassung_Dokumentation.md`, Abschnitt 6a (Beispiel `schulungsbeispiel11`; die Leitadressen 2 und 3 müssen vor dem Programm gesetzt sein, die UP-Bänder dürfen davor oder danach kommen).

**Der Streifen.** Eine Zeichenfolge ohne Zeilenende. Jedes Wort lautet `K1 K2 Ziffern .`; Beispiel `010003000.` = K1 0, K2 1, Adresse 0003, Operationsteil 000. Die Ziffern sind oktal und rechtsbündig (führende Nullen dürfen fehlen; höchstens 11, bei K1 = 2 höchstens 8; überzählige Ziffern laufen zyklisch durch das Wort). Das letzte Zeichen der `.obj` ist `/`. Die Datei selbst ist binär in R300-Code (acht Ziffern je Zeichen); `Hilfsprogramme/c8205_lochstreifen_umwandlung.py --IN-TXT` macht daraus die Zeichenfolge. Der Assembler schreibt die Kennzeichen `00`, `01` (mit dem Pragma `LEITADRESSE` auch `02` bis `09`), `20` und `21`.

**Zustand des Laders.** Alle Werte stehen als Adresse · 01000 (Adressstellen t3 bis t10).

| Größe | Zelle | Bedeutung |
|---|---|---|
| HLA = LA1, Hauptleitadresse | `LA1` | Anfang des Programms, `2 1 a .` |
| LA2 bis LA9 | `LA2` bis `LA9` | 2. bis 9. Leitadresse, `2 k a .` |
| RA, Relativadresse | `RA` | Abstand der nächsten Zelle von der HLA; nach jedem gespeicherten Wort + 01000 (`inc`); liegt auf LA1 − 1 |
| PS, Leitbefehl | `PS` (Folgezelle `PS1`) | `240` mit der Adresse HLA + RA (nächstes Wort); `LAC` = HLA + 0240; nach jeder Änderung von HLA oder RA (K1 = 2) baut `rs0` beide neu |

HLA und RA haben keinen Anfangswert (auf leerer Trommel 0). Vor dem ersten Wort muss die HLA gesetzt sein: durch die Zeile `21` aus `start <Zahl>` (der Operand ist dezimal: `start 2000` gibt `2100003720.`), durch ein `;#PRECOMMAND=21aaaa.` (Assemblerdokumentation, Abschnitt zu PRECOMMAND und POSTCOMMAND) oder von Hand mit `2 1 aaaa .`. Die Zeile `21` setzt die HLA und zusätzlich RA := 0 (Festlegung des Inhabers 24.11.2026; im Minimalprogramm `h2z`). Die Leitadressen 2 bis 9 (`2 2 a .` bis `2 9 a .`) lassen RA unverändert; RA setzt sonst nur der Bediener mit `2 0 a .`.

**Verarbeitung je Wort** (`a` = Zahl aus den Ziffern, `k` = K2, `w` = Wortwert):

| Wort | Wirkung |
|---|---|
| `2 1 a .` | HLA := a · 01000 und RA := 0 |
| `2 0 a .` | RA := a · 01000 |
| `2 k a .` (k = 2 bis 9) | LAk := a · 01000; die Speicherung bleibt unberührt |
| `0 k w .` | w := w + LAk über das ganze 33-Bit-Wort (k = 0 ändert nichts); Zelle (HLA + RA) / 01000 := w; danach RA := RA + 01000. Ohne Ziffern ist w = 0 vor der Addition; `0 .` (Punkt statt K2) ist das Nullwort ohne Addition |
| `1 k w .` | wie `0 k w .`, aber nicht gespeichert: das Wort wird sofort als Befehl ausgeführt (Ausführungszelle `PX`), danach Stopp. **Start eines geladenen Programms:** Sprungbefehl 000 mit der Startadresse, Startadresse = Leitadresse + relative Adresse des Starts, Wort `1 0 <Adresse> 000 .` (Adresse vierstellig oktal, danach der Operationscode 000). Beispiel: Leitadresse 2000 (`212000.`), Hauptprogramm bei Rel 02000, Start bei 4000, also `104000000.` (nicht `102000000.`: das wäre die Leitadresse, nicht die Startadresse). Ein Sprungbefehl verlässt das BIS, das Stopp dahinter wird nicht erreicht. Das Band endet bei `/`; der Startbefehl steht danach auf der Tastatur oder als letztes Wort vor dem `/`. Gemessen (24.11.2026, BIS auf Nulltrommel, Leitadresse 2000): `104000000.` als letztes Wort vor dem `/` startet das Programm bei 4000. Eine `.obj` endet selbst mit `/`: soll der Startbefehl hinter dem Programm auf demselben Band stehen, wird dieses letzte `/` weggelassen und `104000000./` angehängt, sonst kehrt das BIS am ersten `/` zurück und der Start wird nicht gelesen |
| `/` | Ende des Ladens: Rückkehr hinter den Aufruf von UP-LPR 0263 (ohne K2 und ohne Punkt) |
| ZR | neues K1 |
| K1 = 3 bis 9, `+`, `B`, `D` | sofort Ausführung des Inhalts der Anschlusszelle 0200 + K1 (Unterprogrammaufruf), ohne K2 und Ziffern; die Rückkehr des Aufrufs führt über `PA1` (`pa_ret`, bei 3 bis 9 und `+`: AC speichern) oder `PB1` (`rs0`, bei B und D) zum nächsten Kennzeichen (kommt in einer `.obj` nicht vor) |

Die Zelle ist die Adresse in den Stellen t3 bis t6 von HLA + RA; die oberen Stellen t7 bis t10 (zweite Adresse der achtstelligen Eingabe) haben auf die Speicherung keinen Einfluss (BIS-Dokument, Überschrift „K1 = 2: Adresseneingabe“). Für den Streifen des Assemblers heißt das: `01 aaaa ooo.` und `00 …` sind Wörter, die der Reihe nach auf HLA + RA gespeichert werden; `20 0000 aaaa.` (aus `equ`, `spa`, `db`) setzt RA := aaaa und springt damit auf die Zelle HLA + aaaa; bei K2 = 1 wird die HLA in die Adressstellen addiert, das Programm ist also verschieblich. Bei der Hauptleitadresse H liegt die Zelle mit der relativen Adresse r auf H + r.

**Gegenproben.** Die Skripte dazu waren Wegwerfskripte außerhalb des Projekts.

- **Modell gegen Assembler.** Ein Python-Modell des Algorithmus lädt die `.obj` mit HLA = 0 und allen übrigen Leitadressen 0. Je Zelle stimmt es mit dem Speicherbild der zugehörigen `.test` überein bei allen 339 Programmen unter `Assembler/`, die sich übersetzen lassen (sieben brechen schon im Assembler ab, darunter `deepseek_asm_20261007_1`, `equ_ueberlauf`, `marke_allein_vor_start` und `fk_ausgabe`). Bei zwei Streifen ohne die Zeilen, die nicht zum Bild gehören: `Proj_FeldSortieren/code` (die erste Zeile `21 0000 3720.` aus `start 2000` setzt die HLA auf 3720) und `Claude/objbefehl` (PRECOMMAND und POSTCOMMAND sind Sofortbefehle). **Die `.test` nur bis zur Zeile `Prüfungen:` lesen:** dahinter stehen die Sollwerte nach dem Lauf (bei `Claude/mini` steht dort die Zelle 0002 mit dem Wert 017 nach dem Lauf, im Speicherbild ist sie 0).
- **Modell gegen das echte BIS im Interpreter.** Aufbau: leere Trommel, das BIS-Minimalprogramm mit `--LOADONLY` laden, der Streifen ist `212000.` plus `22…` bis `29…` (Leitadressen 2 bis 9) plus die `.obj`. Bei 330 Programmen ist die Trommel 0000 bis 7577 nach dem Lauf Zelle für Zelle gleich dem Modell, darunter Programme mit K2 ≥ 2, mit `start`-Operand, mit Text und mit Nullwörtern. Nicht verprobt sind 17 Programme (zwölf mit mehr als 512 Wörtern, vier mit Zellen außerhalb des Prüfbereichs 0400 bis 7477 oder auf den Testzellen 1000 bis 1002, eines mit Sofortbefehlen im Streifen) und der KEP-Objektcode.
- **Zwei geladene Trommeln vergleichen: ohne 7600 bis 7777.** Der Arbeitsbereich hält den Endzustand des Laders (RA, LA1 bis LA9, Leitbefehl PS, Arbeitszellen der Kennzeicheneingabe) und gehört nicht zum Programm. Gemessen an 330 Paaren (`.obj` des Originals gegen die `.obj` der neu assemblierten `.qlst`): 0000 bis 7577 war immer gleich, die ganze Trommel bei 307 Paaren; bei den übrigen 23 unterschieden sich nur Zellen des Arbeitsbereichs.

**Laden des BIS über das KEP (GRAFIK): Bahnsperre öffnen.** Der Streifen des BIS-Minimalprogramms schreibt als erstes Wort die Zelle 0000 (`000 0263`, Pultstart in UP-LPR). Spur 0 ist durch den Bahnsperrenschalter geschützt, solange der Hauptschalter (0001) auf EIN steht; der Auslieferungsstand von `Trommel/trommel.basp` ist `100000`. Dann wird dieses Wort verworfen (`gesperrte_schreibzugriffe: 1`), Zelle 0000 behält den Sprung des KEP nach 0002, und `H G R` führt nicht in das BIS. Deshalb GRAFIK zum Laden mit `--BASP 000000` starten (sechs Schalter 0001, 0040, 0100, 0200, 0400, 1000, 0 = AUS). Die Stellung wird **dauerhaft** in `Trommel/trommel.basp` gespeichert; danach gilt sie weiter, bis ein Lauf mit `--BASP` oder die Datei sie ändert. Aufruf und Folgen: BIS-Dokument.

**Bahnsperre beim Laden eines Objektcode-Lochstreifens über das BIS-Minimalprogramm.** Jeder BIS-Objektcode-Lochstreifen (`.obj`), der mit Hilfe des auf der Trommel stehenden BIS-Minimalprogramms geladen wird, sollte mit `--BASP 111100` geladen werden:

```
$ ./c8205_grafik.sh <übrige Parameter> --BASP 111100
```

Die Stellung sperrt die Zellen 0000 bis 0377 (Bahnen 0 bis 7: Hauptschalter 0001 und Zusatzschalter 0040, 0100, 0200 EIN, 0400 und 1000 AUS) und schützt damit das KEP und das BIS-Minimalprogramm (Code in 0040 bis 0377) gegen Überschreiben durch ein falsch adressiertes Programm. Alternativ lassen sich die Bahnsperrenschalter in der Datei `Trommel/trommel.basp` mit einem Editor auf `111100` setzen (eine Zeile, sechs Ziffern); GRAFIK übernimmt die Stellung beim Start der Trommel und behält sie bis zur nächsten Änderung. Das BIS-Minimalprogramm selbst über das KEP zu laden braucht dagegen `--BASP 000000` (Absatz davor); die Stellung wird zwischen zwei GRAFIK-Starts gewechselt.

**Ladeversuch im Interpreter (so wurde geprüft).**

1. Leere Trommel: `python3 testscripte/erzeuge_leere_trommel.py --aus <Trommel>`.
2. Minimalprogramm laden: `python3 -I c8205_interp.py --MODUS=TEST --LOADONLY --trommel <Trommel> Tests/BIS-Minimalprogramm.test`.
3. Streifen bauen: den Vorspann als **eine Zeile ohne Zeilenende** mit `c8205_lochstreifen_umwandlung.py --IN-BIN` umwandeln; der Umwandler hängt hinter jede Textzeile das Zeichen SatzMarke/WRZL an (ein Zeichen je Zeile ergab ein Band, mit dem der Lauf ohne Ergebnis endete, Knotenlimit). Dann binär zusammenfügen: Vorspann, `.obj` unverändert. Das `/` am Ende der `.obj` beendet das Laden.
4. Testdatei (so erzeugt sie `testscripte/bis_band_laden_und_starten.sh`): `#TROMMEL=KEEP`, `#STARTE 1000`, `--leser1 <Streifen>`, Zelle 1000 `030 4600` (Kanal K1), 1001 `025 0263`, 1002 `020 0`, Prüfung `BZ=1003 US=1`.
5. `python3 -I c8205_interp.py --MODUS=TEST --trommel <Trommel> <Testdatei>`. Danach steht das Ladebild in der Trommeldatei (4096 Zeilen). Ein Lauf dauert rund 0,3 s.

## Bausteine schreiben

Verschoben (19.11.2026): Der Abschnitt „Bausteine schreiben: Anschlusszelle belegen und als Lochstreifen laden“ (Prinzip, Aufbau des Bausteinstreifens, Ablauf beim Laden, Aufruf im Betrieb, verprobte Vorlage, Checkliste, Beispiel `BIS-Anschlusstest.asm`, Messungen) steht jetzt in `Bausteininterpretiersystem BIS/markdown-dateien/Funktionale Nachprogrammierung BIS-Bausteine.md`, Abschnitt „Bausteine schreiben“. Die dortigen Verweise auf „Anhang B“ meinen diese Datei.

**Sperrlistenprüfung (c82ass ab 1.04-022):** Ein Baustein darf die essentiellen Zellen des Minimalprogramms lesen, aber nicht beschreiben. Beim Assemblieren eines Bausteins wird deshalb `--BAUSTEIN` (oder `--BAUSTEIN=<Sperrdatei>`) angegeben; ein schreibender Befehl auf eine Sperrzelle ist dann ein Fehler (Rückgabecode 16). Die Zellen des Minimalprogramms legt der Baustein mit `abs` an. Einzelheiten, Grenzen der Prüfung und die Sperrliste: Assemblerdokumentation 3.1g; Regeln für Arbeitszellen: `Funktionale Nachprogrammierung BIS-Bausteine.md`, Abschnitt „Arbeitszellen der Bausteine“. Probe des Schalters: `bash testscripte/baustein_sperre_test.sh`. **Regel (Inhaber, 02.12.2026):** Jeder Baustein außer B 1.1 wird immer mit `;#VERSCHIEBEGRENZE=07540` im Quelltext und mit `--BAUSTEIN` assembliert (Assemblerdokumentation 3.1g.5); die Warnung „Arbeitsbereich“ beginnt dann bei 07540 (ab c82ass 1.04-023).
