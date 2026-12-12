# Funktionale Nachprogrammierung BIS-Bausteine

Version: 0.01-132

Stand: 23.11.2026. Übersicht der 19 BIS-Bausteine als Grundlage für ihre funktionale Nachprogrammierung: Nummer, Stichworte, Unterprogramme mit Ansprungzellen, Anschlusszellen der Kennzeichen und Externbefehle. Zusammengestellt aus der BIS-Dokumentation (`C8205-Interpreter-BIS.md`, Version 0.70-018), Tabellen 4, 10, 15 bis 28 und 31 bis 35; maßgeblich bleibt diese. Alle Adressen oktal. Die Stichworte sind Lesehilfe, nicht Wortlaut der Quelle. Der Abschnitt „Abhängigkeiten“ zeigt, welcher Baustein welchen voraussetzt, der Abschnitt „Hilfstabelle: Formatdefinitionen“ die externen Formate (Eingabe E01 bis E11, Ausgabe A01 bis A07) mit zugehöriger Assemblerdefinition (in den Zeilen Z5 und Z6 jeder Tabelle steht das Format der Hingabe und der Rückgabe: nur der Name des Formats, ein externes mit seiner Nummer; in Zeile Z7 die Assemblerdefinition; „–“ = kein Hingabe- bzw. Rückgabewert), der Abschnitt „Aufrufkette eines Externbefehls und Aufgabe von Baustein 2.5“ den Weg eines Externbefehls (Beispiele +73 und +21) in Worten und die konkrete Aufgabe von B 2.5, der Abschnitt „Ablauf der Externbefehle“ je Funktionsbaustein eine Tabelle mit dem Weg der Externbefehle (Spalten = Externbefehle, Zeilen = Ablauf von oben nach unten; zurzeit Bst. 1.1, 2.1 bis 2.4, 2.5 (Externbefehle ohne Unterprogramm: +01 bis +04, +70 bis +76), 4.1 bis 4.5 und 5.1 bis 5.5). Der Abschnitt „Funktionen der Bausteine“ (Tabelle 026) nennt je Funktion das passende Standardmakro. Der letzte Abschnitt „Bausteine schreiben“ (am 19.11.2026 aus Anhang B des Programmierhandbuchs hierher verschoben) beschreibt, wie ein Baustein als Lochstreifen aufgebaut wird und seine Anschlusszelle belegt. Dessen Unterabschnitt 9 enthält Vorlagen (Templates) für alle Bausteine außer B 1.1. Der Abschnitt „Arbeitszellen der Bausteine“ (am Ende, Tabelle 027) legt die Regeln für die kollisionsfreie Benutzung des Arbeitsbereichs 7600 bis 7777 fest und zeigt je Baustein 2.1 bis 6.3 die eigenen Zellen dort; was B 1.1 belegt, gilt nach Quelltext und `.sym` von `BIS-Minimalprogramm.asm`.

**Lesehilfe zu den Spalten**

- **Ansprungzelle:** Feste Zelle je Unterprogramm eines Bausteins (Tabelle 001, Spalte 4, z. B. 7553 für die Gk-Addition mit Rückspeicherung). Beim Laden legt der Baustein dort einen **unbedingten Sprung** auf das Unterprogramm ab: das Wort `000 aaaa` (Code zuerst, wie im Assemblerquelltext; aaaa = Adresse des Unterprogramms im Baustein, gebildet aus seiner Leitadresse; Abschnitt 1.3; Festlegung des Inhabers, 05.12.2026, bis dahin stand dort der Zeigerbefehl `aaaa 025`). Aufgerufen wird die Zelle **immer mit `025 <Zelle>`** (Sprung mit Rückkehrabsicht: der Aufruf legt das Rückkehrwort in den AC und springt in die Zelle, von dort führt `000` ins Unterprogramm). **Schreibweise:** In den Tabellen und in der BIS-Dokumentation steht „Aufruf 7553 025“ (Adresse zuerst, dann Code) als Kurzname für den Aufruf der Zelle 7553; im Assemblerquelltext steht der Code zuerst (`025 7553`, die Zelle selbst enthält `000 einspr21`). Beim Eingeben von `+nn.` lädt B 2.5 den Inhalt der Zelle und gibt ihn an B 1.1 zurück, das ihn ins Programm speichert (Beispiel +21); im gespeicherten Programm steht also der Sprungbefehl `000 aaaa`.
- **Anschlusszelle des Kennzeichens / K₁:** Aufruf bei der Eingabe über das Minimalprogramm, das die Anschlusszelle 0200 + K₁ mit `025` aufruft (Tabelle 10; in der Zelle steht der unbedingte Sprung `000 <Einsprung>` des Bausteins, seit 05.12.2026); bei D und B kommt K₂ hinzu (Zellen 0400 bis 0410 und 0430 bis 0437); K₂ wertet der B/D-Teil von B 2.5 aus.
- **Externbefehl:** Aufruf als Pseudobefehl, eingegeben mit K₁ = `+` (Baustein B 2.5, Anschlusszelle 0220). q, V, N, D, M stehen für Parameter.
- **Tabellennummern:** Jede Tabelle dieses Dokuments trägt über sich eine dreistellige Nummer („Tabelle 001“ bis „Tabelle 027“). Zweistellige Nummern ohne führende Nullen (z. B. Tabelle 21, 27) meinen eine Tabelle der BIS-Dokumentation.
- „–“ bedeutet: in der Quelle nicht vorhanden. o. Rsp. / m. Rsp. = ohne / mit Rückspeicherung.

## Tabelle der Bausteine

Je Baustein eine Zeile; die Unterprogramme stehen in Spalte 3 untereinander, die Spalten 4 bis 7 folgen derselben Reihenfolge Zeile für Zeile. R1 = 7773, R2 = 7776, R3 = 7774. Für Rechen- und Ausgabebausteine gibt es keine Kennzeichen K₁; sie werden nur über Ansprungzelle oder Externbefehl aufgerufen. Die Anschlusszellen 0400 bis 0410 und 0430 bis 0437 liegen auf der Spur 400 (B/D-Teil von B 2.5, Festlegung des Inhabers, 22.11.2026; Sperrschalter muss beim Laden offen sein); der B/D-Teil darf über 0437 hinausgehen (Festlegung des Inhabers, 22.11.2026).

**Tabelle 001**

| Nr. | Stichworte | Länge Original (Zellen, oktal; dezimal) | Länge nachprogrammiert (Zellen, oktal; dezimal) | Unterprogramme / Funktionen | Ansprungzelle (Aufruf mit `025`) | Anschlusszelle des Kennzeichens | Kennzeichen K₁ | Externbefehl |
|---|---|---|---|---|---|---|---|---|
| B 1.1 | Eingabe, Triadendruck, Kennzeichensteuerung | 0340 (224) | – | Eingabeprogramm (K₁, K₂, Ziffern)<br>E(Wort mit Kz)<br>E(Programmstück)<br>E(Adresse)<br>Triadenausgabe<br>Adressenausgabe<br>Befehlsausgabe<br>Druck BZ und AC | – (Start 0000)<br>0262<br>0263<br>0316<br>0276<br>0100<br>0053<br>0001 (nur Tastenfolge) | –<br>–<br>–<br>–<br>–<br>–<br>–<br>– | 0, 1, 2, ZR, /<br>–<br>–<br>–<br>–<br>–<br>–<br>– | –<br>+51.<br>+53.<br>+52.<br>+31.<br>+32.<br>+33.<br>– |
| B 2.1 | Dezimal, Gleitkomma, Satzeingabe | 0400 (256) | – | E(Dez.-Zahl) → Gk<br>E(ext. Gk-Zahl)<br>E(Dez.-Zahlen im Satz) → Gk<br>E(ext. Gk-Zahlen im Satz) | 7574<br>7575<br>7566<br>7567 | 0203<br>0204<br>0210<br>– | 3<br>4<br>8<br>– | +55.<br>+54.<br>+57.<br>+56. |
| B 2.2 | Dezimal, Festkomma (K. h.), Satzeingabe | 0140 (96) | 0126 (86) | E(Fk10-Zahl)<br>E(Fk10-Zahlen im Satz) | 7573<br>7565 | 0205<br>0211 | 5<br>9 | +61.<br>+65. |
| B 2.3 | Tetraden, Festkomma, 8 Ziffern | 0140 (96) | 0103 (67) | E(Zahl in Tetraden)<br>E(Fk8-Zahl) | 7570<br>7571 | 0206<br>0207 | 6<br>7 | +62.<br>+63. |
| B 2.4 | Festkomma, Kommainformation, Satz | 0140 (96) | – | E(Fk-Zahl mit Kommainformation)<br>E(Fk-Zahlen mit Kommainformation im Satz) | 7572<br>7564 | –<br>– | –<br>– | +64M.<br>+66M. |
| B 2.5 | Externbefehle, Pseudobefehle, K₁ = +; Kennzeichenvermittlung K₁ = B und D (B/D-Teil ab 0400); Druck von 7777 | 0140 (96) | 0263 (179) | Eingabe eines Externbefehls (Externbefehlsteil)<br>Kennzeichenvermittlung K₁ = B (B/D-Teil)<br>Kennzeichenvermittlung K₁ = D (B/D-Teil)<br>Druck 7777 als Triaden<br>Druck 7777 als Gk-Zahl (braucht B 4.2)<br>Druck 7777 als ganze Dezimalzahl (braucht UP Variante I, B 4.4) | –<br>–<br>–<br>7777 (Inhalt)<br>7777 (Inhalt)<br>7777 (Inhalt) | 0220<br>0222<br>0224<br>0400<br>0401<br>0402 | +<br>B<br>D<br>D0<br>D1<br>D2 | –<br>–<br>–<br>–<br>–<br>– |
| B 4.1 | Lochband, Triaden, Bereichsausstanzen | 040 (32) | – | Triadenstanzen<br>Bereichsausstanzen | 7563<br>– | –<br>0410 | –<br>D8 | +41.<br>– |
| B 4.2 | Gleitkomma, Ausgabe, Exponentenschreibweise | 0266 (182) | – | Gk-Ausgabe (externe Gk-Zahl) | 7562 | – | – | +34. |
| B 4.3 | Gleitkomma, Dezimalschreibweise, Runden | 0400 (256) | – | Dez.-Ausgabe ohne Runden<br>Dez.-Ausgabe mit Runden | 7560<br>7561 | –<br>– | –<br>– | +35VN.<br>+36VN. |
| B 4.4 | Festkomma, Dezimalschreibweise, Variante I | 0175 (125) | 0745 (485) | Fk-Ausgabe, Variante I | 7557 | – | – | +44VN. |
| B 4.5 | Festkomma Variante II, Tetraden, Runden | 0400 (256) | – | Fk-Ausgabe, Variante II, ohne Runden<br>Fk-Ausgabe, Variante II, mit Runden<br>Tetradenausgabe | 7555<br>7556<br>7554 | –<br>–<br>– | –<br>–<br>– | +45DVN.<br>+46DVN.<br>+47DVN. |
| B 5.1 | Gk-Addition, Gk-Subtraktion, Rückspeicherung | 0674 (444) | – | Gk-Addition o. Rsp.<br>Gk-Addition m. Rsp.<br>Gk-Subtraktion o. Rsp.<br>Gk-Subtraktion m. Rsp. | 7552<br>7553<br>7550<br>7551 | –<br>–<br>–<br>– | –<br>–<br>–<br>– | +11.<br>+21.<br>+12.<br>+22. |
| B 5.2 | Gk-Multiplikation, Gleitkomma, Rückspeicherung | 0116 (78) | – | Gk-Multiplikation o. Rsp.<br>Gk-Multiplikation m. Rsp. | 7546<br>7547 | –<br>– | –<br>– | +13.<br>+23. |
| B 5.3 | Gk-Division, Gleitkomma, Rückspeicherung | 0176 (126) | – | Gk-Division o. Rsp.<br>Gk-Division m. Rsp. | 7544<br>7545 | –<br>– | –<br>– | +14.<br>+24. |
| B 5.4 | Fk-Multiplikation, Festkomma, Exponent q | 0200 (128) | – | Fk-Multiplikation o. Rsp.<br>Fk-Multiplikation m. Rsp. | 7542<br>7543 | –<br>– | –<br>– | +15q.<br>+25q. |
| B 5.5 | Fk-Division, Festkomma, Exponent q | 0340 (224) | – | Fk-Division o. Rsp.<br>Fk-Division m. Rsp. | 7540<br>7541 | –<br>– | –<br>– | +16q.<br>+26q. |
| B 6.1 | Protokoll, Testen, Befehl für Befehl | 0534 (348) | – | Protokollprogramm (Gk-Zahl oder Triaden)<br>Protokollprogramm (Fk-Zahl oder Triaden) | –<br>– | 0406<br>0407 | D6<br>D7 | –<br>– |
| B 6.2 | Bereichsausschreiben, Befehl oder Triaden, Testen | 070 (56) | – | Bereichsausschreiben (Befehl, Triaden)<br>Bereichsausschreiben (zusätzlich Gk-Zahl)<br>Bereichsausschreiben (zusätzlich Fk-Zahl) | –<br>–<br>– | 0403<br>0404<br>0405 | D3<br>D4<br>D5 | –<br>–<br>– |
| B 6.3 | Vergleichen, Lochband, Speicher | 040 (32) | – | Vergleichsprogramm | – (auch Sofortsprung) | 0430 | B0 | – |

**Länge der Bausteine (Spalten „Länge Original“ und „Länge nachprogrammiert“, Wunsch des Inhabers, 03.12.2026).** Beide Spalten stehen nebeneinander, damit man sie vergleichen kann; Angaben in Zellen, oktal und in Klammern dezimal. *Original:* die Speicherbelegung der BIS-Dokumentation (Tabelle 20, Abschnitt 1.6.1) als Größe des belegten Bereichs; Lücken im Bereich sind eingeschlossen, mehrere Bereiche eines Bausteins sind addiert, die Bahnen in Klammern zählen nicht (Beispiel B 2.3: 0100 + 040 = 0140). Bei B 2.5 nennt die Quelle nur den Bereich des Externbefehlsteils. *Nachprogrammiert:* die Zellen, die der Streifen des nachprogrammierten Bausteins beschreibt (Befehle, Konstanten, Tabellenwerte, Tabellensprünge), **ohne** die Initialisierungsroutine (Hilfscode), **ohne** Arbeitszellen (Rückkehrwörter, Ausführungszelle, Merkzellen) und ohne Lücken und Anschlusszellen, die der Hilfscode mit Stopp füllt. „–“ = noch nicht nachprogrammiert gezählt (B 1.1 ist die Neuprogrammierung des Minimalprogramms und wird hier nicht gezählt).

- **B 2.2:** 0126 (86) Zellen: 60 Befehlszellen, 9 Konstanten, 10 Tabellenwerte, 7 Tabellensprünge; ohne den Hilfscode (12 Zellen) und die 10 Arbeitszellen (darunter 3 Ausführungszellen; mit ihnen 96 Zellen). Die Länge schließt den Satz (K₁ = 9 und +65) ein und liegt unter der Länge des Originals (0140). Stand 04.12.2026: nach der Platzprüfung von 0213 (139) auf 0160 (112) Zellen weiter gekürzt auf 0126 (86); zuletzt sind +61 und K₁ = 5 derselbe Einsprung (einspr_k5, der Name einspr61 belegt keine Zelle), minus und fk10 teilen den Schluss, die Arbeitszelle w2 entfällt, der Hilfscode init_22 braucht für 7573 und 0205 nur einen Aufrufbefehl; eine weitere Kürzung nur auf Weisung des Inhabers. **Prüfung in zwei Skripten (Stand 04.12.2026):** `Assembler/BIS-Bausteine/Bst2.2/bst2_2_ladetest.sh` (B 2.2 allein auf dem Minimalprogramm: Laden, Einzelzahl, Sätze, +65) und `Assembler/BIS-Bausteine/Bst2.2/bst2_2_nach_b25_satztest.sh` (Ladereihenfolge: MP-Trommel `Trommel/Trommelvorlagen/MP.txt`, dann B 2.5, dann B 2.2, dann Band `214000.` und `9` mit 10 Zahlen und Satzende `:`; geprüft werden die Ablage der 10 Zahlen im dwf-Format auf 4000 bis 4011 (Sollwerte im Skript aus den Zahlen gerechnet), RA, PS, LAC und LA1 sowie dass B 2.5 beim Laden von B 2.2 unversehrt bleibt). Das zweite Skript lädt die Streifen der Ablage `Lochstreifen/im_BIS-Format/BIS-Bausteine/` und fand am 04.12.2026 einen veralteten `bst2_2.obj` (Anschlusszelle 0205 zeigte auf `einspr65`); die Ablage ist neu angelegt und gleich dem Assemblerergebnis.
- **B 2.3:** 0103 (67) Zellen: 32 Befehlszellen, 1 Konstante, 30 Tabellenwerte, 4 Tabellensprünge; ohne den Hilfscode (14 Zellen) und die 3 Arbeitszellen.
- **B 2.5:** 0263 (179) Zellen (seit 05.12.2026 eine Zelle mehr: die Konstante `c_025` im B/D-Teil; vorher 0262 (178)): B/D-Teil mit `tabK2` 39 Zellen (Entscheidung des Inhabers, 03.12.2026: der B/D-Teil zählt mit) und Externbefehlsteil mit Tabellen und Quellzellen 140 Zellen. Nicht gezählt sind der Hilfscode `init_25` (51 Zellen, 0534 bis 0616), die Arbeitszellen `ausf` 7751 und `rs_bd` 7752 (Arbeitsbereich, seit 06.12.2026), `rs` 7245, `tp` 7246, `w` 7247, `pv` 7250 und die 14 Anschlusszellen 0403 bis 0410 und 0430 bis 0437 (vom Hilfscode mit Stopp gefüllt, sie gehören den anderen Bausteinen); mit diesen 14 wären es 0301 (193). Die Eingabetabellen `tabP` und `tabC` enthalten je eine Lücke von 021 (17) Zellen, die nicht gezählt ist.
- **B 4.4:** 0745 (485) Zellen: 256 Befehlszellen und 229 Datenworte (Konstanten, Ausgabebefehle, Tabellenwerte); ohne den Hilfscode `init_44` (28 Zellen, relativ 1200 bis 1233) und ohne die 24 Arbeitszellen im Arbeitsbereich 7700 bis 7767. Der Baustein ist seit 06.12.2026 zeitoptimal neu geschrieben (Befehl 520 als Ziffernauswahl); er ersetzt den alten Baustein (0154 (108) Zellen, Stand 05.12.2026). Der zuerst abgenommene Stand (Plan 4, 0740 (480) Zellen) ist am 06.12.2026 durch den Stand mit verkürztem Patchweg abgelöst (Freigabe durch den Inhaber, Generator 0.01-010): 5 Zellen mehr (4 Befehle, 1 Datenwort), dafür Dauerleistung 64,4 statt 61,6 Zeichen/s und größter Abstand 59 statt 77 ms. Die belegten Zellen liegen verteilt über relativ 0001 bis 1177 (Einsprung 0004; von 0000 an gezählt 01200 (640) Zellen Spannweite; die Lücken sind die Sektoroptimierung, `gen/bst4_4_platz.py`), daher steht in der Tabelle die Zahl der belegten Zellen, nicht die Spannweite. Gegenüber dem Original (0175) ist der Baustein länger, dafür beträgt der Anlauf bis zum ersten Zeichen im Mittel 91 ms (47 bis 153 ms) und die Dauerleistung 64,4 Zeichen/s (GRAFIK, Wortzeit 104 µs); er schreibt zur Laufzeit in keine Zelle seiner eigenen Spuren (Read-only, Bahnsperrenschalter 111111). Einzelheiten und Arbeitszellen: `Lochstreifen/im_BIS-Format/BIS-Bausteine/bst4_4.readme`; Prüfung: `Assembler/BIS-Bausteine/Bst4.4/bst4_4_ladetest.sh` (Rückgabecode 0 bei Hauptleitadresse 2000, 1000 und 0400) und der direkte Testrahmen `Assembler/BIS-Bausteine/Bst4.4/direkt/`.


## Abhängigkeiten: welcher Baustein braucht welchen

Zusammengestellt aus BIS-Dokumentation Tabellen 4, 10, 16 bis 24, 26, Abschnitt 1.6.4 und „Serviceprogramme“; Einträge mit „(Folgerung)“ stehen so nicht ausdrücklich in der Quelle. **Regel:** Bei K₁ = 3 bis 9, `+`, `B` und `D` springt das Minimalprogramm (B 1.1) sofort nach K₁ auf die Anschlusszelle 0200 + K₁ und liest weder K₂ noch Ziffern noch Eingabeende; das erledigt der angeschlossene Baustein selbst. Bei `B` und `D` ist das der B/D-Teil von B 2.5: Er liest K₂ und ruft das Serviceprogramm auf (Unterabschnitt „Zweiter Teil von Baustein 2.5“). Ohne diesen Baustein ist das Kennzeichen nicht eingebbar (Anschlusszelle leer). B 1.1 wird bei allen Bausteinen vorausgesetzt (Einlesen über das Minimalprogramm; Tabelle 20 führt es deshalb nicht mehr auf, Folgerung) und steht darum nicht in jeder Zeile.

**Tabelle 002**

| Baustein / Funktion | benötigt | wofür | Bedingung |
|---|---|---|---|
| K₁ = 3, 4, 8 | B 2.1 | Eingabe: Ziffern (kein K₂), Konvertierung, Eingabeende | Anschlusszelle 0203, 0204, 0210 |
| K₁ = 5, 9 | B 2.2 | Eingabe wie oben | Anschlusszelle 0205, 0211 |
| K₁ = 6, 7 | B 2.3 | Eingabe wie oben | Anschlusszelle 0206, 0207 |
| K₁ = + (jeder Externbefehl) | B 2.5 | Eingabe: Parameter, Ziffern; sucht den Maschinenbefehl in seiner Liste und speichert ihn | Anschlusszelle 0220 |
| Externbefehl, ausgeführt | Baustein des gerufenen UP (Tabellen 21 bis 25, Spalte BSt) | Aufruf der Ansprungzelle (`025 <Ansprungzelle>`, in den Tabellen als `<Ansprungzelle> 025` geschrieben) | zusätzlich zu B 2.5 nur, wenn der Befehl mit K₁ = + eingegeben wurde |
| `+51.` `+52.` `+53.` `+31.` `+32.` `+33.` | B 1.1 | Ausführung (`0262`, `0316`, `0263`, `0276`, `0100`, `0053`) | – |
| `+51.` `+52.` `+53.` `+31.` `+32.` `+33.` | B 2.5 | Eingabe mit K₁ = + | nur bei Eingabe als Externbefehl |
| E(Wort mit Kz), `+51.` | B 2.1, B 2.2, B 2.3 oder B 2.5 | Konvertierung nach dem Kennzeichen im Wort | je nach Kz (Tabelle 20) |
| E(Programmstück), `+53.` | B 2.1, B 2.2, B 2.3 oder B 2.5 | Konvertierung der Wörter des Stücks | je nach Kz im Stück (Tabelle 20; Beispiel der Quelle enthält `+01.`) |
| E(Adresse), `+52.`; Triaden-, Adressen-, Befehlsausgabe | – | – | nur B 1.1 |
| B 2.1 bis B 2.5 | – | – | Tabelle 20 nennt keine weiteren Bausteine |
| B 4.1 bis B 4.5, B 5.1 bis B 5.5 | – | – | Tabelle 20 nennt keine weiteren Bausteine; Aufruf nur über Ansprungzelle oder Externbefehl |
| D0 (Druck 7777 als Triaden) | B 2.5 (B/D-Teil ab 0400) | Auswahl über K₂, Anschluss der Tasten B und D | Sperrschalter beim Laden offen |
| D1 (7777 als Gk-Zahl) | B 2.5 (B/D-Teil), B 4.2 | Ausgabe der Gk-Zahl | – |
| D2 (7777 als ganze Dezimalzahl) | B 2.5 (B/D-Teil), B 4.4 | Ausgabe, UP Variante I | – |
| D3 | B 2.5 (B/D-Teil), B 6.2 | Bereichsausschreiben | – |
| D4 | B 2.5 (B/D-Teil), B 6.2, B 4.2 | Bereichsausschreiben mit Gk-Zahlen | – |
| D5 | B 2.5 (B/D-Teil), B 6.2, B 4.4 | Bereichsausschreiben mit Fk-Zahlen | B 4.4 nach Entscheidung 19.11.2026; Tabellen 4 und 20 nennen B 4.5 (siehe Anmerkungen) |
| D6 | B 2.5 (B/D-Teil), B 6.1, B 4.2 | Protokollieren, Ausgabe des AC als Gk-Zahl | – |
| D7 | B 2.5 (B/D-Teil), B 6.1, B 4.4 | Protokollieren, Ausgabe des AC als Fk-Zahl | B 4.4 nach Entscheidung 19.11.2026; Tabellen 4 und 20 nennen B 4.5 |
| D3, D4, D5 innerhalb des Protokolls (D6, D7) | offen | Die Eingabe läuft „analog zum Bereichsausschreiben“; ob B 6.2 geladen sein muss, sagt die Quelle nicht | – |
| D8 (Bereichsausstanzen) | B 2.5 (B/D-Teil), B 4.1 | Stanzen in Triaden | – |
| B0 (Vergleichsprogramm) | B 2.5 (B/D-Teil), B 6.3, Eingabebausteine | Vergleich der Eingabe mit dem Speicher | Eingabebausteine je nach Kz der verglichenen Information (Tabelle 20, „je nach Kz“) |
| `B` oder `D` ohne K₂ | B 2.5 (B/D-Teil) | K₂ wird dort ausgewertet, nicht im Minimalprogramm | Anschlusszellen 0222 und 0224 |

## Hilfstabelle: Formatdefinitionen

Alle externen Formate, die in den Zeilen Z5 und Z6 der Tabellen genannt sind, mit ihrer Definition; die internen Formate (Maschinenwort-Festkomma, FIPS-Festkomma, Gleitkomma, intern (Basis 2), Tetraden, Adresse im Maschinenwort) stehen mit ihrem Namen in den Tabellen und sind in der Datenstruktur-Dokumentation (Übersicht der Zahlendarstellungen) definiert. **Externe Formate** (E01 bis E11, A01 bis A07) nach dem Schema Formatnummer, Kurzbezeichnung, symbolische Definition, Zahlenbereich, zugehörige Assemblerdefinition (Quelle: BIS-Doku, Tabelle 2 und die Abschnitte zu Eingabe- und Ausgabeunterprogrammen; „–keine–“ = keine Assemblerdefinition; bei den Ausgabeformaten A01 bis A07 die Assemblerdefinition des Wortes im Speicher, aus dem ausgegeben wird).

### Externe Formate

**Tabelle 003**

| Formatnummer | Kurzbezeichnung | Symbolische Definition | Zahlenbereich | Zugehörige Assemblerdefinition |
|---|---|---|---|---|
| **E01** | Wort mit Kennzeichen | K₁ = 0: `0 K₂ t₁₀ … t₀ .`<br>K₁ = 1: `1 K₂ a₁ a₂ a₃ a₄ BAZ .` (= `1 K₂ t₆ … t₀ .`)<br>K₁ = 2: `2 K₂ b₁ b₂ b₃ b₄ a₁ a₂ a₃ a₄ .`<br>K₂ = 0 bis 9; die Kennzeichen werden nicht abgespeichert | K₁ = 0: bis 11 Oktalziffern<br>K₁ = 1: 7 Oktalziffern<br>K₁ = 2: 8 Oktalziffern | K₁ = 0: `dw`<br>K₁ = 2: `da`<br>K₁ = 1: –keine– |
| **E02** | Adresse | `a₁ a₂ … a₈ .` mit aₓ = 0 bis 7 (oktal)<br>Schlußzeichen Punkt; Adreßkonstante Null: nur `.`<br>kein Zwischenraum (ZR) | maximal 8 Oktalziffern (Wortstellen z₀ bis z₂₃) | `da` |
| **E03** | Dezimalzahl, intern Gleitkomma | `3 (-) a, b .` bzw. `3 (-) a .`<br>Null: `3 0 .` | \|z\| ≤ (1 − 10⁻⁸) · 10⁸<br>nach der ersten Ziffer ≠ 0 höchstens noch 7 Ziffern<br>bei \|z\| < 1 bis zu acht Nullen zwischen Komma und erster Ziffer ≠ 0 | `dwg` |
| **E04** | Gleitkommazahl | `4 (-) d₁ d₂ d₃ d₄ d₅ d₆ d₇ d₈ . (-) e .`<br>d₁ ≠ 0 (normalisiert); Null: `4 0 .`<br>Vorzeichen des Exponenten vor dem Exponenten; maximal 14 Zeichen | wie K₁ = 3: \|z\| ≤ (1 − 10⁻⁸) · 10⁸ | `dwg` |
| **E05** | Dezimalzahl, intern Festkomma, Komma hinten | `5 (-) d₉ d₈ d₇ d₆ d₅ d₄ d₃ d₂ d₁ d₀ .` mit dₓ = 0 bis 9<br>Komma wird überlesen; die Zahl gilt als ganze Zahl; maximal 13 Zeichen | \|d\| ≤ 2³¹ − 1 = 2 147 483 647 | `dwf` |
| **E06** | Tetraden | `6 d₇ d₆ d₅ d₄ d₃ d₂ d₁ d₀ WM` mit dₓ = 0 bis 9<br>Vornullen können entfallen; Komma wird überlesen; maximal 10 Zeichen | d ≤ 10⁸ − 1 (ganze positive Zahl) | –keine– |
| **E07** | Dezimalzahl, intern Festkomma, Komma hinten (schnell) | `7 (-) d₇ d₆ d₅ d₄ d₃ d₂ d₁ d₀ .` mit dₓ = 0 bis 9<br>Komma wird überlesen; die Zahl gilt als ganze Zahl; maximal 11 Zeichen | \|d\| ≤ 10⁸ − 1 | `dwf` |
| **E08** | Dezimalzahlen im Satz, intern Gleitkomma | `8` nur vor dem ersten Wort, danach Zahlen ohne Kennzeichen im Format von K₁ = 3 (E03), je Zahl mit Punkt (Wortmarke) abgeschlossen<br>Satzende: `:` oder SM oder BM | wie E03 | `dwg` |
| **E09** | Dezimalzahlen im Satz, intern Festkomma, Komma hinten | `9` nur vor dem ersten Wort, danach Zahlen ohne Kennzeichen im Format von K₁ = 5 (E05), je Zahl mit Punkt (Wortmarke) abgeschlossen<br>Satzende: `:` oder SM oder BM | wie E05 | `dwf` |
| **E10** | Gleitkommazahl, extern, ohne Kennzeichen | `(±) m₁ m₂ m₃ m₄ m₅ m₆ m₇ m₈ (±) E`, z = ± m · 10ᴱ, 0,1 ≤ m < 1<br>Dezimalschreibweise: `(±) a,b`<br>Vorzeichen in Klammern sind optional; der Exponent wird nicht erhöht | \|z\| ≤ (1 − 10⁻⁸) · 10⁸<br>E bei der Eingabe nicht größer als 8<br>kleinste Zahl ≠ 0: 10⁻⁹ | `dwg` |
| **E11** | Dezimalzahl mit Kommainformation | – (keine Definition in der BIS-Dokumentation) | – | – |
| **A01** | Triaden (Druck) | `t₁₀ t₉ t₈ t₇ _ t₆ t₅ t₄ t₃ _ t₂ t₁ t₀` (nach je vier Oktalziffern ein Leerschritt)<br>Beispiel: `7026 4135 071` | 11 Oktalziffern; ist z₀ besetzt, so ist t₁₀ ≥ 4 | `dw` |
| **A02** | Triaden (Lochband) | `ZR 0 0 t₁₀ … t₀ .`<br>Zwischenraum, K₁ = 0, K₂ = 0, 11 Triaden, Wortmarke Punkt (R 300-Lochbandcode und FS-Code) | 11 Triaden | `dw` |
| **A03** | Gleitkommazahl (Druck) | Mantissenvorzeichen, m₁ … m₇, Exponentenvorzeichen, e₁ e₂ (11 Zeichen; positives Vorzeichen = Leerschritt)<br>Beispiel Null: `0000000−09` | wie intern; echter Dezimalexponent höchstens e₁ e₂ = 10 | `dwg` |
| **A04** | Dezimalzahl aus Gleitkommazahl (Druck) | p₂ Stellen vor dem Komma, p₁ Stellen nach dem Komma<br>Beispiel: −547,13 mit p₂ = 3, p₁ = 2: `547,13−`<br>führende Nullen = Zwischenraum; „zg“ bei zu großer Zahl; negatives Vorzeichen hinter der Zahl | wie intern; 0 ≤ p₁, p₂ ≤ 15 | `dwg` |
| **A05** | Dezimalzahl aus Festkommazahl, Variante I (Druck) | p₂ Stellen vor dem Komma, p₁ Stellen nach dem Komma; Ziffern d₉ d₈ … d₀<br>Beispiel: −347,15 mit p₂ = 5, p₁ = 2: `xx347,15` (intern −34715000)<br>negatives Vorzeichen am Ende; „zg“ bei zu großer Zahl | \|z\| ≤ 2³¹ − 1 = 2 147 483 647<br>0 ≤ p₁, p₂ ≤ 15 | `dwf` |
| **A06** | Dezimalzahl aus Festkommazahl, Variante II (Druck) | p₃ erste zu druckende Ziffer, p₂ Stellen vor dem Komma, p₁ Stellen nach dem Komma<br>Beispiel: 34715 mit p₃ = 6, p₂ = 5, p₁ = 2: `xx347,15`<br>negatives Vorzeichen am Ende; „zg“ bei zu großer Zahl | \|z\| ≤ 2³¹ − 1 = 2 147 483 647<br>0 ≤ p₃ ≤ 9 | `dwf` |
| **A07** | Dezimalzahl aus Tetraden (Druck) | p₃ erste zu druckende Ziffer, p₂ Stellen vor dem Komma, p₁ Stellen nach dem Komma<br>„zg“ bei zu großer Zahl; „p“ bei Pseudotetrade (Tetrade mit Wert 10 bis 15) | z ≤ 10⁸ − 1<br>0 ≤ p₃ ≤ 7 | –keine– |

### Externformate der Eingabe und ihr Kennzeichen K₁

Zuordnung der externen Eingabeformate (Tabelle 003) zu K₁ (BIS-Dokumentation, Tabelle 2), Anschlusszelle (0200 + Zeichencode von K₁), Ansprungzelle, Externbefehl und Baustein (Tabellen 001, 005 bis 008). Der Einsprungbefehl ist der Aufruf der Ansprungzelle, `025 <Ansprungzelle>` (in den Tabellen `<Ansprungzelle> 025`); die Ansprungzelle enthält den Sprung `000 aaaa` (seit 05.12.2026).

**Tabelle 003a**

| K₁ | Format | Eingabebild | Anschlusszelle | Ansprungzelle | Externbefehl | Baustein | Rückgabe |
|---|---|---|---|---|---|---|---|
| 0 | E01 | `0 K₂ t₁₀ … t₀ .` | – | – | – | B 1.1 | Oktalwort, wird gespeichert |
| 1 | E01 | `1 K₂ a₁ a₂ a₃ a₄ BAZ .` | – | – | – | B 1.1 | Sofortbefehl, wird ausgeführt |
| 2 | E01 | `2 K₂ b₁ … b₄ a₁ … a₄ .` | – | – | – | B 1.1 | Adresse (HLA, RA, 2. bis 9. Leitadresse) |
| 3 | E03 | `3 (-) a,b .` | 0203 | 7574 | +55 | B 2.1 | Gleitkomma, intern (Basis 2) |
| 4 | E04 | `4 (-) d₁ … d₈ . (-) e .` | 0204 | 7575 | +54 | B 2.1 | Gleitkomma, intern (Basis 2) |
| 5 | E05 | `5 (-) d₉ … d₀ .` | 0205 | 7573 | +61 | B 2.2 | FIPS-Festkomma, Komma hinten |
| 6 | E06 | `6 d₇ … d₀ .` | 0206 | 7570 | +62 | B 2.3 | Tetraden |
| 7 | E07 | `7 (-) d₇ … d₀ .` | 0207 | 7571 | +63 | B 2.3 | FIPS-Festkomma, Komma hinten |
| 8 | E08 | `8`, dann Zahlen im Format E03 ohne Kennzeichen, je mit `.`; Ende `:`, SM oder BM | 0210 | 7566 | +57 | B 2.1 | Satz von Gleitkommazahlen, Ablage durch den Baustein ab HLA + RA (Abschnitt „Eingabe mit K₁ = 3 bis 9“) |
| 9 | E09 | `9`, dann Zahlen im Format E05 ohne Kennzeichen, je mit `.`; Ende `:`, SM oder BM | 0211 | 7565 | +65 | B 2.2 | Satz von Festkommazahlen, Ablage durch den Baustein ab HLA + RA (Abschnitt „Eingabe mit K₁ = 3 bis 9“) |
| – | E10 | `(±) m₁ … m₈ (±) E`, ohne Kennzeichen | – | 7575 (einzeln), 7567 (Satz) | +54, +56 | B 2.1 | Gleitkomma, intern (Basis 2) |
| – | E11 | Dezimalzahl mit Kommainformation (keine Definition in der BIS-Dokumentation) | – | 7572 (einzeln), 7564 (Satz) | +64M, +66M | B 2.4 | FIPS-Festkomma |
| – | E02 | `a₁ … a₈ .` (Adresse) | – | 0316 | +52 | B 1.1 | Adresse |

Anmerkungen: (1) Ohne Kennzeichen K₁ gibt es keine Anschlusszelle; E10 und E11 sind nur aus einem Programm oder über den Externbefehl erreichbar. (2) Tabelle 005 nennt für `+54` die Formate E10 und E04: E04 ist E10 mit vorangestelltem K₁ = 4 (Beispiel `−2307.2.`). (3) K₁ = 3 bis 9 haben **kein K₂**, es darf auch nicht eingegeben werden; nach K₁ folgen sofort die Zeichen der Zahl. (4) Die Satzeingabe mit K₁ = 8 und 9 legt die Zahlen auf HLA + RA ab, nicht ab R₄; das steht im folgenden Abschnitt.

### Eingabe mit K₁ = 3 bis 9 (Festlegung des Inhabers, 23.11.2026)

1. **Kein K₂.** Auf K₁ = 3 bis 9 folgen sofort die Zeichen der Zahl bis zum Punkt (kein zweites Kennzeichen, es darf nicht eingegeben werden). B 1.1 ruft nach K₁ die Anschlusszelle 0200 + K₁ mit `025` auf; der Baustein liest alles Weitere.
2. **Einzelwert (K₁ = 3 bis 7).** Der Baustein liest die Zahl, wandelt sie um und gibt sie im AC zurück. B 1.1 speichert den AC auf HLA + RA und erhöht RA um 1.
3. **Satz (K₁ = 8 und 9).** Voraussetzung: Vorher, auch weit im Vorfeld, wurde `21 aaaa.` eingegeben (Hauptleitadresse gesetzt; `21` setzt zugleich RA := 0). Der Baustein speichert **jeden Wert des Satzes selbst** auf HLA + RA und **erhöht dabei die Relativadresse RA**, die er mit B 1.1 teilt (Leitbefehl `PS`, Anhang B, „Zustand des Laders“). Nur der **zuletzt eingegebene Wert** wird im AC zurückgegeben; B 1.1 speichert ihn nach der Rückkehr (RA + 1) wie einen Einzelwert. Jeder Wert des Satzes ändert also RA.
4. **Satzende.** Folgt auf ein Wort (Punkt) SM (Satzmarke), BM (Blockmarke) oder `:`, beendet der Baustein seine Arbeit und kehrt zurück; er liest dieses Zeichen selbst. Ein Satz ohne Wert (K₁ = 8 oder 9, gleich danach `:`, SM oder BM) kommt nicht vor und ist ein Eingabefehler. Der Baustein prüft nichts: weder, ob vorher `21 aaaa.` eingegeben wurde, noch den Aufbau der Eingabe. *B 2.2 nachprogrammiert (Stand 04.12.2026):* Das Satzende wird auch erkannt, wenn es das erste Zeichen einer Zahl ist (als erstes Zeichen des Satzes, nach ZR in der neu begonnenen Zahl, nach Minus): die begonnene Zahl entfällt, die letzte fertige Zahl ist die letzte des Satzes. Ein Satz ganz ohne Zahl (K₁ = 9, gleich danach `:`, SM oder BM) liefert den Wert 0, den B 1.1 speichert (Annahme, folgt der WE-Regel von B 1.1; nicht vorgegeben). Außerhalb eines Satzes (+61, K₁ = 5) wirkt das Satzende als erstes Zeichen wie der Punkt (Wert 0).
5. **Aufruf aus einem Programm** (Ansprungzellen 7566 und 7565, Externbefehle `+56`, `+57`, `+65`, `+66M`) ist etwas anderes: Dort bestimmt die Leitadresse in R₄ (Transportbefehl `a₁ a₂ a₃ a₄ 240`, BIS-Dokumentation 5.2) die Ablage. Nach den Tabellen 26 und 27 der BIS-Dokumentation hat jede Anschlusszelle K₁ = 3 bis 9 ihren eigenen Einsprung, verschieden von dem der Ansprungzellen (Anschlussbedingung z. B. 0204: `02 4000 0213 000.`, 7575: `02 336 000.`). Die Vorlagen B 2.1 bis B 2.3 haben deshalb je Anschlusszelle einen eigenen Einsprung `einspr_k3` bis `einspr_k9`.

### Parameter der Externbefehle

Wertebereiche der Parameter V, N, D, M und q nach den Seitenbildern der Quelle (Schreibweise 0(1)15 = von 0 bis 15 in Schritten von 1) und die Grenzen, die als Externbefehl geprüft werden (Externbefehlserfassung-Dokumentation). Die Bedeutung von M ist in der Quelle nicht definiert (Festlegung des Inhabers, 23.11.2026: keine Deutung).

**Tabelle 003b**

| Parameter | Bedeutung (Doku) | Wortstellen im Befehlswort | Wertebereich laut Quelle | Als Externbefehl geprüft |
|---|---|---|---|---|
| V | Stellen vor dem Komma | z₄ bis z₇ (Tetrade p₂) | 0(1)15 | 0 bis 9 |
| N | Stellen nach dem Komma | z₈ bis z₁₁ (Tetrade p₁) | 0(1)15 | 0 bis 9 |
| D | Ziffer, die bei der Fk-Ausgabe (Variante 2) zuerst gedruckt wird | z₀ bis z₃ (Tetrade p₃) | 0(1)9 | 0 bis 9 |
| M | Kommainformation (Bedeutung in der Quelle nicht definiert) | z₈ bis z₁₁ allein (Tetrade p₁) | 1(1)15 | 1 bis 9 (M = 0 ist ein Fehler) |
| q | Zehnerpotenz bei Fk-Multiplikation und -Division | z₀ z₁ z₂ (Triade) | 0(1)7 | 0 bis 7 (Triade) |

Die Wortstellen stammen aus der BIS-Dokumentation (Tabelle 25 in 1.6.2.2 und „Lage der Parameter im Maschinenbefehl“ in 5.2; Zusammenfassung in der Anmerkung unter Tabelle 37). M liegt allein auf der Tetrade p₁ (z₈ bis z₁₁).

## Aufrufkette eines Externbefehls und Aufgabe von Baustein 2.5

Dieser Abschnitt beschreibt in Worten, was von der Eingabe eines Externbefehls bis zum Ende des Eingabezyklus geschieht (Beispiele `+73.` und `+21.`), und legt fest, was Baustein B 2.5 dabei konkret zu leisten hat. Dieselbe Kette zeigen die Tabellen des Abschnitts „Ablauf der Externbefehle“ in den Zeilen Z1 bis Z4 bzw. Z1 bis Z9 (Beispiele: Tabelle 009, Spalte S8, und Tabelle 015, Spalte S2). Quellen: BIS-Dokumentation 1.5.2 („K₁ = +, B, D, ZR, /“) und 5.2; Quelltext `BIS-Minimalprogramm.asm` (`k1s`, Ausführungszellen PA und PB, `pa_ret`, `rs0`); Abschnitt „Bausteine schreiben“, Unterabschnitt 4 „Der Aufruf im Betrieb“. Die Beschreibung folgt den Angaben des Inhabers vom 20.11.2026 (Korrektur: B 2.5 liest den Punkt, nicht das Minimalprogramm, wegen der Parameter einiger Befehle unvermeidlich; der Befehl wird als AC zurückgegeben, nicht ausgeführt); offene Punkte stehen unter „Anmerkungen und offene Punkte“.

### Aufrufkette am Beispiel +73.

**Ausgangslage**

- Das BIS-Minimalprogramm (Baustein B 1.1) ist geladen und wartet auf ein Wort mit Kennzeichen.
- Die Hauptleitadresse ist mit `210400.` auf 0400 gesetzt (K₁ = 2, K₂ = 1, Adresse 0400). Die Relativadresse RA hat den Anfangswert 0; ein jetzt gespeichertes Wort käme also auf die Zelle 0400.
- Baustein B 2.5 ist geladen: Die Anschlusszelle 0220 enthält den unbedingten Sprung `000 einspr_plus` (Vorlage B 2.5); B 1.1 ruft sie mit `025 0220` auf.
- Kanal 0 (K0, Tastatur) ist von Hand angewählt; das BIS liest von der Tastatur.

**Ablauf**

1. Der Bediener gibt den Externbefehl `+73.` ein.
2. B 1.1 liest das erste Kennzeichen K₁ = `+` (Zeichencode 020). Es erkennt, dass K₁ ≥ 3 ist; dann liest B 1.1 weder K₂ noch Ziffern, sondern ruft die Anschlusszelle 0200 + K₁ = **0220** auf: Der Verteiler liest den Inhalt der Zelle und führt ihn aus.
3. Die Zelle 0220 enthält `000 einspr_plus`. B 1.1 ruft sie mit `025 0220` auf: Der Aufruf legt das Rückkehrwort `000 7750` in den AC (Sprung auf die Zelle PA1 = 7750, von dort weiter nach `pa_ret`: AC merken, speichern, nächstes Kennzeichen), der Sprung in der Zelle führt in B 2.5 zum Unterprogramm `einspr_plus`. Das ist die Befehlsverarbeitung von B 2.5; Aufrufer ist B 1.1.
4. `einspr_plus` sichert als Erstes das Rückkehrwort (`240 rs`). Im Eingabekanal steht noch alles hinter dem `+`: `73.`
5. `einspr_plus` liest den zweistelligen Befehlscode: die beiden Oktalziffern O₁ O₂ = 7 und 3.
6. Ein Sprungverteiler wählt zum Code 73 die zugehörige Befehlssequenz aus.
7. Für 73 ist kein weiteres Unterprogramm nötig, B 2.5 erledigt die Funktion selbst (Tabelle 009, S8). Die Funktion ist der Maschinenbefehl `2720 030`: Ausgabebefehl für den angewählten Kanal, Zeichen WRZL (Wagenrücklauf mit Zeilenvorschub). B 2.5 **führt ihn nicht aus und speichert ihn nicht**, sondern bildet ihn im AC und gibt ihn so an B 1.1 zurück.
8. B 2.5 liest das Eingabeende, den Punkt (Wortmarke). Damit ist die Eingabe des Externbefehls vollständig gelesen.
9. Das Unterprogramm `einspr_plus` ist beendet und kehrt nach B 1.1 zurück, den Befehl im AC.
10. B 1.1 speichert den AC als laufendes Wort (auf HLA + RA, hier Zelle 0400; danach RA um eine Zelle weiter) und geht erst dann zur Eingabe des nächsten Kennzeichens über (Eingabezyklus beendet). *Voraussetzung an B 1.1 (erfüllt, neues Minimalprogramm, Stand 03.12.2026):* Bei K₁ = `+` und 3 bis 9 führt das Rückkehrwort `000 7750` (PA1) über `pa_ret` zum Speichern des AC (RA danach + 01000); bei B, D und `/` führt `000 7705` (PB1) über `rs0` ohne Speichern zum nächsten Kennzeichen.

Kurzform: Tastatur → B 1.1 (liest K₁ = `+`) → Anschlusszelle 0220 → B 2.5, `einspr_plus` (Code lesen, Sprungverteiler, Befehl für 73 im AC, Punkt lesen) → Rücksprung nach B 1.1 → B 1.1 speichert den AC → nächstes Kennzeichen.

### Aufrufkette am Beispiel +21.

Zweites Beispiel: ein Externbefehl, dessen Funktion nicht B 2.5 selbst, sondern ein anderer Baustein leistet (hier B 5.1, Gleitkommaaddition mit Rückspeicherung).

**Ausgangslage**

- Das BIS-Minimalprogramm (Baustein B 1.1) ist geladen; die Hauptleitadresse ist mit `210400.` auf 0400 gesetzt (RA = 0).
- Baustein B 2.5 ist geladen: Die Anschlusszelle 0220 enthält `000 einspr_plus`.
- Baustein B 5.1 ist geladen. Sein Hilfscode hat dabei seine Ansprungzellen belegt, darunter die Zelle 07553 (Gk-Addition mit Rückspeicherung, +21): Sie enthält den Sprungbefehl `000 aaaa`, wobei aaaa die Adresse des Einsprungs `einspr21` in B 5.1 ist (bis 05.12.2026 stand dort der Zeigerbefehl `aaaa 025`). Das Wort bildet der Baustein beim Laden aus seiner Leitadresse (Hauptleitadresse plus Relativadresse) und legt es erst dann dorthin.

**Ablauf**

1. Der Bediener gibt den Externbefehl `+21.` ein.
2. B 1.1 liest das erste Kennzeichen K₁ = `+`, erkennt K₁ ≥ 3 und ruft die Anschlusszelle 0200 + K₁ = **0220** auf (wie bei +73, Schritt 2).
3. Die Zelle 0220 enthält `000 einspr_plus`, B 1.1 ruft sie mit `025 0220` auf: Das Rückkehrwort `000 7750` kommt in den AC, B 2.5 beginnt mit dem Unterprogramm `einspr_plus`, der Befehlsverarbeitung von B 2.5.
4. `einspr_plus` sichert das Rückkehrwort (`240 rs`). Im Eingabekanal steht noch `21.`
5. `einspr_plus` liest den zweistelligen Befehlscode: die Oktalziffern O₁ O₂ = 2 und 1.
6. Ein Sprungverteiler wählt zum Code 21 die Befehlssequenz aus. Für 21 wird die Funktion des Gleitkommabausteins B 5.1 benötigt; B 2.5 erledigt sie nicht selbst.
7. B 2.5 kennt die Adresse der Ansprungzelle für +21 (**07553**, Tabelle 001, Spalte 4) und lädt von dort das Maschinenwort `000 aaaa`, den Sprungbefehl nach B 5.1 (bis 05.12.2026 der 025-Befehl `aaaa 025`). B 2.5 führt es nicht aus und ruft B 5.1 nicht auf.
8. +21 hat keinen Parameter. B 2.5 liest den Punkt (Eingabeende).
9. `einspr_plus` kehrt nach B 1.1 zurück, das Maschinenwort `000 aaaa` (der unveränderte Inhalt der Ansprungzelle) im AC.
10. B 1.1 speichert den AC als laufendes Wort (auf HLA + RA, hier Zelle 0400; danach RA um eine Zelle weiter) und liest das nächste Kennzeichen (Voraussetzung an B 1.1 wie bei +73, Schritt 10; offen, siehe Anmerkungen).

Kurzform: Tastatur → B 1.1 (liest K₁ = `+`) → Anschlusszelle 0220 → B 2.5, `einspr_plus` (Code lesen, Sprungverteiler, Wort aus Ansprungzelle 07553 laden, Punkt lesen) → Rücksprung nach B 1.1 mit `000 aaaa` im AC → B 1.1 speichert → nächstes Kennzeichen.

Beim späteren Lauf des gespeicherten Programms steht in Zelle 0400 das Wort `000 aaaa`: Es springt unbedingt direkt in B 5.1 (`einspr21`), ohne über die Zelle 07553 zu laufen. Ein Sprung `000` legt kein Rückkehrwort in den AC; wie ein gespeichertes Programm mit diesem Wort die Rückkehr erhält, ist nicht festgelegt (offen, siehe aufgabe, Punkt (m)).

**Folgen dieser Festlegung** (Beschreibung des Inhabers vom 20.11.2026): B 5.1 muss geladen sein, bevor `+21.` eingegeben wird; ist die Zelle 07553 leer, nimmt B 2.5 ihren leeren Inhalt ohne Prüfung (der Rechner ist zu klein für programmseitige Ausschlüsse). B 2.5 bildet den Aufruf `025 7553` nie; aufgerufen wird die Zelle 7553 (wie jede Ansprungzelle) immer mit `025 7553` (Festlegung des Inhabers, 05.12.2026). Im Programm steht die tatsächliche Adresse des Bausteins (`000 aaaa`). „7553 025“ in BIS-Dokumentation 5.2, Tabelle 32 und in Tabelle 015 ist nicht falsch: Es benennt den Aufruf der Zelle 7553 in der Schreibweise der Tabellen, Adresse zuerst (Klarstellung des Inhabers, 20.11.2026; damals als „025-Zeigerbefehl“ der Zelle bezeichnet).

### Aufgabe des Bausteins 2.5

B 2.5 setzt einen Externbefehl (Pseudobefehl) in den zugehörigen Maschinenbefehl um und gibt ihn im AC an B 1.1 zurück; B 1.1 speichert ihn (nur dort erfolgt die laufende Speicherung). Das gilt für alle 47 Codes. Er hat keine Ansprungzelle: Der Externbefehlsteil wird nur von B 1.1 über die Anschlusszelle 0220 aufgerufen, nachdem K₁ = `+` gelesen wurde. Seit 22.11.2026 hat B 2.5 einen zweiten Teil, den B/D-Teil (Anschlusszellen 0222 und 0224, K₁ = B und D); er steht im folgenden Unterabschnitt „Zweiter Teil von Baustein 2.5“. Dieser Unterabschnitt beschreibt den Externbefehlsteil.

**Eingang.** Beim Einsprung ist nur K₁ = `+` gelesen; alles Weitere steht noch im Eingabekanal. Eingabebild: `+ O₁ O₂ p₃ p₂ p₁ .` O₁ und O₂ sind Oktalziffern und immer beide anzugeben (auch bei O₁ = 0); p₃ p₂ p₁ sind höchstens drei Dezimalziffern, führende Nullen dürfen entfallen (Vornull-Auto-Ergänzung, Schritt 6); der Punkt ist die Wortmarke. Der AC enthält das Rückkehrwort `000 7750` (PA1).

**Aufgaben in der Reihenfolge der Ausführung**

1. **Rückkehrwort sichern** (`240 rs`, erster Befehl; der AC darf vorher nicht verändert werden).
2. **Befehlscode lesen:** die zwei Oktalziffern O₁ O₂.
3. **Verteilen:** Ein Sprungverteiler wählt über den Code die Befehlssequenz. Gültig sind die 47 Codes der Tabellen 004 bis 019 (Zeile Z3): +01 bis +04, +11 bis +16, +21 bis +26, +31 bis +36, +41, +44 bis +47, +51 bis +57, +61 bis +66, +70 bis +76. Nicht realisiert sind +17, +27, +42, +43 (Festlegung des Inhabers, 20.11.2026). **Ungültiger Code** (diese vier, nicht vorhandene Codes wie +00 oder +08, Ziffern 8 und 9): B 2.5 prüft nicht und meldet nichts, sondern gibt einen **Leerbefehl ohne Löschen des AC** zurück (Leer-Operation ohne Löschen, Codes 164 und 166, Einzelbefehlsübersicht Nr. 66; Festlegung des Inhabers, 20.11.2026). Der Befehl ist `164 0000` (Wahl bei der Umsetzung; 166 wäre gleichwertig). Nach dem Erkennen des ungültigen Codes überliest B 2.5 die restlichen Zeichen bis zum Punkt (Festlegung des Inhabers, 20.11.2026) und kehrt erst dann zurück.
4. **Maschinenbefehl bilden.** Drei Arten:
   - 11 Codes ohne Unterprogramm (+01 bis +04, +70 bis +76; Tabelle 009): Der Maschinenbefehl aus Z4 ist die ganze Funktion (Transport AC nach R1, R2, R3 oder R₄; Kanalanwahl; Zeichenausgabe WRZL, Zeilenvorschub, Tabulator, Zwischenraum). B 2.5 ist dafür selbst zuständig.
   - 30 Codes mit Unterprogramm eines geladenen Bausteins (B 2.1 bis 2.4, B 4.1 bis 4.5, B 5.1 bis 5.5): Der Maschinenbefehl steht in der Ansprungzelle des Unterprogramms (Tabelle 001, Spalte 4) als Sprungbefehl `000 aaaa` (bis 05.12.2026 `aaaa 025`); das hat der Baustein beim Laden dorthin gelegt. B 2.5 kennt die Adresse der Zelle, lädt den Inhalt und gibt ihn unverändert zurück (Beispiel +21: Zelle 7553); eine leere Zelle wird ohne Prüfung so übernommen. B 2.5 ruft das Unterprogramm nicht selbst auf; es wird erst beim Lauf des gespeicherten Programms aufgerufen.
   - 6 Codes mit Unterprogramm des Minimalprogramms (+31, +32, +33, +51, +52, +53; Zellen 0276, 0100, 0053, 0262, 0316, 0263): Diese Zellen sind andersartige Anschlusszellen: feste Sprünge (`000 …`), kein `aaaa 025` (so die Festlegung vom 20.11.2026; seit 05.12.2026 stehen auch in den Ansprungzellen der Bausteine Sprünge `000 aaaa`; im Quelltext des Minimalprogramms, Stand 05.12.2026, ist es bisher nur bei 0276, 0262 und 0316 ein `000`-Sprung, bei 0053, 0100 und 0263 beginnt das Unterprogramm selbst, Umstellung offen, aufgabe Punkt d). B 2.5 bildet hier den Befehl aus Tabelle 33 und 34 der BIS-Dokumentation selbst (Beispiel +51: `0262 025`).
5. **Parameter lesen und addieren,** soweit der Code Parameter hat (BIS-Dokumentation 5.2, „Lage der Parameter im Maschinenbefehl“): p₁, p₂, p₃ als Tetraden in die ersten zwölf Dualstellen des Befehlswortes; bei +15, +16, +25, +26 nur q als Triade in die führende Oktalziffer. Wertebereiche: Tabelle 37 der BIS-Dokumentation. Bei den 30 Codes der zweiten Art werden die Parameter zum geladenen Wort `000 aaaa` addiert.
6. **Eingabeende lesen:** den Punkt (Wortmarke). Das ist Sache von B 2.5, nicht des Minimalprogramms (B 1.1): B 2.5 muss wegen der Parameter einiger Befehle ohnehin weiterlesen, also liest es auch bis zum Punkt (Festlegung des Inhabers, 20.11.2026). Für den Punkt gilt die **Vornull-Auto-Ergänzung**: Fehlen führende Parameterziffern p₃ p₂ p₁ (oder alle), sind sie Nullen und müssen nicht getippt werden. *Annahme:* Technisch wie im Minimalprogramm (die Ziffern werden ins Wort geschoben, ohne Ziffern ist der Wert 0; Anhang B), nicht geprüft.
7. **Rücksprung** nach B 1.1 mit dem fertigen Maschinenbefehl im AC (kein Ausführen, kein Speichern in B 2.5). B 1.1 speichert den AC als laufendes Wort und liest dann das nächste Kennzeichen.

**Nicht Aufgabe von B 2.5:** das Belegen der Ansprungzellen (das tut der jeweilige Baustein beim Laden); das Lesen von K₁ und die Verzweigung zur Anschlusszelle (B 1.1); das Ausführen des Maschinenbefehls und der Unterprogramme für Eingabe, Ausgabe und Rechnung (läuft erst mit dem gespeicherten Programm); das Speichern des Befehls (B 1.1); ein zweites Kennzeichen K₂ beim Externbefehl (Externbefehle haben keines; K₂ bei K₁ = B und D liest der B/D-Teil, siehe nächster Unterabschnitt); eine Prüfung oder Meldung bei ungültigen Codes (sie ergeben den Leerbefehl, Schritt 3).

### Zweiter Teil von Baustein 2.5: Kennzeichenvermittlung bei K₁ = B und D (B/D-Teil)

Festlegung des Inhabers, 22.11.2026. Statt eines Externbefehls (K₁ = `+`, Anschlusszelle 0220) soll auch das Kennzeichen K₁ = B oder D ausgewertet werden. B 1.1 unterscheidet `+`, B und D schon durch die Anschlusszellen (0220, 0222, 0224) und durch die Rückkehr: Bei `+` speichert B 1.1 den zurückgegebenen AC als laufendes Wort, bei B und D führt das Rückkehrwort `000 7705` (PB1, `rs0`) ohne Speichern zum nächsten Kennzeichen (Minimalprogramm: Anschlusszellen 0222 und 0224, Ausführung auf PB). B 2.5 bekommt deshalb einen zweiten Eingang und besteht aus zwei Teilen:

- **B/D-Teil (Kennzeichenvermittlung):** beginnt fest auf 0400 und bleibt stehen; die Begrenzung auf die Spur 0400 bis 0437 ist aufgehoben (Inhaber, 22.11.2026), er darf darüber hinausgehen; fest liegen nur die Anschlusszellen, weil die anderen Bausteine dort eintragen. Der Streifen wird mit `;#PRECOMMAND=210000.` geladen (HLA = 0; der Baustein ist absolut adressiert, Stand 03.12.2026, Entwicklungsstand 1); der B/D-Teil steht am Anfang. Er enthält die Anschlusszellen D0 bis D8 (0400 bis 0410) und B0 bis B7 (0430 bis 0437) und dazwischen Code (B/D-Dekodierung, Zellen 0411 bis 0427, also 15 Zellen); was dort nicht Platz hat, liegt ab 0440 (hinter den Zellen 0430 bis 0437), ebenso die Zweige D0 bis D2 und der Hilfscode. Sein einziger Zweck ist die Vermittlung von K₁ K₂ an das ausführende Serviceprogramm (D0 bis D2 siehe unten). Er bleibt stehen, auch wenn der hintere Teil überschrieben wird, und benutzt deshalb nichts aus dem hinteren Teil.
- **Externbefehlsteil (hinterer Teil):** der Rest des Bausteins (Aufgaben 1 bis 7 oben, Anschlusszelle 0220). Er wird nach hinten gerückt: eine Anweisung `equ 0aaaa` (Relativadresse, bei HLA 0400 liegt der Teil ab absolut 0400 + aaaa) legt seinen Anfang so, dass sein Ende dicht an die Spur 7540 bis 7577 (Ansprungzellen, Tabelle 27 der BIS-Dokumentation) angrenzt. **Stand 03.12.2026:** Das `equ` entfällt; der Externbefehlsteil steht in Blöcken `begin RELOC-ALL` ohne `equ`, und `;#VERSCHIEBEGRENZE=07540` legt sie dicht unter 07540 (die frühere Angabe `equ 06000`, absolut ab 06400 bei HLA 0400, ist überholt). Hat B 1.1 zusammen mit B 2.5 das Band mit den Externbefehlen eingelesen und steht das Programm im Speicher, darf der Externbefehlsteil überschrieben werden; danach darf kein K₁ = `+` mehr eingegeben werden (die Anschlusszelle 0220 zeigt dann ins Leere; Folgerung).

**Eingänge:** `einspr_plus` (Anschlusszelle 0220, Externbefehlsteil), `einspr_B` (0222) und `einspr_D` (0224), beide im B/D-Teil. B 1.1 ruft die Anschlusszelle mit `025` auf (dort steht der Sprung auf den Eingang), im AC steht bei `einspr_plus` das Rückkehrwort `000 7750` (PA1), bei `einspr_B` und `einspr_D` `000 7705` (PB1). `einspr_B` und `einspr_D` unterscheiden sich nur in der Basis der Zellentabelle (B: 0430, D: 0400); der Rest ist gemeinsam.

**Aufgaben des B/D-Teils in der Reihenfolge der Ausführung**

1. **Rückkehrwort sichern** (`240 rs_bd`, erster Befehl; der AC darf vorher nicht verändert werden). `rs_bd` liegt im B/D-Teil.
2. **Basis wählen:** K₁ = D: 0400; K₁ = B: 0430.
3. **K₂ lesen:** ein Zeichen. Der Code einer Ziffer ist ihr Wert (Tabelle 10 der BIS-Dokumentation).
4. **Zelle bilden und laden:** Basis + K₂ (D3 → 0403, D8 → 0410, B0 → 0430, B7 → 0437).
5. **Leere Zelle** (Inhalt 0): sofort zurück nach B 1.1 (`000 rs_bd`), keine Meldung (Inhaber, 22.11.2026). B 1.1 speichert bei B und D nichts und liest das nächste Kennzeichen; das ist in B 1.1 verwirklicht.
6. **Sonst die Dienstzelle aufrufen:** Ihr Inhalt ist der Sprungbefehl `000 aaaa`, den das Serviceprogramm beim Laden dort abgelegt hat (Tabelle 26 der BIS-Dokumentation, Vorlagen B 4.1, B 6.1 bis B 6.3). Der B/D-Teil bildet den Aufruf `025 <Dienstzelle>` (`210 c_025`: Operationscode 025 plus Adresse der Zelle), bringt ihn in die Ausführungszelle `ausf` und führt ihn dort aus; der Aufruf legt das Rückkehrwort in den AC und springt in die Dienstzelle, von dort mit `000` ins Serviceprogramm. Hinter `ausf` steht `000 rs_bd`; so kehrt das Serviceprogramm in den B/D-Teil zurück (Festlegung des Inhabers, 05.12.2026; bis 04.12.2026 wurde der Inhalt der Zelle, der Zeigerbefehl `aaaa 025`, selbst ausgeführt).
7. **Rücksprung** nach B 1.1 mit `000 rs_bd`. Ein Ergebnis im AC ist nicht nötig; B 1.1 speichert es nicht.

**D0 bis D2** (Druck des Inhalts von 7777 als Triaden, Gk-Zahl oder ganze Dezimalzahl) gehören nach der Quelle zum Ansprungprogramm (BIS-Dokumentation 1.6.3) und damit zum B/D-Teil; ihre Anschlusszellen sind 0400 bis 0402. D0, D1 und D2 müssen in beliebiger Folge hintereinander dasselbe Wort drucken (BIS-Dokumentation 1.6.5, „der Inhalt von 7777 nicht verändert“), die Druckprogramme von B 1.1 benutzen 7777 aber als Arbeitskopie (`adr7777` in `BIS-Minimalprogramm.asm`): 7777 muss vor dem Druck nach R1 kopiert und danach wiederhergestellt werden. Die Zweige D0 bis D2 liegen im B/D-Teil, wenn nötig hinter 0437 (Entscheidung des Inhabers, 22.11.2026). Die Anschlusszellen 0400 bis 0402 enthalten je einen unbedingten Sprung auf den Zweig (`000 einspr_D0` bis `000 einspr_D2`), jeder Zweig endet mit `000 rs_bd`.

**Nicht Aufgabe des B/D-Teils:** das Eingabebild nach K₂ und die Ausführung (Sache des Serviceprogramms); das Speichern oder Auswerten eines Ergebnisses (B 1.1 speichert bei B und D nichts); das Belegen der Zellen 0403 bis 0410 und 0430 (das tun B 4.1, B 6.1 bis B 6.3 beim Laden; der B/D-Teil legt sie nur mit 0 an); eine Meldung bei leerer Zelle.

### Baustein 2.5 programmiert: Lage, Anschlusszellen, Laden, Prüfung (Entwicklungsstand 1, 03.12.2026)

Quelle: `Assembler/BIS-Bausteine/Bst2.5/bst2_5.asm` (c82ass 1.04-025, `;#VERSCHIEBEGRENZE=07540`, assembliert mit `--BAUSTEIN --OHNE-ENDEKZ`); ladbarer Streifen `Lochstreifen/im_BIS-Format/BIS-Bausteine/bst2_5.obj`. Der Baustein ist **absolut adressiert** (Hauptleitadresse 0, der Streifen setzt sie mit `210000.` selbst); alle Adressen unten sind absolut und oktal, aus `bst2_5.sym` und `bst2_5.dmp`. Die Definition des Inhabers (1) und (2) und die Regel zur Eingabe von `b` und `d` stehen in der Vorlage B 2.5 (Abschnitt „Bausteine schreiben“, Unterabschnitt 9).

**Lage und Größe** (283 Zellen im Streifen, der Hilfscode ist darin enthalten):

| Zellen | Inhalt |
|---|---|
| 0400 bis 0402 | D0, D1, D2: je `000 einspr_Dn` |
| 0403 bis 0410 | D3 bis D8 (`init_25` füllt mit Stopp; B 6.2, B 6.1, B 4.1 tragen beim Laden ein) |
| 0411 bis 0421 | `einspr_D` 0411, `einspr_B` 0414, `wahl` 0416 (`010 tabK2`, `210 c_025`, `240 ausf`, `000 ausf`); 0422 und 0423 frei. Die Ausführungszelle `ausf` (enthält `025 <Dienstzelle>`) liegt seit 06.12.2026 im Arbeitsbereich auf 7751, ihre Folgezelle ist `rs_bd` (7752, Rückkehrwort von B 1.1), weil die Bahn 0400 bis 0577 im Betrieb (BASP 111111) nicht beschrieben werden darf |
| 0424 bis 0426 | Konstanten `c_D` (0400 · 01000), `c_B` (0430 · 01000) und `c_025` (Operationscode 025 des Aufrufs, seit 05.12.2026) |
| 0430 bis 0437 | B0 bis B7 (`init_25` füllt mit Stopp) |
| 0440 bis 0454 | `dz_B8` 0440 (`000 rs_bd`, B8 als Dienstzelle: Sprung auf `rs_bd` 7752), Zweige `einspr_D0` 0441, `einspr_D1` 0445, `einspr_D2` 0451 |
| 0500 bis 0511, 0533 | `tabK2`: Ziffer d = d · 01000; Punkt 0533 = `000 rs_bd` |
| 0534 bis 0616 | Hilfscode `init_25` (nur beim Laden, danach frei): `fuell` 0564, Arbeitszellen `rs_init` 0563, `ex` 0572, `rs_f` 0601, `cnt` 0602, `lim` 0603, Konstanten 0604 bis 0613, Sprungwörter `befp` 0614, `befB` 0615, `befD` 0616 (`000 einspr_...`) |
| 7206 bis 7256 | Externbefehlsteil: `einspr_plus` 7206 (`bad` 7216, `g_ok` 7222, Parameterschleife `pl` 7231, `pk` 7236, `pk_q` 7244), `rs` 7250, `tp` 7251, `w` 7252, `pv` 7253, Konstanten `c_leer` 7254, `c_77` 7255, `p_leer` 7256 |
| 7257 bis 7277 | Quellzellen `cst01` bis `cst76` (Maschinenbefehle ohne Unterprogramm eines Bausteins) |
| 7300 bis 7377 | Zeigertabelle `tsrc` (Index O1 · 8 + O2) |
| 7400 bis 7433 | `tabP` (Eingabetabelle der Parameter) |
| 7500 bis 7533 | `tabC` (Eingabetabelle des Codes) |

Der Externbefehlsteil liegt dicht unter der Spur 7540 und darf nach dem Einlesen des Externbefehlsbandes überschrieben werden; danach darf kein K₁ = `+` mehr eingegeben werden.

**B 2.5 ist der einzige Baustein, der fest für das Laden ab 0400 programmiert ist** (Hinweis des Inhabers, 03.12.2026). Der B/D-Teil muss auf 0400 liegen, weil die Anschlusszellen D0 bis D8 und B0 bis B7 feste Adressen auf der Spur 0400 bis 0437 haben. Deshalb ist der Baustein **absolut adressiert** (`;#; LEITADRESSE 00`) und sein Streifen `bst2_5.obj` ist ein absolut adressierter Streifen mit `210000.` als erstem Wort; es ist keine Hauptleitadresse einzugeben, und der Baustein kann nicht an anderer Stelle geladen werden. Alle anderen Bausteine sind verschiebbar (Hauptleitadresse beim Laden). Von der Spur 0400 bis 0437 belegt B 2.5 die Anschlusszellen und den Code 0411 bis 0425; frei bleiben 0426 und 0427, der Rest des Codes liegt ab 0440.

**Anschlusszellen nach dem Laden:** 0220 = `000 einspr_plus` (7206), 0222 = `000 einspr_B` (0414), 0224 = `000 einspr_D` (0411); 0400 bis 0402 springen auf die Zweige 0441, 0445 und 0451; 0403 bis 0410, 0430 bis 0437 und 7540 bis 7577 enthalten den Stopp `020 <eigene Adresse>`, bis ein Baustein dort einträgt.

**Wirkung der Externbefehle:** Die Quellzellen `cst01` bis `cst76` liefern die Befehle ohne Unterprogramm eines Bausteins (+01 bis +04: Transport des AC nach R1, R2, R3 und 7745; +31 bis +33 und +51 bis +53: Aufrufe des Minimalprogramms; +70 bis +76: Kanalanwahl, WRZL, Zeilenvorschub, Tabulator, Zwischenraum). Alle anderen gültigen Codes laden die Ansprungzelle 7540 bis 7577 des jeweiligen Bausteins (Beispiel +21: Zelle 7553). Bei den q-Befehlen (+15, +16, +25, +26) steht q als Triade in z0 bis z2 (q · 2³⁰), die Parameter p₃ p₂ p₁ stehen als Tetraden in z0 bis z11. Ungültige Codes ergeben den Leerbefehl `164 0000`; der Rest bis zum Punkt wird überlesen.

**Laden:** Der Streifen beginnt mit `210000.`, enthält den Baustein und endet mit dem Sofortbefehl `11 init_25 025` (POSTCOMMAND). `init_25` trägt 0220, 0222 und 0224 ein und füllt die Anschlusszellen mit Stopp; danach hält der Rechner im Stopp `sx` (Halt nach jedem Sofortbefehl). Der Ladetest prüft, dass die Ablage dem Assemblerergebnis gleicht.

**Prüfung:** `Assembler/BIS-Bausteine/Bst2.5/bst2_5_ladetest.sh` (Rückgabecode 0 = in Ordnung; zuletzt am 05.12.2026 (Lieferung 269) mit c82ass 1.04-025: alles in Ordnung). Geprüft werden: Laden auf einer Trommel mit dem BIS-Minimalprogramm (Anschlusszellen, Stopp-Füllung); jede geladene Zelle gegen die Assemblerliste (259 Zellen, 0 abweichend, außerhalb des Bausteins keine Änderung); Betrieb mit 13 Externbefehlen (Sollwerte von Hand, darunter ungültige Codes +78., +08. und +17123.); B/D-Teil mit den Bändern `d4b1d1` (Sprungbefehle `000` in D4 und B1, Zähler), `d2`, `d3`, `b7` (Stopp in der aufgerufenen Dienstzelle selbst, BZ = Zelle + 1; bis 04.12.2026 in `ausf`) und `d0` (Druck von 7777 auf dem Schreibwerk).

**Offen:** Umschaltzeichen im Externbefehlsteil (Annahme: keine, der Teil liest nur `+`, Ziffern und Punkt).

## Ablauf der Externbefehle: Weg und Teiltabellen je Funktionsbaustein

Je Funktionsbaustein gibt es eine eigene Tabelle. Die Anordnung folgt dem Ablaufbild: Was im Bild nebeneinander steht, ist je eine **Spalte** (eine Spalte je Externbefehl, der diesen Baustein benutzt, bei B 1.1 sechs: 51, 52, 53, 31, 32, 33); was im Bild untereinander steht, sind die **Zeilen**, von oben nach unten (Externbefehl, Anschlusszelle 0220, Erkennung in B 2.5, Eingabe-, Ausgabe- oder Rechenunterprogramm, Formate, Unterprogramm). Je Kästchen eine eigene Zeile; je nach Baustein können weitere Zeilen dazukommen. Jede Tabelle hat, auch die Tabelle Bst. 2.5, die zwei Zeilen **Format Hingabe** (Z5) und **Format Rückgabe** (Z6), jede in einer eigenen Zeile, vor dem Unterprogramm: Z5 nennt das Format des Hingabewertes, Z6 das des Rückgabewertes. Ein Format ist die abstrakte Definition; in der Zelle steht nur ihr **Name**: bei einem externen Format die Nummer (E01 bis E11 für Eingabe, A01 bis A07 für Ausgabe; Definition in Tabelle 003), bei einem internen der Name aus der Datenstruktur-Dokumentation. Z7 nennt die Assemblerdefinition des Formats (`dw`, `dwf`, `dwg`, `da`; bei A07 „– (Druckbild)“). Bei einem Eingabe-UP ist die Hingabe das eingegebene externe Format, die Rückgabe das interne Format des Ergebnisses; bei einem Ausgabe-UP ist die Hingabe das interne Format des Wortes in R1, die Rückgabe das externe Druckformat; bei einem Rechen-UP sind beide intern. Gibt es keinen Hingabe- oder Rückgabewert, steht „–“. In Z4 steht UP für Unterprogramm (Eingabe-UP, Ausgabe-UP, Rechen-UP). Auf die Zeile mit dem Aufruf des Unterprogramms folgt eine Zeile, die seine Funktion in einem Wort oder einer Wortgruppe nennt. Die Tabelle Bst. 2.5 hat andere Zeilen, weil dort kein Unterprogramm aufgerufen wird: Z1 Eingabe, Z2 Anschlusszelle, Z3 Erkennung, Z4 Maschinenbefehl bilden, Z5 Format Hingabe, Z6 Format Rückgabe, Z7 Punkt lesen, Z8 Rückgabe an B 1.1, Z9 Speichern in B 1.1, Z10 Funktion beim Programmlauf. Jeder Externbefehl wird an B 1.1 zurückgegeben; nur B 1.1 speichert (laufende Speicherung). In Tabelle 009 stehen gleiche Wortgruppen nur als Schlüssel (W1 bis W10, Wn gehört zur Zeile Zn); der Wortlaut folgt hinter der Tabelle. **Bezeichnung:** Jede Tabelle heißt nach ihrem Baustein (Überschrift, z. B. Bst. 1.1), jede Spalte S1 bis Sn (Kopfzeile 1; Kopfzeile 2 nennt den Externbefehl der Spalte), jede Zeile Z1 bis Zm (erste Spalte). Ein Feld wird so angesprochen: Bst. 1.1 S3 Z8. Was ein Externbefehl nicht hat, bleibt „–“. Die Konnektoren A und E des Ablaufbildes sind nicht als Zeilen aufgenommen (sie verbinden nur und tragen keine Information). Die frühere Bildfassung (`abb_externbefehle/ext_uebersicht.png`) ist nicht mehr eingebunden.

### Bst. 1.1  Unterprogramme des Minimalprogrammes

**Tabelle 004**

|  | S1 | S2 | S3 | S4 | S5 | S6 |
|---|---|---|---|---|---|---|
| | **+51** | **+52** | **+53** | **+31** | **+32** | **+33** |
| **Z1** | **Externbefehl +51**<br>kommt zum B 1.1 | **Externbefehl +52**<br>kommt zum B 1.1 | **Externbefehl +53**<br>kommt zum B 1.1 | **Externbefehl +31**<br>kommt zum B 1.1 | **Externbefehl +32**<br>kommt zum B 1.1 | **Externbefehl +33**<br>kommt zum B 1.1 |
| **Z2** | **B 1.1 → 0220** | **B 1.1 → 0220** | **B 1.1 → 0220** | **B 1.1 → 0220** | **B 1.1 → 0220** | **B 1.1 → 0220** |
| **Z3** | **B 2.5 erkennt KZ₁ KZ₂ = 51** | **B 2.5 erkennt KZ₁ KZ₂ = 52** | **B 2.5 erkennt KZ₁ KZ₂ = 53** | **B 2.5 erkennt KZ₁ KZ₂ = 31** | **B 2.5 erkennt KZ₁ KZ₂ = 32** | **B 2.5 erkennt KZ₁ KZ₂ = 33** |
| **Z4** | **Eingabe-UP (Tabelle 21):** kein Übergabeparameter | **Eingabe-UP (Tabelle 21):** kein Übergabeparameter | **Eingabe-UP (Tabelle 21):** kein Übergabeparameter | **Ausgabe-UP (Tabelle 24):** Übergabe im Register R1 = 7773 | **Ausgabe-UP (Tabelle 24):** Übergabe im Register R1 = 7773 | **Ausgabe-UP (Tabelle 24):** Übergabe im Register R1 = 7773 |
| **Z5**<br>Format Hingabe | E01 | E02 | E01 | Maschinenwort-Festkomma | Maschinenwort-Festkomma | Maschinenwort-Festkomma |
| **Z6**<br>Format Rückgabe | Maschinenwort-Festkomma | Adresse im Maschinenwort | – | A01 | A01 | A01 |
| **Z7**<br>Assemblerdefinition | `dw` | `da` | `dw` | `dw` | `dw` | `dw` |
| **Z8** | *E(Wort mit Kz)*<br>**B 1.1 Adresse 0262**<br>Aufruf 0262 025<br>**Übergabe: keine**<br>**Ergebnis:** Wort im AC; K₁ in z1, K₂ in z2, Wort in wort_erg | *E(Adresse)*<br>**B 1.1 Adresse 0316**<br>Aufruf 0316 025<br>**Übergabe: keine**<br>**Ergebnis:** Adresse × 01000 im AC; Wort auch in wort_erg | *E(Programmstück)*<br>**B 1.1 Adresse 0263**<br>Aufruf 0263 025<br>**Übergabe: keine**<br>**Wirkung:** speichert Worte mit K₁ = 0 fortlaufend; Ende bei K₁ = / (Rücksprung hinter den Aufruf) | *Triadenausgabe*<br>**B 1.1 Adresse 0276**<br>Aufruf 0276 025<br>**Übergabe: Wort in R1 (7773)**<br>**Wirkung:** druckt 11 Oktalziffern in Gruppen zu 4; R1 unverändert | *Adressenausgabe*<br>**B 1.1 Adresse 0100**<br>Aufruf 0100 025<br>**Übergabe: Wort in R1 (7773)**<br>**Wirkung:** druckt Ziffern 5 bis 8 (Adressteil) | *Befehlsausgabe*<br>**B 1.1 Adresse 0053**<br>Aufruf 0053 025<br>**Übergabe: Wort in R1 (7773)**<br>**Wirkung:** druckt Ziffern 5 bis 11 (Befehlsteil, Gruppen 4 und 3) |
| **Z9** | Eingabe oktales Maschinenwort mit Kennzeichen | Eingabe 4 Oktalziffern als Adresse | Eingabe Programmstück | Ausgabe Wort als 11 Oktalziffern in Gruppen zu 4 | Ausgabe Adressteil (Ziffern 5 bis 8) | Ausgabe Befehlsteil (Ziffern 5 bis 11) |

### Bst. 2.1  Eingabe von Gleitkomma- und Dezimalzahlen

**Tabelle 005**

|  | S1 | S2 | S3 | S4 |
|---|---|---|---|---|
| | **+54** | **+55** | **+56** | **+57** |
| **Z1** | **Externbefehl +54**<br>kommt zum B 2.1 | **Externbefehl +55**<br>kommt zum B 2.1 | **Externbefehl +56**<br>kommt zum B 2.1 | **Externbefehl +57**<br>kommt zum B 2.1 |
| **Z2** | **B 1.1 → 0220** | **B 1.1 → 0220** | **B 1.1 → 0220** | **B 1.1 → 0220** |
| **Z3** | **B 2.5 erkennt KZ₁ KZ₂ = 54** | **B 2.5 erkennt KZ₁ KZ₂ = 55** | **B 2.5 erkennt KZ₁ KZ₂ = 56** | **B 2.5 erkennt KZ₁ KZ₂ = 57** |
| **Z4** | **Eingabe-UP (Tabelle 21):** kein Übergabeparameter | **Eingabe-UP (Tabelle 21):** kein Übergabeparameter | **Eingabe-UP (Tabelle 21):** Leitadresse in R₄ (Transportbefehl „a₁ a₂ a₃ a₄ 240“) | **Eingabe-UP (Tabelle 21):** Leitadresse in R₄ (Transportbefehl „a₁ a₂ a₃ a₄ 240“) |
| **Z5**<br>Format Hingabe | E10, E04 | E03 | E10 | E08 |
| **Z6**<br>Format Rückgabe | Gleitkomma, intern (Basis 2) | Gleitkomma, intern (Basis 2) | Gleitkomma, intern (Basis 2) | Gleitkomma, intern (Basis 2) |
| **Z7**<br>Assemblerdefinition | `dwg` | `dwg` | `dwg` | `dwg` |
| **Z8** | *E(ext. Gk-Zahl)*<br>**B 2.1 Adresse 7575**<br>Aufruf 7575 025<br>**Übergabe: keine**<br>**Wirkung:** liest eine externe Gk-Zahl (Beispiel `−2307.2.`) und konvertiert sie in eine Gk-Zahl<br>**Ergebnis:** Gk-Zahl im AC<br>**Anschlussbedingung 7575:** `02 336 000.` (Tabelle 27); **Anschlussbedingung 204 (K₁ = 4):** `02 4000 0213 000.` (Tabelle 26) | *E(Dez.-Zahl)*<br>**B 2.1 Adresse 7574**<br>Aufruf 7574 025<br>**Übergabe: keine**<br>**Wirkung:** liest eine Dezimalzahl (Beispiel `−22,64407.`) und konvertiert sie in eine Gk-Zahl<br>**Ergebnis:** Gk-Zahl im AC<br>**Anschlussbedingung 7574:** `02 335 000.` (Tabelle 27); **Anschlussbedingung 203 (K₁ = 3):** `02 4000 0253 000.` (Tabelle 26) | *E(ext. Gk-Zahlen im Satz)*<br>**B 2.1 Adresse 7567**<br>Aufruf 7567 025<br>**Übergabe: Leitadresse in R₄**<br>**Wirkung:** liest externe Gk-Zahlen (Beispiel `−897.−1. 125.−1. 102.1. BM`) und speichert sie als Gk-Zahlen ab der Leitadresse<br>**Anschlussbedingung 7567:** `02 270 000.` (Tabelle 27); keine Anschlusszelle für K₁ (Tabelle 26) | *E(Dez.-Zahlen im Satz)*<br>**B 2.1 Adresse 7566**<br>Aufruf 7566 025<br>**Übergabe: Leitadresse in R₄**<br>**Wirkung:** liest Dezimalzahlen (Beispiel `401,3. 422,6. 470,0. SM`) und speichert sie als Gk-Zahlen ab der Leitadresse<br>**Anschlussbedingung 7566:** `02 267 000.` (Tabelle 27); **Anschlussbedingung 210 (K₁ = 8):** `02 4000 0167 000.` (Tabelle 26); Ablage ab HLA + RA (Abschnitt „Eingabe mit K₁ = 3 bis 9“) |
| **Z9** | Eingabe externe Gleitkommazahl | Eingabe Dezimalzahl, Umwandlung in Gleitkommazahl | Eingabe externe Gleitkommazahlen im Satz | Eingabe Dezimalzahlen im Satz, Umwandlung in Gleitkommazahlen |

### Bst. 2.2  Eingabe von Dezimalzahlen als Festkommazahlen

**Tabelle 006**

|  | S1 | S2 |
|---|---|---|
| | **+61** | **+65** |
| **Z1** | **Externbefehl +61**<br>kommt zum B 2.2 | **Externbefehl +65**<br>kommt zum B 2.2 |
| **Z2** | **B 1.1 → 0220** | **B 1.1 → 0220** |
| **Z3** | **B 2.5 erkennt KZ₁ KZ₂ = 61** | **B 2.5 erkennt KZ₁ KZ₂ = 65** |
| **Z4** | **Eingabe-UP (Tabelle 21):** kein Übergabeparameter | **Eingabe-UP (Tabelle 21):** Leitadresse in R₄ (Transportbefehl „a₁ a₂ a₃ a₄ 240“) |
| **Z5**<br>Format Hingabe | E05 | E09 |
| **Z6**<br>Format Rückgabe | FIPS-Festkomma | FIPS-Festkomma |
| **Z7**<br>Assemblerdefinition | `dwf` | `dwf` |
| **Z8** | *E(Fk10-Zahl)*<br>**B 2.2 Adresse 7573**<br>Aufruf 7573 025<br>**Übergabe: keine**<br>**Wirkung:** liest eine Dezimalzahl mit höchstens 10 Ziffern (Beispiele `12675.`, `−2018999120.`) und konvertiert sie in eine Fk-Zahl, Komma hinten<br>**Ergebnis:** Fk-Zahl im AC<br>**Anschlussbedingung 7573:** `02 121 000.` (Tabelle 27); **Anschlussbedingung 205 (K₁ = 5):** `02 4000 0114 000.` (Tabelle 26) | *E(Fk10-Zahlen im Satz)*<br>**B 2.2 Adresse 7565**<br>Aufruf 7565 025<br>**Übergabe: Leitadresse in R₄**<br>**Wirkung:** liest Dezimalzahlen mit höchstens 10 Ziffern (Beispiel `10025. 30,25. 135. SM`; das Komma wird überlesen) und speichert sie als Fk-Zahlen, Komma hinten, ab der Leitadresse<br>**Anschlussbedingung 7565:** `02 43 000.` (Tabelle 27); **Anschlussbedingung 211 (K₁ = 9):** `02 4000 0102 000.` (Tabelle 26); Ablage ab HLA + RA (Abschnitt „Eingabe mit K₁ = 3 bis 9“) |
| **Z9** | Eingabe Dezimalzahl (höchstens 10 Ziffern), Umwandlung in Festkommazahl | Eingabe Dezimalzahlen (höchstens 10 Ziffern) im Satz, Umwandlung in Festkommazahlen |

### Bst. 2.3  Eingabe von Dezimalzahlen mit höchstens 8 Ziffern

**Tabelle 007**

|  | S1 | S2 |
|---|---|---|
| | **+62** | **+63** |
| **Z1** | **Externbefehl +62**<br>kommt zum B 2.3 | **Externbefehl +63**<br>kommt zum B 2.3 |
| **Z2** | **B 1.1 → 0220** | **B 1.1 → 0220** |
| **Z3** | **B 2.5 erkennt KZ₁ KZ₂ = 62** | **B 2.5 erkennt KZ₁ KZ₂ = 63** |
| **Z4** | **Eingabe-UP (Tabelle 21):** kein Übergabeparameter | **Eingabe-UP (Tabelle 21):** kein Übergabeparameter |
| **Z5**<br>Format Hingabe | E06 | E07 |
| **Z6**<br>Format Rückgabe | Tetraden | FIPS-Festkomma |
| **Z7**<br>Assemblerdefinition | `dw`; der Assembler hat kein Tetraden-Literal | `dwf` |
| **Z8** | *E(Zahl in Tetraden)*<br>**B 2.3 Adresse 7570**<br>Aufruf 7570 025<br>**Übergabe: keine**<br>**Wirkung:** liest eine Dezimalzahl mit höchstens 8 Ziffern (Beispiel `65437100.`) und konvertiert sie in Tetradendarstellung<br>**Ergebnis:** Zahl in Tetradendarstellung im AC<br>**Anschlussbedingung 7570:** `02 14 000.` (Tabelle 27); **Anschlussbedingung 206 (K₁ = 6):** `02 4000 0060 000.` (Tabelle 26) | *E(Fk8-Zahl)*<br>**B 2.3 Adresse 7571**<br>Aufruf 7571 025<br>**Übergabe: keine**<br>**Wirkung:** liest eine Dezimalzahl mit höchstens 8 Ziffern (Beispiel `355.`) und konvertiert sie in eine Fk-Zahl, Komma hinten<br>**Ergebnis:** Fk-Zahl im AC<br>**Anschlussbedingung 7571:** `02 53 000.` (Tabelle 27); **Anschlussbedingung 207 (K₁ = 7):** `02 4000 0062 000.` (Tabelle 26) |
| **Z9** | Eingabe Dezimalzahl (höchstens 8 Ziffern), Umwandlung in Tetraden | Eingabe Dezimalzahl (höchstens 8 Ziffern), Umwandlung in Festkommazahl |

### Bst. 2.4  Eingabe von Dezimalzahlen mit Kommainformation

**Tabelle 008**

|  | S1 | S2 |
|---|---|---|
| | **+64M** | **+66M** |
| **Z1** | **Externbefehl +64M**<br>kommt zum B 2.4 | **Externbefehl +66M**<br>kommt zum B 2.4 |
| **Z2** | **B 1.1 → 0220** | **B 1.1 → 0220** |
| **Z3** | **B 2.5 erkennt KZ₁ KZ₂ = 64** | **B 2.5 erkennt KZ₁ KZ₂ = 66** |
| **Z4** | **Eingabebefehle (Tabelle 35):** Parameter M (1 bis 15) im Einsprungbefehl „M“ aaaa 025; die Tabelle 21 nennt das Programm nicht | **Eingabebefehle (Tabelle 35):** Parameter M (1 bis 15) im Einsprungbefehl „M“ aaaa 025; die Tabelle 21 nennt das Programm nicht; bei Satzeingabe wie +56/+57/+65: Leitadresse in R₄ (Folgerung, nicht belegt) |
| **Z5**<br>Format Hingabe | E11 | E11 |
| **Z6**<br>Format Rückgabe | FIPS-Festkomma | FIPS-Festkomma |
| **Z7**<br>Assemblerdefinition | `dwf` | `dwf` |
| **Z8** | *E(Dez.-Zahl mit Kommainformation)*<br>**B 2.4 Adresse 7572**<br>Aufruf 7572 025<br>**Übergabe: Parameter M im Einsprungbefehl `„M“ 7572 025`**<br>**Wirkung:** liest eine Dezimalzahl mit Kommainformation und konvertiert sie in eine Fk-Zahl, Komma hinten<br>**Anschlussbedingung 7572:** `02 53 000.` (Tabelle 27); keine Anschlusszelle für K₁ (Tabelle 26) | *E(Dez.-Zahlen mit Kommainformation im Satz)*<br>**B 2.4 Adresse 7564**<br>Aufruf 7564 025<br>**Übergabe: Parameter M im Einsprungbefehl `„M“ 7564 025`**<br>**Wirkung:** liest Dezimalzahlen mit Kommainformation im Satz ohne Kennzeichen und konvertiert sie in Fk-Zahlen, Komma hinten<br>**Anschlussbedingung 7564:** `02 45 000.` (Tabelle 27); keine Anschlusszelle für K₁ (Tabelle 26) |
| **Z9** | Eingabe Dezimalzahl mit Kommainformation, Umwandlung in Festkommazahl | Eingabe Dezimalzahlen mit Kommainformation im Satz, Umwandlung in Festkommazahlen |

### Bst. 2.5  Externbefehle mit direktem Maschinenbefehl zur laufenden Speicherung

**Tabelle 009**

|  | S1 | S2 | S3 | S4 | S5 | S6 | S7 | S8 | S9 | S10 | S11 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| | **+01** | **+02** | **+03** | **+04** | **+70** | **+71** | **+72** | **+73** | **+74** | **+75** | **+76** |
| **Z1** | **W1** | **W1** | **W1** | **W1** | **W1** | **W1** | **W1** | **W1** | **W1** | **W1** | **W1** |
| **Z2** | **W2** | **W2** | **W2** | **W2** | **W2** | **W2** | **W2** | **W2** | **W2** | **W2** | **W2** |
| **Z3** | **W3** | **W3** | **W3** | **W3** | **W3** | **W3** | **W3** | **W3** | **W3** | **W3** | **W3** |
| **Z4** | **W4a**<br>`7773 240` | **W4a**<br>`7776 240` | **W4a**<br>`7774 240` | **W4a**<br>`7745 240` | **W4b**<br>`4700 030` | **W4b**<br>`4600 030` | **W4b**<br>`4500 030` | **W4b**<br>`2720 030` | **W4b**<br>`1720 030` | **W4b**<br>`1550 030` | **W4b**<br>`0320 030` |
| **Z5**<br>Format Hingabe | **W5** | **W5** | **W5** | **W5** | **W5** | **W5** | **W5** | **W5** | **W5** | **W5** | **W5** |
| **Z6**<br>Format Rückgabe | **W6** | **W6** | **W6** | **W6** | **W6** | **W6** | **W6** | **W6** | **W6** | **W6** | **W6** |
| **Z7** | **W7** | **W7** | **W7** | **W7** | **W7** | **W7** | **W7** | **W7** | **W7** | **W7** | **W7** |
| **Z8** | **W8**<br>`7773 240` | **W8**<br>`7776 240` | **W8**<br>`7774 240` | **W8**<br>`7745 240` | **W8**<br>`4700 030` | **W8**<br>`4600 030` | **W8**<br>`4500 030` | **W8**<br>`2720 030` | **W8**<br>`1720 030` | **W8**<br>`1550 030` | **W8**<br>`0320 030` |
| **Z9** | **W9** | **W9** | **W9** | **W9** | **W9** | **W9** | **W9** | **W9** | **W9** | **W9** | **W9** |
| **Z10** | **W10** Transport AC nach R1 (7773) | **W10** Transport AC nach R2 (7776) | **W10** Transport AC nach R3 (7774) | **W10** Transport AC nach Zelle 7745 | **W10** Anwahl Kanal 0 | **W10** Anwahl Kanal 1 | **W10** Anwahl Kanal 2 | **W10** Wagenrücklauf mit Zeilenvorschub | **W10** Zeilenvorschub | **W10** Tabulator | **W10** Zwischenraum |

**Wortgruppen der Tabelle 009** (Schlüssel W1 bis W10; Wn gehört zur Zeile Zn). In der Tabelle stehen gleiche Wortgruppen nur als Schlüssel. `nn` ist der Externbefehl der Spalte (Kopfzeile 2). Ein Wert, der je Spalte anders ist (Maschinenbefehl in Z4 und Z8, Stichwort in Z10), steht hinter dem Schlüssel.

- **W1** = Eingabe `+nn.`: der Externbefehl kommt zum B 1.1
- **W2** = B 1.1 → 0220: liest K₁ = `+`, ruft die Anschlusszelle auf
- **W3** = B 2.5 erkennt KZ₁ KZ₂ = nn
- **W4a** = B 2.5 bildet den Maschinenbefehl (Wert in der Zelle); Quelle: BIS-Doku Tabelle 30 (S1 bis S4)
- **W4b** = B 2.5 bildet den Maschinenbefehl (Wert in der Zelle); Quelle: BIS-Doku Tabelle 36 (S5 bis S11)
- **W5** = Externbefehl
- **W6** = Befehlswort
- **W7** = B 2.5 liest den Punkt (Eingabeende; fehlende Vornullen der Parameter ergänzen sich selbsttätig)
- **W8** = Rückgabe an B 1.1: Maschinenbefehl (Wert in der Zelle) im AC
- **W9** = B 1.1 speichert den AC als laufendes Wort (HLA + RA, danach RA + 1) und liest das nächste Kennzeichen
- **W10** = Funktion beim Programmlauf: (Stichwort hinter dem Schlüssel)

### Bst. 4.1  Triadenstanzen auf Lochband

**Tabelle 010**

|  | S1 |
|---|---|
| | **+41** |
| **Z1** | **Externbefehl +41**<br>kommt zum B 4.1 |
| **Z2** | **B 1.1 → 0220** |
| **Z3** | **B 2.5 erkennt KZ₁ KZ₂ = 41** |
| **Z4** | **Ausgabe-UP (Tabelle 24):** Übergabe im Register R1 = 7773 |
| **Z5**<br>Format Hingabe | Maschinenwort-Festkomma |
| **Z6**<br>Format Rückgabe | A02 |
| **Z7**<br>Assemblerdefinition | `dw` |
| **Z8** | *Triadenstanzen*<br>**B 4.1 Adresse 7563**<br>Aufruf 7563 025<br>**Übergabe: Wort in R1 (7773)**<br>**Wirkung:** stanzt R1 in Triaden mit K₁ = K₂ = 0 und Wortmarke Punkt (Beispiel `0000004100211.`); vor den 11 Triaden einmal ZR, K₁ = 0 und K₂ = 0; zwei Ausführungen: R 300-Lochbandcode und FS-Code<br>**Anschlussbedingung 7563:** `02 26 000.` (Tabelle 27) |
| **Z9** | Ausgabe Wort in Triaden auf Lochband, wieder einlesbar |

### Bst. 4.2  Ausgabe von Gleitkommazahlen als externe Gleitkommazahl

**Tabelle 011**

|  | S1 |
|---|---|
| | **+34** |
| **Z1** | **Externbefehl +34**<br>kommt zum B 4.2 |
| **Z2** | **B 1.1 → 0220** |
| **Z3** | **B 2.5 erkennt KZ₁ KZ₂ = 34** |
| **Z4** | **Ausgabe-UP (Tabelle 24):** Übergabe im Register R1 = 7773 |
| **Z5**<br>Format Hingabe | Gleitkomma, intern (Basis 2) |
| **Z6**<br>Format Rückgabe | E10, A03 |
| **Z7**<br>Assemblerdefinition | `dwg` |
| **Z8** | *Gk-Ausgabe*<br>**B 4.2 Adresse 7562**<br>Aufruf 7562 025<br>**Übergabe: Gk-Zahl in R1 (7773)**<br>**Wirkung:** gibt die Gk-Zahl in R1 als externe Gk-Zahl aus (Beispiel `−1500000−01`); Druckbild 11 Zeichen: Mantissenvorzeichen, 7 Mantissenziffern, Exponentenvorzeichen, 2 Exponentenziffern<br>**Anschlussbedingung 7562:** `02 100 000.` (Tabelle 27) |
| **Z9** | Ausgabe Gleitkommazahl als externe Gleitkommazahl |

### Bst. 4.3  Ausgabe von Gleitkommazahlen als Dezimalzahlen

**Tabelle 012**

|  | S1 | S2 |
|---|---|---|
| | **+35VN** | **+36VN** |
| **Z1** | **Externbefehl +35VN**<br>kommt zum B 4.3 | **Externbefehl +36VN**<br>kommt zum B 4.3 |
| **Z2** | **B 1.1 → 0220** | **B 1.1 → 0220** |
| **Z3** | **B 2.5 erkennt KZ₁ KZ₂ = 35** | **B 2.5 erkennt KZ₁ KZ₂ = 36** |
| **Z4** | **Ausgabe-UP (Tabelle 24):** Übergabe im Register R1 = 7773; Parameter im Einsprungbefehl (Tabelle 25) | **Ausgabe-UP (Tabelle 24):** Übergabe im Register R1 = 7773; Parameter im Einsprungbefehl (Tabelle 25) |
| **Z5**<br>Format Hingabe | Gleitkomma, intern (Basis 2) | Gleitkomma, intern (Basis 2) |
| **Z6**<br>Format Rückgabe | A04 | A04 |
| **Z7**<br>Assemblerdefinition | `dwg` | `dwg` |
| **Z8** | *Dez.-Ausgabe ohne Runden*<br>**B 4.3 Adresse 7560**<br>Aufruf 7560 025<br>**Übergabe: Gk-Zahl in R1 (7773); V und N im Einsprungbefehl `0„VN“ 7560 025` (V = Stellen vor dem Komma in z₄ bis z₇, N = Stellen nach dem Komma in z₈ bis z₁₁, je 0 bis 15)**<br>**Wirkung:** gibt die Gk-Zahl in R1 als Dezimalzahl mit V Stellen vor und N Stellen nach dem Komma aus (Beispiel V = 5, N = 1: `21,4`); führende Nullen als Zwischenraum, bei zu vielen Stellen vor dem Komma „zg“, negatives Vorzeichen hinter der Zahl<br>**Anschlussbedingung 7560:** `00 27 210.` (Tabelle 27) | *Dez.-Ausgabe mit Runden*<br>**B 4.3 Adresse 7561**<br>Aufruf 7561 025<br>**Übergabe: Gk-Zahl in R1 (7773); V und N im Einsprungbefehl `0„VN“ 7561 025` (V = Stellen vor dem Komma in z₄ bis z₇, N = Stellen nach dem Komma in z₈ bis z₁₁, je 0 bis 15)**<br>**Wirkung:** gibt die Gk-Zahl in R1 als Dezimalzahl mit V Stellen vor und N Stellen nach dem Komma aus (Beispiel V = 5, N = 1: `21,4`); führende Nullen als Zwischenraum, bei zu vielen Stellen vor dem Komma „zg“, negatives Vorzeichen hinter der Zahl<br>**Anschlussbedingung 7561:** `02 156 000.` (Tabelle 27) |
| **Z9** | Ausgabe Gleitkommazahl als Dezimalzahl ohne Runden | Ausgabe Gleitkommazahl als Dezimalzahl mit Runden |

### Bst. 4.4  Ausgabe von Festkommazahlen, Variante I

**Tabelle 013**

|  | S1 |
|---|---|
| | **+44VN** |
| **Z1** | **Externbefehl +44VN**<br>kommt zum B 4.4 |
| **Z2** | **B 1.1 → 0220** |
| **Z3** | **B 2.5 erkennt KZ₁ KZ₂ = 44** |
| **Z4** | **Ausgabe-UP (Tabelle 24):** Übergabe im Register R1 = 7773; Parameter im Einsprungbefehl (Tabelle 25) |
| **Z5**<br>Format Hingabe | FIPS-Festkomma |
| **Z6**<br>Format Rückgabe | A05 |
| **Z7**<br>Assemblerdefinition | `dwf` |
| **Z8** | *Fk-Ausgabe, Variante I*<br>**B 4.4 Adresse 7557**<br>Aufruf 7557 025<br>**Übergabe: Fk-Zahl in R1 (7773), vorher kommagerecht aufbereitet; V und N im Einsprungbefehl `0„VN“ 7557 025` (V in z₄ bis z₇, N in z₈ bis z₁₁, je 0 bis 15)**<br>**Wirkung:** gibt die Fk-Zahl in R1 als Dezimalzahl mit V Stellen vor und N Stellen nach dem Komma aus (Beispiel V = 3, N = 4, Ziffern `0 2 4 1 0 3 6 0 0 0`: Druck von `24,1036`); negatives Vorzeichen am Ende der Zahl, bei positivem ein Leerschritt<br>**Anschlussbedingung 7557:** `02 12 000.` (Tabelle 27) |
| **Z9** | Ausgabe Festkommazahl als Dezimalzahl, Variante I |

### Bst. 4.5  Ausgabe von Festkommazahlen, Variante II, und Tetradenausgabe

**Tabelle 014**

|  | S1 | S2 | S3 |
|---|---|---|---|
| | **+45DVN** | **+46DVN** | **+47DVN** |
| **Z1** | **Externbefehl +45DVN**<br>kommt zum B 4.5 | **Externbefehl +46DVN**<br>kommt zum B 4.5 | **Externbefehl +47DVN**<br>kommt zum B 4.5 |
| **Z2** | **B 1.1 → 0220** | **B 1.1 → 0220** | **B 1.1 → 0220** |
| **Z3** | **B 2.5 erkennt KZ₁ KZ₂ = 45** | **B 2.5 erkennt KZ₁ KZ₂ = 46** | **B 2.5 erkennt KZ₁ KZ₂ = 47** |
| **Z4** | **Ausgabe-UP (Tabelle 24):** Übergabe im Register R1 = 7773; Parameter im Einsprungbefehl (Tabelle 25) | **Ausgabe-UP (Tabelle 24):** Übergabe im Register R1 = 7773; Parameter im Einsprungbefehl (Tabelle 25) | **Ausgabe-UP (Tabelle 24):** Übergabe im Register R1 = 7773; Parameter im Einsprungbefehl (Tabelle 25) |
| **Z5**<br>Format Hingabe | FIPS-Festkomma | FIPS-Festkomma | Tetraden |
| **Z6**<br>Format Rückgabe | A06 | A06 | A07 |
| **Z7**<br>Assemblerdefinition | `dwf` | `dwf` | – (Druckbild) |
| **Z8** | *Fk-Ausgabe, Variante II, ohne Runden*<br>**B 4.5 Adresse 7555**<br>Aufruf 7555 025<br>**Übergabe: Wort in R1 (7773); D, V und N im Einsprungbefehl `„DVN“ 7555 025` (D in z₀ bis z₃, V in z₄ bis z₇, N in z₈ bis z₁₁)**<br>**Wirkung:** gibt die Fk-Zahl in R1 als Dezimalzahl aus, beginnend mit der D-ten Ziffer, V Stellen vor und N Stellen nach dem Komma (Beispiel D = 7, V = 4, N = 3: Druck von `321,371−`); ist die Zahl größer, als D angibt, „zg“<br>**Anschlussbedingung 7555:** `00 27 210.` (Tabelle 27) | *Fk-Ausgabe, Variante II, mit Runden*<br>**B 4.5 Adresse 7556**<br>Aufruf 7556 025<br>**Übergabe: Wort in R1 (7773); D, V und N im Einsprungbefehl `„DVN“ 7556 025` (D in z₀ bis z₃, V in z₄ bis z₇, N in z₈ bis z₁₁)**<br>**Wirkung:** wie ohne Runden, gerundet (Beispiel D = 7, V = 4, N = 3: Druck von `321,372−`); ist die Zahl größer, als D angibt, „zg“<br>**Anschlussbedingung 7556:** `02 14 000.` (Tabelle 27) | *Tetradenausgabe*<br>**B 4.5 Adresse 7554**<br>Aufruf 7554 025<br>**Übergabe: Wort in R1 (7773); D, V und N im Einsprungbefehl `„DVN“ 7554 025` (D in z₀ bis z₃, V in z₄ bis z₇, N in z₈ bis z₁₁)**<br>**Wirkung:** gibt das Wort in R1 als Zahl in Tetradendarstellung wie bei Variante II aus (D höchstens 7; Zahl höchstens 10^8 − 1); ist die Zahl größer, als D angibt, „zg“; bei einer Pseudotetrade wird „p“ geschrieben<br>**Anschlussbedingung 7554:** `02 275 000.` (Tabelle 27) |
| **Z9** | Ausgabe Festkommazahl als Dezimalzahl, Variante II, ohne Runden | Ausgabe Festkommazahl als Dezimalzahl, Variante II, mit Runden | Ausgabe Wort in Tetradendarstellung als Dezimalzahl |

### Bst. 5.1  Gleitkommaaddition und -subtraktion

*Die Rücksprungadressen in Zeile Z8 (7707, 7710) sind die des Originals; im nachprogrammierten System wählt der Baustein jede nicht gesperrte Arbeitszelle (Abschnitt „Arbeitszellen der Bausteine“, Tabelle 027).*

**Tabelle 015**

|  | S1 | S2 | S3 | S4 |
|---|---|---|---|---|
| | **+11** | **+21** | **+12** | **+22** |
| **Z1** | **Externbefehl +11**<br>kommt zum B 5.1 | **Externbefehl +21**<br>kommt zum B 5.1 | **Externbefehl +12**<br>kommt zum B 5.1 | **Externbefehl +22**<br>kommt zum B 5.1 |
| **Z2** | **B 1.1 → 0220** | **B 1.1 → 0220** | **B 1.1 → 0220** | **B 1.1 → 0220** |
| **Z3** | **B 2.5 erkennt KZ₁ KZ₂ = 11** | **B 2.5 erkennt KZ₁ KZ₂ = 21** | **B 2.5 erkennt KZ₁ KZ₂ = 12** | **B 2.5 erkennt KZ₁ KZ₂ = 22** |
| **Z4** | **Rechen-UP (Tabelle 23):** Operanden in R1 = 7773 und R2 = 7776 | **Rechen-UP (Tabelle 23):** Operanden in R1 = 7773 und R2 = 7776 | **Rechen-UP (Tabelle 23):** Operanden in R1 = 7773 und R2 = 7776 | **Rechen-UP (Tabelle 23):** Operanden in R1 = 7773 und R2 = 7776 |
| **Z5**<br>Format Hingabe | Gleitkomma, intern (Basis 2) | Gleitkomma, intern (Basis 2) | Gleitkomma, intern (Basis 2) | Gleitkomma, intern (Basis 2) |
| **Z6**<br>Format Rückgabe | Gleitkomma, intern (Basis 2) | Gleitkomma, intern (Basis 2) | Gleitkomma, intern (Basis 2) | Gleitkomma, intern (Basis 2) |
| **Z7**<br>Assemblerdefinition | `dwg` | `dwg` | `dwg` | `dwg` |
| **Z8** | *Gk-Addition o. Rsp.*<br>**B 5.1 Adresse 7552**<br>Aufruf 7552 025<br>**Übergabe: Operanden in R1 und R2**<br>**Wirkung:** AC := R1 + R2<br>**Ergebnis:** im AC; R1 und R2 behalten die Ausgangswerte<br>**Überlauf:** FÜ und US, Stoppbefehl mit Adresse 7553<br>**Rücksprungadresse:** Zelle 7707<br>**Anschlussbedingung 7552:** `02 140 000.` (Tabelle 27) | *Gk-Addition m. Rsp.*<br>**B 5.1 Adresse 7553**<br>Aufruf 7553 025<br>**Übergabe: Operanden in R1 und R2**<br>**Wirkung:** R1 := AC := R1 + R2<br>**Ergebnis:** im AC und in R1; R2 behält den Ausgangswert<br>**Überlauf:** FÜ und US, Stoppbefehl mit Adresse 7553<br>**Rücksprungadresse:** Zelle 7710; in Zelle 7707 steht der Befehl `7773 240`<br>**Anschlussbedingung 7553:** `02 456 000.` (Tabelle 27) | *Gk-Subtraktion o. Rsp.*<br>**B 5.1 Adresse 7550**<br>Aufruf 7550 025<br>**Übergabe: Operanden in R1 und R2**<br>**Wirkung:** AC := R2 − R1; R1 := − R1<br>**Ergebnis:** im AC; R2 behält den Ausgangswert, in R1 steht der mit (−1) multiplizierte Ausgangswert<br>**Überlauf:** FÜ und US, Stoppbefehl mit Adresse 7553<br>**Rücksprungadresse:** Zelle 7707<br>**Anschlussbedingung 7550:** `02 440 000.` (Tabelle 27) | *Gk-Subtraktion m. Rsp.*<br>**B 5.1 Adresse 7551**<br>Aufruf 7551 025<br>**Übergabe: Operanden in R1 und R2**<br>**Wirkung:** R1 := AC := R2 − R1<br>**Ergebnis:** im AC und in R1; R2 behält den Ausgangswert<br>**Überlauf:** FÜ und US, Stoppbefehl mit Adresse 7553<br>**Rücksprungadresse:** Zelle 7710; in Zelle 7707 steht der Befehl `7773 240`<br>**Anschlussbedingung 7551:** `02 56 000.` (Tabelle 27) |
| **Z9** | Gleitkommaaddition ohne Rückspeicherung | Gleitkommaaddition mit Rückspeicherung | Gleitkommasubtraktion ohne Rückspeicherung | Gleitkommasubtraktion mit Rückspeicherung |

### Bst. 5.2  Gleitkommamultiplikation

*Die Rücksprungadressen in Zeile Z8 (7766) sind die des Originals; im nachprogrammierten System wählt der Baustein jede nicht gesperrte Arbeitszelle (Abschnitt „Arbeitszellen der Bausteine“, Tabelle 027).*

**Tabelle 016**

|  | S1 | S2 |
|---|---|---|
| | **+13** | **+23** |
| **Z1** | **Externbefehl +13**<br>kommt zum B 5.2 | **Externbefehl +23**<br>kommt zum B 5.2 |
| **Z2** | **B 1.1 → 0220** | **B 1.1 → 0220** |
| **Z3** | **B 2.5 erkennt KZ₁ KZ₂ = 13** | **B 2.5 erkennt KZ₁ KZ₂ = 23** |
| **Z4** | **Rechen-UP (Tabelle 23):** Operanden in R1 = 7773 und R3 = 7774 | **Rechen-UP (Tabelle 23):** Operanden in R1 = 7773 und R3 = 7774 |
| **Z5**<br>Format Hingabe | Gleitkomma, intern (Basis 2) | Gleitkomma, intern (Basis 2) |
| **Z6**<br>Format Rückgabe | Gleitkomma, intern (Basis 2) | Gleitkomma, intern (Basis 2) |
| **Z7**<br>Assemblerdefinition | `dwg` | `dwg` |
| **Z8** | *Gk-Multiplikation o. Rsp.*<br>**B 5.2 Adresse 7546**<br>Aufruf 7546 025<br>**Übergabe: Operanden in R1 und R3**<br>**Wirkung:** AC := R1 × R3<br>**Ergebnis:** im AC; R1 und R3 zerstört<br>**Überlauf:** FÜ und US, Stoppbefehl mit Adresse 7546<br>**Rücksprungadresse:** Zelle 7766<br>**Anschlussbedingung 7546:** `02 34 000.` (Tabelle 27) | *Gk-Multiplikation m. Rsp.*<br>**B 5.2 Adresse 7547**<br>Aufruf 7547 025<br>**Übergabe: Operanden in R1 und R3**<br>**Wirkung:** R1 := AC := R1 × R3<br>**Ergebnis:** im AC und in R1; R3 zerstört<br>**Überlauf:** FÜ und US, Stoppbefehl mit Adresse 7546<br>**Rücksprungadresse:** Zelle 7766<br>**Anschlussbedingung 7547:** `02 34 000.` (Tabelle 27) |
| **Z9** | Gleitkommamultiplikation ohne Rückspeicherung | Gleitkommamultiplikation mit Rückspeicherung |

### Bst. 5.3  Gleitkommadivision

*Die Rücksprungadressen in Zeile Z8 (7766) sind die des Originals; im nachprogrammierten System wählt der Baustein jede nicht gesperrte Arbeitszelle (Abschnitt „Arbeitszellen der Bausteine“, Tabelle 027).*

**Tabelle 017**

|  | S1 | S2 |
|---|---|---|
| | **+14** | **+24** |
| **Z1** | **Externbefehl +14**<br>kommt zum B 5.3 | **Externbefehl +24**<br>kommt zum B 5.3 |
| **Z2** | **B 1.1 → 0220** | **B 1.1 → 0220** |
| **Z3** | **B 2.5 erkennt KZ₁ KZ₂ = 14** | **B 2.5 erkennt KZ₁ KZ₂ = 24** |
| **Z4** | **Rechen-UP (Tabelle 23):** Operanden in R1 = 7773 und R3 = 7774 | **Rechen-UP (Tabelle 23):** Operanden in R1 = 7773 und R3 = 7774 |
| **Z5**<br>Format Hingabe | Gleitkomma, intern (Basis 2) | Gleitkomma, intern (Basis 2) |
| **Z6**<br>Format Rückgabe | Gleitkomma, intern (Basis 2) | Gleitkomma, intern (Basis 2) |
| **Z7**<br>Assemblerdefinition | `dwg` | `dwg` |
| **Z8** | *Gk-Division o. Rsp.*<br>**B 5.3 Adresse 7544**<br>Aufruf 7544 025<br>**Übergabe: Operanden in R1 und R3**<br>**Wirkung:** AC := R1 / R3<br>**Ergebnis:** im AC; R1 und R3 zerstört<br>**Überlauf:** FÜ und US, Stoppbefehl mit Adresse 7544<br>**Rücksprungadresse:** Zelle 7766<br>**Anschlussbedingung 7544:** `02 134 000.` (Tabelle 27) | *Gk-Division m. Rsp.*<br>**B 5.3 Adresse 7545**<br>Aufruf 7545 025<br>**Übergabe: Operanden in R1 und R3**<br>**Wirkung:** R1 := AC := R1 / R3<br>**Ergebnis:** im AC und in R1; R3 zerstört<br>**Überlauf:** FÜ und US, Stoppbefehl mit Adresse 7544<br>**Rücksprungadresse:** Zelle 7766<br>**Anschlussbedingung 7545:** `02 134 000.` (Tabelle 27) |
| **Z9** | Gleitkommadivision ohne Rückspeicherung | Gleitkommadivision mit Rückspeicherung |

### Bst. 5.4  Festkommamultiplikation

*Die Rücksprungadressen in Zeile Z8 (7741, 7742) sind die des Originals; im nachprogrammierten System wählt der Baustein jede nicht gesperrte Arbeitszelle (Abschnitt „Arbeitszellen der Bausteine“, Tabelle 027).*

**Tabelle 018**

|  | S1 | S2 |
|---|---|---|
| | **+15q** | **+25q** |
| **Z1** | **Externbefehl +15q**<br>kommt zum B 5.4 | **Externbefehl +25q**<br>kommt zum B 5.4 |
| **Z2** | **B 1.1 → 0220** | **B 1.1 → 0220** |
| **Z3** | **B 2.5 erkennt KZ₁ KZ₂ = 15** | **B 2.5 erkennt KZ₁ KZ₂ = 25** |
| **Z4** | **Rechen-UP (Tabelle 22):** Operanden in R1 = 7773 und R3 = 7774; Exponent q im Einsprungbefehl (Wortstellen z₀ z₁ z₂) | **Rechen-UP (Tabelle 22):** Operanden in R1 = 7773 und R3 = 7774; Exponent q im Einsprungbefehl (Wortstellen z₀ z₁ z₂) |
| **Z5**<br>Format Hingabe | FIPS-Festkomma | FIPS-Festkomma |
| **Z6**<br>Format Rückgabe | FIPS-Festkomma | FIPS-Festkomma |
| **Z7**<br>Assemblerdefinition | `dwf` | `dwf` |
| **Z8** | *Fk-Multiplikation o. Rsp.*<br>**B 5.4 Adresse 7542**<br>Aufruf 7542 025<br>**Übergabe: Operanden in R1 und R3; q (0 bis 7) als Triade in z₀ bis z₂ des Einsprungbefehls `q000 7542 025`**<br>**Wirkung:** AC := R1 × R3 × 10^(−q)<br>**Ergebnis:** im AC; R1 und R3 unverändert<br>**Überlauf:** Zahlenbereich: Betrag von z höchstens 2³¹ − 1; sonst FÜ und US, Stoppbefehl mit Adresse 7542<br>**Rücksprungadresse:** Zelle 7741<br>**Anschlussbedingung 7542:** `02 132 000.` (Tabelle 27) | *Fk-Multiplikation m. Rsp.*<br>**B 5.4 Adresse 7543**<br>Aufruf 7543 025<br>**Übergabe: Operanden in R1 und R3; q (0 bis 7) als Triade in z₀ bis z₂ des Einsprungbefehls `q000 7543 025`**<br>**Wirkung:** R1 := AC := R1 × R3 × 10^(−q)<br>**Ergebnis:** im AC und in R1; R3 bleibt erhalten<br>**Überlauf:** Zahlenbereich: Betrag von z höchstens 2³¹ − 1; sonst FÜ und US, Stoppbefehl mit Adresse 7542<br>**Rücksprungadresse:** Zelle 7742; in Zelle 7741 steht der Befehl `7773 240`<br>**Anschlussbedingung 7543:** `02 70 000.` (Tabelle 27) |
| **Z9** | Festkommamultiplikation ohne Rückspeicherung | Festkommamultiplikation mit Rückspeicherung |

### Bst. 5.5  Festkommadivision

*Die Rücksprungadressen in Zeile Z8 (7741, 7742) sind die des Originals; im nachprogrammierten System wählt der Baustein jede nicht gesperrte Arbeitszelle (Abschnitt „Arbeitszellen der Bausteine“, Tabelle 027).*

**Tabelle 019**

|  | S1 | S2 |
|---|---|---|
| | **+16q** | **+26q** |
| **Z1** | **Externbefehl +16q**<br>kommt zum B 5.5 | **Externbefehl +26q**<br>kommt zum B 5.5 |
| **Z2** | **B 1.1 → 0220** | **B 1.1 → 0220** |
| **Z3** | **B 2.5 erkennt KZ₁ KZ₂ = 16** | **B 2.5 erkennt KZ₁ KZ₂ = 26** |
| **Z4** | **Rechen-UP (Tabelle 22):** Operanden in R1 = 7773 und R3 = 7774; Exponent q im Einsprungbefehl (Wortstellen z₀ z₁ z₂) | **Rechen-UP (Tabelle 22):** Operanden in R1 = 7773 und R3 = 7774; Exponent q im Einsprungbefehl (Wortstellen z₀ z₁ z₂) |
| **Z5**<br>Format Hingabe | FIPS-Festkomma | FIPS-Festkomma |
| **Z6**<br>Format Rückgabe | FIPS-Festkomma | FIPS-Festkomma |
| **Z7**<br>Assemblerdefinition | `dwf` | `dwf` |
| **Z8** | *Fk-Division o. Rsp.*<br>**B 5.5 Adresse 7540**<br>Aufruf 7540 025<br>**Übergabe: Operanden in R1 und R3; q (0 bis 7) als Triade in z₀ bis z₂ des Einsprungbefehls `q000 7540 025`**<br>**Wirkung:** AC := R1 : R3 × 10^(+q)<br>**Ergebnis:** im AC; R1 und R3 unverändert<br>**Überlauf:** Zahlenbereich: Betrag von z höchstens 2³¹ − 1; sonst FÜ und US, Stoppbefehl mit Adresse 7540<br>**Rücksprungadresse:** Zelle 7741<br>**Anschlussbedingung 7540:** `02 217 000.` (Tabelle 27) | *Fk-Division m. Rsp.*<br>**B 5.5 Adresse 7541**<br>Aufruf 7541 025<br>**Übergabe: Operanden in R1 und R3; q (0 bis 7) als Triade in z₀ bis z₂ des Einsprungbefehls `q000 7541 025`**<br>**Wirkung:** R1 := AC := R1 : R3 × 10^(+q)<br>**Ergebnis:** im AC und in R1; R3 bleibt erhalten<br>**Überlauf:** Zahlenbereich: Betrag von z höchstens 2³¹ − 1; sonst FÜ und US, Stoppbefehl mit Adresse 7540<br>**Rücksprungadresse:** Zelle 7742; in Zelle 7741 steht der Befehl `7773 240`<br>**Anschlussbedingung 7541:** `02 73 000.` (Tabelle 27) |
| **Z9** | Festkommadivision ohne Rückspeicherung | Festkommadivision mit Rückspeicherung |

## Ablauf der Kennzeichen B und D: Weg und Teiltabellen je Funktionsbaustein

Statt eines Externbefehls wählt hier das Kennzeichen K₁ = `D` oder `B` zusammen mit dem zweiten Kennzeichen K₂ ein Serviceprogramm (Festlegung des Inhabers, 22.11.2026). Die Anordnung folgt dem Abschnitt „Ablauf der Externbefehle“: je Funktionsbaustein eine Tabelle, je Kombination K₁ K₂ eine **Spalte** (S1 bis Sn; Kopfzeile 2 nennt K₁ K₂), die Zeilen Z1 bis Z9 von oben nach unten, Formate in Z5 bis Z7 wie dort. **Unterschiede:** Z1 nennt das Kennzeichen statt des Externbefehls; Z2 die Anschlusszelle 0224 (D) oder 0222 (B); Z3 die Auswahl im B/D-Teil von B 2.5, der K₂ liest und die Zelle 0400 + K₂ (D) oder 0430 + K₂ (B) bildet; Z4 nennt das Serviceprogramm (bei D0 bis D2 das Ausgabe-UP); Z8 nennt den Baustein mit seiner Anschlusszelle (die Serviceprogramme haben keine Ansprungzelle, Tabelle 001) und den Sprungbefehl `000 aaaa`, den er beim Laden dort ablegt (bis 05.12.2026 der Zeigerbefehl `aaaa 025`). Die Rückkehr führt über B 2.5 zu B 1.1 und zum nächsten Kennzeichen; B 1.1 speichert bei B und D nichts. Zurzeit Bst. 2.5 (D0 bis D2), 4.1 (D8), 6.1 (D6, D7), 6.2 (D3 bis D5) und 6.3 (B0); B1 bis B7 (Zellen 0431 bis 0437) sind im BIS nicht belegt. Die Auswahl selbst beschreibt der Unterabschnitt „Zweiter Teil von Baustein 2.5“. Ein Feld dieses Abschnitts heißt z. B. „B/D Bst. 6.2 S1 Z8“.

### Bst. 2.5  Druck von 7777 mit D0 bis D2 (B/D-Teil)

**Tabelle 020**

|  | S1 | S2 | S3 |
|---|---|---|---|
| | **D0** | **D1** | **D2** |
| **Z1** | **Kennzeichen D0**<br>kommt zum B 2.5 | **Kennzeichen D1**<br>kommt zum B 2.5 | **Kennzeichen D2**<br>kommt zum B 2.5 |
| **Z2** | **B 1.1 → 0224** | **B 1.1 → 0224** | **B 1.1 → 0224** |
| **Z3** | **B 2.5 erkennt KZ₁ KZ₂ = D0**<br>Zelle 0400 + 0 = 0400 | **B 2.5 erkennt KZ₁ KZ₂ = D1**<br>Zelle 0400 + 1 = 0401 | **B 2.5 erkennt KZ₁ KZ₂ = D2**<br>Zelle 0400 + 2 = 0402 |
| **Z4** | **Ausgabe-UP (Tabelle 24):** Übergabe im Register R1 = 7773 | **Ausgabe-UP (Tabelle 24):** Übergabe im Register R1 = 7773 | **Ausgabe-UP (Tabelle 24):** Übergabe im Register R1 = 7773 |
| **Z5**<br>Format Hingabe | Maschinenwort-Festkomma | Gleitkomma, intern (Basis 2) | FIPS-Festkomma |
| **Z6**<br>Format Rückgabe | A01 | A03 | A05 |
| **Z7**<br>Assemblerdefinition | `dw` | `dwg` | `dwf` |
| **Z8** | *Triadenausgabe*<br>**B 1.1 Adresse 0276**<br>Aufruf 0276 025<br>**Übergabe: Wort in R1 (7773)**<br>**Vorbereitung:** Inhalt von 7777 nach R1; 7777 bleibt nach dem Druck unverändert (BIS-Dokumentation 1.6.5) | *Gk-Ausgabe*<br>**B 4.2 Adresse 7562**<br>Aufruf 7562 025<br>**Übergabe: Gk-Zahl in R1 (7773)**<br>**Vorbereitung:** wie D0<br>**Anschlussbedingung 7562:** `02 100 000.` (Tabelle 27) | *Fk-Ausgabe, Variante I*<br>**B 4.4 Adresse 7557**<br>Aufruf 7557 025<br>**Übergabe: Wort in R1 (7773); V und N im Einsprungbefehl `0„VN“ 7557 025`: V und N gibt der Benutzer ein; sie werden genau so übernommen, geprüft werden nur die Grenzwerte (je 0 bis 15)**<br>**Vorbereitung:** wie D0<br>**Anschlussbedingung 7557:** `02 12 000.` (Tabelle 27) |
| **Z9** | Druck 7777 als Triaden | Druck 7777 als Gk-Zahl | Druck 7777 als ganze Dezimalzahl |

### Bst. 4.1  Bereichsausstanzen (D8)

**Tabelle 021**

|  | S1 |
|---|---|
| | **D8** |
| **Z1** | **Kennzeichen D8**<br>kommt zum B 4.1 |
| **Z2** | **B 1.1 → 0224** |
| **Z3** | **B 2.5 erkennt KZ₁ KZ₂ = D8**<br>Zelle 0400 + 8 = 0410 |
| **Z4** | **Serviceprogramm:** kein Übergabeparameter |
| **Z5**<br>Format Hingabe | E02 |
| **Z6**<br>Format Rückgabe | A02 |
| **Z7**<br>Assemblerdefinition | `da` |
| **Z8** | *Bereichsausstanzen*<br>**B 4.1 Anschlusszelle 0410**<br>Eintrag: Sprungbefehl `000 aaaa`, vom Baustein beim Laden abgelegt<br>**Anschlussbedingung 0410:** `02 … 000.` (Wert fehlt in der BIS-Dokumentation, Tabelle 26) |
| **Z9** | Bereichsausstanzen in Triaden auf Lochband |

### Bst. 6.1  Protokollprogramm (D6, D7)

**Tabelle 022**

|  | S1 | S2 |
|---|---|---|
| | **D6** | **D7** |
| **Z1** | **Kennzeichen D6**<br>kommt zum B 6.1 | **Kennzeichen D7**<br>kommt zum B 6.1 |
| **Z2** | **B 1.1 → 0224** | **B 1.1 → 0224** |
| **Z3** | **B 2.5 erkennt KZ₁ KZ₂ = D6**<br>Zelle 0400 + 6 = 0406 | **B 2.5 erkennt KZ₁ KZ₂ = D7**<br>Zelle 0400 + 7 = 0407 |
| **Z4** | **Serviceprogramm:** kein Übergabeparameter | **Serviceprogramm:** kein Übergabeparameter |
| **Z5**<br>Format Hingabe | E02 | E02 |
| **Z6**<br>Format Rückgabe | A01, A03 | A01, A05 |
| **Z7**<br>Assemblerdefinition | `da` | `da` |
| **Z8** | *Protokollprogramm (Gk-Zahl oder Triaden)*<br>**B 6.1 Anschlusszelle 0406**<br>Eintrag: Sprungbefehl `000 aaaa`, vom Baustein beim Laden abgelegt<br>**Anschlussbedingung 0406:** `02 … 000.` (Wert fehlt in der BIS-Dokumentation, Tabelle 26) | *Protokollprogramm (Fk-Zahl oder Triaden)*<br>**B 6.1 Anschlusszelle 0407**<br>Eintrag: Sprungbefehl `000 aaaa`, vom Baustein beim Laden abgelegt<br>**Anschlussbedingung 0407:** `02 144 000.` (Tabelle 26) |
| **Z9** | Protokollprogramm, Ausgabe des AC als Gk-Zahl oder Triaden | Protokollprogramm, Ausgabe des AC als Fk-Zahl oder Triaden |

### Bst. 6.2  Bereichsausschreiben (D3 bis D5)

**Tabelle 023**

|  | S1 | S2 | S3 |
|---|---|---|---|
| | **D3** | **D4** | **D5** |
| **Z1** | **Kennzeichen D3**<br>kommt zum B 6.2 | **Kennzeichen D4**<br>kommt zum B 6.2 | **Kennzeichen D5**<br>kommt zum B 6.2 |
| **Z2** | **B 1.1 → 0224** | **B 1.1 → 0224** | **B 1.1 → 0224** |
| **Z3** | **B 2.5 erkennt KZ₁ KZ₂ = D3**<br>Zelle 0400 + 3 = 0403 | **B 2.5 erkennt KZ₁ KZ₂ = D4**<br>Zelle 0400 + 4 = 0404 | **B 2.5 erkennt KZ₁ KZ₂ = D5**<br>Zelle 0400 + 5 = 0405 |
| **Z4** | **Serviceprogramm:** kein Übergabeparameter | **Serviceprogramm:** kein Übergabeparameter | **Serviceprogramm:** kein Übergabeparameter |
| **Z5**<br>Format Hingabe | E02 | E02 | E02 |
| **Z6**<br>Format Rückgabe | A01 | A01, A03 | A01, A05 |
| **Z7**<br>Assemblerdefinition | `da` | `da` | `da` |
| **Z8** | *Bereichsausschreiben (Befehl, Triaden)*<br>**B 6.2 Anschlusszelle 0403**<br>Eintrag: Sprungbefehl `000 aaaa`, vom Baustein beim Laden abgelegt<br>**Anschlussbedingung 0403:** `02 10 000.` (Tabelle 26) | *Bereichsausschreiben mit Gk-Zahl*<br>**B 6.2 Anschlusszelle 0404**<br>Eintrag: Sprungbefehl `000 aaaa`, vom Baustein beim Laden abgelegt<br>**Anschlussbedingung 0404:** `02 26 000.` (Tabelle 26) | *Bereichsausschreiben mit Fk-Zahl*<br>**B 6.2 Anschlusszelle 0405**<br>Eintrag: Sprungbefehl `000 aaaa`, vom Baustein beim Laden abgelegt<br>**Anschlussbedingung 0405:** `02 55 000.` (Tabelle 26) |
| **Z9** | Bereichsausschreiben, Triaden oder Befehl | Bereichsausschreiben, Triaden, Befehl oder Gk-Zahl | Bereichsausschreiben, Triaden, Befehl oder Fk-Zahl |

**Auszunehmende Zellen (D3 bis D5; Festlegung des Inhabers, 23.11.2026):** Das Bereichsausschreiben schreibt alle Arbeitszellen ab 07600 nicht aus.

### Bst. 6.3  Vergleichsprogramm (B0)

**Tabelle 024**

|  | S1 |
|---|---|
| | **B0** |
| **Z1** | **Kennzeichen B0**<br>kommt zum B 6.3 |
| **Z2** | **B 1.1 → 0222** |
| **Z3** | **B 2.5 erkennt KZ₁ KZ₂ = B0**<br>Zelle 0430 + 0 = 0430 |
| **Z4** | **Serviceprogramm:** kein Übergabeparameter |
| **Z5**<br>Format Hingabe | E01 |
| **Z6**<br>Format Rückgabe | A01 |
| **Z7**<br>Assemblerdefinition | `dw` |
| **Z8** | *Vergleichsprogramm*<br>**B 6.3 Anschlusszelle 0430**<br>Eintrag: Sprungbefehl `000 aaaa`, vom Baustein beim Laden abgelegt<br>**Anschlussbedingung 0430:** `02 … 000.` (Wert fehlt in der BIS-Dokumentation, Tabelle 26) |
| **Z9** | Vergleich der Eingabe mit dem Speicher |

**Eingabegerät (B0; Festlegung des Inhabers, 23.11.2026):** Lochbandleser.

## Anmerkungen und offene Punkte

- **Zwei Wege:** Zahlen werden mit K₁ = 3 bis 9 bei der Eingabe gelesen (Anschlusszellen 0203 bis 0211); die Ansprungzellen 7564 bis 7575 sind die Aufrufe aus einem Programm heraus (Tabelle 27). Die Anschlussbedingungen (Inhalt der Zellen) stehen in den Tabellen 26 und 27.
- **D5 und D7 (entschieden, Inhaber 19.11.2026):** Es gilt, was die Seitenbilder der Quelle sagen: D5 und D7 brauchen das UP „Festkommaausgabe, Variante I“, also B 4.4 (Zelle 7557, +44VN.). D4 und D6 brauchen B 4.2 (Zelle 7562). Die Angaben B 4.5 in Tabelle 4 und Tabelle 20 der BIS-Dokumentation widersprechen dem und sind dort noch nicht berichtigt.
- **Offen:** In Tabelle 26 fehlen die Anschlussbedingungen von D6 (0406), D8 (0410) und B0 (0430) („Wert fehlt in dieser Dokumentation“).
- **Externbefehle +64M. und +66M.** (Tabelle 35) rufen 7572 und 7564 auf; „M“ ist ein Parameter im Einsprungbefehl. B 6.3 und die Serviceprogramme haben keinen Externbefehl.
- **Ohne Ablauftabelle:** `+17.` und `+27.` (nur im GIS) sowie `+42.` und `+43.` (7576, 7577; die Quelle nennt sie nur mit „\*“ und ohne Baustein) werden nicht realisiert (Festlegung des Inhabers, 20.11.2026); keine Tabelle nötig. `+01.` bis `+04.` und `+70.` bis `+76.` sind direkte Maschinenbefehle (Tabellen 30 und 36); B 2.5 ist dafür selbst zuständig (Auskunft des Inhabers, 20.11.2026), Tabelle Bst. 2.5. B 6.1 bis B 6.3 haben keinen Externbefehl. +64M und +66M stehen nicht in Tabelle 21; Bst. 2.4 stützt sich auf die Tabellen 27 und 35, bei +66M ist „Leitadresse in R₄“ nur Folgerung (wie bei +65).
- **B 2.5, Stand 20.11.2026:** Geklärt (Inhaber): B 2.5 liest den Punkt selbst; B 2.5 führt den Maschinenbefehl weder aus noch speichert es ihn, sondern gibt ihn im AC zurück; B 1.1 speichert den AC als laufendes Wort und liest dann das nächste Kennzeichen. Offen: (a) *Rückkehr:* Erledigt im neuen Minimalprogramm (Stand 03.12.2026): Bei K₁ = `+` und 3 bis 9 führt das Rückkehrwort `000 7750` (PA1) über `pa_ret` zum Speichern des AC (RA danach + 01000), bei B, D und `/` das Rückkehrwort `000 7705` (PB1) über `rs0` ohne Speichern. B 2.5 kehrt mit `000 rs` zurück und springt nicht selbst auf eine Speicherzelle. (b) *Punkt lesen* (geklärt, Inhaber, 20.11.2026: B 2.5 liest den Punkt, wegen der Parameter unvermeidlich; Vornull-Auto-Ergänzung, Aufgabe 4, Schritt 6): Der Zeicheneingabebefehl `011 ztab` springt bei einem Punkt in die Zeichentabelle (Zelle 0333, Rückkehrzelle `rueck_eig_w` des Worteingabe-Unterprogramms); B 2.5 braucht dafür eine eigene Behandlung des Punkts (Hinweis zum Bau, aus dem Quelltext gelesen, nicht im Lauf geprüft). (c) Gilt „AC als laufendes Wort speichern“ auch für K₁ = 3 bis 9? Im neuen Minimalprogramm ja (PA1, `pa_ret`). (d) *Ungültiger Code* (nicht realisierte Codes, nicht vorhandene Codes wie +00 oder +08, Ziffern 8 und 9 als O₁ O₂): Geklärt (Inhaber, 20.11.2026): Leerbefehl ohne Löschen des AC im AC, keine Meldung (Aufgabe 4, Schritt 3). Auch nach dem Erkennen des ungültigen Codes überliest B 2.5 die restlichen Zeichen bis zum Punkt (Inhaber, 20.11.2026); der Leerbefehl ist `164 0000`. Nichts mehr offen. (e) Im Wortlaut des Inhabers gelesen: „K0“ als Kanal 0 (Tastatur). (f) *Wort aus der Ansprungzelle* (Entscheidung des Inhabers, 20.11.2026, Beispiel +21): B 2.5 lädt das Wort aus der Ansprungzelle und gibt es zurück (damals `aaaa 025`, seit 05.12.2026 der Sprung `000 aaaa`); aaaa bildet der Baustein beim Laden aus seiner Leitadresse. Eine leere Zelle (Baustein nicht geladen) wird ohne Prüfung mit ihrem leeren Inhalt übernommen: Der Rechner ist so klein, dass programmseitig praktisch nichts ausgeschlossen wird. B 2.5 bildet den Aufruf `025 7553` nie (seit 05.12.2026 wird die Zelle immer mit `025 7553` aufgerufen). Tabelle 015, Zeile Z8 („Aufruf 7553 025“, „Anschlussbedingung 7553“) gibt unverändert die BIS-Dokumentation wieder; „Aufruf 7553 025“ benennt den Aufruf der Zelle 7553 (siehe Lesehilfe). Die sechs Zellen von B 1.1 (Aufgabe 4, dritte Art) sind andersartige Anschlusszellen.
- **B 2.5, B/D-Teil, Stand 22.11.2026 (Inhaber):** B 2.5 hat zwei Teile (Unterabschnitt „Zweiter Teil von Baustein 2.5“). *Entschieden:* (a) Der B/D-Teil beginnt auf 0400 (Streifen mit `;#PRECOMMAND=210400.`), die Begrenzung auf 0400 bis 0437 ist aufgehoben (Inhaber, 22.11.2026), und er besorgt neben der Kennzeichenvermittlung die Zweige D0 bis D2; (b) der Externbefehlsteil liegt hinter `equ 0aaaa`, vorläufig `equ 06000`; (c) bei leerer Anschlusszelle springt B 2.5 nur zu B 1.1 zurück; (d) Tabellen im neuen Abschnitt „Ablauf der Kennzeichen B und D“ (Tabellen 020 bis 024; die Tabellen dahinter folgen fortlaufend: Aufbau des Bausteinstreifens 025, Funktionen der Bausteine 026, Arbeitszellen der Bausteine 027). *Offen:* (1) *Platz:* (erledigt, Inhaber 22.11.2026) Die Begrenzung auf 0400 bis 0437 ist aufgehoben; Code, der nicht in 0411 bis 0427 passt, liegt ab 0440. (2) *D0 bis D2:* (erledigt, Inhaber 22.11.2026) Die Zweige liegen im B/D-Teil; 0400 bis 0402 enthalten je `000 einspr_Dn`, jeder Zweig endet mit `000 rs_bd`. (3) *Ende des Externbefehlsteils:* Der Inhaber nannte „dicht an 07600“; unter 07600 liegt die Spur 7540 bis 7577 mit den Ansprungzellen der Bausteine (Tabelle 27), der Teil endet deshalb spätestens bei 07537 (Auslegung). Außerdem ist `equ` relativ zur HLA: `equ 06000` liegt bei HLA 0400 ab absolut 06400. (4) *K₂ außerhalb der Tabelle* (D mit 9, B mit 8 oder 9, Nichtziffern): D9 träfe Zelle 0411 (Code), B8 und B9 träfen 0440 und 0441 (jetzt Code des B/D-Teils); die Quelle sagt nichts. Vorschlag: wie eine leere Zelle behandeln (kostet 2 bis 3 Zellen), sonst würde Code oder fremder Speicher ausgeführt. (5) *V und N bei D2* (B 4.4): (erledigt, Inhaber 23.11.2026) Werte in der Tabelle B/D Bst. 2.5, Feld D2 Z8; bei N = 0 wird kein Komma gedruckt. (6) *Ladereihenfolge:* B 2.5 zuerst (`dbn` überschreibt sonst schon eingetragene Anschlusszellen). (7) Das Prüfskript `bausteine_tabellen_pdf.py` prüft nur den Abschnitt „Ablauf der Externbefehle“, nicht den neuen. (8) Der Wortlaut der BIS-Dokumentation („Ansprungprogramm, kein Baustein“) bleibt unverändert; maßgeblich ist hier die Festlegung des Inhabers (L3).
- **B 2.5, Stand 03.12.2026 (Entwicklungsstand 1, Inhaber):** Der Baustein ist absolut adressiert (`;#PRECOMMAND=210000.`, `;#; LEITADRESSE 00`); `init_25` füllt die Anschlusszellen 7540 bis 7577, 0403 bis 0410 und 0430 bis 0437 mit Stopp (Definition (1) und (2) in der Vorlage B 2.5); `b` und `d` als K₁ sind immer klein, kein Umschaltzeichen vor K₂. Ladetest `Assembler/BIS-Bausteine/Bst2.5/bst2_5_ladetest.sh` (laden, Zellenvergleich, 13 Externbefehle, d0 bis d3, b7): alle Test wahr; Ablage `Lochstreifen/im_BIS-Format/BIS-Bausteine/bst2_5.obj`; Beschreibung im Unterabschnitt „Baustein 2.5 programmiert“ (Festlegung des Inhabers, 03.12.2026: auch B 2.5 bekommt eine `.readme`, als einseitige Karte, Regel 8 der Checkliste; Vorlage `Lochstreifen/im_BIS-Format/BIS-Bausteine/bst2_5.readme`). Offen: Umschaltzeichen im Externbefehlsteil (Annahme: keine).
- **B 4.4, Stand 06.12.2026 (Freigabe des neuen Stands, Inhaber):** Der neue Baustein (verkürzter Patchweg, 485 Zellen, Anlauf im Mittel 91 ms, Ziel unter 99 ms) gilt; der zuerst abgenommene Stand (Plan 4, 480 Zellen, Anlauf 94 ms) und der alte Baustein (Lieferung 008) sind abgelöst. Ablage `Lochstreifen/im_BIS-Format/BIS-Bausteine/bst4_4.obj` (6357 Zeichen) und `bst4_4.readme`; Quelle `Assembler/BIS-Bausteine/Bst4.4/bst4_4.asm`, erzeugt von `gen/bst4_4_gen.py`. Anschluss: 7557 = `000 <HLA + 0004>`; Hauptleitadresse ein Vielfaches von 040. *Offen:* (1) Dauerleistung 64,4 Zeichen/s und größter Abstand 59 ms (nur im Fall V > 0, N > 0 mit Leerschritt) sind nur noch durch weitere Codeänderung zu verbessern, nicht beauftragt (Ansätze in der `aufgabe`: `tb` schon bei `iv` und `it` addieren, feste Rückkehrpaare je Patch, Komma-Abstand, Nachlauf bei V + N > 10); (2) die dauerhafte Arbeitszelle `jw2` (7707) fällt mit der Arbeitszelle zusammen, die die BIS-Dokumentation für B 5.1 nennt (Tabelle 027); schreibt B 5.1 zwischen zwei Aufrufen von B 4.4 in 7707, ist die Sprungzelle `jw2` zerstört; (3) `X1` (7701) ist seit diesem Stand keine dauerhafte Zelle mehr (jeder Patch schreibt es neu), `ptr` (7737) hat keine Funktion mehr.
- **Konstantenspur 0340 bis 0377 (Festlegung des Inhabers, 23.11.2026):** entfällt, sie wird nicht programmiert.

## Bausteine schreiben: Anschlusszelle belegen und als Lochstreifen laden

Quellen: `Assembler/Claude/BIS-Anschlusstest/BIS-Anschlusstest.asm` (Beispiel, belegt alle zehn Anschlusszellen), Assemblerdokumentation 3.1e (`;#PRECOMMAND`, `;#POSTCOMMAND`), Quelltext des BIS-Minimalprogramms (`k1s`, PA/PB, `pa_ret`, `rs0`). Geprüft am 18.11.2026 im Interpreter am früheren Minimalprogramm (Messungen im letzten Unterabschnitt; die Rückkehrwörter und Stoppzellen des neuen Minimalprogramms stehen in Abschnitt 3 und 4 dieses Teils). „Anhang B“ ist `markdown-dateien/C8205-Programmierhandbuch-Anhang_B_BIS_Anschluss.md` (Programmierhandbuch, Minimalprogramm, Laden einer `.obj`). Dieser Abschnitt gilt für Bausteine, die über das BIS-Minimalprogramm geladen werden und ein oder mehrere Kennzeichen K1 = 3 bis 9, `+`, `B`, `D` für sich beanspruchen.

**Festlegung des Inhabers (02.12.2026): Alle BIS-Bausteine außer B 1.1 (dem Minimalprogramm selbst) werden immer mit `;#VERSCHIEBEGRENZE=07540` im Quelltext und mit `--BAUSTEIN` assembliert.** Die Anweisung steht im Kopf jedes Baustein-`.asm` (einmal), der Schalter in jedem Assemblieraufruf (Beispiel aus `Assembler/`: `./c82ass.sh -p BIS-Bausteine/Bst2.3 -s bst2_3.asm --WARN=ALLE --BAUSTEIN --QLISTE --no-color`). Die Verschiebegrenze hält verlegte Literale, RELOC-Blöcke und Makro-Rümpfe unter 07540; ab c82ass 1.04-023 warnt außerdem die Warnung „Arbeitsbereich“ ab 07540 statt ab 07600, wenn der Programmierer selbst eine Zelle oberhalb belegt (Assemblerdokumentation 3.3.12 und 3.3.16). `--BAUSTEIN` prüft die Sperrliste (Assemblerdokumentation 3.1g, Regel in 3.1g.5). Neue Bausteine nennen die Regel im Kopf der `.asm` und der `.readme`.

### 1. Das Prinzip

1. Ein **Baustein** ist ein Unterprogramm (UP), das irgendwo im Speicher liegt (Lage = Hauptleitadresse HLA beim Laden) und über ein Kennzeichen K1 erreichbar sein soll.
2. Jedes dieser K1 hat eine **Anschlusszelle** mit fester Adresse `0200 + Zeichencode` (K1 = 3 bis 9: 0203 bis 0211, `+`: 0220, `B`: 0222, `D`: 0224). Sie enthält im leeren BIS-Minimalprogramm `.STOP <eigene Adresse>` (`020 aaaa`; bis 04.12.2026 0); der Baustein trägt dort einen unbedingten Sprung `000 <Einsprung>` ein.
3. Der Baustein trägt **beim Laden** in seine Anschlusszelle einen **unbedingten Sprung** ein: `000 <Beginn des Bausteins>` (Festlegung des Inhabers, 05.12.2026; bis dahin stand dort ein Aufruf `025 <Beginn des Bausteins>`). Mehr braucht das BIS nicht zu wissen.
4. Tippt der Bediener später K1, ruft das BIS-Minimalprogramm die Anschlusszelle selbst auf: `210 c_az` bildet aus K1 · 01000 den Befehl `025 (0200 + K1)`, er wird auf PB (7704; bei K1 = 3 bis 9 und `+` auf PA 7747) ausgeführt, der Sprung in der Anschlusszelle führt in den Baustein. Damit läuft der Baustein; der Rückkehrbefehl steht im AC (`000 7705` bzw. `000 7750`).
5. Wer die Anschlusszelle beim Laden belegt, braucht **Hilfscode**. Der Hilfscode wird nur beim Laden gebraucht. Er steht deshalb **am Ende des Bausteinstreifens** und darf nach dem Laden mit anderen Daten überschrieben werden. Gestartet wird er durch einen **Sofortbefehl (K1 = 1) mit Aufruf `025`**, der als letztes Programmwort auf dem Streifen steht. Der Hilfscode endet mit `000 rs`, der Rechner hält im Stopp `sx` (BZ 0041): der Baustein hat sich geladen und in die Kennzeichenverarbeitung des BIS eingeklinkt (Abschnitt 3, Punkt 5). Das `/` am Streifenende wird nicht mehr gelesen.

Im Praxisfall belegt ein Baustein nur ein oder wenige Kennzeichen. Der Anschlusstest belegt zu Testzwecken alle zehn.

### 2. Aufbau des Bausteinstreifens (Reihenfolge)

**Tabelle 025**

| Nr | Streifen | im Quelltext | Wirkung beim Laden |
|---|---|---|---|
| 1 | `212000.` | `;#PRECOMMAND=212000.` | HLA := 02000 und RA := 0. Man kann es weglassen, wenn der Bediener die HLA selbst eingibt (`2 1 aaaa .`); dann den Baustein ausschließlich relativ schreiben (Nr. 4) |
| 2 | Wörter `00…`/`01…` | Code und Daten des Bausteins, die **bleiben** müssen | werden der Reihe nach auf HLA + RA gespeichert (Anhang B, „Verarbeitung je Wort“) |
| 3 | Wörter hinter `20 0 a.` | **Hilfscode** (Beginn bei einer Marke, z. B. `einricht`) und das Befehlswort `000 up` (unbedingter Sprung auf das UP, seit 05.12.2026; vorher `025 up`) | liegen im Speicher hinter dem bleibenden Teil; nach dem Laden frei |
| 4 | `11"einricht"025.` | `;#POSTCOMMAND=11"einricht"025.` | **Sofortbefehl-Aufruf** des Hilfscodes: K1 = 1, K2 = 1 (HLA wird addiert, der Baustein bleibt verschieblich), Symbolform (Assemblerdokumentation 3.1e, ab c82ass 1.04-005), Operationsteil 025 (der Hilfscode endet mit `000 rs`, Stopp `sx`) |
| 5 | `/` | vom Assembler angehängt (mit `--OHNE-ENDEKZ` entfällt es) | wird nach dem Stopp `sx` nicht mehr gelesen |

Die Reihenfolge Nr. 2 vor Nr. 3 ist wichtig: **alles, was der Baustein zur Laufzeit braucht, muss vor der Marke des Hilfscodes stehen** (auch die Rückkehrzelle `rs` des UP). Ab der Marke des Hilfscodes ist der Speicher nach dem Laden frei. Nach dem Assemblieren in `.sym` oder `.dmp` prüfen, dass die Marke hinter der letzten bleibenden Zelle liegt (auch bei Optimierer und Blockverschiebung, Assemblerdokumentation 3.1e).

Die feste Operandenadresse einer Anschlusszelle schreibt man als `abs`-Symbol (`anschl_b: abs 0222`): ein Befehl auf ein `abs`-Symbol wird ein Wort mit K2 = 0 (absolute Adresse, ohne HLA). Alles innerhalb des Bausteins ist relativ (K2 = 1).

### 3. Ablauf beim Laden, Wort für Wort

1. `212000.` setzt HLA und RA.
2. Die bleibenden Wörter und der Hilfscode werden gespeichert; `20 0 a.` (aus `db`, `dw`) springt in RA über reservierte Zellen. Das Befehlswort `000 up` (z. B. `befb: 000 up_b`) ist ein gewöhnliches Datenwort mit K2 = 1: beim Laden wird die HLA addiert, im Speicher steht dann `000 <HLA + up>`.
3. Der Sofortbefehl `11"einricht"000.` wird gebildet (K2 = 1: plus HLA) und **nicht gespeichert**, sondern in der Ausführungszelle PX (7755) ausgeführt (PX1 7756 = `000 sx`); bei `000` ist der AC 0, bei `025` steht das Rückkehrwort `000 7756` im AC. Er startet den Hilfscode.
4. Der Hilfscode trägt für jedes beanspruchte Kennzeichen zwei Befehle ein: `211 <Befehlswort>` (Befehlswort `000 up` in den AC) und `240 <Anschlusszelle>` (in die Anschlusszelle schreiben).
5. **Der Hilfscode wird mit `025` gestartet und endet mit `000 rs`** (neues Minimalprogramm, Festlegung des Inhabers, 02.12.2026): Beim Start steht das Rückkehrwort `000 7756` (PX1) im AC; der Hilfscode sichert es als Erstes (`240 rs`) und kehrt am Ende mit `000 rs` nach PX1 zurück. Dort steht `000 sx`: der Rechner hält im Stopp `sx` (Zelle 0040, BZ 0041, US 1). Das ist der Halt nach **jedem** Sofortbefehl; das Laden endet damit, das Bandende wird nicht mehr gelesen, weiter geht es mit HGR. Die Wege des früheren Minimalprogramms (`000 xw2` über XW2 7604, Halt auf XW1 7603 mit Taste R, Rückkehr über `211 rueck_kz` und `000 0263`) gibt es nicht mehr.
   - **B 2.3 als Beispiel (Stand 03.12.2026):** `;#POSTCOMMAND=11"init_23"025.` (am Streifen `110341025.`); der Hilfscode `init_23` (0341 bis 0352 plus vier Befehlswörter bis 0356) trägt die Anschlusszellen ein und endet mit `000 rs`. Der Ladetest `Assembler/BIS-Bausteine/Bst2.3/bst2_3_ladetest.sh` (0.01-004) erwartet BZ 0041, US 1 und assembliert mit `--BAUSTEIN --OHNE-ENDEKZ`. `rueck_kz` (7715) steht weiter auf der Sperrliste von `--BAUSTEIN`; der Baustein beschreibt sie nicht.
   - **Initialisierung von Hand:** Ohne Assembler-POSTCOMMAND gibt der Bediener denselben Sofortbefehl selbst ein: nach den Zellen des Bausteins als Letztes auf dem Band (danach hält der Rechner, ein `/` wird nicht mehr gelesen) die Zeichen `11 <init_NN relativ> 025 .` (bei B 2.3 `110341025.`; K2 = 1, die Hauptleitadresse kommt dazu). Die Initialisierung ist unverzichtbar: ohne sie bleiben die Anschlusszellen und Ansprungzellen des Bausteins leer. Am Pult nicht geprüft.

   **Startbefehl des Hilfscodes: symbolisch, mit K2 = 1.** Den Sofortbefehl, der den Hilfscode („Einklink-Teil“, der die Anschlusszellen belegt) startet, gibt man besser **symbolisch und mit zweitem Kennzeichen K2 = 1** an, nicht absolut:

   ```
   ;#POSTCOMMAND=11"fill_anschl"025.    ; empfohlen: K1 = 1, K2 = 1, Marke des Hilfscodes, Operationsteil 025
   ;#POSTCOMMAND=110212025.              ; gleichwertig, ausnummeriert (Relativadresse 0212 aus .sym oder .dmp)
   ;#POSTCOMMAND=102212025.              ; absolut (K2 = 0): nur für Hauptleitadresse 02000 richtig
   ```

   Bei K2 = 1 addiert das BIS die Hauptleitadresse zur Relativadresse. Die symbolische Form (und die ausnummerierte mit K2 = 1) funktioniert deshalb mit **jeder** Hauptleitadresse (`;#PRECOMMAND=21xxxx.`), die absolute nur mit der, die beim Schreiben der Zahl galt. Die ausnummerierte Form muss man bei jeder Änderung des Programms nachführen, die symbolische folgt dem Assembler von selbst. Für den Operationsteil gilt das Gleiche wie oben: `025` startet als Unterprogramm (Hilfscode endet mit `000 rs`, Stopp sx, BZ 0041); `000` startet mit Sprung (der Hilfscode muss dann selbst enden, im neuen Minimalprogramm gibt es keinen Rücksprung über XW2). Geprüft am 18.11.2026: `;#POSTCOMMAND=11"fill_anschl"025.` ergibt im Streifen `110212025.` (K1 = 1, K2 = 1, Adresse 0212, Operationsteil 025).
6. Steht kein Sofortbefehl auf dem Band, ist das nächste Kennzeichen `/`: Ende des Ladens, Rückkehr hinter den Aufruf von `kz_eingabe` (Anhang B, Tabelle „Verarbeitung je Wort“). Mit Sofortbefehl endet das Laden im Stopp `sx` (Punkt 5).

Anmerkung des Anschlusstests zu `060 muell` hinter `240 rs`: Beim Sofortbefehl, der kein Sprung ist, führt die Starttaste ST nach Original-BIS-Regel (BIS-Dokument, Sofortbefehle) den Befehl mit um 1 erhöhter Adresse aus. Der Schreibbefehl `240` würde dann zu `260` (disjunktive Verknüpfung). Der Anschlusstest lenkt das mit `060 muell` auf eine harmlose Zelle ab. Der Sprung mit `000 xw2` kennt dieses Problem nicht.

### 4. Der Aufruf im Betrieb

1. Bediener gibt K1 ein (z. B. `B`). Das BIS ruft sofort (ohne K2 und ohne Ziffern) die Anschlusszelle 0222 auf: `025 0222` wird auf PB (7704) ausgeführt (bei 3 bis 9 und `+`: auf PA 7747); in der Zelle steht `000 <HLA + up_b>`.
2. Wirkung des Aufrufs `025 0222`: **AC := `000 7705`** (Rückkehrbefehl: Sprung auf die Folgezelle PB1 = 7705; bei Ausführung auf PA: `000 7750`) und Sprung in die Anschlusszelle, von dort mit `000` zum UP. Der AC ist beim Einsprung also immer das Rückkehrwort und darf vor dem Sichern nicht verändert werden.
3. Das UP **sichert als erstes das Rückkehrwort in einer eigenen Zelle** (`240 rs`), nicht in seiner eigenen ersten Zelle (sonst überschreibt es seinen Anfang, ein zweiter Aufruf liefe ins Leere).
4. Das UP erledigt alles Weitere selbst: Kanal anwählen, weitere Zeichen lesen (K2, Ziffern, Eingabeende), ausgeben, rechnen. Hilfsprogramme des BIS dafür stehen in der Tabelle am Kopf von Anhang B (Adresseneingabe 0316, Druck 0053, 0100, 0276, Eingabe eines Wortes 0262, Programmstück 0263).
5. Rückkehr: **`000 rs`** (das gesicherte Wort `000 7705` bzw. `000 7750`) führt über PB1 (`rs0`, nichts speichern) bzw. PA1 (`pa_ret`, AC speichern) zur Eingabe des nächsten Kennzeichens. Ein Sprung auf einen anderen Eingabeeinstieg (z. B. 0262, so beschrieb es der frühere Kopfkommentar des Anschlusstests) ist nicht verprobt.
6. **Eingabekanal:** Das BIS liest das nächste Kennzeichen vom **zuletzt angewählten Kanal**. Wählt das UP für die Ausgabe Kanal 2 (`030 04500`, Schreibwerk SW1), liest das BIS danach von Kanal 2 (im Interpreter von `--leser2`, gemessen). Soll weiter vom Kanal des Bedieners gelesen werden (z. B. Leser 1, `030 04600`), muss das UP ihn vor der Rückkehr wieder anwählen. Dieses Zurückwählen ist nicht verprobt.
7. Zellen des BIS nicht beschreiben: die für Bausteine **gesperrten** Arbeitszellen (Sperrtabelle, BIS-Dokumentation 1.5.2.5, Tabelle 11, Spalte „Gesperrt für Bausteine“) und Spur 0 mit 0040 bis 0377. Alle anderen Arbeitszellen des Arbeitsbereichs 7600 bis 7777 darf ein Baustein benutzen, auch 7777 und R1 bis R3 (Abschnitt „Arbeitszellen der Bausteine“); R1 ist dabei die Übergabezelle der Druckprogramme und wird nach deren Regeln beschrieben.
8. **Kein rekursiver Aufruf** (Festlegung des Inhabers, 30.11.2026): Ein Baustein wird nie rekursiv aufgerufen, weder unmittelbar noch mittelbar; er sichert sein Rückkehrwort in genau einer Zelle (Punkt 3), und ein zweiter Aufruf vor der Rückkehr würde sie überschreiben. Ein Baustein darf 0262 nur aufrufen, solange kein Aufruf von 0262 aussteht (0262 wird nie rekursiv aufgerufen), und 0263 nie (`rueck_kz`). Das Minimalprogramm sichert sich nicht dagegen (BIS-Dokumentation 1.5.2.5, Aufgabenstellung Abschnitt 2).

### 5. Verprobte Vorlage: Mini-Baustein für K1 = B

Kein Projektprogramm, nur Vorlage in dieser Dokumentation. Quelltext (relativ geschrieben, `start` ohne Operand, kein Pragma `LEITADRESSE`):

```
;#PRECOMMAND=212000.
;#POSTCOMMAND=11"einricht"025.
anschl_b:       abs     0222             ; Anschlusszelle K1 = B
                start
up_b:           240     rs               ; Rückkehrwort des Aufrufs sichern
                030     04500            ; Kanal 2 (SW1) anwählen
                dtm     BB               ; Text
                dz      $wrzl            ; Zeilenschaltung
                000     rs               ; zurück ins BIS (PB1, nichts speichern)
rs:             db      1                ; Rückkehrwort
einricht:       240     rs               ; Hilfscode ab hier: Rückkehrwort des Starts (025) sichern
                211     befb             ; Sprungbefehl holen
                240     anschl_b         ; in Anschlusszelle 0222 schreiben
                000     rs               ; Rückkehr nach PX1, dort Stopp sx (BZ 0041)
befb:           000     up_b             ; Befehlswort: unbedingter Sprung in den Baustein (seit 05.12.2026, vorher 025)
                end
```

Der Streifen (`.obj`, als Zeichen dargestellt, 145 Zeichen, 1305 Byte): `212000.` `010007240.` `004500030.` `000570030.` `000620030.` `000620030.` `002720030.` `010007000.` `200010.` `010007240.` `010014211.` `000222240.` `010007000.` `010000000.` `110010025.` `/`. Lesart: `010007240.` = `240 rs` mit HLA (K2 = 1); `200010.` = RA := 0010 (Zelle `rs` 0007 bleibt leer, Hilfscode ab 0010); `010014211.` = `211 befb` (befb liegt jetzt auf 0014); `000222240.` = `240 0222` absolut; `010000000.` = `000 up_b` mit HLA (seit 05.12.2026, vorher `010000025.` = `025 up_b`); `110010025.` = Sofortbefehl: Aufruf `025` des Hilfscodes bei HLA + 0010. Hinter dem Sofortbefehl wird nichts mehr gelesen, auch das `/` nicht.

Geprüft am 03.12.2026 im Interpreter mit dem neuen Minimalprogramm (`bash testscripte/bis_band_laden_und_starten.sh <band.obj> 2000 2000 BZ=0041`): Test wahr, Lauf endet im Stopp `sx` (Zelle 0040, BZ 0041, US 1); der Hilfscode kehrt über PX1 (7756) nach `sx` zurück. Zelle 0222 enthielt danach `025 2000` (HLA 02000, der AC am Ende war `00002000025`), Zelle 2000 = `240 2007`; seit der Umstellung vom 05.12.2026 steht dort `000 2000` und der AC am Ende ist `00002000000` (gemessen am 05.12.2026 mit dem Minimalprogramm vom 05.12.2026: Streifen 1305 Byte aus dem hier gezeigten Quelltext, `bash testscripte/bis_band_laden_und_starten.sh <band.obj> 2000 2000 BZ=0041 0222=00002000000 2000=00002007240`, Test wahr). Der Aufruf mit K1 = B ist am 03.12.2026 mit dem neuen Minimalprogramm gemessen: zweiter Lauf auf der behaltenen Trommel nach dem Laden (`BAND_BEHALTEN=1 bash testscripte/bis_band_laden_und_starten.sh <band.obj> 2000 2000 BZ=0041`; Testdatei mit `#TROMMEL=KEEP`, bei 1000 `030 04700`, `025 0263`, `020 0`, Tastenfolge `H SW=1 M+ E M- R`, K0-Datei mit dem Zeichen `B`, `--leser2` mit dem Zeichen `/`, `--sw-ausgabe`): das Schreibwerk druckt `BB` und eine Zeilenschaltung, die Rückkehr `000 rs` führt über PB1 ohne Speichern zum BIS, das nächste Kennzeichen kommt von Kanal 2 (der Baustein hat ihn angewählt, Abschnitt 4 Punkt 6), das `/` von dort beendet die Eingabe: Test wahr, BZ 1003, AC `00007710000` (`000 ende_c`); mit dem Minimalprogramm vom 05.12.2026 ist der AC am Ende `00007705000` (`000 PB1`), weil K1 = `/` jetzt ebenfalls mit `025 0221` über PB aufgerufen wird (so im Test BIS-Anschlusstest_ablauf). Dieses Beispiel ist am 05.12.2026 mit dem Minimalprogramm vom 05.12.2026 neu gemessen: zweiter Lauf auf der behaltenen Trommel wie oben beschrieben, das Schreibwerk druckt `BB` und eine Zeilenschaltung, Test wahr, BZ 1003, AC am Ende `00007705000` (`000 PB1`).

### 6. Checkliste für einen neuen Baustein

1. Kennzeichen wählen (3 bis 9, `+`, `B`, `D`), Anschlusszelle = 0200 + Zeichencode; je Kennzeichen ein `abs`-Symbol.
2. UP schreiben: erster Befehl `240 rs` (Rückkehrwort sichern), Arbeit, letzter Befehl `000 rs`; `rs: db 1` hinter dem UP, innerhalb des bleibenden Teils.
3. Hilfscode **hinter** allen bleibenden Zellen: je Kennzeichen `211 <Befehlswort>`, `240 <Anschlusszelle>`; Befehlswörter `000 <up>` als Datenwörter (unbedingte Sprünge); erster Befehl `240 rs` (Rückkehrwort des Starts mit `025` sichern), Ende `000 rs` (Rückkehr nach PX1, Stopp `sx`).
4. Streifen: `;#PRECOMMAND=212000.` (oder HLA vom Bediener) und `;#POSTCOMMAND=11"<marke_hilfscode>"025.` (der Hilfscode wird als Unterprogramm gestartet und endet mit `000 rs`; immer symbolisch und mit K2 = 1, nicht absolut wie `102212025.`); Quelltext relativ, `start` ohne Operand, kein `;#; LEITADRESSE`, kein `beginn`/`equ 02000` (diese Zeilen sind nur für das KEP).
5. Assemblieren und mit der Marke des Hilfscodes in `.sym` prüfen: Speicher ab dort ist nach dem Laden frei.
6. Laden und Aufrufen wie im Unterabschnitt „Ladeversuch im Interpreter“ (Anhang B, Abschnitt „Laden einer `.obj`“): erst das Minimalprogramm, dann `030 4600`, `025 0263` und der Streifen; danach den Aufruf mit einem zweiten Lauf (K1 im Streifen, `--sw-ausgabe` für die Ausgabe). Für das Laden eines Bausteins genügt `bash testscripte/bis_band_laden_und_starten.sh <band.obj> 2000 2000 BZ=0041` (Test wahr, wenn der Hilfscode im Stopp `sx` endet). In der Praxis werden mehrere Bausteine nacheinander geladen, zuletzt das zu testende Programm.
7. Ein Baustein überschreibt nur die Anschlusszellen, die ihm gehören (Abschnitt „Anschlusszellen“ in Anhang B).
8. **Festlegung des Inhabers (23.11.2026, Form geändert am 03.12.2026): Zu jedem Baustein, der programmiert wird, ist eine `<baustein>.readme` auszugeben, und zwar als Karte** (ebenso für das Minimalprogramm B 1.1, `Lochstreifen/im_KEP-Format/BIS-Minimalprogramm/BIS-Minimalprogramm.readme`, und für Programme, die über das BIS geladen werden, zum Beispiel `Lochstreifen/im_BIS-Format/Spiele/namen_raten.readme`, `Lochstreifen/im_BIS-Format/BIS-Bausteine/BIS-Anschlusstest.readme` und `Lochstreifen/im_BIS-Format/Unterprogramme/gk_ausgabe.readme`; bei Programmen nur die Stichworte, die zutreffen): eine Seite (rund 40 Zeilen zu höchstens 120 Zeichen), nur die wichtigsten Parameter, je Stichwort höchstens ein Satz, besser eine Wortgruppe oder eine Einzelangabe; keine Zellenlisten, keine Rechnungen, keine Beispielwerte (die stehen in `.asm`, `.dmp` und im Ladetest). Die Karte liegt im Lochstreifenordner neben dem Streifen (zum Beispiel `Lochstreifen/im_BIS-Format/BIS-Bausteine/bst2_2.readme`), **nicht** im Assembler-Ordner des Bausteins (Festlegung des Inhabers, 03.12.2026), und kommt in derselben Lieferung wie der Baustein. Aufbau (Vorlagen: `Lochstreifen/im_BIS-Format/BIS-Bausteine/bst2_3.readme` (ohne PRECOMMAND) und `Lochstreifen/im_BIS-Format/BIS-Bausteine/bst2_5.readme` (mit PRECOMMAND); für Programme `Lochstreifen/im_BIS-Format/Spiele/namen_raten.readme`; Adressen oktal, „relativ“ = Abstand von der Hauptleitadresse HLA): Titelzeile mit Baustein und Zweck; Zeile `Stand` mit Datum, Quelle, Assemblerstand und Streifen; dann die Stichworte in fester Reihenfolge, jedes in einer Zeile `Stichwort: Angabe` (Fortsetzung eingerückt): `Zweck`, `Aufruf` (Externbefehle, Kennzeichen), `Anschlusszellen` (nur die Funktionen, die der Baustein selbst programmiert hat: je Zelle Kennzeichen oder Externbefehl, Subfunktionsbezeichnung und Einsprung; dazu bei Bedarf eine Zeile `Eigene Externbefehle ohne Anschlusszelle`; Zellen, die der Hilfscode nur mit Stopp füllt und die anderen Bausteinen gehören, nur in einer Zeile `Fremde Anschlusszellen` mit Bereich und Zahl, ohne Subfunktionen und ohne dass sie zur Länge zählen), `Eingabe` und `Ergebnis` (AC, Übergabe), `Leitadresse` (Bedingung an die HLA oder absolut; dazu immer, ob der Streifen mit einem PRECOMMAND `21aaaa.` beginnt: gelesen aus dem ersten Wort des Streifens, den `python3 Hilfsprogramme/c8205_lochstreifen_umwandlung.py --ls-leser <band> --ls-stanzer <text> --in-txt` in Text umwandelt, und mit `;#PRECOMMAND=` im Quelltext verglichen; sonst „kein PRECOMMAND“ mit dem ersten Wort des Streifens), `Übersetzung` (Pflicht bei jedem `.obj`-Band, eine Zeile: `relativ ab Rel 0` (auch bei `equ` unter 0100 am Anfang), `relativ ab Rel <adr>` (`equ` ab 0100 am Anfang) oder `absolut, Leitadresse <aaaa>, Code ab <adr>`; Bestimmung: Programmierhandbuch, Abschnitt 3, „Regeln für die Lochstreifen im Ordner `Lochstreifen/`“, Nr. 8), `Einsprung` (Pflicht bei jedem `.obj`-Band: der Startpunkt des geladenen Bandes als relative Einsprungadresse ab der Ladeadresse, bei Einsprung auf Rel 0 also die Ladeadresse selbst, sonst Ladeadresse + relativ; auch bei einem absolut übersetzten Band, dort auf die feste Ladeadresse bezogen; **bei einem Baustein `keiner`** (Festlegung des Inhabers, 09.12.2026): ein Baustein hat keinen Einsprung, er ist nicht selbst startbar und wird nur über seine Anschlusszellen aufgerufen (deren Einsprünge stehen unter `Anschlusszellen`); der Hilfscode (init-Zweig), den ein vorprogrammierter POSTCOMMAND-Startbefehl aufruft, zählt nicht; ebenso `keiner` bei einem als Bausteinersatz programmierten Band ohne Hauptprogramm (BIS-Anschlusstest); bei einem Unterprogrammband das erste Unterprogramm), `POSTCOMMAND` (Pflicht bei einem Baustein, einem Bausteinersatz und einem Selbststartprogramm, sonst weglassen oder `keiner`; Form `POSTCOMMAND: Pflicht (Initialisierungszweig)` bzw. `POSTCOMMAND: Pflicht (Definition)` am Zeilenanfang, danach das Startwort des Bandes; ein Baustein hat einen Initialisierungszweig, dessen Start immer ein POSTCOMMAND ist; `lochstreifen_regeln_pruefen.py` liest die Zeile, Festlegung des Inhabers, 09.12.2026), `Länge` (bleibender Code ohne Hilfscode in Zellen, oktal und dezimal, mit Aufschlüsselung; alle Kernteile des Bausteins zählen, zum Beispiel bei B 2.5 auch der Externbefehlsteil; was nicht gezählt ist, in einer Zeile), `Lage` (Bereich, Hilfscode), `Arbeitszellen` (eigene Zellen im Baustein, benutzte Einzelzellen des BIS auf 7700 bis 7777 jeweils mit „beschrieben“ oder „nur gelesen“) und `Arbeitsspuren` (Spur 7600 und Spur 7640, soweit der Baustein sie mit Spurbefehlen benutzt, mit „beschrieben“ oder „nur gelesen“; sonst „keine“), `Braucht` (andere Bausteine, KEP-Zellen), `Laden` (Streifen, Start, Halt; ob ein POSTCOMMAND am Ende steht, zum Beispiel `11.` = Sprung nach LA1 + 0, der das Programm selbsttätig startet, oder ob der Startbefehl von Hand getippt wird; ob der Streifen mit `/` endet), `Tasten` (die Tastenfolge am Pult: mit PRECOMMAND im Streifen `H G K1 R` (Leser 1) oder `H G K2 R` (Leser 2), nichts tippen; ohne PRECOMMAND `H G K0 SW R`, `2 1 aaaa .` tippen, dann `K1` oder `K2`; ein Startbefehl von Hand mit `H G K0 SW R`), `Benutzer-Script` (die Skripte in `Benutzer-Scripte/`, die den Streifen laden oder prüfen, je mit einem Halbsatz; gibt es keines, entfällt die Zeile; nennt der Echotext eines Skripts etwas anderes als Streifen und Klickspur, steht der Unterschied in `Besonderheiten`), `Assemblieren` (`;#VERSCHIEBEGRENZE=07540`, `--BAUSTEIN`), `Prüfung` (Ladetest, Ergebnis), `Besonderheiten` (nur, was ein Nutzer sonst falsch macht). Fehlt ein Stichwort, entfällt die Zeile. Die Angaben stammen aus `.asm`, `.sym` und `.dmp`, nicht aus dem Gedächtnis; die `readme` gehört zur Fertigstellung des Bausteins, so wie der ladbare Streifen unter `Lochstreifen/im_BIS-Format/BIS-Bausteine`.

### 7. Das Beispiel `BIS-Anschlusstest.asm` (Stand 18.11.2026, Fassung des Inhabers)

Es belegt alle zehn Anschlusszellen (0203 bis 0211, 0220, 0222, 0224). Zehn Einsprungstellen (`einsprung3` bis `einsprung_D`) sichern als **erste Anweisung das Rückkehrwort** (`240 rs`), wählen Kanal 2, drucken `K1 = <Zeichen>` und kehren mit `000 rs` zurück. Der Hilfscode `fill_anschl` (Relativadresse 0212, im Stand 03.12.2026 0226) holt je Kennzeichen das Befehlswort (`bef3: 000 einsprung3` und so fort; bis 04.12.2026 `025 einsprung3`) und schreibt es mit `240 anschl3` usw. in die Zelle. Der Streifen endet mit den zehn Befehlswörtern (bis 04.12.2026 `025 <Einsprung>`, seit 05.12.2026 `000 <Einsprung>`) und dem Sofortbefehl `102212025.` (= `025 2212`, **absolut**, also nur für HLA 02000 richtig). Besser ist die symbolische Form `;#POSTCOMMAND=11"fill_anschl"025.` (oder ausnummeriert `110212025.`, K2 = 1): sie läuft mit jeder Hauptleitadresse `21xxxx.` (Abschnitt 3, Punkt 5). Im Quelltext des Anschlusstests ist (Stand 03.12.2026) die symbolische Form `;#POSTCOMMAND=11"fill_anschl"025.` aktiv: `fill_anschl` liegt relativ 0226, der Streifen endet mit `110226025.` und `/` (Karte `Lochstreifen/im_BIS-Format/BIS-Bausteine/BIS-Anschlusstest.readme`); die absolute Form `102212025.` und die Adresse 0212 gehören zur Fassung vom 18.11.2026. Das Laden endet im Stopp `sx` (BZ 0041), weil der Hilfscode mit `025` gestartet wird und mit `000 rs` endet (Abschnitt 3, Punkt 5).

Der Fehler der früheren Fassung (Rückkehrwort nur einmal beim Laden gesichert, Rückkehr deshalb auf den Stopp XW1 des früheren Minimalprogramms; erste Zelle von `einsprung3` mit `240` ohne Operand) ist behoben: **jede Einsprungstelle sichert das Rückkehrwort selbst**, so wie es die Vorlage in Abschnitt 5 und die Regel in Abschnitt 4 verlangen. Das ist die Form, die Claude für neue Bausteine übernimmt.

Der Kopfkommentar der Datei (drei Zeilen `#DOK-0001`, Stand 05.12.2026, Lieferung 260; nur Kommentare, der Code ist unverändert) beschreibt die heutige Fassung: jede Anschlusszelle 0203 bis 0211, 0220, 0222, 0224 enthält nach dem Laden den unbedingten Sprung `000 <Einsprung>` (vor dem Laden den Stopp `.STOP <eigene Adresse>`); das BIS-Minimalprogramm ruft die Anschlusszelle mit `025` auf, im AC steht das Rückkehrwort; die Einsprungstelle sichert es, wählt Kanal 2, druckt `K1 = <Zeichen>`, gibt eine Zeilenschaltung und kehrt über `rs` zum BIS zurück (PB1 bzw. PA1, nächstes Kennzeichen); der Hilfscode wird mit `025` gestartet und das Laden endet im Stopp `sx`. Das frühere Symbol `eingabewortkz` (0262) gibt es im Quelltext nicht mehr (auch nicht im Ausgangsstand 0.98.5-017).

### 8. Was gemessen wurde und was nicht

Gemessen am 18.11.2026 mit dem früheren Minimalprogramm (die Angaben zu XW1, `lb_neu` und BZ 1003 gelten für das neue nicht mehr; Messung am neuen: Abschnitt 5; Interpreter, leere Trommel, BIS-Minimalprogramm geladen, Streifen über Leser 1 mit `030 4600`, `025 0263`):

- Anschlusstest, Fassung des Inhabers: Laden endet auf XW1 (BZ 7604, US = 1); alle Anschlusszellen standen auf `025 <Einsprung>` (0203 = `025 2000`, 0224 = `025 2175`; seit 05.12.2026 `000 <Einsprung>`). Aufruf mit `3` (Leser 1) und `4/` (Leser 2): Ausgabe `K1 = 3` und `K1 = 4` in zwei Zeilen, danach endet `/` normal (BZ 1003). Das zeigt, dass zwei verschiedene Kennzeichen nacheinander durch die Rückkehr über `lb_neu` laufen.
- Mini-Baustein (früheres Minimalprogramm): Laden endet nach `/` ohne Halt (BZ 1003); Zelle 0222 = `025 2000` (seit 05.12.2026 `000 2000`); K1 = B druckt `BB`.
- Neues Minimalprogramm, 03.12.2026: Mini-Baustein aus Abschnitt 5 (Hilfscode mit `240 rs` am Anfang, Start `025`, Ende `000 rs`) mit `testscripte/bis_band_laden_und_starten.sh` geladen: Test wahr, BZ 0041, US 1; Zelle 0222 = `025 2000` (seit 05.12.2026 `000 2000`). Der Aufruf K1 = B ist am 03.12.2026 gemessen (Abschnitt 5): Ausgabe `BB`, Rückkehr über PB1, BZ 1003.
- Nach der Ausgabe auf Kanal 2 (`030 04500`) liest das BIS das nächste Kennzeichen von Kanal 2 (Leser 2), nicht mehr von Leser 1.

Nicht verprobt: zweiter Aufruf desselben Kennzeichens; Zurückwählen des Eingabekanals nach der Ausgabe; mehrere Bausteine nacheinander; Verhalten mit einer anderen HLA als 02000.

### 9. Vorlagen (Templates) für die Bausteine 2.1 bis 6.3

Vorlagen nach dem Muster von B 2.2 (Festlegung des Inhabers, 20.11.2026) für alle Bausteine außer B 1.1; B 1.1 ist das Minimalprogramm und wird nicht als Baustein geladen. Aufbau und Regeln:

- **Streifen:** nur der Baustein. Es gibt kein `;#PRECOMMAND` (Ausnahme B 2.5: `;#PRECOMMAND=210000.`, der Baustein ist absolut adressiert, der B/D-Teil liegt fest auf 0400); die Hauptleitadresse gibt der Bediener beim Laden ein (`2 1 aaaa .`), der Quelltext ist relativ (`start` ohne Operand).
- **Start des Hilfscodes:** `;#POSTCOMMAND=11"init_NN"025.` (NN = Nummer des Bausteins ohne Punkt). Der Wert endet mit einem Punkt, sonst meldet der Assembler einen Fehler (Assemblerdokumentation 3.1e). Weil der Hilfscode mit `025` gestartet wird und mit `000 rs` endet, hält der Rechner nach dem Laden im Stopp `sx` (BZ 0041; Abschnitt 3, Punkt 5). Verbindlich für alle Bausteine ist der Ablauf von B 2.3 (Festlegung des Inhabers, 02.12.2026): Start `;#POSTCOMMAND=11"init_NN"025.`, Ende des Hilfscodes `000 rs`. Der Quelltext der Vorlagen entspricht dem (Start mit `025`, Ende `000 rs`).
- **Einsprünge:** je Zelle ein Einsprung `einspr<xx>` (xx = Externbefehl ohne `+`, bei K₁ = D oder B das Kennzeichen mit Ziffer, z. B. `D8`, `B0`; `plus` für K₁ = +). Erster Befehl `240 rs`, dann `... befehle` (Platzhalter für den Code des Bausteins, kein Assemblerbefehl), letzter Befehl `000 rs`. Die Rücksprungzelle `rs` ist allen Einsprüngen gemeinsam und bleibt im Betrieb.
- **Zellen:** `anschl<xx>` ist die feste Zelle (Ansprungzelle 7540 bis 7575 oder Anschlusszelle) als `abs`-Symbol, `upruf_<xx>` das Befehlswort `000 einspr<xx>` (Ansprungzellen, unbedingter Sprung; bis 05.12.2026 `025 einspr<xx>`). Für die Anschlusszellen der Kennzeichen K₁ (0203 bis 0211, 0220, 0222, 0224) heißt das Wort `sprung_<xx>` und ist ebenfalls ein unbedingter Sprung `000 einspr<xx>` (Festlegung des Inhabers, 05.12.2026). Der Hilfscode `init_NN` holt je Zelle `211 upruf_<xx>` (Ansprungzellen) bzw. `211 sprung_<xx>` (Anschlusszellen; B 2.5 nennt diese Wörter `befp`, `befB`, `befD`) und schreibt es mit `240 anschl<xx>`; er endet mit `000 rs`. Alles ab `init_NN` ist nach dem Laden frei, `einspr<xx>` und `rs` liegen davor.
- **Belegte Zellen:** Reihenfolge wie in Tabelle 001. Belegt werden die Ansprungzellen (Spalte 4); hat der Baustein keine, die Anschlusszelle (Spalte 5: B 2.5, D8 in B 4.1, B 6.1 bis B 6.3); die Dienstzellen D8 und B 6.1 bis B 6.3 tragen wie alle Ansprungzellen den Sprung `000 einspr<xx>` und werden vom B/D-Teil von B 2.5 mit `025` aufgerufen (Festlegung des Inhabers, 05.12.2026). Die Anschlusszellen K₁ = 3 bis 9 der Bausteine 2.1 bis 2.3 werden zusätzlich belegt (Festlegung des Inhabers, 22.11.2026): je Anschlusszelle ein eigener unbedingter Sprung `000 einspr_k<n>` (Wort `sprung_k<n>`; bis 04.12.2026 ein Aufruf `025 einspr_k<n>`; die Anschlussbedingungen der Tabellen 26 und 27 sind verschieden), direkt eingetragen, nicht über die Ansprungzellentabelle 7540 bis 7577 (ein Baustein kann sich in zwei Zellen registrieren). Zuordnung nach Tabelle 001: 0203 = +55, 0204 = +54, 0210 = +57, 0205 = +61, 0211 = +65, 0206 = +62, 0207 = +63.
- **Prüfung (20.11.2026):** Alle Vorlagen ohne die Zeile `... befehle` mit einem Testrahmen (Aufruf `025 init_NN`, danach `020 0`) assembliert und mit `asm_und_test.sh` geprüft: die Ansprungzellen bzw. Anschlusszellen enthielten danach `025 <einspr>`; seit 05.12.2026 enthalten alle `000 <einspr>` (die Vorlagen sind dafür von Hand umgestellt, nicht neu assembliert). Das Laden über das BIS-Minimalprogramm ist nicht geprüft.

#### Vorlage B 2.1  Eingabe von Gleitkomma- und Dezimalzahlen

Ansprungzellen 7574, 7575, 7566, 7567. Die Anschlusszellen 0203, 0204 und 0210 (K₁ = 3, 4, 8) haben je einen eigenen Einsprung `einspr_k3`, `einspr_k4`, `einspr_k8` (Abschnitt „Eingabe mit K₁ = 3 bis 9“); bei K₁ = 8 liegt die Ablage des Satzes ab HLA + RA.

```
;#POSTCOMMAND=11"init_21"025.
;
            start
einspr55:   240      rs              ; +55 E(Dez.-Zahl) in Gk-Zahl
            ... befehle
            000      rs
einspr54:   240      rs              ; +54 E(ext. Gk-Zahl)
            ... befehle
            000      rs
einspr57:   240      rs              ; +57 E(Dez.-Zahlen im Satz) in Gk
            ... befehle
            000      rs
einspr56:   240      rs              ; +56 E(ext. Gk-Zahlen im Satz)
            ... befehle
            000      rs
einspr_k3:  240      rs              ; K1 = 3: Dez.-Zahl in Gk, Wert im AC
            ... befehle
            000      rs
einspr_k4:  240      rs              ; K1 = 4: ext. Gk-Zahl, Wert im AC
            ... befehle
            000      rs
einspr_k8:  240      rs              ; K1 = 8: Satz Dez.-Zahlen in Gk, Ablage auf HLA + RA, RA erhöhen; letzter Wert im AC
            ... befehle
            000      rs
rs:         db       1               ; gemeinsame Rücksprungzelle, bleibt im Betrieb
;
anschl55:   abs      07574           ; Zelle 7574
anschl54:   abs      07575           ; Zelle 7575
anschl57:   abs      07566           ; Zelle 7566
anschl56:   abs      07567           ; Zelle 7567
k1_3:       abs      0203            ; Anschlusszelle K1 = 3 (+55)
k1_4:       abs      0204            ; Anschlusszelle K1 = 4 (+54)
k1_8:       abs      0210            ; Anschlusszelle K1 = 8 (+57)
;
init_21:    240      rs              ; Hilfscode ab hier, nach dem Laden frei
            211      upruf_55
            240      anschl55
            211      upruf_54
            240      anschl54
            211      upruf_57
            240      anschl57
            211      upruf_56
            240      anschl56
            211      sprung_k3
            240      k1_3
            211      sprung_k4
            240      k1_4
            211      sprung_k8
            240      k1_8
            000      rs
;
upruf_55:   000      einspr55
upruf_54:   000      einspr54
upruf_57:   000      einspr57
upruf_56:   000      einspr56
sprung_k3:   000      einspr_k3
sprung_k4:   000      einspr_k4
sprung_k8:   000      einspr_k8
            end
```

#### Vorlage B 2.2  Eingabe von Dezimalzahlen als Festkommazahlen

Ansprungzellen 7573 und 7565. Die Anschlusszellen 0205 und 0211 (K₁ = 5, 9) haben je einen eigenen Einsprung `einspr_k5`, `einspr_k9` (Abschnitt „Eingabe mit K₁ = 3 bis 9“); bei K₁ = 9 liegt die Ablage des Satzes ab HLA + RA.

```
;#POSTCOMMAND=11"init_22"025.
;
            start
einspr61:   240      rs              ; +61 E(Fk10-Zahl)
            ... befehle
            000      rs
einspr65:   240      rs              ; +65 E(Fk10-Zahlen im Satz)
            ... befehle
            000      rs
einspr_k5:  240      rs              ; K1 = 5: Fk10-Zahl, Wert im AC
            ... befehle
            000      rs
einspr_k9:  240      rs              ; K1 = 9: Satz Fk10-Zahlen, Ablage auf HLA + RA, RA erhöhen; letzter Wert im AC
            ... befehle
            000      rs
rs:         db       1               ; gemeinsame Rücksprungzelle, bleibt im Betrieb
;
anschl61:   abs      07573           ; Zelle 7573
anschl65:   abs      07565           ; Zelle 7565
k1_5:       abs      0205            ; Anschlusszelle K1 = 5 (+61)
k1_9:       abs      0211            ; Anschlusszelle K1 = 9 (+65)
;
init_22:    240      rs              ; Hilfscode ab hier, nach dem Laden frei
            211      upruf_61
            240      anschl61
            211      upruf_65
            240      anschl65
            211      sprung_k5
            240      k1_5
            211      sprung_k9
            240      k1_9
            000      rs
;
upruf_61:   000      einspr61
upruf_65:   000      einspr65
sprung_k5:   000      einspr_k5
sprung_k9:   000      einspr_k9
            end
```

#### Vorlage B 2.3  Eingabe von Dezimalzahlen mit höchstens 8 Ziffern

Ansprungzellen 7570 und 7571. Die Anschlusszellen 0206 und 0207 (K₁ = 6, 7) haben je einen eigenen Einsprung `einspr_k6`, `einspr_k7`.

```
;#POSTCOMMAND=11"init_23"025.
;
            start
einspr62:   240      rs              ; +62 E(Zahl in Tetraden)
            ... befehle
            000      rs
einspr63:   240      rs              ; +63 E(Fk8-Zahl)
            ... befehle
            000      rs
einspr_k6:  240      rs              ; K1 = 6: Zahl in Tetraden, Wert im AC
            ... befehle
            000      rs
einspr_k7:  240      rs              ; K1 = 7: Fk8-Zahl, Wert im AC
            ... befehle
            000      rs
rs:         db       1               ; gemeinsame Rücksprungzelle, bleibt im Betrieb
;
anschl62:   abs      07570           ; Zelle 7570
anschl63:   abs      07571           ; Zelle 7571
k1_6:       abs      0206            ; Anschlusszelle K1 = 6 (+62)
k1_7:       abs      0207            ; Anschlusszelle K1 = 7 (+63)
;
init_23:    240      rs              ; Hilfscode ab hier, nach dem Laden frei
            211      upruf_62
            240      anschl62
            211      upruf_63
            240      anschl63
            211      sprung_k6
            240      k1_6
            211      sprung_k7
            240      k1_7
            000      rs
;
upruf_62:   000      einspr62
upruf_63:   000      einspr63
sprung_k6:   000      einspr_k6
sprung_k7:   000      einspr_k7
            end
```

#### Vorlage B 2.4  Eingabe von Dezimalzahlen mit Kommainformation

Ansprungzellen 7572 und 7564; M ist ein Parameter im Einsprungbefehl des Aufrufers.

```
;#POSTCOMMAND=11"init_24"025.
;
            start
einspr64:   240      rs              ; +64M E(Fk-Zahl mit Kommainformation)
            ... befehle
            000      rs
einspr66:   240      rs              ; +66M E(Fk-Zahlen mit Kommainformation im Satz)
            ... befehle
            000      rs
rs:         db       1               ; gemeinsame Rücksprungzelle, bleibt im Betrieb
;
anschl64:   abs      07572           ; Zelle 7572
anschl66:   abs      07564           ; Zelle 7564
;
init_24:    240      rs              ; Hilfscode ab hier, nach dem Laden frei
            211      upruf_64
            240      anschl64
            211      upruf_66
            240      anschl66
            000      rs
;
upruf_64:   000      einspr64
upruf_66:   000      einspr66
            end
```

#### Vorlage B 2.5  Externbefehle mit direktem Maschinenbefehl zur laufenden Speicherung, und Kennzeichenvermittlung B und D

Anschlusszellen 0220 (K₁ = +), 0222 (K₁ = B) und 0224 (K₁ = D); B 2.5 hat keine Ansprungzelle. Zwei Teile (Festlegung des Inhabers, 22.11.2026): Der **B/D-Teil** beginnt fest auf 0400 (Streifen mit `;#PRECOMMAND=210000.`, absolut adressiert, Ausnahme von der Regel oben) und bleibt stehen; die Begrenzung auf 0400 bis 0437 ist aufgehoben (Inhaber, 22.11.2026), fest sind nur die Anschlusszellen 0400 bis 0410 und 0430 bis 0437, der übrige Code liegt in 0411 bis 0427 und ab 0440. Der **Externbefehlsteil** liegt in einem Block `begin RELOC-ALL` … `bend` ohne `equ` am Blockanfang; die **Tabelle der Anschlusszellen** (`dbn 040`) steht hinter dem Block auf der festen Adresse 07540 (`equ40 07540`). Das Pragma `;#VERSCHIEBEGRENZE=07540` (c82ass ab 1.04-018) setzt die Obergrenze, unter die der Assembler den Block legt: Er endet dicht unter 07540, mit `rs` als letzter Zelle auf 07537, und liegt nicht mehr bis 07600, wo er sich mit der Tabelle überschnitte; ohne das Pragma meldet der Assembler diese Überschneidung als Fehler. Der Externbefehlsteil steht dadurch unmittelbar vor der Tabelle (Anfang je nach Umfang des Befehlsteils); nach dem Einlesen des Externbefehlsbandes darf er überschrieben werden. Mit `equ40 *` oder `equ100 *` am Blockanfang würde der Block auf 040 bzw. 0100 ausgerichtet und rückte unter 07540 nach unten ab. Das Pragma `;#; LEITADRESSE 00` und `;#PRECOMMAND=210000.` erzwingen die Leitadresse, damit der Bediener sie nicht eingeben muss und nicht falsch eingeben kann; der Quelltext ist absolut adressiert: `equ 0400` nach `start` setzt den Zähler auf 0400, `equ 0430` und `equ 0440` sind absolute Adressen. Der Hilfscode folgt ohne eigenes `equ` auf den B/D-Teil (ab 0440), damit er bei dicht an 07540 gerücktem Externbefehlsteil keine Ansprungzelle überschreibt. B 2.5 vor den Serviceprogrammen laden, weil `dbn` die Anschlusszellen 0403 bis 0410 und 0430 bis 0437 mit 0 anlegt; 0400 bis 0402 enthalten Sprünge auf die Zweige D0 bis D2, 0220, 0222 und 0224 trägt `init_25` mit unbedingten Sprüngen auf die Einsprünge ein (bis 04.12.2026 mit Aufrufen `025`), nicht die Werte der Tabelle 26 (die gehören zum Original, Inhaber, 22.11.2026). Form des Inhabers (20.11.2026) mit eigenen Namen: `einsprung_plus`, `einsprung_B`, `einsprung_D`, `anschlp`, `anschlB`, `anschlD`, `init_25`, `befp`, `befB`, `befD`. Die ausgeführte Quelle `Assembler/BIS-Bausteine/Bst2.5/bst2_5.asm` (nachgelesen 05.12.2026) nennt die Einsprünge kürzer `einspr_plus`, `einspr_B`, `einspr_D` und `einspr_D0` bis `einspr_D2`, die übrigen Namen gleich; diese Fassung der Namen steht im Gerüst unten und in den Abläufen (Maßstab ist der Code). Der Anschlusstest `BIS-Anschlusstest.asm` behält `einsprung3` bis `einsprung_D`. Aufgabe und Aufrufkette: Abschnitt „Aufrufkette eines Externbefehls und Aufgabe von Baustein 2.5“ mit dem Unterabschnitt „Zweiter Teil von Baustein 2.5“. `...befehle` steht im Externbefehlsteil für die Aufgaben 2 bis 6 (Code lesen bis Punkt lesen; der Rücksprung mit dem Befehl im AC ist Aufgabe 7), im B/D-Teil für die Aufgaben 2 bis 6 des Unterabschnitts.

**Definition des Inhabers (03.12.2026, Stand 132; umgesetzt in `Assembler/BIS-Bausteine/Bst2.5/bst2_5.asm`, Entwicklungsstand 1):** (1) Der Initialisierungsteil `init_25` füllt die Anschlusszellen des Bausteins mit einem unbedingten Stopp (`020`), dessen Adressteil die Adresse der Zelle selbst ist: die Ansprungzellen 7540 bis 7577 und die Anschlusszellen 0403 bis 0410 (D3 bis D8) und 0430 bis 0437 (B0 bis B7). Ein nicht geladener Baustein hält dann beim Aufruf mit der Zelladresse in BZ − 1 (der Stopp zeigt, welcher Baustein fehlt). 0400 bis 0402 (D0 bis D2) sind Sprungzellen von B 2.5 selbst. (2) Organisatorisch: Wenn B 2.5 geladen wird, werden alle geladenen Bausteine undefiniert; Bausteine, die über B 2.5 angesprochen werden sollen, werden **immer nach B 2.5** geladen.

**Eingabe von B und D (Festlegung des Inhabers, 03.12.2026):** `b` und `d` als K₁ sind **immer Kleinbuchstaben** (KB; die Eingabe geschieht meist über die Pulttastatur; auch wo im Text Großbuchstaben stehen, ist es das K₁-Steuerzeichen b oder d). Zwischen dem Buchstaben und der Ziffer K₂ steht deshalb **kein Umschaltzeichen**, und der B/D-Teil liest K₂ unmittelbar mit `010 tabK2`. Wer ein Testband aus Text erzeugt, schreibt `d2` und `b7` klein: ein Großbuchstabe `D` würde der Wandler als Um. GB, D, Um. KB setzen (Um. KB = Code 057, Um. GB = 037, beide mit Sprungumstellung), und die Eingabe spränge auf eine Tabellenzelle außerhalb der Tabelle. Der Ladetest `bst2_5_ladetest.sh` verwendet deshalb `d4b1d1`, `d2`, `d3` und `b7`.

```
;Leitadresse erzwingen, damit keine Fehlbedienung erfolgen kann
;#PRECOMMAND=210000.
;#POSTCOMMAND=11"init_25"025.
;Programm absolut addressieren, wegen der festen Adresse 0400  und der festen Tabelle auf 07540
;#; LEITADRESSE 00
;Obergrenze für die verschobenen Blöcke: der Externbefehlsteil endet unter der Tabelle auf 07540
;#VERSCHIEBEGRENZE=07540
;
; ---- B/D-Teil: beginnt auf 0400, bleibt im Betrieb; Anschlusszellen fest 0400 bis 0410 und 0430 bis 0437 ----
                start
                equ     0400            ; Zähler auf 0400 (absolut adressiert)
                000     einspr_D0    ; 0400 D0: Sprung auf den Zweig Druck 7777 als Triaden
                000     einspr_D1    ; 0401 D1: Sprung auf den Zweig Druck 7777 als Gk-Zahl
                000     einspr_D2    ; 0402 D2: Sprung auf den Zweig Druck 7777 als ganze Dezimalzahl
                dbn     6               ; 0403 bis 0410: D3 bis D8 (Inhalt 0 = leer; belegen B 6.2, B 6.1, B 4.1)
einspr_D:    240     rs_bd           ; 0411 K1 = D: Rückkehrwort sichern
                ...befehle              ; Basis D = 0400 wählen
                000     wahl
einspr_B:    240     rs_bd           ; K1 = B: Rückkehrwort sichern
                ...befehle              ; Basis B = 0430 wählen
wahl:           ...befehle              ; K2 lesen, Zelle Basis + K2 laden; Inhalt 0: Sprung nach rs_bd
                ...befehle              ; Inhalt in die Ausführungszelle ausf bringen und dort ausführen
ausf:           db      1               ; Ausführungszelle
                000     rs_bd           ; Folgezelle: Rückkehr des Serviceprogramms in den B/D-Teil; hier muss der Code bei 0427 enden
;                                         (reicht der Platz nicht, einen Teil des Codes ab 0440 anordnen und dorthin springen)
                equ     0430            ; 0430
                dbn     8               ; 0430 bis 0437: B0 bis B7 (Inhalt 0 = leer)
; ---- Fortsetzung des B/D-Teils ab 0440 (ohne equ, folgt auf die Zellen 0430 bis 0437) ----
rs_bd:          db      1               ; Rücksprungzelle des B/D-Teils (Rückkehrwort von B 1.1)
einspr_D0:   ...befehle              ; D0: 7777 nach R1, Triadendruck (B 1.1, 0276 025), 7777 wiederherstellen
                000     rs_bd           ; Zweig fertig: Rücksprung
einspr_D1:   ...befehle              ; D1: 7777 nach R1, Gk-Ausgabe (B 4.2, 7562 025), 7777 wiederherstellen
                000     rs_bd           ; Zweig fertig: Rücksprung
einspr_D2:   ...befehle              ; D2: 7777 nach R1, Fk-Ausgabe Variante I (B 4.4, 7557 025), 7777 wiederherstellen
                000     rs_bd           ; Zweig fertig: Rücksprung
;
; ---- Hilfscode (nur beim Laden), folgt auf den B/D-Teil, nach dem Laden frei ----
init_25:        240     rs_bd           ; Rückkehrwort sichern
                211     befp
                240     anschlp
                211     befB
                240     anschlB
                211     befD
                240     anschlD
                000     rs_bd
befp:           000     einspr_plus
befB:           000     einspr_B
befD:           000     einspr_D
;
                begin   RELOC-ALL
; ---- Externbefehlsteil und Tabelle: weit hinten, nach dem Einlesen des Externbefehlsbandes überschreibbar ----
; Kein equ am Blockanfang; die Lage bestimmt ;#VERSCHIEBEGRENZE=07540: der Block endet dicht unter 07540 (rs auf 07537).
einspr_plus: 240     rs
                ...befehle              ; Aufgaben 2 bis 6 (Code lesen bis Punkt lesen)
                000     rs
rs:             db      1               ; Rücksprungbefehl aus den Unterprogrammen
                bend
                equ40   07540
                dbn     040             ; Tabelle der Anschlußzellen 07540 bis 07577 (hinter dem Block, feste Adresse). Das Laden von B2.5 löscht diese Tabelle immer.
;                                         Die gewünschten Bausteine dürfen immer erst NACH B2.5 geladen werden.
; ---- Anschlusszellen des BIS-Minimalprogramms (0200 + Zeichencode von K1), absolut (abs): im Streifen ohne Hauptleitadresse ----
anschlp:        abs     0220
anschlB:        abs     0222
anschlD:        abs     0224
                end
```

#### Vorlage B 4.1  Triadenstanzen auf Lochband

Ansprungzelle 7563; Anschlusszelle 0410 (D8) liegt auf der Spur 400, der Sperrschalter muss beim Laden offen sein.

```
;#POSTCOMMAND=11"init_41"025.
;
            start
einspr41:   240      rs              ; +41 Triadenstanzen
            ... befehle
            000      rs
einsprD8:   240      rs              ; Bereichsausstanzen (K₁ = D, D8)
            ... befehle
            000      rs
rs:         db       1               ; gemeinsame Rücksprungzelle, bleibt im Betrieb
;
anschl41:   abs      07563           ; Zelle 7563
anschlD8:   abs      00410           ; Zelle 0410
;
init_41:    240      rs              ; Hilfscode ab hier, nach dem Laden frei
            211      upruf_41
            240      anschl41
            211      upruf_D8
            240      anschlD8
            000      rs
;
upruf_41:   000      einspr41
upruf_D8:   000      einsprD8
            end
```

#### Vorlage B 4.2  Ausgabe von Gleitkommazahlen als externe Gleitkommazahl

Ansprungzelle 7562.

```
;#POSTCOMMAND=11"init_42"025.
;
            start
einspr34:   240      rs              ; +34 Gk-Ausgabe (externe Gk-Zahl)
            ... befehle
            000      rs
rs:         db       1               ; gemeinsame Rücksprungzelle, bleibt im Betrieb
;
anschl34:   abs      07562           ; Zelle 7562
;
init_42:    240      rs              ; Hilfscode ab hier, nach dem Laden frei
            211      upruf_34
            240      anschl34
            000      rs
;
upruf_34:   000      einspr34
            end
```

#### Vorlage B 4.3  Ausgabe von Gleitkommazahlen als Dezimalzahlen

Ansprungzellen 7560 und 7561.

```
;#POSTCOMMAND=11"init_43"025.
;
            start
einspr35:   240      rs              ; +35VN Dez.-Ausgabe ohne Runden
            ... befehle
            000      rs
einspr36:   240      rs              ; +36VN Dez.-Ausgabe mit Runden
            ... befehle
            000      rs
rs:         db       1               ; gemeinsame Rücksprungzelle, bleibt im Betrieb
;
anschl35:   abs      07560           ; Zelle 7560
anschl36:   abs      07561           ; Zelle 7561
;
init_43:    240      rs              ; Hilfscode ab hier, nach dem Laden frei
            211      upruf_35
            240      anschl35
            211      upruf_36
            240      anschl36
            000      rs
;
upruf_35:   000      einspr35
upruf_36:   000      einspr36
            end
```

#### Vorlage B 4.4  Ausgabe von Festkommazahlen, Variante I

Ansprungzelle 7557.

```
;#POSTCOMMAND=11"init_44"025.
;
            start
einspr44:   240      rs              ; +44VN Fk-Ausgabe, Variante I
            ... befehle
            000      rs
rs:         db       1               ; gemeinsame Rücksprungzelle, bleibt im Betrieb
;
anschl44:   abs      07557           ; Zelle 7557
;
init_44:    240      rs              ; Hilfscode ab hier, nach dem Laden frei
            211      upruf_44
            240      anschl44
            000      rs
;
upruf_44:   000      einspr44
            end
```

#### Vorlage B 4.5  Ausgabe von Festkommazahlen, Variante II, und Tetradenausgabe

Ansprungzellen 7555, 7556 und 7554.

```
;#POSTCOMMAND=11"init_45"025.
;
            start
einspr45:   240      rs              ; +45DVN Fk-Ausgabe II ohne Runden
            ... befehle
            000      rs
einspr46:   240      rs              ; +46DVN Fk-Ausgabe II mit Runden
            ... befehle
            000      rs
einspr47:   240      rs              ; +47DVN Tetradenausgabe
            ... befehle
            000      rs
rs:         db       1               ; gemeinsame Rücksprungzelle, bleibt im Betrieb
;
anschl45:   abs      07555           ; Zelle 7555
anschl46:   abs      07556           ; Zelle 7556
anschl47:   abs      07554           ; Zelle 7554
;
init_45:    240      rs              ; Hilfscode ab hier, nach dem Laden frei
            211      upruf_45
            240      anschl45
            211      upruf_46
            240      anschl46
            211      upruf_47
            240      anschl47
            000      rs
;
upruf_45:   000      einspr45
upruf_46:   000      einspr46
upruf_47:   000      einspr47
            end
```

#### Vorlage B 5.1  Gleitkommaaddition und -subtraktion

Ansprungzellen 7552, 7553, 7550 und 7551.

```
;#POSTCOMMAND=11"init_51"025.
;
            start
einspr11:   240      rs              ; +11 Gk-Addition ohne Rückspeicherung
            ... befehle
            000      rs
einspr21:   240      rs              ; +21 Gk-Addition mit Rückspeicherung
            ... befehle
            000      rs
einspr12:   240      rs              ; +12 Gk-Subtraktion ohne Rückspeicherung
            ... befehle
            000      rs
einspr22:   240      rs              ; +22 Gk-Subtraktion mit Rückspeicherung
            ... befehle
            000      rs
rs:         db       1               ; gemeinsame Rücksprungzelle, bleibt im Betrieb
;
anschl11:   abs      07552           ; Zelle 7552
anschl21:   abs      07553           ; Zelle 7553
anschl12:   abs      07550           ; Zelle 7550
anschl22:   abs      07551           ; Zelle 7551
;
init_51:    240      rs              ; Hilfscode ab hier, nach dem Laden frei
            211      upruf_11
            240      anschl11
            211      upruf_21
            240      anschl21
            211      upruf_12
            240      anschl12
            211      upruf_22
            240      anschl22
            000      rs
;
upruf_11:   000      einspr11
upruf_21:   000      einspr21
upruf_12:   000      einspr12
upruf_22:   000      einspr22
            end
```

#### Vorlage B 5.2  Gleitkommamultiplikation

Ansprungzellen 7546 und 7547.

```
;#POSTCOMMAND=11"init_52"025.
;
            start
einspr13:   240      rs              ; +13 Gk-Multiplikation ohne Rückspeicherung
            ... befehle
            000      rs
einspr23:   240      rs              ; +23 Gk-Multiplikation mit Rückspeicherung
            ... befehle
            000      rs
rs:         db       1               ; gemeinsame Rücksprungzelle, bleibt im Betrieb
;
anschl13:   abs      07546           ; Zelle 7546
anschl23:   abs      07547           ; Zelle 7547
;
init_52:    240      rs              ; Hilfscode ab hier, nach dem Laden frei
            211      upruf_13
            240      anschl13
            211      upruf_23
            240      anschl23
            000      rs
;
upruf_13:   000      einspr13
upruf_23:   000      einspr23
            end
```

#### Vorlage B 5.3  Gleitkommadivision

Ansprungzellen 7544 und 7545.

```
;#POSTCOMMAND=11"init_53"025.
;
            start
einspr14:   240      rs              ; +14 Gk-Division ohne Rückspeicherung
            ... befehle
            000      rs
einspr24:   240      rs              ; +24 Gk-Division mit Rückspeicherung
            ... befehle
            000      rs
rs:         db       1               ; gemeinsame Rücksprungzelle, bleibt im Betrieb
;
anschl14:   abs      07544           ; Zelle 7544
anschl24:   abs      07545           ; Zelle 7545
;
init_53:    240      rs              ; Hilfscode ab hier, nach dem Laden frei
            211      upruf_14
            240      anschl14
            211      upruf_24
            240      anschl24
            000      rs
;
upruf_14:   000      einspr14
upruf_24:   000      einspr24
            end
```

#### Vorlage B 5.4  Festkommamultiplikation

Ansprungzellen 7542 und 7543.

```
;#POSTCOMMAND=11"init_54"025.
;
            start
einspr15:   240      rs              ; +15q Fk-Multiplikation ohne Rückspeicherung
            ... befehle
            000      rs
einspr25:   240      rs              ; +25q Fk-Multiplikation mit Rückspeicherung
            ... befehle
            000      rs
rs:         db       1               ; gemeinsame Rücksprungzelle, bleibt im Betrieb
;
anschl15:   abs      07542           ; Zelle 7542
anschl25:   abs      07543           ; Zelle 7543
;
init_54:    240      rs              ; Hilfscode ab hier, nach dem Laden frei
            211      upruf_15
            240      anschl15
            211      upruf_25
            240      anschl25
            000      rs
;
upruf_15:   000      einspr15
upruf_25:   000      einspr25
            end
```

#### Vorlage B 5.5  Festkommadivision

Ansprungzellen 7540 und 7541.

```
;#POSTCOMMAND=11"init_55"025.
;
            start
einspr16:   240      rs              ; +16q Fk-Division ohne Rückspeicherung
            ... befehle
            000      rs
einspr26:   240      rs              ; +26q Fk-Division mit Rückspeicherung
            ... befehle
            000      rs
rs:         db       1               ; gemeinsame Rücksprungzelle, bleibt im Betrieb
;
anschl16:   abs      07540           ; Zelle 7540
anschl26:   abs      07541           ; Zelle 7541
;
init_55:    240      rs              ; Hilfscode ab hier, nach dem Laden frei
            211      upruf_16
            240      anschl16
            211      upruf_26
            240      anschl26
            000      rs
;
upruf_16:   000      einspr16
upruf_26:   000      einspr26
            end
```

#### Vorlage B 6.1  Protokollprogramm

Anschlusszellen 0406 und 0407 (K₁ = D) liegen auf der Spur 400, der Sperrschalter muss beim Laden offen sein; B 6.1 hat keine Ansprungzelle.

```
;#POSTCOMMAND=11"init_61"025.
;
            start
einsprD6:   240      rs              ; D6 Protokollprogramm (Gk-Zahl oder Triaden)
            ... befehle
            000      rs
einsprD7:   240      rs              ; D7 Protokollprogramm (Fk-Zahl oder Triaden)
            ... befehle
            000      rs
rs:         db       1               ; gemeinsame Rücksprungzelle, bleibt im Betrieb
;
anschlD6:   abs      00406           ; Zelle 0406
anschlD7:   abs      00407           ; Zelle 0407
;
init_61:    240      rs              ; Hilfscode ab hier, nach dem Laden frei
            211      upruf_D6
            240      anschlD6
            211      upruf_D7
            240      anschlD7
            000      rs
;
upruf_D6:   000      einsprD6
upruf_D7:   000      einsprD7
            end
```

**Arbeitsweise des Protokollprogramms** (Inhaber, 22.11.2026): Das Protokollprogramm führt das zu protokollierende Programm Befehl für Befehl in einem eigenen Ablauf aus und führt dessen Maschinenzustand in eigenen Speicherplätzen mit (Pseudo-AC, Adresse des nächsten Befehls).

- Es liest den Befehl aus dem Speicher des protokollierten Programms und schreibt ihn in eine Arbeitszelle, hinter der ein Sprung zurück ins Protokollprogramm steht.
- Vorher lädt es den AC mit dem Pseudo-AC, dem im protokollierten Programm erreichten Wert; das protokollierte Programm hat also seinen eigenen AC, getrennt vom AC des Protokollprogramms. Nach der Ausführung sichert es den AC zurück.
- Sprünge werden nicht ausgeführt. Das Protokollprogramm wertet nur die Bedingung am Pseudo-AC aus und liest als nächsten Befehl den von der Sprungadresse, statt wirklich zu springen.

B 6.1 ist ein Baustein, der aus Teilen besteht (die Quelle nennt B 6.1./5 und B 6.1./8). Die Teile können mit gesonderten Lochstreifen getrennt nachgeladen werden, damit der resident belegte Speicher fein gesteuert werden kann (Auskunft des Inhabers, 22.11.2026). Welche Teile es außer /5 und /8 gibt und was jeder enthält, ist nicht bekannt.

#### Vorlage B 6.2  Bereichsausschreiben

Anschlusszellen 0403, 0404 und 0405 (K₁ = D) liegen auf der Spur 400, der Sperrschalter muss beim Laden offen sein; B 6.2 hat keine Ansprungzelle.

```
;#POSTCOMMAND=11"init_62"025.
;
            start
einsprD3:   240      rs              ; D3 Bereichsausschreiben (Befehl, Triaden)
            ... befehle
            000      rs
einsprD4:   240      rs              ; D4 Bereichsausschreiben mit Gk-Zahl
            ... befehle
            000      rs
einsprD5:   240      rs              ; D5 Bereichsausschreiben mit Fk-Zahl
            ... befehle
            000      rs
rs:         db       1               ; gemeinsame Rücksprungzelle, bleibt im Betrieb
;
anschlD3:   abs      00403           ; Zelle 0403
anschlD4:   abs      00404           ; Zelle 0404
anschlD5:   abs      00405           ; Zelle 0405
;
init_62:    240      rs              ; Hilfscode ab hier, nach dem Laden frei
            211      upruf_D3
            240      anschlD3
            211      upruf_D4
            240      anschlD4
            211      upruf_D5
            240      anschlD5
            000      rs
;
upruf_D3:   000      einsprD3
upruf_D4:   000      einsprD4
upruf_D5:   000      einsprD5
            end
```

#### Vorlage B 6.3  Vergleichsprogramm

Anschlusszelle 0430 (K₁ = B) liegt auf der Spur 400, der Sperrschalter muss beim Laden offen sein; B 6.3 hat keine Ansprungzelle.

```
;#POSTCOMMAND=11"init_63"025.
;
            start
einsprB0:   240      rs              ; B0 Vergleichsprogramm
            ... befehle
            000      rs
rs:         db       1               ; gemeinsame Rücksprungzelle, bleibt im Betrieb
;
anschlB0:   abs      00430           ; Zelle 0430
;
init_63:    240      rs              ; Hilfscode ab hier, nach dem Laden frei
            211      upruf_B0
            240      anschlB0
            000      rs
;
upruf_B0:   000      einsprB0
            end
```

## Funktionen der Bausteine

Je Funktion eine Zeile (alle Bausteine der Tabelle 001). Spalte 3 nennt das Standardmakro aus `c82ass.makros` (Beschreibung: `Assembler/Dokumentation/C8205_Standardmakros_c82ass.md`), das **genau dieselbe** Funktion im Assemblerprogramm liefert, sonst „–ohne–“. Spalte 4 ist das Eintrittssymbol des Unterprogramms im Makro („–“: kein Unterprogramm, das Makro erzeugt die Befehle an der Aufrufstelle). Spalte 5 ist ein Aufrufbeispiel: bei einem Makro der Aufruf des Makro-Unterprogramms, sonst der Aufruf des Bausteins (Aufruf der Ansprungzelle mit `025`, Externbefehl oder Tastenfolge).

**Tabelle 026**

| Baustein | Funktion | Makro (Standardmakrodatei) | Eintrittssymbol | Aufrufbeispiel |
|---|---|---|---|---|
| Bst. 1.1 | Eingabeprogramm (K₁, K₂, Ziffern) | –ohne– | – | Start 0000 (Taste) |
| Bst. 1.1 | E(Wort mit Kz) | –ohne– | – | `0262 025` |
| Bst. 1.1 | E(Programmstück) | –ohne– | – | `0263 025` |
| Bst. 1.1 | E(Adresse) | –ohne– | – | `0316 025` |
| Bst. 1.1 | Triadenausgabe | –ohne– | – | `0276 025` |
| Bst. 1.1 | Adressenausgabe | –ohne– | – | `0100 025` |
| Bst. 1.1 | Befehlsausgabe | –ohne– | – | `0053 025` |
| Bst. 1.1 | Druck BZ und AC | –ohne– | – | 0001 (nur Tastenfolge) |
| Bst. 2.1 | E(Dez.-Zahl), Umwandlung in Gk-Zahl | –ohne– | – | `7574 025` |
| Bst. 2.1 | E(ext. Gk-Zahl) | –ohne– | – | `7575 025` |
| Bst. 2.1 | E(Dez.-Zahlen im Satz), Umwandlung in Gk-Zahlen | –ohne– | – | `7566 025` |
| Bst. 2.1 | E(ext. Gk-Zahlen im Satz) | –ohne– | – | `7567 025` |
| Bst. 2.2 | E(Fk10-Zahl), Dezimalzahl mit höchstens 10 Ziffern in Fk-Zahl | –ohne– | – | `7573 025` |
| Bst. 2.2 | E(Fk10-Zahlen im Satz) | –ohne– | – | `7565 025` |
| Bst. 2.3 | E(Zahl in Tetraden), höchstens 8 Ziffern | –ohne– | – | `7570 025` |
| Bst. 2.3 | E(Fk8-Zahl), höchstens 8 Ziffern in Fk-Zahl | –ohne– | – | `7571 025` |
| Bst. 2.4 | E(Fk-Zahl mit Kommainformation) | –ohne– | – | `„M“ 7572 025` |
| Bst. 2.4 | E(Fk-Zahlen mit Kommainformation im Satz) | –ohne– | – | `„M“ 7564 025` |
| Bst. 2.5 | Eingabe eines Externbefehls (K₁ = `+`, Anschlusszelle 0220) | –ohne– | – | `+54.` (Beispiel) |
| Bst. 2.5 | Transport AC nach R1 (7773) | –ohne– | – | `+01.` |
| Bst. 2.5 | Transport AC nach R2 (7776) | –ohne– | – | `+02.` |
| Bst. 2.5 | Transport AC nach R3 (7774) | –ohne– | – | `+03.` |
| Bst. 2.5 | Transport AC nach R₄ | –ohne– | – | `+04.` |
| Bst. 2.5 | Anwahl Kanal 0 | `ANWAHL` | – | `ANWAHL 4700` |
| Bst. 2.5 | Anwahl Kanal 1 | `ANWAHL` | – | `ANWAHL 4600` |
| Bst. 2.5 | Anwahl Kanal 2 | `ANWAHL` | – | `ANWAHL 4500` |
| Bst. 2.5 | Wagenrücklauf mit Zeilenvorschub | –ohne– | – | `+73.` |
| Bst. 2.5 | Zeilenvorschub | –ohne– | – | `+74.` |
| Bst. 2.5 | Tabulator | –ohne– | – | `+75.` |
| Bst. 2.5 | Zwischenraum | –ohne– | – | `+76.` |
| Bst. 2.5 | Kennzeichenvermittlung K₁ = B (B/D-Teil, Anschlusszelle 0222) | –ohne– | – | `B0` (Beispiel) |
| Bst. 2.5 | Kennzeichenvermittlung K₁ = D (B/D-Teil, Anschlusszelle 0224) | –ohne– | – | `D3` (Beispiel) |
| Bst. 2.5 | Druck 7777 als Triaden | –ohne– | – | `D0` |
| Bst. 2.5 | Druck 7777 als Gk-Zahl | –ohne– | – | `D1` |
| Bst. 2.5 | Druck 7777 als ganze Dezimalzahl | –ohne– | – | `D2` |
| Bst. 4.1 | Triadenstanzen auf Lochband | –ohne– | – | `7563 025` |
| Bst. 4.1 | Bereichsausstanzen (K₁ = D, Anschlusszelle 0410) | –ohne– | – | `D8` |
| Bst. 4.2 | Gk-Ausgabe als externe Gk-Zahl | –ohne– | – | `7562 025` |
| Bst. 4.3 | Dez.-Ausgabe ohne Runden | –ohne– | – | `7560 025` |
| Bst. 4.3 | Dez.-Ausgabe mit Runden | –ohne– | – | `7561 025` |
| Bst. 4.4 | Fk-Ausgabe, Variante I | –ohne– | – | `7557 025` |
| Bst. 4.5 | Fk-Ausgabe, Variante II, ohne Runden | –ohne– | – | `7555 025` |
| Bst. 4.5 | Fk-Ausgabe, Variante II, mit Runden | –ohne– | – | `7556 025` |
| Bst. 4.5 | Tetradenausgabe | –ohne– | – | `7554 025` |
| Bst. 5.1 | Gk-Addition ohne Rückspeicherung | `GK_MATH add` | `gk_add` | `025 gk_add` (R1, R2 geladen) |
| Bst. 5.1 | Gk-Addition mit Rückspeicherung | –ohne– | – | `7553 025` |
| Bst. 5.1 | Gk-Subtraktion ohne Rückspeicherung | –ohne– | – | `7550 025` |
| Bst. 5.1 | Gk-Subtraktion mit Rückspeicherung | –ohne– | – | `7551 025` |
| Bst. 5.2 | Gk-Multiplikation ohne Rückspeicherung | –ohne– | – | `7546 025` |
| Bst. 5.2 | Gk-Multiplikation mit Rückspeicherung | –ohne– | – | `7547 025` |
| Bst. 5.3 | Gk-Division ohne Rückspeicherung | –ohne– | – | `7544 025` |
| Bst. 5.3 | Gk-Division mit Rückspeicherung | –ohne– | – | `7545 025` |
| Bst. 5.4 | Fk-Multiplikation ohne Rückspeicherung | –ohne– | – | `q000 7542 025` |
| Bst. 5.4 | Fk-Multiplikation mit Rückspeicherung | –ohne– | – | `q000 7543 025` |
| Bst. 5.5 | Fk-Division ohne Rückspeicherung | –ohne– | – | `q000 7540 025` |
| Bst. 5.5 | Fk-Division mit Rückspeicherung | –ohne– | – | `q000 7541 025` |
| Bst. 6.1 | Protokollprogramm (Gk-Zahl oder Triaden) | –ohne– | – | `D6` |
| Bst. 6.1 | Protokollprogramm (Fk-Zahl oder Triaden) | –ohne– | – | `D7` |
| Bst. 6.2 | Bereichsausschreiben (Befehl, Triaden) | –ohne– | – | `D3` |
| Bst. 6.2 | Bereichsausschreiben (zusätzlich Gk-Zahl) | –ohne– | – | `D4` |
| Bst. 6.2 | Bereichsausschreiben (zusätzlich Fk-Zahl) | –ohne– | – | `D5` |
| Bst. 6.3 | Vergleichsprogramm | –ohne– | – | `B0` |

**Anmerkung zur Tabelle 026**

`GK_MATH`, `FK_MATH` und `WRZL` leisten Ähnliches wie die Bausteine 5.1 bis 5.5 und +73, aber nicht dasselbe (andere Operandenzellen, andere Operandenfolge bei der Subtraktion, Ergebnis nur im AC ohne Rückspeicherung, `FK_MATH` ohne Exponent q, `WRZL` wählt danach Kanal 0 an). Deshalb steht dort „–ohne–“. Quelle der Makroangaben: Makrodokumentation 0.01-026, nicht durch einen Lauf geprüft.

## Arbeitszellen der Bausteine

**Festlegung (Inhaber, 01.12.2026; ersetzt die Festlegung vom 20.11.2026 und die Ersatzzellen vom 30.11.2026):**

- Das nachprogrammierte B 1.1 (`BIS-Minimalprogramm.asm`) ist **frei, alle Arbeitszellen neu zu belegen**. Es hat keine Sperrliste; seine Lage ist das Ergebnis der Platzierung und ändert sich.
- Die Bausteine 2.1 bis 6.3 dürfen **alle Arbeitszellen benutzen außer den gesperrten, insbesondere 7777 und R1 bis R3**. Gesperrt sind die in der Sperrtabelle (BIS-Dokumentation 1.5.2.5, Tabelle 11, Spalte „Gesperrt für Bausteine“) gekennzeichneten essentiellen Zellen des Minimalprogramms. Die Zellen, die die BIS-Dokumentation für das Original nennt (z. B. 7707 bei B 5.1, 7741 bei B 5.4 und B 5.5), sind für nachprogrammierte Bausteine nicht verbindlich.
- **Feste Ersatzzellen gibt es nicht mehr.** Die früheren Zuordnungen (B 5.1, B 5.2 und B 5.3, B 5.4 und B 5.5) sind aufgehoben: Ein Baustein wählt seine Arbeitszellen aus den nicht gesperrten Zellen oder legt sie im Baustein selbst an.
- **Diese Dokumentation nennt keine Adressen der Arbeitszellen des Minimalprogramms.** Sie ändern sich mit jeder Neuplatzierung; die einzige Stelle mit Adressen ist die Sperrtabelle. Ein Baustein prüft seine Zellen vor dem Assemblieren gegen die aktuelle Sperrtabelle. Das Assemblieren prüft der Assembler selbst: **`c82ass ... --BAUSTEIN`** (ab 1.04-022, Assemblerdokumentation 3.1g) meldet jeden Befehl, der eine Sperrzelle beschreibt, als Fehler (Rückgabecode 16); Lesen ist zulässig. Der Schalter wird nur für Bausteine angegeben, nie für das Minimalprogramm. Seine eingebaute Liste ist eine Abschrift der Sperrtabelle (Lage Stand 094); ändert sich die Sperrtabelle, ist die Liste im Assembler nachzuführen oder mit `--BAUSTEIN=<Sperrdatei>` (eine Zeile je Zelle, `<Oktaladresse> [Name]`) zu überstimmen. Die Zellen des Minimalprogramms legt der Baustein dazu mit `abs` an (wie `RA: abs ...` im Minimalprogramm): nur absolute Operanden und bei `LEITADRESSE 00` belegte Zellen sind prüfbar, berechnete Adressen (Befehl im AC, `251`-Form) und die Länge von Gruppenbefehlen nicht; dafür bleibt der Test des Bausteins zuständig.

**Regeln für die Kollisionsfreiheit** (Inhaber, 20.11.2026, geändert 01.12.2026; Ableitungen von Claude):

1. **Schutz von B 1.1:** B 1.1 ruft die anderen Bausteine auf (Anschlusszellen, Ansprungzellen) und muss nach der Rückkehr seine essentiellen Werte unverändert vorfinden. Kein Baustein 2.1 bis 6.3 darf deshalb eine gesperrte Zelle beschreiben. (Prüfung beim Assemblieren: `--BAUSTEIN`, siehe die Liste oben.) Alle anderen Zellen der Tabelle 11 belegt B 1.1 bei jedem Eintritt neu (`init`, `rs0`, `pa_ret`); ein Baustein darf sie verändern. Die Rechenbausteine zerstören nach der Quelle R1 bis R3. **R₄** (Leitadresse der Satzeingabe der Bausteine 2.1, 2.2 und 2.4; `+04.` der B 2.5, BIS-Dokumentation Tabelle 14) ist eine Schnittstellenzelle der Bausteine und gehört nicht zum Minimalprogramm: `LA9` liegt auf einer eigenen Zelle (Festlegung des Inhabers, 01.12.2026).
2. **Bausteine untereinander:** Die Arbeitszellen der Bausteine sind unkritisch. Sie werden zeitlich nacheinander belegt und bei jedem Aufruf neu gesetzt. Mehrere Bausteine dürfen dieselben Zellen benutzen (wie im Original: B 5.2 und B 5.3 teilen eine Zelle, B 5.4 und B 5.5 ein Paar, B 5.1 hat sein eigenes Paar; die drei Gruppen behalten getrennte Zellen); die Zuordnung steht in Tabelle 027.
3. Einzelzellen der Bausteine liegen nur auf der Spur 7700 bis 7777. Die Spuren 7600 und 7640 sind für Spuroperationen vorgesehen (Handbuch, Auftrag 11.11.2026: Schiebe- und Spurbefehle überschreiben ganze Spuren). Ausnahme: B 1.1 (die Nullspur und die Arbeitszellen `lak`, `wort`, `adr_rs` und `zr_c` in der Spur 7640 bis 7677), weil die BIS-Dokumentation diese Lage vorgibt. **Nullspur verkürzt** (Festlegung des Inhabers, 29.11.2026; BIS-Dokumentation Tabelle 11 und Absatz „Verkürzte Nullspur“): B 1.1 verlangt von der Spur 7640 bis 7677 nur noch die 16 Nullzellen der Lagen 16 bis 31 mit Inhalt 0 und löscht sie mit `641 nz_16` statt der ganzen Spur mit `441`; die 16 übrigen Zellen der Spur trägt B 1.1 für eigene Arbeitszellen, die es bei jedem Eintritt oder je Wort neu belegt. Ein Baustein darf die Spur wie bisher ganz überschreiben und löscht die Nullspur vor Gebrauch selbst (z. B. mit `441`); B 1.1 verlässt sich nach der Rückkehr aus einem Baustein nicht auf ihren Inhalt. Einzelzellen legen die Bausteine weiterhin nicht auf die Spur 7640 bis 7677.
4. Weitere Arbeitszellen der Bausteine liegen im Baustein selbst (verschiebbar, `dw`/`dz`; BIS-Dokumentation Tabelle 20). Braucht ein Baustein eine feste Zelle, wird sie vor dem Gebrauch in Tabelle 027 eingetragen und darf keine gesperrte Zelle sein.

Quellen: BIS-Dokumentation 1.5.1, 1.5.2.5 (Tabelle 11 als Sperrtabelle, Tabelle 14), 1.6.1, 1.6.2.4, 1.6.4 (Sperrliste), 2.6 und 3 (FIPS und FIPS-V), Datenstruktur-Doku, Programmierhandbuch (Auftrag 11.11.2026 zu den Arbeitsspuren, Abschnitt 026 zur Nullspur), Quelltext und Listing von `BIS-Minimalprogramm.asm`. Alle Adressen oktal. Arbeitsbereich: die vier Spuren 7600, 7640, 7700 und 7740 (128 Zellen).

**Tabelle 027**

| Baustein | Eigene Zellen im Arbeitsbereich | Übergabe und Schnittstellenzellen | Original laut BIS-Dokumentation | Bemerkung |
|---|---|---|---|---|
| B 2.1 | keine | Ergebnis im AC; liest bei der Satzeingabe die Leitadresse aus R₄ | keine genannt | Konstanten auf Spur 0340 bis 0377 liegen im Bereich von B 1.1; B 2.1 führt sie selbst |
| B 2.2 | keine | Ergebnis im AC; liest die Leitadresse aus R₄ (Satzeingabe) | keine genannt | – |
| B 2.3 | keine | Ergebnis im AC | keine genannt | Konstanten wie B 2.1 |
| B 2.4 | keine | Ergebnis im AC; liest die Leitadresse aus R₄ (Satzeingabe) | keine genannt | – |
| B 2.5 | `ausf` 7751, `rs_bd` 7752 (dauerhaft, B/D-Teil) | Maschinenbefehl im AC; schreibt R₄ (`+04`), R1 (`+01`), R2 (`+02`), R3 (`+03`) über die direkten Befehle | keine genannt | Rückkehrwort wird im Baustein gesichert (`rs`, Vorlage); B/D-Teil: ab 0400, Begrenzung auf 0437 aufgehoben (22.11.2026), Ausführungszelle `ausf` 7751 und Rücksprungzelle `rs_bd` 7752 im Arbeitsbereich (seit 06.12.2026, Bahn 0400 bis 0577 im Betrieb gesperrt; frei laut Tabelle 11, nicht von B 4.4 belegt) |
| B 4.1 | keine | R1 (7773), nur gelesen | keine genannt | Anschlusszelle D8 = 0410 |
| B 4.2 | keine | R1 (7773), nur gelesen | Arbeitszellen von B 4.2 werden vom Bereichsausschreiben D4 ausgenommen, ohne Adressen | – |
| B 4.3 | keine | R1 (7773), nur gelesen | keine genannt | – |
| B 4.4 | nachprogrammiert seit 06.12.2026: 24 Zellen in 7700 bis 7767, dauerhaft jw0 bis jw9, je Aufruf X 7700, X1 7701 und 12 Merkzellen (Liste: `bst4_4.readme`) | R1 (7773), nur gelesen | Arbeitszellen von B 4.4 werden vom Bereichsausschreiben D5 ausgenommen, ohne Adressen | `jw2` (7707, dauerhaft) fällt mit der Arbeitszelle von B 5.1 zusammen (offen) |
| B 4.5 | keine | R1 (7773), nur gelesen | keine genannt | – |
| B 5.1 | Rücksprungpaar: zwei aufeinanderfolgende nicht gesperrte Arbeitszellen oder zwei Zellen im Baustein | R1, R2; mit Speicherung R1 := AC | 7707 (ohne Speicherung), 7710 (mit Speicherung); bei Speicherung steht in 7707 der Befehl `7773 240` | Die erste Zelle ersetzt 7707, die zweite 7710. Ohne Speicherung Rücksprung über die erste Zelle; mit Speicherung enthält sie den Befehl `7773 240` und fällt in die zweite durch. Beide Zellen müssen aufeinander folgen |
| B 5.2 | eine nicht gesperrte Arbeitszelle oder eine Zelle im Baustein | R1, R3; mit Speicherung R1 := AC | 7766 (gemeinsam mit B 5.3) | ersetzt 7766; gemeinsam mit B 5.3 (zeitlich nacheinander) |
| B 5.3 | dieselbe Zelle wie B 5.2 | R1, R3; mit Speicherung R1 := AC | 7766 (gemeinsam mit B 5.2) | ersetzt 7766; gemeinsam mit B 5.2 |
| B 5.4 | Rücksprungpaar: zwei aufeinanderfolgende nicht gesperrte Arbeitszellen oder zwei Zellen im Baustein | R1, R3; mit Speicherung R1 := AC | 7741 (ohne Speicherung), 7742 (mit Speicherung); bei Speicherung steht in 7741 der Befehl `7773 240` | Die erste Zelle ersetzt 7741, die zweite 7742, Wirkung wie bei B 5.1 |
| B 5.5 | dasselbe Paar wie B 5.4 | R1, R3; mit Speicherung R1 := AC | wie B 5.4 (gemeinsam) | gemeinsam mit B 5.4, wie im Original |
| B 6.1 | keine | – | Protokollprogramm; keine genannt | Spur 400 (B/D-Teil von B 2.5, L3); Arbeitsweise siehe Vorlage B 6.1 |
| B 6.2 | keine | – | – | – |
| B 6.3 | keine | – | keine genannt | Anschlusszelle B0 = 0430 |
