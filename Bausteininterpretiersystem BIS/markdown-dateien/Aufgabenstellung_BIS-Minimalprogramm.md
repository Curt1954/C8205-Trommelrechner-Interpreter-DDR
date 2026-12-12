# Aufgabenstellung: BIS-Minimalprogramm (Neuprogrammierung)

Version: 0.01-023
Status: umgesetzt in `Assembler/Claude/BIS-Minimalprogramm/BIS-Minimalprogramm.asm` (Stand 30.11.2026, Checkpoint 071), Doku BIS 1.5.2.5. Diese Datei beschreibt den Stand des Quelltextes 1:1; Maßstab ist der Code (geprüft gegen `.asm`, `.dmp`, `.sym`, die Tests und eine Neumessung). Nicht erreicht gegenüber der Vorgabe des Inhabers: Messlatte 130 Z/s (Abschnitt 9; gemessen 124,0 am 05.12.2026). Vom Code abweichende Sätze früherer Fassungen sind angepasst: ein Stopp-Befehl für den Sofortbefehl K1 = 1 (Abschnitt 0), keine Ziffernzahlprüfung in der Adreßeingabe (11.4), Rückkehr von 0262 bei `/` über `ew0` und `rueck_w` (11.1). Ergänzt in 0.01-006: Lesebereich der KEP-Konstanten 0014 bis 0037 (Abschnitt 0, wieder aufgenommen aus der Fassung des Inhabers), kein rekursiver Aufruf der Anschluss-UP (Abschnitt 2), Hinweis auf die verkürzte Nullspur (Abschnitt 9). Ergänzt in 0.01-007: Rekursionsverbot auch für die Bausteine und Regel für Aufrufe von 0262 aus Bausteinen (Abschnitt 2), Hinweis auf doppelte Pfade (Abschnitt 9). Ergänzt in 0.01-008: Regel, wann sich das Zusammenführen doppelter Pfade lohnt (Abschnitt 9). Ergänzt in 0.01-009: `Test_i` auf die gedrehten Werte für 9 und 12 Ziffern umgestellt, Test wahr (Abschnitt 0, 11.4). Ergänzt in 0.01-010: `Test_k` (Komma zwischen K1 und K2) in der Testliste (Abschnitt 0). Ergänzt in 0.01-013: Ziffernschleife mit 3 Befehlen (016 tab, 006, 006), Wortende über die Tabellenzellen 006 k1h, kein Überlesen von + und / in den Ziffern (Entscheidung des Inhabers 01.12.2026), Test_h neu (ZWR, Komma, + in K2). Ergänzt in 0.01-016: `b` und `d` als K1 sind immer Kleinbuchstaben, kein Umschaltzeichen vor K2 (Abschnitt 3). Ergänzt in 0.01-017: Die Anschlusszellen der Kennzeichen enthalten unbedingte Sprünge `000 <Einsprung>` des Bausteins, das Minimalprogramm ruft sie selbst mit `025 (0200 + K1)` auf (`210 c_az`, Abschnitt 0, 3, 4, 11; Festlegung des Inhabers 05.12.2026), und die zehn Zellen stehen nach dem Laden auf `.STOP <eigene Adresse>` statt auf 0 (Abschnitt 0 „Stopp“, Abschnitt 3). Diese Ergänzung folgt der aufgabe_historie H149 bis H154 und ist NICHT gegen den Quelltext geprüft (die Quellen der Lieferungen 250 bis 252 lagen nicht vor); die Zahlen der Belegung (Abschnitt 0, Tabelle der Bereiche) waren in dieser Fassung noch nicht neu gezählt. Berichtigt in 0.01-018: Messwert neu gemessen (124,0 statt 91,8 Z/s, Abschnitt 9), Belegung neu gezählt, 216 von 224 Zellen belegt, 8 frei (Abschnitt 0, Tabelle der Bereiche; zuvor "223 von 224, frei nur 0360", Stand 071, überholt auch durch `c_az` auf 0345 und weitere Änderungen).

## 0 Das Minimalprogramm (Festlegungen, wie programmiert)

Das Minimalprogramm `BIS-Minimalprogramm.asm` ist von Grund auf neu programmiert (Entwicklungsstand 2).

- **Belegung:** Es belegt Zelle 0000 (Pultstart) und von 0040 bis 0377 216 (oktal 0330) der 224 Zellen; frei sind 8: 0050, 0070, 0223, 0317, 0321, 0323, 0360 und 0371 (nachgezählt am 05.12.2026 aus `BIS-Minimalprogramm.dmp` und unabhängig aus `Trommel/Trommelvorlagen/MP.txt`; 0257 belegt die Konstante `c_blank`, 0300 die Tabellenzelle `tab[0]` (Wert 0, belegt), 0345 die Konstante `c_az`). Die Zellen 0001 bis 0037 sind leer. Auf 0000 bis 0377 steht kein Speicherbefehl, weil die Bahnsperrenschalter das nicht zulassen würden. Die Zieladressen der Wörter, die das Programm im Betrieb speichert (LA1 + RA) und des Sofortbefehls bestimmt der Bediener.
- **Arbeitszellen:** Alle Speicherbefehle des Programms (240, 241, 641) haben Operanden nur auf den Arbeitszellen der Sperrtabelle (BIS-Dokumentation Tabelle 11; 26 verschiedene Zellen, Abschnitt 1) und den Nullzellen. Die Bereiche 7600 bis 7637 und 7774 bis 7777 benutzt das Programm derzeit nicht; R1 (7773) wird nur gelesen. Das Minimalprogramm selbst ist frei, jede Arbeitszelle neu zu belegen (Festlegung des Inhabers, 01.12.2026); die Lage steht nur in der Sperrtabelle.
- **KEP:** Das KEP steht immer vor dem Minimalprogramm auf der Trommel. Die Konstanten des KEP dürfen lesend benutzt werden von 0014 bis 0037 (Vorgabe des Inhabers); Schreiben ist nicht zulässig. Das Minimalprogramm liest davon nur die KEP-Zellen 0020 (0), 0025 (01000) und 0037 (014000); geschrieben wird dort nie. Belegung des KEP: BIS-Dokumentation 1.5.1, „Beispiel: Speicherbelegung des KEP“.
- **Lage:** Jede Zelle hat zwei zeitoptimal zugreifbare Sektoren. Die Lage der Befehle, Konstanten und Arbeitszellen ist nach dem Nachspielmodell (`testscripte/bis_platzierung.py`) auf die Sektoren optimiert; die Adresse jeder Zelle steht in der `.sym`.
- **Assemblierung:** absolut adressiert, `;#; LEITADRESSE 00` ist gesetzt.
- **Stopp:** Im Ablauf gibt es genau einen Stopp-Befehl: `sx` (0334, `.STOP 0`), der Halt des Sofortbefehls K1 = 1 (11.1). Dazu kommen die zehn Anschlusszellen der Kennzeichen K1 = 3 bis 9, `+`, B, D, die nach dem Laden `.STOP <eigene Adresse>` enthalten (Abschnitt 3); sie gehören nicht zum Ablauf, sondern werden nur erreicht, wenn der Baustein fehlt, und der Baustein überschreibt sie mit einem Sprung. Sonst wird nirgends gestoppt.
- **Eingabetabelle:** Für K1, K2, die Ziffernschleife und die Adreßeingabe gibt es nur eine gemeinsame Tabelle `tab` (Eingabeadresse = 0300 + Zeichencode, letzte Zeichenzelle 0375 = Tab; 0376 und 0377 gehören nicht mehr zur Tabelle: `c_st` und `aeing`; zwischen den Tabellenzellen liegen Befehle und Konstanten).
- **Druck:** Die drei Druck-UP kommen ohne Ausgabetabelle aus (Musterschleife, Abschnitt 4).

Hinweise zu den Prüfwerkzeugen:
- Tests: `Assembler/Claude/BIS-Minimalprogramm_Test/` (`BIS-Minimalprogramm_Test` und `_b` bis `_k`, zusammen elf Tests, alle Test wahr (Stand 01.12.2026); `_i` erwartet die gedrehten Werte, siehe 11.4; `_j` prüft das Komma in den Ziffern bei K2 ≠ 0, `_k` das Komma zwischen K1 und K2). Aufruf `Assembler/asm_und_test.sh Claude/BIS-Minimalprogramm_Test <name>`.
- Baustein-Test: `Assembler/Claude/BIS-Anschlusstest/BIS-Anschlusstest.asm` (Minimalprogramm-Objektcode) beziehungsweise `Benutzer-Scripte/anschlusszellentest-BIS.sh` (nur im Gesamt-Zip); der Anschlusstest muss initialisiert werden (Quelltext ansehen) und erwartet die Eingabe eines Kennzeichens 3 bis 9, +, B, D und schreibt das Ergebnis auf SW aus.
- Zeitmessung in Zeichen/Sekunde: `bash testscripte/bis_messen.sh` (Band `Lochstreifen/im_BIS-Format/Selbststartprogramme/geschwindigkeitstest.obj`) beziehungsweise `Benutzer-Scripte/geschwindigkeitstest_Minimalprogramm.sh` (nur im Gesamt-Zip).

-----------------------------------
## Ablauf der Eingabe (wie programmiert)

Für die Eingabe von K1, K2, der Ziffernschleife und der Adreßeingabe gibt es nur EINE gemeinsame Eingabetabelle `tab`. Da einzelne Zeichen verschieden reagieren sollen, arbeitet das Unterprogramm „Eingabe eines Wortes mit Kennzeichen“ (UP-EWKZ, Anschluss 0262) so; die „Eingabe eines Programmstückes mit Kennzeichen“ (UP-LPR, 0263) ruft es in einer Schleife auf:

- **Speicherbefehl:** Die Arbeitszelle `PS` enthält den Leitbefehl `240` auf LA1 + RA (die Zelle für das nächste Wort), unmittelbar dahinter `PS1` den Sprung `000 inc`. Das Wortende springt mit `000` auf `PS`; danach erhöht `inc` die Relativadresse RA um 01000, baut `PS` für die nächste Zelle neu (`LAC` + RA) und fällt in den Wortanfang `k1` durch. `LAC` ist der Leitbefehl ohne RA (LA1 + 0240); `rs0` baut `LAC` und `PS` neu (beim Eintritt, nach K1 = 2, nach B und D).
- **Wortanfang `k1`:** Die Leitadresse des K2 (`lak`) wird gelöscht (das löscht zugleich den AC), das Wortende-Ziel `k1h` wird aus `kzz` geladen. Das laufende Wort steht in den Ziffern im AC (seit 01.12.2026, Umbau der Ziffernschleife); die Zelle `wort` ist nur noch Zwischenablage (K1 = 1 und 2, Rückkehr aus Bausteinen, 0262).
- **Drei Eingabebefehle:** K1 (`k1a`) und K2 (`k2`) lesen mit `111 tab` (Eingabe 2. Art: setzt den Vergleicher), die Ziffernschleife (`zs1`) mit `016 tab` (Eingabe 1. Art ohne Löschen: addiert den Tabellenwert zum AC und dreht 1 Bit zyklisch links); alle aus derselben Tabelle. Die Phase steht im Vergleicher: V1 = K1 (gesetzt in `k1` durch `311 kzz`), V2 = K2 (gesetzt in `k2x` durch `331 c_neg`), V3 = Ziffern (gesetzt durch den Vergleich von `111 tab` bei K2 = 0 oder durch `341 wort` in `eing`; `016 tab` ändert den Vergleicher nicht). Ein Komma springt über die Tabellenzelle 0373 nach `kodisp` und dort je nach Vergleicher in die Phase zurück (V3: `zs1`, V2: `k2x`, V1: `k1a`); weil `016 tab` bei dem Sprungzeichen den AC um 1 Bit gedreht hat, dreht `kodisp` zuerst zweimal `616 nz_16` (32 Bit links = 1 Bit zurück; in K1 und K2 ist der AC ohne Belang). Eine Merkmalszelle „1. KZ noch nicht eingegeben“ gibt es nicht.
- **K1 ungleich 0:** `616 nz_14` macht aus dem Tabellenwert K1 · 01000. Ab K1 = 3 (3 bis 9, +, B, D, `/`) wird die Anschlusszelle 0200 + K1 vom Minimalprogramm selbst mit `025` aufgerufen: `210 c_az` addiert zu K1 · 01000 die Konstante `c_az` (das Befehlswort `025` mit Adresse 0200, Zelle 0345) und ergibt den Befehl `025 (0200 + K1)`; er wird auf die Ausführungszelle `PA` (K1 = 3 bis 9, +) beziehungsweise `PB` (B, D, `/`) gebracht (`240 PA`, `240 PB`) und mit `000` ausgeführt. Im AC steht dabei das Rückkehrwort `000 PA1` beziehungsweise `000 PB1`; die Folgezelle `PA1` (`000 pa_ret`) beziehungsweise `PB1` (`000 rs0`) ist die Rückkehr. K1 = 1 und 2 setzen `k1h` auf `000 hb0` + K1 (Wortende-Sprung nach `h1` beziehungsweise `h2`), dann folgt K2.
- **Wortende (. : BM Tab):** Die vier Tabellenzellen (0315, 0333, 0372, 0375) enthalten `006 k1h`: der AC (das Wort) wird ein letztes Mal um 1 Bit gedreht (zusammen mit der Drehung von `016 tab` 2 Bit hinter der letzten Ziffer, damit steht sie auf den Stellen t0) und der Sprung über `k1h` führt: K1 = 0 nach `h0` (Wort + `lak` auf `PS` speichern), K1 = 1 nach `h1` (Sofortbefehl), K1 = 2 nach `h2` (Adresse setzen). In der Adreßeingabe zeigt `k1h` auf `aend`. Als K1 oder K2 gelesen ist der AC 0 (Löschen von `111 tab`): Wort 0.
- **Besondere Fälle:** Komma wird in jeder Phase überlesen (er springt nicht an den Anfang des Wortes). `+` reagiert als K1 (Anschlusszelle 0220); in K2 wird es überlesen (`000 k2x`). In den Ziffern prüft die Schleife kein Zeichen (Entscheidung des Inhabers 01.12.2026): `+`, `/`, B, D, 8 und 9 haben dort keine festgelegte Wirkung, ihr Tabellenwert wird addiert. Ein Wortende-Zeichen als K1 oder K2 speichert Wort 0 (der AC ist nach `111 tab` 0; `lak` ist seit `k1` 0).
- **ZR:** springt über `zr_c` (`000 k1`, in der Adreßeingabe `001 eing`) und verwirft die Eingabe (Abschnitt 10.1).
- **`/`:** beendet UP-LPR über `ende_c` (`000 rueck_kz`); bei Aufruf von 0262 über `ew0` und `rueck_w` (11.1).

## 1 Speicherbereiche

| Bereich | Regel | Was das Minimalprogramm tut |
|---|---|---|
| 0000, 0040 bis 0377 | Nur hier liegt das Programm. Zur Laufzeit keine Schreiboperation (Bahnsperrenschalter, Abschnitt 8). | belegt 0000 und 216 von 224 Zellen (frei 0050, 0070, 0223, 0317, 0321, 0323, 0360, 0371); kein Speicherbefehl dorthin |
| 7600 bis 7777 | Nur hier darf das Programm Zellen verändern. | schreibt nur die Zellen der Sperrtabelle (Tabelle 11) und löscht die Nullzellen |
| 7600 bis 7637 | Wird für Spuroperationen benutzt und kann deshalb immer wieder überschrieben werden: nichts Dauerhaftes dort ablegen. | unbenutzt |
| 7640 bis 7677 | Spur der Spurbefehle des Programms (`616`, `641`). | Nullzellen (Lagen 16 bis 31, immer 0 nach `641 nz_16`): `nz_3`, `nz_9`, `nz_12`, `nz_14`, `nz_16` als Operanden der Schiebebefehle bzw. des Löschbefehls; die übrigen Zellen der Spur tragen `lak`, `wort`, `adr_rs`, `zr_c` (Adressen nur in der Sperrtabelle, BIS-Dokumentation Tabelle 11, und der `.sym`) |
| Arbeitsbereich (ohne 7773 bis 7777) | Werte, die für die Laufzeit des BIS gebraucht werden, möglichst hier ablegen. | `PS`, `PS1`, `PB`, `PB1`, `k2adr`, `pm`, `ex`, `ex1`, `PX`, `PX1`, `rueck_w`, `LAC`, `kzz`, `k1h`, `RA`, `LA1` bis `LA9`, `pw`, `rueck_kz`, `ende_c`, `PA`, `PA1`, `pr` (Adressen: nur Sperrtabelle, BIS-Dokumentation Tabelle 11) |
| 7777 | Darf nur **vorübergehend** benutzt werden (z. B. als Transportzelle für den AC); dort kann nichts länger abgelegt werden. | unbenutzt |
| 7773, 7774, 7775, 7776 | Register. Sie können von den Bausteinen verändert werden, die das Minimalprogramm aufruft. | nur 7773 (`R1`, Übergabezelle der Druck-UP) wird gelesen |

Aufgerufene Bausteine können Arbeitszellen verändern. Die unveränderlich bleibenden (essentiellen) Zellen sind: `RA`, `LA1` bis `LA9`, `PS`, `PS1`, `LAC`, `rueck_kz` (Rücksprung von UP-LPR), `PA1`, `PB1` und `PX1`, zusammen 17 Zellen; sie sind in der Sperrtabelle als gesperrt für Bausteine gekennzeichnet. Alle anderen Arbeitszellen darf ein Baustein verändern; jeder Eintritt (`init`, `rs0`, `pa_ret`) belegt die nötigen neu. Keine essentielle Zelle liegt in der Spur 7640 bis 7677. Beschreibung: BIS-Dokumentation 1.5.2.5, Tabelle 11.

## 2 Enthaltene Unterprogramme

**Tabelle 001**

| Anschlusszelle (Aufruf `025`) | Inhalt der Zelle | Unterprogramm: was es tut |
|---|---|---|
| 0262 | `000 up2` | Wort mit Kennzeichen einlesen bis Wortende, Ergebnis im AC |
| 0263 | `240 rueck_kz` (= `lpr`) | Programmstück einlesen bis `/` |
| 0316 | `000 adr_eingab` | Adresse einlesen (bis 8 Oktalziffern, AC = Wert · 01000) bis Wortende |
| 0100 | `240 pr` | Adressteil (Ziffern 5 bis 8) drucken |
| 0053 | `240 pr` | Befehlsteil (Ziffern 5 bis 11) drucken |
| 0276 | `000 et` | Ganzes Wort als Triaden drucken (alle 11 Ziffern) |

Aufruf mit `025 aaaa` (R-Befehl): Die Anschlusszelle enthält den ersten Befehl des Unterprogramms (oder einen Sprung `000` darauf); der AC trägt das Rückkehrwort, das das Unterprogramm sichert (`pr`, `rueck_kz`, `rueck_w`, `adr_rs`). Die Zellen 0053, 0100, 0262, 0263, 0276 und 0316 liegen fest.
**Kein rekursiver Aufruf** (Festlegung des Inhabers, 30.11.2026): Die Unterprogramme der Anschlusszellen von Tabelle 001 (0053, 0100, 0262, 0263, 0276, 0316) und die Bausteine hinter den Anschlusszellen 0203 bis 0224 dürfen nie rekursiv aufgerufen werden, weder unmittelbar noch mittelbar (über ein anderes dieser UP oder über einen Baustein). Jedes sichert sein Rückkehrwort in genau einer Zelle: `pr` (gemeinsam für 0053, 0100 und 0276), `rueck_kz` (0263), `rueck_w` (Aufruf von 0262), `adr_rs` (0316), ein Baustein in seiner eigenen Zelle (`rs`); ein zweiter Aufruf vor der Rückkehr würde sie überschreiben, und das Minimalprogramm sichert sich nicht dagegen. Folge für 0262: Ein Baustein darf 0262 nur aufrufen, solange kein Aufruf von 0262 aussteht (0262 nicht gerade selbst aktiv); 0263 darf ein Baustein nie aufrufen (`rueck_kz`). Für UP-LPR (0263) und 0262 war das schon festgelegt (BIS-Dokumentation 1.5.2.5); für die übrigen vier UP folgt es aus der einen Rückkehrzelle.
Pultstart: Zelle 0000 springt nach 0263.

## 3 Kennzeichen K1 und Anschlusszellen

Die Kennzeichen K1 = 3 bis 9, `+`, `B` und `D` rufen ihre Anschlusszelle auf. `b` und `d` als K1 sind immer Kleinbuchstaben (Festlegung des Inhabers, 03.12.2026; die Eingabe läuft meist über die Pulttastatur); auch wo hier `B` und `D` steht, ist das Steuerzeichen `b` beziehungsweise `d` gemeint, und zwischen `b`, `d` und der Ziffer K2 steht kein Umschaltzeichen. In jeder Anschlusszelle steht ein unbedingter Sprung `000 <Einsprung>` auf den Beginn des Unterprogramms des Bausteins (kein `025`; Festlegung des Inhabers, 05.12.2026); den Eintrag schreibt der jeweilige Baustein beim Laden. Das Minimalprogramm ruft die Zelle selbst mit `025 <Anschlusszelle>` auf (`210 c_az`, `240 PA` beziehungsweise `PB`, `000 PA` beziehungsweise `PB`): im AC steht das Rückkehrwort, mit dem man in den Baustein eintritt; er sichert es und benutzt es später für die Rückkehr. Nach dem Laden des Minimalprogramms stehen die zehn Zellen 0203 bis 0207, 0210, 0211, 0220, 0222 und 0224 auf `.STOP <eigene Adresse>` (`020 aaaa`; bis 04.12.2026 auf 0, definiert mit `dbn 1`): Fehlt der Baustein, hält das Minimalprogramm beim Aufruf in der Zelle (`BZ` = Adresse + 1).

| K1 | Code | Zelle | Inhalt nach dem Laden | Eintragender Baustein (nach Tabelle 10 der BIS-Dokumentation) | Rückkehr in B 1.1 |
|----------|-----:|-------|-----------------------|--------------------------------------------------------------|-------------------|
| 3 | 003 | 0203 | `020 0203` | B 2.1 Dezimalzahl, Umwandlung in Gleitkommazahl | Rückkehrwort `000 PA1` (`PA1` = `000 pa_ret`): AC speichern (über `PS`), dann nächstes Kennzeichen |
| 4 | 004 | 0204 | `020 0204` | B 2.1 Gleitkommazahl | wie K1 = 3 |
| 5 | 005 | 0205 | `020 0205` | B 2.2 Dezimalzahl, Festkommazahl, Komma hinten | wie K1 = 3 |
| 6 | 006 | 0206 | `020 0206` | B 2.3 Dezimalzahl bis 8 Ziffern, Tetraden | wie K1 = 3 |
| 7 | 007 | 0207 | `020 0207` | B 2.3 Dezimalzahl bis 8 Ziffern, Festkomma | wie K1 = 3 |
| 8 | 010 | 0210 | `020 0210` | B 2.1 Dezimalzahlen im Satz, Gleitkommazahlen | wie K1 = 3 |
| 9 | 011 | 0211 | `020 0211` | B 2.2 Dezimalzahlen im Satz, Festkommazahlen | wie K1 = 3 |
| + | 020 | 0220 | `020 0220` | B 2.5 Externbefehle | wie K1 = 3 (der Befehl im AC wird als Wort gespeichert) |
| B | 022 | 0222 | `020 0222` | Hilfsprogramme (B/D-Teil von B 2.5) | Rückkehrwort `000 PB1` (`PB1` = `000 rs0`): kein Speichern, dann nächstes Kennzeichen |
| D | 024 | 0224 | `020 0224` | Bedienungs- und Kontrollprogramme (B/D-Teil von B 2.5) | wie K1 = B |
| / | 061 | 0221 | `000 ende_c` | kein Baustein: die Zelle gehört dem Minimalprogramm und darf nicht beschrieben werden | UP-LPR wird verlassen, nichts gespeichert |

Der Baustein überschreibt seine Anschlusszelle beim Laden mit `000 <Einsprung>`. Die Zelle 0221 (`/`) wird wie B und D über `PB` mit `025 0221` aufgerufen und enthält schon den Sprung `000 ende_c`; das Rückkehrwort im AC bleibt dort unbenutzt.

Ein einzelner `.` ohne davorkommende Ziffern ist dasselbe wie `00 00000000000`: das Wort 0 wird gespeichert.

## 4 Unterprogramme

Eingabe:

1. **Eingabe eines Wortes mit Kennzeichen** (025 0262): Lage der Zellen für die Laufzeit optimiert (Abschnitt 9); das gilt für die Ziffernschleife und die Kennzeichenauswertung. Die Ziffernschleife braucht 3 Befehle je Ziffer (`zs1` bis `zs3`: `016 tab`, `006`, `006`).
2. **Eingabe eines Programmstückes** (025 0263): unter Benutzung von Nr. 1.
3. **Adreßeingabe** (025 0316): benutzt die Ziffernschleife und die Tabelle von Nr. 1 und Nr. 2 mit; nicht eigens zeitoptimiert.

Druck (Wort aus `R1` 7773, nur gelesen; der Kanal ist vorher angewählt; Muster-Schleife ohne Tabelle: je Aktion ein Bit des Musters `pm`, 1 = Ziffer, 0 = Blank, Ende bei 0; Blank mit `dz $zr`; Ziffer d als Ausgabebefehl `030` mit Adresse Code · 010, Code d für d = 1 bis 7, 16 für d = 0); nicht zeitoptimiert:

4. **Adreßdruck** (025 0100): Ziffern 5 bis 8, 4 Ziffern.
5. **Befehlsdruck** (025 0053): Ziffern 5 bis 11, Gruppen 4 und 3, durch Blank getrennt (aaaa BAZ).
6. **Triadendruck** (025 0276): alle 11 Ziffern, Gruppen 4, 4 und 3, durch Blank getrennt.

## 5 Start durch Pult (H G R)

Auf Zelle 0000 liegt ein unbedingter Sprung zum Unterprogramm „Eingabe eines Programmstückes“ (`lpr`, 0263). Beim Erststart wird dieses Unterprogramm also als normaler Programmzweig angesprungen, **nicht** mit 025; der leere AC ist dann das Rückkehrwort (Sprung nach 0000, UP-LPR beginnt nach `/` von vorn).

## 6 Verhalten der Wort-Eingabe (Abschnitt 4, Nr. 1 und 2)

- Das laufende Wort steht standardmäßig auf 00000000000. Dadurch führt auch die alleinige Eingabe eines Punktes dazu, dass Null gespeichert wird. Fehlen die Ziffern (z. B. `0.`, `1.`, `11.`), ist das Wort 0 (bei K2 = 1 bis 9 plus die Leitadresse LAk).
- Beim Speichern wird immer der gerade erreichte `<AC>` gespeichert. Der AC wird nicht nur von der Zifferneingabeschleife erzeugt, sondern auch bei der Rückkehr aus den Kennzeichen 3 4 5 6 7 8 9 und `+`.
- Diese Kennzeichen führen den Unterprogrammaufruf mit R-Befehl aus (`210 c_az`, `240 PA`, `000 PA`; der Befehl `025 (0200 + K1)` entsteht aus K1 · 01000 plus `c_az`).
- Die Relativadresse wird bei jeder Eingabe von `21 aaaa .` wieder auf Null gesetzt (K1 = 2, K2 = 1: LA1 := Wert und RA := 0).
- Gespeichert wird ein Wort immer auf LA1 + RA; nach der Speicherung wird RA um 01000 (oktal eine Adreßeinheit) erhöht.
- **ZR (Zwischenraum)** verwirft die laufende Eingabe eines Wortes (K1, K2, Ziffern); das Eingabe-UP wird dabei nicht verlassen und die Eingabe beginnt wieder bei K1 (Abschnitt 10.1).

## 7 Kein Speicherbefehl im Bereich 0040 bis 0377

Ein Speicherbefehl auf eine Zelle im Bereich 0040 bis 0377 funktioniert technisch nicht, weil die Bahnsperrenschalter, die zwingend gesetzt werden, ihn verhindern. Das Minimalprogramm hat dort keinen Speicherbefehl (Abschnitt 0 und 1); Schnittstellen, Aufbau und Umfang richten sich allein nach dieser Aufgabenstellung.

## 8 Bahnsperre

Das Minimalprogramm ist für **BASP = 111100** beim Start ausgelegt; **Laden** geht von BASP = 000000 aus, erst beim **Starten** gilt BASP = 111100.
Im TEST-Modus des Simulators wirkt BASP seit `c8205_interp.py` 0.95-023 ebenfalls (`--BASP=111100`; Schreibbefehle auf gesperrte Bahnen werden verworfen und im Protokoll gezählt). Die Einhaltung von 0000 bis 0377 ist bisher durch statische Prüfung der Speicherbefehle belegt: Alle Speicherbefehle (240, 241, 641) haben Operanden nur auf den Arbeitszellen der Sperrtabelle und den Nullzellen (Prüfung am Objektcode, Checkpoint 067).

## 9 Festlegungen aus der Klärung (25.11.2026)

- Zelle 0000 springt nach **0263** (`lpr`).
- Zelle 7777 wird vom Minimalprogramm nicht benutzt (Abschnitt 1).
- BASP = 111100 beim Start, BASP = 000000 beim Laden (Abschnitt 8).
- „Zeitoptimal“ bedeutet: Die Laufzeit der Eingabe eines Wortes mit Kennzeichen wird optimiert (Lage von Befehlen, Operanden und Sprungzielen auf der Trommel). Das betrifft Ziffernschleife und KZ-Auswertung.
- Messlatte der Zeitoptimierung (Vorgabe des Inhabers): mehr als 130 Z/s = fertig, nicht weiter optimieren; unter 90 Z/s unerwünscht. **Den aktuellen Wert liefert `bash testscripte/bis_messen.sh`**; er steht nicht in der Dokumentation, weil er sich mit jedem Stand von Programm und Band ändert.
- **Hinweis für die Optimierung: verkürzte Nullspur** (Festlegung des Inhabers, 29.11.2026). Der Wiederholungsbefehl `616` und der Löschbefehl `641` wirken nur vom Operandensektor bis zum Spurende: Ein Operand auf Lage L durchläuft 32 − L Zellen, und nur diese müssen 0 sein. Das Minimalprogramm hält deshalb von der Spur 7640 bis 7677 nur 16 Nullzellen (Lagen 16 bis 31) und löscht sie mit `641 nz_16` (16 statt 32 Zellen); die übrigen 16 Zellen der Spur sind für Arbeitszellen frei (Abschnitt 1). Wer das Programm weiter optimiert (Zeit oder Zellen), geht von diesem Prinzip aus. Beschreibung: BIS-Dokumentation 1.5.2.5, Tabelle 11 und Absatz „Verkürzte Nullspur“.
- **Hinweis für die Optimierung: doppelte Pfade.** Zwei gleiche Befehle oder Befehlspaare mit demselben Folgeweg, die an zwei Stellen stehen, werden zu einem Pfad zusammengeführt (je Paar eine Zelle weniger). Beispiel im Minimalprogramm: `lpr_e` (`240 ende_c`, `000 init`), das UP-LPR und 0262 gemeinsam benutzen. Claude erkennt solche Doppelungen beim Lesen schlecht: vier paarweise auftretende doppelte Pfade wurden erst auf ausdrücklichen Hinweis des Inhabers zusammengeführt. Deshalb vor jeder weiteren Optimierung den Quelltext mechanisch auf gleiche Folgen aufeinanderfolgender Befehle absuchen (z. B. mit einem kurzen Python-Skript über die Befehlszeilen der `.asm`), nicht nur durchsehen.
  **Wann sich das Zusammenführen lohnt** (Hinweis des Inhabers, 30.11.2026): Gut gelingt es, wenn die gleiche Folge auf einen Sprung endet; dann springt die eine Stelle in die Folge der anderen, und der Weg danach ist für beide gleich. Steht die gleiche Folge dagegen als Mittelstück eines Codestrangs (danach laufen die beiden Stellen mit verschiedenen Befehlen weiter), ist das Zusammenführen weit schwieriger oder gar nicht sinnvoll. Der mechanische Suchlauf liefert deshalb nur Kandidaten: bei jedem Fund zuerst prüfen, womit die Folge endet und wie beide Stellen danach weiterlaufen.

## 10 Präzisierungen (25.11.2026, nach Version 0.01-002)

### 10.1 ZR (Zwischenraum)

- **In Eingabe eines Wortes mit Kennzeichen (0262, ebenso in UP-LPR):** ZR verwirft die laufende Eingabe an jeder Stelle (vor und nach K1, bei K2, in den Ziffern des Wortes). Es wird nichts gespeichert, das laufende Wort steht wieder auf 00000000000, und das UP wird von vorn begonnen (Sprung nach `k1`), ohne es verlassen zu haben. Die Relativadresse RA ändert sich dadurch nicht.
- **In Adreßeingabe (0316):** Es gibt kein K1. ZR verwirft nur die bisher gelesene Adresse (Ziffern); danach beginnt eine **neue Adresse**, wieder mit der ersten Ziffer (Sprung nach `eing`). Die Adreßeingabe wird dabei **nicht** verlassen und es wird **kein** K1 gelesen.
- Die Adreßeingabe liest Oktalziffern bis zum Wortende; sie prüft die Zahl der Ziffern nicht und ist für bis zu 8 Ziffern ausgelegt (11.4).

### 10.2 K1 = 3 bis 9, `+`, `B`, `D` in Eingabe eines Wortes mit Kennzeichen (0262)

- K2 wird nur bei K1 = 0, 1, 2 gelesen, weil in allen anderen Fällen nach K1 das Bausteinunterprogramm aufgerufen wird.
- Bei K1 = 3 bis 9, `+` speichert das UP nach der Rückkehr aus dem Baustein-UP nur noch den AC. Bei `B`, `D` wird ohne AC-Speicherung zurückgekehrt.
- Der AC bei dieser Rückkehr ist nicht festgelegt.
- Leitadressen werden nur durch den Benutzer mittels expliziter Eingabe gesetzt: `21 xxxx aaaa .`, wobei xxxx auch Vornullen sein können. Ansonsten gilt der gespeicherte Wert der Zelle (das Minimalprogramm belegt RA und LA1 bis LA9 nie vor).
- Die Relativadresse RA wird nur explizit durch den Benutzer gesetzt: `20 xxxx eeee .`, wobei xxxx auch Vornullen sein können, und nach jedem gespeicherten Wort um 01000 erhöht.
- Oder die RA wird bei Eingabe der 1. Leitadresse auf den Wert 0 gesetzt: `21 ssss .` setzt RA auf 0000.

### 10.3 Komma wird überlesen

- Ein Komma wird überlesen, so als wäre es nicht da (in K1, in K2 und in den Ziffern; Ausnahme: in der Adreßeingabe 0316 ist es unzulässig, 11.4).

## 11 Zeichentabellen (KZ-Tabellen)

Übernommen aus der früheren `Zeichentabellen.md` (Version 0.01-007); diese Datei entfällt. Die früheren Abschnitte 1 bis 4 der Zeichentabellen sind hier 11.1 bis 11.4.

Stand der Tabellen: 30.11.2026, Checkpoint 067, geprüft gegen den Quelltext. Aufgeführt sind nur die Zeichen, die laut BIS-Dokumentation 1.5.2 (Tabellen 2 und 3, Eingaberegeln) und dieser Aufgabenstellung in der jeweiligen Abteilung möglich sind. Alle anderen Zeichen sind in der Abteilung nicht zulässig und werden nicht geprüft.

Wortende-Zeichen (WE): `.` `:` BM Tab, alle vier wirken gleich wie der Punkt (Tabellenzellen 0333, 0315, 0372, 0375, je `000 we`).
St: F = festgelegt (Inhaber oder Aufgabenstellung), A = Annahme von Claude.

### 11.1 KZ1 (erstes Zeichen eines Wortes)

| Zeichen | Wirkung im Programm | St |
|---|---|---|
| 0 | K2 lesen, Ziffern bis WE; Wort + LAk (K2) auf LA1 + RA speichern, RA + 01000 | F |
| 1 | K2, Ziffern bis WE; nicht speichern, sondern als Sofortbefehl ausführen (Wort + LAk auf die Ausführungszelle `PX`, `PX1` = `000 sx`). Kein Sprungbefehl: Der Befehl wird an Stelle des Speicherbefehls ausgeführt, danach unbedingter Stopp (`sx`, 0334); Start erhöht die Adresse des Befehls um 01000, führt ihn aus, hält wieder; Ausgang nur HGR. Sprungbefehl: wird ausgeführt, der Rücksprung des UP-LPR wird ignoriert. AC ist undefiniert und wird genommen, wie er ist | F |
| 2 | K2, Ziffern bis WE; nicht speichern. K2 = 0: RA := Wert; K2 = 1: LA1 := Wert und RA := 0; K2 = 2 bis 9: LA2 bis LA9 := Wert (Wert = getippte Zahl · 01000, bis 8 Ziffern); danach Leitbefehl neu (`rs0`); sofort neues Wort | F |
| 3 4 5 6 7 8 9 | kein K2, keine Ziffern: Anschlusszelle 0200 + K1 mit `025` aufrufen (dort steht `000 <Einsprung>` des Bausteins); nach der Rückkehr AC auf LA1 + RA speichern, RA + 01000, nächstes KZ1 | F |
| + | wie 3 bis 9 mit Anschlusszelle 0220 | F |
| B, D | Anschlusszelle 0222 bzw. 0224 mit `025` über `PB` aufrufen; nach der Rückkehr nicht speichern, Leitbefehl neu (`rs0`), nächstes KZ1 | F |
| / | Ende von UP-LPR (Sprung über `ende_c` nach `rueck_kz`); kein K2, kein Speichern. Bei direktem Aufruf von 0262: Rücksprung zum Aufrufer über `ew0` und `rueck_w` (AC undefiniert), ohne UP-LPR eines umgebenden Aufrufs zu beenden | F |
| ZR | löscht KZ1, KZ2 und Wort, Eingabe beginnt wieder bei KZ1 | F |
| WE (. : BM Tab) | Wort ohne Kennzeichen: AC = 0 wird gespeichert (wie `0.`), RA + 01000 | F |
| , | überlesen, nächstes Zeichen wieder als KZ1 | F |

Bei direktem Aufruf von 0262 (statt UP-LPR) liefert K1 = 0 das Wort + LAk nur im AC (kein Speichern, Rückkehr zum Aufrufer über `ew0` und `rueck_w`); die übrigen Kennzeichen arbeiten wie in UP-LPR und die Eingabe geht danach weiter.

### 11.2 KZ2 (nur nach K1 = 0, 1, 2)

| Zeichen | Wirkung im Programm | St |
|---|---|---|
| 0 | keine Adressänderung (absolut); bei K1 = 2: Ziel ist RA | F |
| 1 | LA1 addieren; bei K1 = 2: Ziel ist LA1 (und RA := 0) | F |
| 2 bis 9 | LA2 bis LA9 addieren; bei K1 = 2: Ziel ist LA2 bis LA9 | F |
| WE (. : BM Tab) | K2 fehlt: AC = 0, Wort 0, Auswertung wie K2 = 0 (Sprung über `we`) | F |
| ZR | löscht KZ1, KZ2 und Wort, Eingabe beginnt wieder bei KZ1 | F |
| , | überlesen, nächstes Zeichen wieder als KZ2 | F |
| + | überlesen, nächstes KZ2 (`000 k2x`); auch direkt vor einem Wortende (K2 fehlt, Wort 0, Test_h) | F |
| / | verwirft die angefangene Eingabe und verlässt UP-LPR (nichts speichern; bei 0262 wie in 11.1) | F |

B und D werden in K2 wie `+` überlesen (nicht geprüft).

### 11.3 Ziffernschleife (nach K2)

| Zeichen | Wirkung im Programm | St |
|---|---|---|
| 0 bis 7 | Wort := Wort · 8 + Ziffer (bis 11 Ziffern beim Wort, 8 bei K1 = 2; überzählige werden nicht geprüft). Ziffern 8 und 9 sind hier unzulässig | F |
| WE (. : BM Tab) | Wortende: Wort fertig im AC; speichern (K1 = 0), ausführen (K1 = 1) oder als Adresse setzen (K1 = 2) | F |
| ZR | löscht KZ1, KZ2 und Wort, Eingabe beginnt wieder bei KZ1 | F |
| , | überlesen | F |
| + | keine festgelegte Wirkung: die Schleife prüft nicht, der Tabellenwert wird zum Wort addiert (Entscheidung des Inhabers 01.12.2026; vorher „überlesen“, Festlegung 30.11.2026, aufgehoben, weil das Originalhandbuch kein + zwischen den Ziffern kennt) | F |
| / | zwischen den Ziffern keine festgelegte Wirkung (wie `+`: der Tabellenwert wird addiert, nicht geprüft). Als KZ1 und als KZ2 verwirft `/` die angefangene Eingabe und verlässt UP-LPR (nichts speichern); es steht üblicherweise nach einem Punkt an der Stelle des nächsten KZ1 (Antwort des Inhabers 30.11.2026) | F |

### 11.4 Adreßeingabe 0316 (Aufruf `025 0316`, ohne KZ1 und KZ2)

Zulässig sind nur 0 bis 7, ZR und die vier Wortende-Zeichen. Komma, `+` und `/` sind hier nicht zulässig und haben keine festgelegte Wirkung (nicht geprüft; 0316 benutzt die Ziffernschleife mit, die ihren Tabellenwert addiert).

| Zeichen | Wirkung im Programm | St |
|---|---|---|
| 0 bis 7 | Adresse := Adresse · 8 + Ziffer; die Adresse darf 8 Oktalziffern haben. Mehr Ziffern werden nicht geprüft und ergeben keinen festgelegten Wert: Die vordersten Ziffern laufen im 33-Bit-Wort um und verfälschen die unteren (so programmiert; `Test_i` erwartet seit 01.12.2026 genau diese Werte, von Hand aus der Drehung hergeleitet: 9 Ziffern `1 2 3 4 5 6 7 0 1` ergeben 23456701001, 12 Ziffern `1 2 3 4 5 6 7 0 1 2 3 4` ergeben 56701235234; je Ziffer dreht das Wort zyklisch um 3 Bit, am Wortende um 9 Bit) | F |
| WE (. : BM Tab) | Ende der Eingabe, Rückkehr zum Aufrufer mit der Adresse im AC (Adresse · 01000, bei 8 Ziffern in den Oktalstellen t3 bis t10 (Zählung der Oktalstellen von t0 rechts bis t10 links, wie im Abschnitt „Eingabekennzeichen K₁ und K₂“ der BIS-Dokumentation), `aend`: `616 nz_9`); ein Wortende-Zeichen ohne vorherige Ziffern ergibt Adresse 0 | F |
| ZR | verwirft nur die bisher gelesenen Ziffern; neue Adresse beginnt, ohne die Adreßeingabe zu verlassen und ohne KZ1 zu lesen | F |

## 12 Assemblieren der Bausteine (Festlegung des Inhabers, 02.12.2026)

**Festlegung des Inhabers (02.12.2026): Alle BIS-Bausteine außer B 1.1 (dem Minimalprogramm selbst, das diese Aufgabenstellung beschreibt) werden immer mit `;#VERSCHIEBEGRENZE=07540` im Quelltext und mit `--BAUSTEIN` assembliert.** Die Anweisung steht im Kopf jedes Baustein-`.asm` (einmal), der Schalter in jedem Assemblieraufruf (Beispiel aus `Assembler/`: `./c82ass.sh -p BIS-Bausteine/Bst2.3 -s bst2_3.asm --WARN=ALLE --BAUSTEIN --QLISTE --no-color`). Die Verschiebegrenze hält verlegte Literale, RELOC-Blöcke und Makro-Rümpfe unter 07540; ab c82ass 1.04-023 warnt außerdem die Warnung „Arbeitsbereich“ ab 07540 statt ab 07600, wenn der Programmierer selbst eine Zelle oberhalb belegt (Assemblerdokumentation 3.3.12 und 3.3.16). `--BAUSTEIN` prüft die Sperrliste (Assemblerdokumentation 3.1g, Regel in 3.1g.5). Neue Bausteine nennen die Regel im Kopf der `.asm` und der `.readme`.
