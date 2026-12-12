# C 8205 – BIS-Bausteinmakros aus `macro_bis_bausteine.macro`

Version: 0.01-002

Stand: 05.12.2026 · Quelle: `Assembler/BIS-Bausteine/macro_bis_bausteine.macro` (30 Makros für die Ansprungzellen 7540 bis 7575 und 2 Hilfsmakros, jedes mit `$SPEC`-Zeile; Assembler c82ass 1.04-025)
Art: Übersicht, abgeleitet aus den `#`-Kommentaren der Makrodatei, aufgebaut wie `C8205_ZT_Makros_Uebersicht.md` und `C8205_Standardmakros_c82ass.md`. Diese Übersicht sagt, **was ein Makro tut und wie man es aufruft**. Die Funktionen der Bausteine, ihre Übergaben und die Zellen der Bausteine stehen in `Bausteininterpretiersystem BIS/markdown-dateien/Funktionale Nachprogrammierung BIS-Bausteine.md` (Tabellen 001, 026, Zeile Z8 je Baustein); bei Abweichung gilt der `#`-Kommentar der Makrodatei für das Makro, die Funktionale Nachprogrammierung für den Baustein.
Alle Zahlen sind oktal, wie in der Quelle, außer wo „dezimal“ dabeisteht.

## 0. Gemeinsame Regeln

- **Einbinden:** Im Quelltext `;#MACRODATEI1=<Pfad>` (Pfad relativ zur Quelldatei). Aus einem Ordner `Assembler/Claude/<programm>/` also `;#MACRODATEI1=../../BIS-Bausteine/macro_bis_bausteine.macro`.
- **Ein Makro je Ansprungzelle (Festlegung des Inhabers, 05.12.2026):** Ein Makro übernimmt **nur die Parameterversorgung und den Aufruf** `025 <Ansprungzelle>`. Es gibt keinen Parameter für ein Ergebnisziel, kein Makro speichert oder verschiebt das Ergebnis. Das Ergebnis liegt danach dort, wo der Baustein es abliefert (Spalte „Ergebnis“ unten).
- **Namen:** Endung `_O` = ohne Rückspeicherung (Ergebnis nur im AC), Endung `_M` = mit Rückspeicherung (Ergebnis im AC und in R1). Ein- und Ausgaben haben keine Endung.
- **Voraussetzung:** Der Baustein ist geladen, seine Ansprungzelle trägt den Sprung `000 aaaa`; sonst läuft der Aufruf in eine leere Zelle. Die Makros prüfen das nicht.
- **Aufruf an der Stelle (`$SPEC TYP=A`):** Das Makro erzeugt seine Befehle an der Aufrufstelle, keinen Rumpf und keine eigene Marke; eine Marke auf der Aufrufzeile steht auf der ersten erzeugten Zelle. Mehrfachaufruf ist ohne Einschränkung erlaubt, jeder Aufruf erzeugt Code.
- **Register:** R1 = Zelle 7773, R2 = 7776, R3 = 7774, R4 = 7745 (Leitadresse der Satzeingabe, der Transportbefehl `aaaa 240`).
- **Parameter in fester Reihenfolge:** zuerst die Quellen der Register, dann die Leitadresse, dann die Parameter des Aufrufworts (q, D, V, N oder M).
- **Quelle eines Registers (`quelle1`, `quelle2`, `quelle3`):** Adresse (Zahl oder Symbol) der Zelle, die den Operanden enthält; das Makro lädt sie in den AC und speichert nach R1, R2 bzw. R3. Steht der Operand schon im Register, schreibt man statt der Adresse ein Minus `-`: dann entfällt Laden und Speichern dieses Registers.
- **Leitadresse (`leitadresse`):** Marke des Zielbereichs der Satzeingabe; das Makro bildet den Transportbefehl `240 <Leitadresse>` und speichert ihn nach R4. Statt der Marke `-`: R4 ist schon gesetzt, nichts wird geladen.
- **Zerstört wird in jedem Makro der AC** (Versorgung und Rückkehrwort des Aufrufs).
- **Zellen je Aufruf:** 1 Zelle für den Aufruf (`025 <Ansprungzelle>` oder das Parameterwort `dw`), dazu 2 Zellen (`211`, `240`) je Quelle ungleich `-`, dazu 3 Zellen und 2 Literalzellen für eine Leitadresse ungleich `-` (die Literalzellen verlegt der Optimierer). Beispiel: `BST_FK_MUL_O a b 2` = 2 + 2 + 1 = 5 Zellen.
- **Prüfung der Parameter:** Die Parameter des Aufrufworts prüft der Assembler beim Übersetzen auf ihren Zahlenbereich (`$TYPZAHL`, Spalte „Bereich“ unten); die Quellen und Adressen prüft er nicht inhaltlich.

## 1. Übersicht

| Thema | Makros | Zweck in einem Satz |
|---|---|---|
| Eingabe (B 2.1 bis B 2.4) | `BST_GK_EIN_DEZ`, `_EXT`, `BST_GK_SATZ_DEZ`, `_EXT`, `BST_FK10_EIN`, `BST_FK10_SATZ`, `BST_TETR_EIN`, `BST_FK8_EIN`, `BST_FKK_EIN`, `BST_FKK_SATZ` | Eine Zahl oder einen Satz von Zahlen lesen und in Gk-, Fk- oder Tetradendarstellung wandeln. |
| Ausgabe (B 4.1 bis B 4.5) | `BST_TRIAD_STANZ`, `BST_GK_AUS`, `BST_GK_DEZ_AUS`, `_RUND`, `BST_FK_AUS_I`, `BST_FK_AUS_II`, `_RUND`, `BST_TETR_AUS` | Das Wort in R1 stanzen oder als Zahl ausgeben. |
| Rechnen (B 5.1 bis B 5.5) | `BST_GK_ADD_*`, `BST_GK_SUB_*`, `BST_GK_MUL_*`, `BST_GK_DIV_*`, `BST_FK_MUL_*`, `BST_FK_DIV_*` (je `_O` und `_M`) | Zwei Zahlen verknüpfen, Ergebnis im AC (und bei `_M` in R1). |
| Hilfsmakros | `BST_RLAD`, `BST_R4LAD` | Register versorgen; nur von den Makros dieser Datei benutzt. |

## 2. Eingabe (Bausteine B 2.1 bis B 2.4)

Ohne Parameter bzw. nur mit Leitadresse und M. **Ergebnis** der Einzeleingaben: im AC. **Ergebnis** der Satzeingaben: im Zielbereich ab der Leitadresse; zerstört wird R4 (der Baustein zählt die Leitadresse fort).

| Makro | Ansprungzelle | Parameter | Wirkung (Beispiel) |
|---|---|---|---|
| `BST_GK_EIN_DEZ` | 7574 | – | B 2.1: liest eine Dezimalzahl (`-22,64407.`), Ergebnis Gk-Zahl im AC |
| `BST_GK_EIN_EXT` | 7575 | – | B 2.1: liest eine externe Gk-Zahl (`-2307.2.`), Ergebnis Gk-Zahl im AC |
| `BST_GK_SATZ_DEZ` | 7566 | `leitadresse` | B 2.1: liest Dezimalzahlen im Satz (`401,3. 422,6. 470,0. SM`), speichert Gk-Zahlen ab der Leitadresse |
| `BST_GK_SATZ_EXT` | 7567 | `leitadresse` | B 2.1: liest externe Gk-Zahlen im Satz (`-897.-1. 125.-1. 102.1. BM`), speichert Gk-Zahlen ab der Leitadresse |
| `BST_FK10_EIN` | 7573 | – | B 2.2: liest eine Dezimalzahl mit höchstens 10 Ziffern, Ergebnis Fk-Zahl im AC |
| `BST_FK10_SATZ` | 7565 | `leitadresse` | B 2.2: liest Dezimalzahlen mit höchstens 10 Ziffern im Satz, speichert Fk-Zahlen ab der Leitadresse |
| `BST_TETR_EIN` | 7570 | – | B 2.3: liest eine Dezimalzahl mit höchstens 8 Ziffern, Ergebnis in Tetradendarstellung im AC |
| `BST_FK8_EIN` | 7571 | – | B 2.3: liest eine Dezimalzahl mit höchstens 8 Ziffern, Ergebnis Fk-Zahl im AC |
| `BST_FKK_EIN` | 7572 | `M` (1 bis 15) | B 2.4: liest eine Dezimalzahl mit Kommainformation M, Ergebnis Fk-Zahl im AC (Komma hinten) |
| `BST_FKK_SATZ` | 7564 | `leitadresse`, `M` (1 bis 15) | B 2.4: liest Dezimalzahlen mit Kommainformation M im Satz ohne Kennzeichen, speichert Fk-Zahlen ab der Leitadresse |

Grenze: Die Leitadresse der Satzeingabe von B 2.4 (R4) ist in der Funktionalen Nachprogrammierung nicht belegt (`Folgerung, nicht belegt`); `BST_FKK_SATZ` versorgt R4 wie die Satzeingabe von B 2.1 und B 2.2. Die Bedeutung von M ist in der Quelle nicht definiert (Festlegung des Inhabers, 23.11.2026: keine Deutung).

## 3. Ausgabe (Bausteine B 4.1 bis B 4.5)

Die Ausgaben geben das Wort in R1 aus und liefern **keine Rückgabe**; das Wort bleibt in R1. Zerstörte Zellen: siehe den Baustein (Funktionale Nachprogrammierung).

| Makro | Ansprungzelle | Parameter | Wirkung |
|---|---|---|---|
| `BST_TRIAD_STANZ` | 7563 | `quelle1` | B 4.1: stanzt das Wort in R1 in Triaden mit K1 = K2 = 0, Wortmarke Punkt |
| `BST_GK_AUS` | 7562 | `quelle1` | B 4.2: gibt die Gk-Zahl in R1 als externe Gk-Zahl aus (`-1500000-01`, 11 Zeichen) |
| `BST_GK_DEZ_AUS` | 7560 | `quelle1`, `V`, `N` (je 0 bis 15) | B 4.3: Gk-Zahl in R1 als Dezimalzahl mit V Stellen vor und N nach dem Komma, ohne Runden |
| `BST_GK_DEZ_AUS_RUND` | 7561 | `quelle1`, `V`, `N` (je 0 bis 15) | wie `BST_GK_DEZ_AUS`, gerundet |
| `BST_FK_AUS_I` | 7557 | `quelle1`, `V`, `N` (je 0 bis 15) | B 4.4: Fk-Zahl in R1 (vorher kommagerecht aufbereitet) als Dezimalzahl mit V und N Stellen |
| `BST_FK_AUS_II` | 7555 | `quelle1`, `D` (0 bis 9), `V`, `N` (je 0 bis 15) | B 4.5: Fk-Zahl in R1 als Dezimalzahl, beginnend mit der D-ten Ziffer, ohne Runden |
| `BST_FK_AUS_II_RUND` | 7556 | `quelle1`, `D`, `V`, `N` | wie `BST_FK_AUS_II`, gerundet |
| `BST_TETR_AUS` | 7554 | `quelle1`, `D` (0 bis 7), `V`, `N` (je 0 bis 15) | B 4.5: Wort in R1 als Zahl in Tetradendarstellung wie Variante II (Zahl höchstens 10^8 − 1) |

## 4. Rechnen (Bausteine B 5.1 bis B 5.5)

Jedes Makro versorgt R1 (und R2 bzw. R3) aus den Quellen und ruft den Baustein auf. Bei `_M` steht das Ergebnis im AC und in R1, bei `_O` nur im AC.

| Makro | Ansprungzelle | Parameter | Wirkung | Register danach |
|---|---|---|---|---|
| `BST_GK_ADD_O` | 7552 | `quelle1`, `quelle2` | AC := R1 + R2 | R1, R2 behalten ihre Werte |
| `BST_GK_ADD_M` | 7553 | `quelle1`, `quelle2` | R1 := AC := R1 + R2 | R1 = Ergebnis, R2 behält den Wert |
| `BST_GK_SUB_O` | 7550 | `quelle1`, `quelle2` | AC := R2 − R1 (R1 ist der Subtrahend); R1 := −R1 | R2 behält den Wert, R1 mit (−1) multipliziert |
| `BST_GK_SUB_M` | 7551 | `quelle1`, `quelle2` | R1 := AC := R2 − R1 | R1 = Ergebnis, R2 behält den Wert |
| `BST_GK_MUL_O` | 7546 | `quelle1`, `quelle3` | AC := R1 × R3 | R1 und R3 zerstört |
| `BST_GK_MUL_M` | 7547 | `quelle1`, `quelle3` | R1 := AC := R1 × R3 | R1 = Ergebnis, R3 zerstört |
| `BST_GK_DIV_O` | 7544 | `quelle1`, `quelle3` | AC := R1 / R3 | R1 und R3 zerstört |
| `BST_GK_DIV_M` | 7545 | `quelle1`, `quelle3` | R1 := AC := R1 / R3 | R1 = Ergebnis, R3 zerstört |
| `BST_FK_MUL_O` | 7542 | `quelle1`, `quelle3`, `q` (0 bis 7) | AC := R1 × R3 × 10^(−q) | R1, R3 unverändert |
| `BST_FK_MUL_M` | 7543 | `quelle1`, `quelle3`, `q` (0 bis 7) | R1 := AC := R1 × R3 × 10^(−q) | R1 = Ergebnis, R3 bleibt |
| `BST_FK_DIV_O` | 7540 | `quelle1`, `quelle3`, `q` (0 bis 7) | AC := R1 : R3 × 10^(+q) | R1, R3 unverändert |
| `BST_FK_DIV_M` | 7541 | `quelle1`, `quelle3`, `q` (0 bis 7) | R1 := AC := R1 : R3 × 10^(+q) | R1 = Ergebnis, R3 bleibt |

## 5. Lage der Parameter im Aufrufwort (q, D, V, N und M)

Die Parameter stehen im Aufrufwort an denselben Wortstellen wie im Externbefehl und im Einsprungbefehl des BIS (BIS-Dokumentation 5.2, „Lage der Parameter im Maschinenbefehl“; Tabelle 25 in 1.6.2.2). Ein Wort hat 33 Bit z₀ bis z₃₂ (z₀ ist die höchste Stelle). Ohne solche Parameter steht statt des Worts der Befehl `025 <Ansprungzelle>`; mit Parametern ist der Aufruf das Wort `dw`

`D × 2^29 + V × 2^25 + N × 2^21 (bzw. q × 2^30, bzw. M × 2^21) + Ansprungzelle × 2^9 + 025`

wie im Standardmakro `TROUT`.

| Parameter | Wortstellen | Faktor | Bereich im Makro | Makros |
|---|---|---|---|---|
| q | z₀ bis z₂ (Triade) | 2^30 = 1073741824 | 0 bis 7 | `BST_FK_MUL_*`, `BST_FK_DIV_*` |
| D | z₀ bis z₃ (Tetrade p₃) | 2^29 = 536870912 | 0 bis 9 (bei `BST_TETR_AUS` 0 bis 7) | `BST_FK_AUS_II`, `_RUND`, `BST_TETR_AUS` |
| V | z₄ bis z₇ (Tetrade p₂) | 2^25 = 33554432 | 0 bis 15 | `BST_GK_DEZ_AUS`, `_RUND`, `BST_FK_AUS_I`, `BST_FK_AUS_II`, `_RUND`, `BST_TETR_AUS` |
| N | z₈ bis z₁₁ (Tetrade p₁) | 2^21 = 2097152 | 0 bis 15 | dieselben Makros wie V |
| **M** | **z₈ bis z₁₁ allein (Tetrade p₁), p₃ und p₂ sind 0** | **2^21 = 2097152** | **1 bis 15** | `BST_FKK_EIN`, `BST_FKK_SATZ` |

**Lage von M:** M liegt auf derselben Stelle wie N, auf der Tetrade p₁ (z₈ bis z₁₁); p₃ und p₂ sind 0. Nach BIS-Dokumentation 5.2 hat das Eingabebild eines Externbefehls die Form `+ O1 O2 p3 p2 p1 .`, jeder Parameter ist eine Tetrade, p₃ = z₀ bis z₃, p₂ = z₄ bis z₇, p₁ = z₈ bis z₁₁; nur q (bei +15, +16, +25, +26) ist eine Triade auf z₀ bis z₂. `+64M.` und `+66M.` haben nur den einen Parameter M (Tabellen 35 und 37: 1 bis 15). Die Ziffern stehen rechtsbündig, die letzte gehört zum letzten Buchstaben (Externbefehlserfassung-Dokumentation 7 und 8); ein einzelner Parameter ist also p₁. Die Bedeutung von M ist nicht definiert. Die Lage steht im Code nur in den Makros `BST_FKK_EIN` und `BST_FKK_SATZ` (Faktor 2097152). Weitere Fundstellen: BIS-Dokumentation, Anmerkung „Wortstellen der Parameter“ unter Tabelle 37 (Sucheinstieg: Tabelle „Fundstellen häufiger Fragen“ in der Karte am Dateianfang); Funktionale Nachprogrammierung, Tabelle 003b.

**Rechenbeispiele (Probe `Assembler/Claude/bst_makro_probe/probe.asm`, Sollwerte von Hand hergeleitet, `asm_und_test.sh`: Test wahr):**

| Aufruf | Rechnung | Wort |
|---|---|---|
| `BST_FKK_EIN 3` | 3 × 2^21 + 7572 × 2^9 + 025 | `00037572025` (entspricht der Eingabe `+643.`: 0003 7572 025) |
| `BST_FK_AUS_II a 5 3 2` | 5 × 2^29 + 3 × 2^25 + 2 × 2^21 + 7555 × 2^9 + 025 | `24627555025` |
| `BST_FK_MUL_O a b 2` | 2 × 2^30 + 7542 × 2^9 + 025 | `20007542025` |

Die Probe prüft nur die erzeugten Parameterworte, nicht den Lauf gegen die geladenen Bausteine.

## 6. Hilfsmakros

Nur von den Makros dieser Datei benutzt, nicht für den direkten Aufruf gedacht.

| Makro | Parameter | Wirkung | Zellen |
|---|---|---|---|
| `BST_RLAD` | `quelle`, `registeradresse` (R1 = 07773, R2 = 07776, R3 = 07774) | AC := Zelle `quelle`, Register := AC; bei `quelle` = `-` entsteht nichts | 2 (`211`, `240`) oder 0 |
| `BST_R4LAD` | `leitadresse` | R4 (7745) := Transportbefehl `240 <Leitadresse>`; bei `-` entsteht nichts | 3 und 2 Literalzellen (`@leitadresse`, `#0240`), die der Optimierer verlegt |

## 7. Spezifikationszeile (`$SPEC`)

Alle 32 Makros tragen als zweite Zeile `$SPEC TYP=A ACTION=None` (Assemblerdokumentation 4.32).

- **`TYP=A` (Aufrufstelle):** Befehle an der Aufrufstelle, kein Unterprogramm-Rumpf, keine Marke, keine Einmalerzeugung; deshalb kein `CLASS`, kein globaler Merker und kein `$BLOCK`.

## 8. Stand und Grenzen

- Geprüft: Zellenzahl und Parameterworte nach Abschnitt 5 (Probe). Nicht geprüft: der Lauf eines Aufrufs gegen den geladenen Baustein, das Testprogramm mit Bausteinattrappen steht noch aus (`aufgabe`).
- Die Makrodatei hat keine eigene Versionsnummer; maßgeblich ist der Assemblerstand (c82ass 1.04-025).
- Die Makros prüfen nicht, ob der Baustein geladen ist, und nicht, ob die Quelle eine Gk- oder Fk-Zahl enthält.
