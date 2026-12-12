# ** Bausteininterpretiersystem (BIS) **

Version: 0.70-054

**Vorwort**

Die Interpretiersysteme umfassen zwei Festkommainterpretiersysteme (FIPS und FIPS-V), ein Gleitkommainterpretiersystem (GIPS) und ein Bausteininterpretiersystem (BIS).

Das BIS scheint das jüngste Interpretiersystem zu sein und die Erfahrungen mit den drei anderen zu vereinigen. Durch die flexibel nachladbaren Programmbausteine ermöglicht es einen Mischbetrieb.
Mit dem C8205Z und den neuen Möglichkeiten der Zusatztrommeln wurden auch Versuche eines zusatztrommelgestützten Betriebssystems gemacht, für die das BIS die beste Voraussetzung bot.
Dazu liegen leider gar keine Unterlagen vor.
Auch Unterlagen zum C8205Z sind nur rudimentär vorhanden, sodass die Anbindung der im vorliegenden Simulatorprojekt modellierten Zusatztrommeln (--C8205Z) rein experimentell ist, aber durch die technischen Parameter, die von einer solchen Anbindung bekannt sind, doch mit hoher Wahrscheinlichkeit sehr ähnlich realisiert werden musste.

Während die Originalunterlagen von FIPS, FIPS-V und BIS die Funktion recht vollständig rekonstruieren lassen, gibt es zum GIPS nur wenig Unterlagen.

Software (in Form von Lochstreifen-Listings oder gar echten Lochstreifen) liegt mir nicht vor. Das ist die größte Lücke. Lediglich das KEP ist mit seinem Originallisting bekannt.

Das BIS-Minimalprogramm wurde unter Beachtung der gut bekannten Restriktionen NACHPROGRAMMIERT. Solange es nur auf seine Funktion ankommt, sollte es voll äquivalent sein und auch den Betrieb eventuell vorhandener „echter" C8205-Programme ermöglichen.
Bausteine, die die Spur 0340-0377 als Konstantenspur mitbenutzen, werden aber nicht laufen, da die benötigten Freistellen des originalen BIS nicht bekannt sind.

## Karte für Claude (Lesehilfe, nicht Teil der Originaldokumentation)

Die Datei hat rund 59.300 Wörter und sollte nie ganz gelesen werden. Zeilennummern gelten für diese Fassung; sie werden mit `python3 testscripte/bis_doku_karte.py` neu berechnet (`--pruefen` meldet, ob sie noch stimmen).

- **Abschnitt lesen:** `sed -n '<von>,<bis>p' "Bausteininterpretiersystem BIS/markdown-dateien/C8205-Interpreter-BIS.md"` mit den Zeilen aus der Tabelle.
- **Suchen:** Die Indexziffern und Klammern des Textes sind Sonderzeichen (K₁, S₁S₂, ⟨R⟩). Zum Suchen mit ASCII-Schreibweise vorher umsetzen; die Zeilennummern bleiben gleich. Vorher `export LC_ALL=C.UTF-8` setzen: in der POSIX-Locale meldet `sed y` „strings for `y' command are different lengths“ und bricht ab. `sed 'y/₀₁₂₃₄₅₆₇₈₉⟨⟩/0123456789<>/' "Bausteininterpretiersystem BIS/markdown-dateien/C8205-Interpreter-BIS.md" | grep -n 'K1 = 3'`. Wortstellen (z₈ usw.), Parameter und Einsprungbefehl: Tabelle „Fundstellen häufiger Fragen“ unten.
- **Schreibweise:** „Anschlusszelle“ und „Anschlußzelle“ kommen beide vor, ebenso „Anschlussbedingung“ und „Anschlußbedingung“: mit `grep -nE 'Anschlu(ss|ß)'` suchen.
- **Tabellen:** Die Beschriftung (`*Tabelle n*`) steht vor der Tabelle.
- **Quelle oder Deutung:** Absätze mit „Anmerkung (…)“ sind Lesehilfe oder Deutung des Projekts und nicht Wortlaut der Quelle (`grep -n 'Anmerkung ('`).
- **Fehlende Werte:** Wo ein Wert in dieser Dokumentation fehlt, steht „(Wert fehlt in dieser Dokumentation)“. Sonst ist „…“ eine Auslassung (z. B. `t₁₀ … t₀`).
- **Externbefehle des FIPS:** Den Befehl im Index am Anfang von 2.5 suchen und nur seine Zeilen lesen (53 Befehle, rund 11.000 Wörter).
- **Gebrauch:** FIPS, FIPS-V und GIPS (Abschnitte 2 bis 4, mehr als die Hälfte der Datei) braucht man nur für Programme dieser Interpretiersysteme. Für das Programmieren am BIS (Minimalprogramm, Anschlusszellen, Bausteine) genügen 1.2, 1.3, 1.5 und 1.6. Das ist eine Einschätzung nach `CLAUDE.md` und nicht Teil der Quelle.
- **Zweite Quelle:** `markdown-dateien/C8205-Programmierhandbuch-Anhang_B_BIS_Anschluss.md` beschreibt feste Zellen, Anschlusszellen und das Laden einer `.obj` aus Sicht des Simulators. Widersprechen sich beide Dateien, nicht selbst entscheiden, sondern den Inhaber fragen.

| Abschnitt | Zeilen | Wörter | Inhalt | Gebrauch |
|---|---|---|---|---|
| Vorwort | 5-19 | 215 | Herkunft; Lücken der Quellen; das Minimalprogramm ist nachprogrammiert | einmal lesen |
| 1.1 | 89-119 | 311 | Wesen des BIS: offenes Unterprogrammsystem, zeitoptimale Bausteine | Überblick |
| 1.2 | 121-196 | 738 | Datenformate: Maschinenwort, FIPS, FIPS-V, Gleitkomma, Tetraden, Text (10 Bilder) | Programmieren am BIS, bei Zahlenformaten |
| 1.3 | 198-208 | 441 | Anschlusszellen: wie ein Programm die Bausteine findet (zentrales Prinzip) | Programmieren am BIS, vor jedem Baustein-Aufruf |
| 1.4 | 210-214 | 76 | Abgrenzung zu Interpreter und Assembler | Überblick |
| 1.5 | 217-252 | 381 | Minimalprogramm: Aufgabe und Überblick | Programmieren am BIS |
| 1.5.1 | 254-483 | 3061 | Kleines Eingabeprogramm (KEP) auf Spur 0, Voraussetzung des BIS | Programmieren am BIS |
| 1.5.2 | 485-734 | 3778 | BIS-Minimalprogramm: Eingaberegeln, Kennzeichen K₁ und K₂ (Tabellen 2 und 3), Verhalten bei der Eingabe | Programmieren am BIS |
| 1.5.2.1 | 736-790 | 894 | Eingabeunterprogramme des Minimalprogramms | Programmieren am BIS |
| 1.5.2.2 | 792-829 | 369 | Ausgabeunterprogramme des Minimalprogramms (Triaden-, Adreß-, Befehlsdruck) | Programmieren am BIS |
| 1.5.2.3 | 831-877 | 605 | Programme laden | Programmieren am BIS |
| 1.5.2.4 | 879-946 | 788 | Tastenkombinationen | Programmieren am BIS |
| 1.5.2.5 | 948-1198 | 6507 | Aufbau, Belegung, Arbeitszellen und Test von `BIS-Minimalprogramm.asm` | Programmieren am BIS |
| 1.6.1 | 1201-1310 | 1672 | Übersicht der Bausteine und Speicherbedarf | Programmieren am BIS |
| 1.6.2 | 1312-1399 | 1167 | Unterprogramme des BIS: Eingabe-, Rechen-, Ausgabeunterprogramme (1.6.2.1 bis 1.6.2.3) | Programmieren am BIS |
| 1.6.2.4 | 1401-1465 | 1015 | Wirkungsweise der Rechenunterprogramme: Register R1 bis R3, Ansprungzellen, Überlauf, Rücksprungzellen; Gk- und Fk-Rechnung (Handbuch 3) | Programmieren am BIS |
| 1.6.2.5 | 1467-1506 | 970 | Wirkungsweise der Ausgabeunterprogramme: Gk-, Fk-, Tetraden-, Triadenausgabe, Parameter, „zg“ (Handbuch 4.2, 4.3) | Programmieren am BIS |
| 1.6.3 | 1508-1593 | 1461 | Ansprungzellen und Anschlussbedingungen (Tabellen 26 bis 28) | Programmieren am BIS, Adressen der Anschlusszellen |
| 1.6.4 | 1596-1650 | 986 | Benutzung der Bausteine: Anschlusszellen der Serviceprogramme (Spur 400) und der Spur 7540, Verwendung (Vergleicher), Programmeingabe mit Unterprogrammen, Zelle drucken, Bereichsausschreiben, Korrektur | Programmieren am BIS, Bedienung |
| 1.6.5 | 1652-1738 | 1355 | Serviceprogramme (Beschreibung der Quelle): Zweck, Druck von ⟨7777⟩ (D0 bis D2), Bereichsausschreiben D3 bis D5, Protokollprogramm D6/D7 mit Eingabebild und Ausdruck, Bereichsausstanzen D8, Vergleichsprogramm B0 | Programmieren am BIS, Bedienung, Testen |
| 2.1 | 1741-1758 | 217 | FIPS: notwendige Teilprogramme und benutzte Bausteine | Nachschlagen (FIPS-Programme) |
| 2.2 | 1761-1972 | 2802 | Kennzeichen K₁ des FIPS (Eingabekennzeichen und ihre Formate) | Nachschlagen (FIPS-Programme) |
| 2.3 | 1974-1990 | 294 | Externbefehle des FIPS: Überblick | Nachschlagen (FIPS-Programme) |
| 2.4 | 1992-2011 | 223 | Indexregister und Indexmodifikation | Nachschlagen (FIPS-Programme) |
| 2.5 | 2013-3057 | 12158 | Erläuterung der 53 Externbefehle des FIPS, mit Index (Code, Name, Zeilen) am Anfang | Nachschlagen (FIPS-Programme) |
| 2.6 | 3059-3274 | 1880 | Erläuterung der Unterprogramme des FIPS | Nachschlagen (FIPS-Programme) |
| 3 | 3276-3919 | 8814 | FIPS-V: eigener Pseudobefehlssatz | Nachschlagen (FIPS-V-Programme) |
| 4 | 3921-4122 | 2308 | GIPS (Gleitkomma, lückenhafte Unterlagen): 4.1 Teilprogramme, 4.2 Pseudobefehl, 4.3 Befehlsgruppen, 4.4 Beispiele | Nachschlagen (GIPS-Programme) |
| 5.1 | 4124-4231 | 824 | Externbefehle der Interpretiersysteme: allgemein | Nachschlagen |
| 5.2 | 4233-4381 | 1889 | Externbefehle des BIS (Baustein B 2.5, Eingabe mit K₁ = +) | Nachschlagen, bei Externbefehlen |
| 5.3 | 4383-4554 | 1956 | Beispiele zu Externbefehlen und Gleitkommaunterprogrammen | Nachschlagen |

**Fundstellen häufiger Fragen** (Fettabsätze und Tabellen, die in der Tabelle oben unter einer Überschrift stehen; mehrere Bereiche je Zeile sind durch Semikolon getrennt)

| Frage oder Stichwort | Zeilen | Wörter | Inhalt |
|---|---|---|---|
| Wortstellen z₀ bis z₃₂ (Nummerierung der Stellen eines Maschinenwortes) | 1765-1773 | 211 | Ein Maschinenwort hat 33 Bit z₀ bis z₃₂, elf Triaden |
| Parameter q, D, V, N, M: Wortstellen im Einsprungbefehl und im Externbefehl | 1391-1399; 4243-4254; 4371-4371 | 385 | Tabelle 25 (D, V, N im Einsprungbefehl), Lage von p₃ p₂ p₁ und q (Triade), zusammenfassende Anmerkung unter Tabelle 37 |
| Wertebereich der Parameter V, N, D, M, q | 4360-4369 | 45 | Tabelle 37 |
| Externbefehle des BIS: Code, Maschinenbefehl, Funktion (Tabellen 30 bis 36) | 4256-4356 | 848 | Transporte, Rechen-, Ausgabe-, Eingabe- und Anwahlbefehle; Befehle der Eingabe mit K₁ = + |
| Anschlusszellen 0203 bis 0211, 0220, 0222, 0224 der Kennzeichen K₁ = 3 bis 9, +, B, D | 1016-1050 | 909 | Zuordnung K₁ zur Anschlusszelle (Tabelle 10), Aufruf der Zelle mit 025 |
| Ansprungzellen 7540 bis 7575 der Rechen-, Ausgabe- und Satzeingabeprogramme (Tabelle 27) | 1543-1580 | 610 | Tabelle 27: Baustein, Programm, Ansprungzelle, Anschlussbedingung |
| Funktionen des BIS-Minimalprogramms: Ansprungadresse, Parameterversorgung, Testscript (Tabelle 28) | 1582-1601 | 377 | Tabelle 28 und Erläuterung |
| Anschlusszellen der Eingabe- und Hilfsprogramme (Tabelle 26) | 1512-1541 | 580 | Tabelle 26: Baustein, Programm, Anschlusszelle, Anschlussbedingung (Zellen 201 bis 430) |
| Register R₁, R₂, R₃ und Arbeitsbereich 7600 bis 7777 | 1158-1180 | 365 | Definitionen der Arbeitszellen, Register und des Arbeitsbereichs |
| Sperrtabelle (gesperrte Arbeitszellen), Tabelle 11, Sperrregeln | 1054-1054; 1058-1107 | 1332 | einzige Stelle mit den Adressen der gesperrten Arbeitszellen; Sperrregeln, essentielle Zellen |
| Bausteine assemblieren: --BAUSTEIN, ;#VERSCHIEBEGRENZE=07540 (Festlegung 02.12.2026) | 1056-1056 | 41 | jeder Baustein außer B 1.1 |
| Eingabe im Satz (K₁ = 8 und 9): Regeln | 698-704 | 97 | Regeln des Satzes, Satzende, Satzmarke |
| Programm laden: bitweise über das KEP oder Objektdatei über das Minimalprogramm | 844-888 | 686 | Weg 1 über das KEP, Weg 2 über das Minimalprogramm |

**Tabellenverzeichnis** (42 Tabellen; Nummer: Zeile der Beschriftung `*Tabelle n*`, die Tabelle folgt gleich danach): 1: 299 · 2: 555 · 3: 579 · 4: 724 · 5: 745 · 6: 810 · 7: 915 · 8: 981 · 9: 1000 · 10: 1023 · 11: 1058 · 12: 1113 · 13: 1122 · 14: 1184 · 15: 1209 · 16: 1223 · 17: 1237 · 18: 1252 · 19: 1268 · 20: 1286 · 21: 1320 · 22: 1342 · 23: 1353 · 24: 1372 · 25: 1393 · 26: 1519 · 27: 1545 · 28: 1584 · 29: 4175 · 30: 4258 · 31: 4269 · 32: 4283 · 33: 4299 · 34: 4319 · 35: 4333 · 36: 4346 · 37: 4360 · 38: 4391 · 39: 4430 · 40: 4443 · 41: 4500 · 42: 4522

## 1 Bausteininterpretiersystem BIS

### 1.1 Beschreibung des BIS

- **Wesen:** Das vollständige Bausteininterpretiersystem „BIS" stellt ein **offenes Unterprogrammsystem** dar. Es enthält alle Routinen für
  - Ein- und Ausgabe von Dezimalzahlen,
  - Multiplikation und Division von Festkomma- und Gleitkommazahlen,
  - Addition und Subtraktion von Gleitkommazahlen,
  - eine Reihe von Serviceprogrammen.
- **Zeitoptimal:** Alle Bausteine sind so aufgebaut, dass sie zeitoptimal arbeiten.
- **Länge:** Ein Baustein umfasst zwischen 67₈ und 377₈ Speicherplätzen.
- **Rechengeschwindigkeit:** Bei der für Kleinrechner relativ hohen Rechengeschwindigkeit ist der Zeitaufwand für die Abarbeitung
  der Bausteine, z. B. gegenüber der Ein- bzw. Ausgabe, gering.
- **Zusammenstellung und Ablage:** Das BIS ist so konzipiert, dass mit einigen Einschränkungen die einzelnen Bausteine nach Bedarf
  zusammengestellt und auf beliebigen Bereichen der Magnettrommel abgespeichert werden können. Dabei ist gewährleistet, dass alle
  Bausteine trotz frei wählbarer Abspeicherung unter **festen Adressen** erreichbar sind. Das erleichtert dem Programmierer die
  Arbeit: Er braucht die Abspeicheradressen nicht zu kennen.
- **Herausgeber:** Das BIS wird vom VEB Kombinat Zentronik zur Verfügung gestellt.
- **Gruppen:** Das BIS besteht aus einer Reihe von Bausteinen, die in vier Gruppen eingeteilt werden können:
  Eingabebausteine, Rechenbausteine, Ausgabebausteine, Serviceprogramme.
- **Zahlenarten:** Das System gestattet, sowohl mit Festkommazahlen als auch mit Gleitkommazahlen zu arbeiten.
- **Programmierung:** Die praktische Programmierung erfolgt in der Maschinensprache.
- **Einsatz:** Es eignet sich grundsätzlich für die Bearbeitung wissenschaftlich-technischer, mathematischer und mit
  Einschränkungen auch ökonomischer Probleme.
- **Interpretation der Zahlen:** Sowohl die Ein- und Ausgabe von Zahlen als auch die Interpretation des Inhalts der Maschinenworte
  werden durch das jeweils zur Anwendung kommende Interpretiersystem bestimmt, das die entsprechenden Routinen enthalten muss.

Anmerkung (Einordnung): Die Bausteine sind die Vorläufer dessen, was spätere Rechner als Betriebssystem bereitstellen. Der Rechner
C 8205 selbst kennt nur die fest verdrahtete Eingabe eines Zeichens; alles Weitere (Worte einlesen, Dezimalzahlen wandeln,
Multiplikation, Division, Gleitkomma, Ausgabe) leisten Programme aus dem BIS. Die Gleitkomma- und die Tetradendarstellung sind
daher Konventionen des BIS.

### 1.2 Datenformate der Interpretiersysteme

Das BIS ist auf keine Zahlendarstellung beschränkt: Es verarbeitet Maschinenwort-Festkomma, FIPS-Festkomma, FIPS-V-Festkomma (das
variable Festkommaformat), Gleitkomma und Text.

Alle Formate sind im Vergleich nur in `C8205-Interpreter-Datenstruktur_und_Verarbeitungseinheiten.md`, Abschnitt „Übersicht der
Zahlendarstellungen“, beschrieben; dort stehen auch die externe Gleitkommadarstellung und die Tetradendarstellung. Die Quelle bezeichnet
die FIPS-Festkommazahl als „Festkommazahl, Komma hinten“ (K. h.). Welche Formate die Kennzeichen K₁ einlesen, zeigt die Tabelle in Abschnitt 1.5.2 „Eingabekennzeichen K₁ und K₂“; die Zahlenbereiche der Eingabe stehen in Abschnitt 1.5.2 „K₁ = 3 bis 9“.

Die Abbildungen Z1 bis Z9 zeigen die Formate auf den 33 Bit des Maschinenworts (Stelle z₀ links, z₃₂ rechts; Vorzeichen orange, Ziffern und Wertstellen blau, Exponent grün, nicht benutzte Stellen grau schraffiert, das gedachte Komma ein schwarzer Strich; im Beispielwort ist eine 1 ein ausgefülltes Feld, darunter stehen die Oktalziffern). Es sind dieselben Abbildungen wie in `C8205-Interpreter-Datenstruktur_und_Verarbeitungseinheiten.md`; die Erläuterungen zu jedem Format stehen dort.

![Zahlenformate auf den 33 Bit](../../markdown-dateien/abbildungen/C8205-Abb-Format_Uebersicht.png)

*Abbildung Z1: Die Zahlen- und Datenformate im Vergleich auf den 33 Bit des Maschinenworts.*

![Maschinenwort-Festkomma](../../markdown-dateien/abbildungen/C8205-Abb-Format_MW_Festkomma.png)

*Abbildung Z2: Maschinenwort-Festkomma, ganze Zahl (Komma hinter z₃₂); Beispiele 302 und −14.*

![FIPS-Festkomma, ganze Zahl](../../markdown-dateien/abbildungen/C8205-Abb-Format_FIPS_Festkomma_ganz.png)

*Abbildung Z3: FIPS-Festkomma, ganze Zahl (Komma hinter z₃₁, z₃₂ frei, Wort = 2 · Wert); Beispiele 302 und −14.*

![FIPS-V, Normalwort](../../markdown-dateien/abbildungen/C8205-Abb-Format_FIPSV_Normalwort.png)

*Abbildung Z4: FIPS-V, Normalwort: Vorzeichen in z₀, Betrag in z₁ bis z₃₂ (Betragsdarstellung); Beispiele +302 und −14.*

![FIPS-V, Miniwort und Füllwort](../../markdown-dateien/abbildungen/C8205-Abb-Format_FIPSV_Miniwort.png)

*Abbildung Z5: FIPS-V, Miniwort (z₁₃ bis z₃₂) und Füllwort (z₁ bis z₁₂) in einer Zelle; Beispiele M = +1000 sowie F = 100 mit M = −5.*

![FIPS-V, Doppelwort](../../markdown-dateien/abbildungen/C8205-Abb-Format_FIPSV_Doppelwort.png)

*Abbildung Z6: FIPS-V, Doppelwort aus zwei aufeinanderfolgenden Zellen (Normalwort und Füllwort · 2³²), 44 Bit Betrag; Beispiele +10¹¹ und −10¹².*

Bei der Dezimaleingabe liegen Füllwort, Miniwort und Normalwort im Pseudoakkumulator AC (Zellen 7607, 7612 und 7610) hintereinander; Abbildung Z10 zeigt sie nicht bitweise, sondern in Halbworten (jede Zelle = oberes Füllwort-Halbwort und unteres Miniwort-Halbwort): Vorzeichen in z₀ von 7607, Füllwort im oberen Halbwort von 7612 (höherwertige Bit), Normalwort in 7610 (beide Halbworte), Miniwort im unteren Halbwort von 7610. Normalwort und Füllwort zusammen sind das Doppelwort (44 Bit). Die Lage ist aus „Dezimalzahlen“ und Abb. 2 der Quelle abgeleitet;
die Verwendung des unteren Halbworts von 7612 beschreibt die Quelle nicht.

![Pseudoakkumulator AC](../../markdown-dateien/abbildungen/C8205-Abb-Format_Pseudoakkumulator.png)

*Abbildung Z10: Pseudoakkumulator AC (7607, 7612, 7610) in Halbwort-Einteilung: Vorzeichen, Füllwort, Normalwort und Miniwort; darüber zum Vergleich eine Hauptspeicherzelle.*

![Gleitkomma, intern](../../markdown-dateien/abbildungen/C8205-Abb-Format_Gleitkomma_intern.png)

*Abbildung Z7: Gleitkomma, intern: Vorzeichen, Exponent e′ = e + 32 und normalisierte Mantisse; Beispiele +16 und −16.*

![Tetradendarstellung](../../markdown-dateien/abbildungen/C8205-Abb-Format_Tetraden.png)

*Abbildung Z8: Tetradendarstellung: acht Dezimalziffern linksbündig; Beispiel 28136905.*

![Text, FIPS](../../markdown-dateien/abbildungen/C8205-Abb-Format_Text_FIPS.png)

*Abbildung Z9: Text, FIPS: fünf Schlüsselnummern zu je 6 Bit; Beispiel D4a (Wort 03724570421).*

**Textdarstellung** (Abschnitt 1.4 der Quelle)

Für die Darstellung eines alphanumerischen Zeichens werden intern 6 Bits benötigt. Jedem Zeichen ist eine ganz bestimmte Bitkombination zugeordnet. In einem Wort können 5 alphanumerische Zeichen entsprechend der Abb. 3 der Quelle (unten als Tabelle) gespeichert werden.

Eine numerische Eingabedarstellung der alphanumerischen Zeichen ergibt sich, wenn man die 6 Bits eines Zeichens zu zwei Oktalziffern (Triaden) zusammenfaßt. Diese Zuordnung ist in der Tabelle 1 angegeben (siehe Anmerkung unten).

Die 5 in einem Wort speicherbaren alphanumerischen Zeichen können in der Triadenschreibweise zusammengefaßt werden (Abb. 3 der Quelle). Die Entschlüsselung geschieht durch ein spezielles Ausgabeprogramm. Der Aufruf dieses Programmes kann durch einen entsprechenden Externbefehl erfolgen (S₁S₂ = 24, Textausgabe).

Eine alphanumerische Eingabe ist im vorliegenden Standardsystem nicht enthalten. Sie kann über ein Zusatzprogramm realisiert werden.

| Stelle | 1. Z. | 2. Z. | 3. Z. | 4. Z. | 5. Z. |
|---|---|---|---|---|---|
| Triadenstellen (t₁₀ beliebig) | t₉ t₈ | t₇ t₆ | t₅ t₄ | t₃ t₂ | t₁ t₀ |
| Dual | 011 111 | 010 100 | 101 111 | 000 100 | 010 001 |
| Oktal | 37 | 24 | 57 | 04 | 21 |
| Zeichen | GB | D | KB | 4 | a |

*Abb. 3 der Quelle als Tabelle: Beispielwort mit den Zeichen GB D KB 4 a (Oktalwort 03724570421, vgl. Abbildung Z9).*

Anmerkung (Lesehilfe, nicht Wortlaut der Quelle): Im Bild der Quelle trägt die Spalte der 4. Z. die Beschriftung „t₈“ und „t₂“; gemeint ist t₃ und t₂ (Zählung der Triaden von t₀ rechts bis t₁₀ links, vgl. 2.2).

Anmerkung (Abgleich, nicht Wortlaut der Quelle): Die Tabelle 1 der Quelle ist hier nicht wiederholt. Sie stimmt für alle 51 Zeilen (Zeichen und Oktalpaar) mit den Eingabeadressen der Tabelle 1 in `C8205-Interpreter-Kodetabellen.md` (Abschnitt 1.4 dort) überein; maßgeblich ist diese Datei.

### 1.3 Anschlusszellen: wie ein Programm die Bausteine findet

Anmerkung (zentrales Prinzip des BIS, steht so nicht im Wortlaut der Quelle):

- **Ausgangslage:** Ein eigenständiges Programm (Standalone-Programm, einfaches Testprogramm) braucht nur seinen Assemblercode. Im Praxiseinsatz werden dagegen zuerst ein oder mehrere Programme, die Bausteine, über das Minimalprogramm geladen und zuletzt das eigentliche, zum Beispiel zu testende Programm. Jeder Baustein liefert bestimmte Programmfunktionen, die aufeinander abgestimmt sind; das zu testende Programm benötigt diese Funktionen. Die Bausteine dürfen in gewissen Grenzen frei im Speicher liegen.
- **Das Problem:** Das Programm kann nicht wissen, wo ein Baustein im Speicher liegt, und braucht doch die Einsprungstelle seiner Unterprogramme.
- **Die Lösung, die Anschlusszellen:** Für jede Funktion, die ein Baustein anbietet, gibt es eine Zelle mit **fester, dauerhaft definierter Adresse**, die Anschlusszelle (beim Aufruf durch ein Programm auch Ansprungzelle genannt). Die Adressen stehen in Abschnitt 1.6.3 „Eingabe- und Hilfsprogramme“ (Anschlusszellen 201 bis 430), in „Rechen-, Ausgabe- und Satzeingabeprogramme“ (Ansprungzellen 7540 bis 7575) und für die Unterprogramme des Minimalprogramms selbst in „Funktionen des Minimalprogramms“. Sie sind auch für Bausteine festgelegt, die noch nicht programmiert sind.
- **Pflicht des Bausteins:** Beim Laden schreibt der Baustein in seine Anschlusszelle einen **unbedingten Sprung auf den Beginn seines Unterprogramms** (`000 <UP-Beginn>`; Festlegung des Inhabers, 05.12.2026; bis dahin stand dort ein Aufruf `025 <UP-Beginn>`). Das Minimalprogramm ruft die Anschlusszelle selbst mit `025 <Anschlusszelle>` auf: im AC steht das Rückkehrwort, mit dem der Baustein eintritt; er sichert es und führt am Ende ins Minimalprogramm zurück (bei K₁ = 3 bis 9 und + wird der AC als Wort gespeichert, bei B und D nicht), dann folgt das nächste Kennzeichen. Mehr braucht er nicht zu tun.
- **Aufruf:** Das Programm springt die Anschlusszelle mit Rückkehrabsicht an (`025 <Anschlusszelle>`) und landet über den eingetragenen Sprung im Unterprogramm, ohne zu wissen, wo der Baustein liegt. Aufrufer kann auch das Minimalprogramm sein (Kennzeichen K₁, siehe Abschnitt 1.6.3 „Eingabe- und Hilfsprogramme“).
- **Baustein nicht geladen:** Wird ein Baustein nicht benötigt oder nicht geladen, ist seine Anschlusszelle **undefiniert**. Das muß der Bediener des Rechners koordinieren: Er lädt alle Bausteine, deren Funktionen das Programm aufruft. Das Programm prüft das nicht.
- **Minimalprogramm:** Es liegt fest und braucht keinen Eintrag. Seine sechs Ansprungzellen sind 0276, 0100 und 0053 (Triaden-, Adreß- und Befehlsdruck, Zellen nach der Quelle; in `BIS-Minimalprogramm.asm` steht bei 0276 ein unbedingter Sprung `000 et`, bei 0100 und 0053 beginnt das Unterprogramm selbst) sowie 0262, 0263 und 0316 (Eingabe eines Wortes mit Kennzeichen, Eingabe eines Programmstückes, Adresseneingabe; bei 0262 steht `000 up2`, bei 0316 `000 adr_eingab`, bei 0263 beginnt UP-LPR selbst). Die Zelle 0001 (Sprung zum Druck von BZ und AC) ist kein Unterprogrammaufruf, sondern wird über die Tastenfolge angesprungen.

### 1.4 Abgrenzung zu Interpreter und Assembler

Der Interpreter kennt das BIS nicht: Das BIS ist Anwendungs-Software auf dem C 8205 und kein Teil der simulierten Hardware.
Der Assembler kennt das BIS (er erzeugt Objektcode für die Eingabe mit Kennzeichen über das Minimalprogramm und mit `--ABSPR` den binären Lochstreifen für das KEP), ist aber ein eigenes Teilprojekt. Anmerkung (Folgerung, nicht aus der Quelle): Es ließe sich als Programm, etwa als Trommeldatei eines Tests,
im Interpreter ausführen.


### 1.5 Minimalprogramm

**Aufgabe.** Da beim C 8205 nur die Eingabe **eines Zeichens** fest verdrahtet ist, sind zur Eingabe von Worten (Befehle, Zahlen
oder Adressen) Leseprogramme erforderlich. Das Minimalprogramm enthält solche Routinen bzw. stellt den Anschluss zu anderen
Bausteinen des BIS her. Mit Hilfe des Minimalprogramms werden **Adressen und Programme** eingegeben. Die Darstellung dieser
Informationen erfolgt mit wenigen Ausnahmen im **Oktalsystem**.

**Abgrenzung der Eingabearten.** Bei der Eingabe wird unterschieden zwischen
- der Eingabe von **Adressen, Befehlen und Konstanten**, die mit den einzugebenden Programmen in Verbindung stehen, und
- zu verarbeitenden **Daten** (im Allgemeinen Dezimalzahlen).

Das Minimalprogramm steuert nur die Eingabe von Befehlen, Adressen und Konstanten. Die Eingabe von zu verarbeitenden Daten
erfolgt über die Anwenderprogramme durch spezielle Eingabebausteine.

**Umfang und Bestandteile.** Das Minimalprogramm (MP) bildet den Grundbaustein des BIS und belegt die Speicherplätze 0–337.
Anmerkung: Da Zahlenangaben im Projekt oktal gelesen werden, sind das 0000 … 0337, genau die Bahnen 0 bis 6 (7 · 32 = 224 Zellen);
Spur 0 gehört dazu. Zum MP gehören neben anderen Programmen das Kleine Eingabeprogramm und ein Programm für die Eingabe mit
Kennzeichen. Das Programm für die Eingabe mit Kennzeichen besteht aus einer Reihe von Eingabeunterprogrammen. Auf Spur 0 liegt das
Kleine Eingabeprogramm (KEP).

**Bezeichnung.** Das Minimalprogramm als Ganzes ist der Baustein B 1.1. Dieses Dokument beschreibt die Ausführung für 8-Kanal-Lochstreifen (R 300-Code).

**Welche Kennzeichen das MP selbst verarbeitet.** Von den als erstes Kennzeichen definierten Zeichen verarbeitet das MP nur K₁ = 0, 1, 2
sowie K₁ = „ZR" und K₁ = „/". Es enthält also nur Leseprogramme für abzuspeichernde und für sofort auszuführende Maschinenworte, für
Hilfsadressen sowie für die Zeichen „ZR" und „Schrägstrich (/)". Für alle übrigen zugelassenen Kennzeichen (K₁ = 3 bis 9, +, B, D, „:"
und BM) enthält das MP lediglich Anschlussbedingungen für die diesen Kennzeichen entsprechenden Eingabeprogramme. Soll z. B. eine
Dezimalzahl mit K₁ = 3 eingegeben werden, muss vorher das Leseprogramm für Dezimalzahlen abgespeichert werden. Wird als erstes
Kennzeichen ein nicht als K₁ definiertes Zeichen eingegeben, geht das MP zur Eingabe eines neuen K₁ über.

Die vom MP verarbeiteten Kennzeichen K₁ im Überblick:

- K₁ = 0: Eingabe von Triaden und Befehlen
- K₁ = 1: Eingabe von Sofortbefehlen
- K₁ = 2: Eingabe von Hilfsadressen
- K₁ = „ZR" (Zwischenraum): Löschen
- K₁ = „/" (Schrägstrich): Lochbandschlußzeichen

#### 1.5.1 Das kleine Eingabeprogramm (KEP): Voraussetzung des BIS

- **Lage:** Das KEP befindet sich auf Spur 0 der Trommel und belegt die Adressen 0000₈ … 0037₈ (die 32 Zellen der Spur 0). Es wird über
  den Speicherplatz 0002 angesprungen.
- **Zweck:** Es ermöglicht die Eingabe leistungsstaerkerer Programme als bitweise notierte und abgelochte Programme. Ohne dieses
  Programm wäre die Eingabe nur mit technischen Mitteln unter großem Aufwand möglich. 
- **Schutz:** Das KEP sollte durch Sperrung der Spur 0 grundsätzlich gegen Überschreiben geschützt sein (Bahnsperrenschalter; bei
  Hauptschalter EIN ist Spur 0 immer gesperrt). Die Eingabe des KEP selbst ist bei vollständig gelöschtem Speicher nur über eine
  Hilfstastatur möglich (dafür dient die Serviceeinheit).
- **Systemunabhängig:** Es ist systemunabhängig und kann daher von allen Systemen gleichermaßen verwendet werden.
- **Zeichenvorrat:** Das KEP verarbeitet nur die Ziffern „0" und „1", die Zeichen Punkt „.", Doppelpunkt „:" und Zwischenraum „ZR" (ZR, ZWR und Zwischenraum bezeichnen dasselbe Zeichen, die Leertaste).
  Alle Wörter müssen demzufolge dual dargestellt sein. Anmerkung: Die Vorlage nennt hier zusätzlich das Komma „,"; das ist
  ein Fehler der Vorlage und gilt nicht. Es gibt **kein Eingabekennzeichen**, und eine **Adressenänderung ist
  nicht möglich**.
- **Eingabe von Worten:** Alle Wörter müssen entsprechend ihrer internen dualen Darstellung durch Kombinationen von „0" und „1"
  eingegeben werden; es kann mit dem ersten von Null verschiedenen Bit begonnen werden. Das Wort wird im Akkumulator aufgebaut.
  Als Schlusszeichen dienen Punkt und Doppelpunkt, der Zwischenraum dient zur Korrektur.
- **Wirkung der Schlusszeichen:** Das Schlusszeichen „:" speichert die im Akkumulator aufgebaute Information als Befehl auf einem
  festen Speicherplatz (Aufbau des Leitbefehls) und setzt anschließend die Eingabe fort. Das Schlusszeichen „." führt den Leitbefehl
  aus; ist er kein Sprungbefehl, wird anschließend seine Adresse um eine Einheit erhöht und zur Eingabe eines neuen Zeichens
  übergegangen. Beispiel: Ist der Leitbefehl ein Transportbefehl `a₁ a₂ a₃ a₄ 240`, so wird durch den Punkt das zuvor im Akkumulator
  aufgebaute Wort nach der Zelle a₁ a₂ a₃ a₄ abgespeichert; die Erhöhung des Leitbefehls um eine Adresseneinheit gewährleistet die
  Abspeicherung in natürlicher Reihenfolge, die nur durch die Eingabe eines neuen Leitbefehls unterbrochen werden kann. Soll der im
  Akkumulator aufgebaute Befehl sofort abgearbeitet werden, müssen als Schlusszeichen „:" und „." gegeben werden.
- **Korrektur:** Mit „ZR" können Tipp- und Lochfehler korrigiert werden, solange noch kein Schlusszeichen gegeben wurde; der
  Akkumulatorinhalt wird gelöscht und das Wort kann nochmals eingegeben werden.
- **Zugehörigkeit:** Das KEP liegt auf Spur 0 und zählt zur Gesamtbelegung des Minimalprogramms (0000–0337). Es ist aber nicht Teil dessen, was geladen wird, sondern Voraussetzung des BIS: Das separat ladbare Minimalprogramm (0040–0337) wird erst mit Hilfe des KEP geladen.
- **Aufgabe im BIS:** Mit Hilfe des KEP wird das auf dem Lochband dargestellte **Minimalprogramm**, der Grundbaustein des BIS,
  eingegeben.

Der Leitbefehl des KEP liegt auf Speicherplatz 7723. Die Belegung der Zellen steht im folgenden Beispiel.

**Beispiel: Speicherbelegung des KEP (Zellen 0000 … 0037).**
Inhalt oktal (11 Ziffern: Adreßteil, dann BAZ); „R 300" und „FS" bezeichnen den Eingabecode, für den die Zelle gilt (FS = Fernschreibcode).
Zellen, die in dieser Wiedergabe fehlen (0001, 0003 bis 0013), sind in dem Beispiel nicht belegt.

Anmerkung: Die Tabelle zeigt den Zustand nach dem Laden des KEP auf die Magnettrommel, also vor dem Laden des
Minimalprogramms. Zelle 0000 enthält dann den Sprung zu 0002 (Anfang des KEP). Das BIS-Minimalprogramm hat kein Hauptprogramm; es setzt Zelle 0000 auf den Sprung `000 0263` zur Eingabe eines Programmstückes mit Kennzeichen (UP-LPR, Marke `lpr`), sein Lochstreifen enthält also diesen Sprung nach 0000. Seine Unterprogramme und Ansprungzellen stehen in Abschnitt 1.6.3 „Funktionen des Minimalprogramms“, seine Arbeitszellen in Abschnitt 1.5.2.5 „Arbeitszellen des Minimalprogramms“.
Die „Hauptprogramm“-Rolle hat die Eingabe mit Kennzeichen (Ansprung 0262/0263).
Die Zellen 0002 und 0022 bis 0024 bleiben dabei erhalten: Sie sind die Initialisierung des KEP (0022 und 0023 setzen die
Hauptleitadresse in Zelle 7724 auf `0014 000`, weil sie beim frisch geladenen KEP noch nicht gesetzt ist; 0024 setzt ⟨AC⟩ := 0 und springt zur
Eingabe).
Überschrieben wird außerdem die im KEP unbelegte Zelle 0001: Dort steht dann ein unbedingter Sprung zum Druck von BZ und AC
(Einsprung von HG M↓ E M↑ R, s. Abschnitt 1.5.2.4). Alle übrigen Zellen des KEP bleiben unverändert.

*Tabelle 1*

| Zelle | Inhalt | BAZ / Adresse | Bedeutung |
|---|---|---|---|
| 0000 | 00000002000 | 000 0002 | Sprung zum Programmanfang des KEP |
| 0002 | 00000022000 | 000 0022 | Sprung zur KEP-Initialisierung (Zelle 0022) |
| 0014 | 00007723211 | 211 7723 | ⟨AC⟩ := ⟨7723⟩ (Leitbefehl erhöhen) |
| 0015 | 00000025210 | 210 0025 | ⟨AC⟩ := ⟨AC⟩ + 1 Adresseneinheit |
| 0016 | 00007723240 | 240 7723 | ⟨7723⟩ := ⟨AC⟩ = Leitbefehl |
| 0017 | 00000030001 | 001 0030 | ⟨AC⟩ := 0, Sprung zur Eingabe |
| 0020 | 00000000000 | Konstante | „0" im R 300-Code |
| 0021 | 40000000000 | Konstante | „1" im R 300-Code |
| 0022 | 00000037211 | 211 0037 | ⟨AC⟩ := 0014 000 (Initialisierung der Hauptleitadresse) |
| 0023 | 00007724240 | 240 7724 | ⟨7724⟩ := 0014 000 (Hauptleitadresse setzen) |
| 0024 | 00000030001 | 001 0030 | „ZWR" im FS-Code, ⟨AC⟩ := 0 |
| 0025 | 00000001000 | Konstante | Adresseneinheit 1 |
| 0026 | 00000000000 | Konstante | „0" im FS-Code |
| 0027 | 40000000000 | Konstante | „1" im FS-Code (Zeile im Listing verdruckt, ergänzt) |
| 0030 | 00000020010 | 010 0020 | Eingabe-Halt für 0, 1, „:", „." und ZWR |
| 0031 | 00000030006 | 006 0030 | ⟨AC⟩ := Vzl(⟨AC⟩) (Vzl = zyklische Verschiebung links), Sprung zur Eingabe |
| 0032 | 00000030001 | 001 0030 | „ZWR" im R 300-Code, ⟨AC⟩ := 0 |
| 0033 | 00007723000 | 000 7723 | „." im R 300-Code, Sprung zur Ausführung des Leitbefehls |
| 0034 | 00007723000 | 000 7723 | „." im FS-Code |
| 0035 | 00000016000 | 000 0016 | „:" im R 300-Code, Leitbefehl speichern |
| 0036 | 00000016000 | 000 0016 | „:" im FS-Code |
| 0037 | 00000014000 | Konstante | 0014 000 |

Die Eingabeschleife (Zelle 0030) spricht die Zelle „Adreßteil ∨ Eingabeadresse" an.

Anmerkung: Die folgenden Schritte 1 bis 5 führen Weg 1 aus Abschnitt 1.5.2.3 „Laden eines Programms“ praktisch aus (KEP und
Minimalprogramm laden); danach folgt Weg 2 (Objektdatei über das Minimalprogramm).

**Schritt 1: das KEP assemblieren.** Der Quelltext des KEP (`bsp_5_18_kep.asm`) ist absolut adressiert und beginnt auf Zelle 0000.
Er wird mit dem Schalter `-t` zu einer Testdatei übersetzt, die der TEST-Interpreter laden kann:

```
$ cd Assembler
$ ./c82ass.sh -p Claude_bsp_reassemblierung/bsp_5_18_kep -s bsp_5_18_kep.asm -t ../Tests
C8205 Assembler C82aas Version 1.00-027
Projektverzeichnis: Claude_bsp_reassemblierung/bsp_5_18_kep
Benutze für -s die Datei: bsp_5_18_kep.asm

Pass 0
Verarbeite 'c82ass.makros', Erzeuge Macroersetzungen

Pass 1
Löse Literale auf

Pass 2
Löse Symbole auf nach Claude_bsp_reassemblierung/bsp_5_18_kep/bsp_5_18_kep.log und Claude_bsp_reassemblierung/bsp_5_18_kep/bsp_5_18_kep.sym
Startadresse: 0000

Pass 3
Erzeuge Kennzeichen-Befehle in Objektdatei Claude_bsp_reassemblierung/bsp_5_18_kep/bsp_5_18_kep.obj

0000: 01 0002 000    m0000: 000 m0002        ; Sprung zum Programmanfang des KEP
      20 0000 0002          equ 00002
0002: 01 0022 000    m0002: 000 m0022        ; Programmanfang
      20 0000 0014          equ 00014
0014: 00 7723 211    m0014: 211 m7723        ; <AC>:=<7723>
0015: 01 0025 210           210 m0025        ; <AC>:=<AC>+1°
0016: 00 7723 240    m0016: 240 m7723        ; <7723>:=<AC> = Leitbefehl
0017: 01 0030 001           001 m0030        ; <AC>:=0, Sprung zur Eingabe
0020: 01 0000 000           000 m0000        ; "0" Konstante im R 300-Code
0021: 00 40000000000        dw  040000000000 ; "1" Konstante im R 300-Code
0022: 01 0037 211    m0022: 211 m0037        ; <AC>:=0014 000
0023: 00 7724 240           240 d7724        ; <7724>:=0014 000
0024: 01 0030 001           001 m0030        ; "ZWR" im FS-Code, <AC>:=0
0025: 00 0001 000    m0025: 000 m0001        ; Konstante (Adresseneinheit 1°)
0026: 01 0000 000           000 m0000        ; "0" Konstante im FS-Code
0027: 00 40000000000        dw  040000000000 ; "1" Konstante im FS-Code (Zeile im Listing verdruckt, ergaenzt)
0030: 01 0020 010    m0030: 010 00020        ; E (0|1|:|.|ZWR), Eingabe-Halt
0031: 01 0030 006           006 m0030        ; <AC>:=Vzl(<AC>), Sprung zur Eingabe
0032: 01 0030 001           001 m0030        ; "ZWR" im R 300-Code, <AC>:=0
0033: 00 7723 000           000 m7723        ; "." im R 300-Code, Sprung zur Ausfuehrung des Leitbefehls
0034: 00 7723 000           000 m7723        ; "." im FS-Code
0035: 01 0016 000           000 m0016        ; ":" im R 300-Code, Leitbefehl speichern
0036: 01 0016 000           000 m0016        ; ":" im FS-Code
0037: 01 0014 000    m0037: 000 m0014        ; Konstante 0014 000

Ausgabe als Minimalprogramm-Objektdatei nach: Claude_bsp_reassemblierung/bsp_5_18_kep/bsp_5_18_kep.obj
Ausgabe der formatierten Speicherbelegung nach: Claude_bsp_reassemblierung/bsp_5_18_kep/bsp_5_18_kep.dmp
Ausgabe der Testdatei (Spalten 1,3,4,5 fuer K1=00/01) nach: ../Tests/bsp_5_18_kep.test
```

**Schritt 2: das KEP auf die Trommel laden.** Der TEST-Interpreter überträgt das KEP aus der Testdatei auf die Trommel und führt den Test
nicht aus (`--LOADONLY`). Die Testdatei trägt `#TROMMEL=LEER`: Vorher wird die Trommel geleert, auf ihr steht danach nur das KEP (Zellen 0000, 0002 und 0014 bis 0037; Zelle 0001 und alles Übrige ist 0, also auch kein Rest eines früher geladenen Minimalprogramms). Im Projektordner:

```
$ cd ..
$ python3 c8205_interp.py --MODUS=TEST Tests/bsp_5_18_kep.test --LOADONLY

=== Test bsp_5_18_kep (#PROT STUFE=2) ===
--LOADONLY: Programm aus Tests/bsp_5_18_kep.test auf die Trommel <Pfad>/Trommel/trommel.txt geladen; Test nicht ausgefuehrt
```

Das KEP steht nun auf der Spur 0 der Trommel (Adressen 0000 bis 0037). Das Ersetzen dieser Schritte 1 und 2 durch das Bearbeiten der
Trommeldatei von Hand ist ebenso möglich.

**Schritt 3: das zu ladende Programm als KEP-Lochstreifen assemblieren.** Das Minimalprogramm oder ein anderes, absolut adressiertes
Programm wird mit dem Schalter `--ABSPR` in den Ordner des Lesers 1 ausgegeben. Es entsteht ein absolut adressierter Lochstreifen im
binären R 300-Code, so wie ihn das KEP lesen kann (Dateiendung `.kep`; Aufbau siehe Abschnitt 1.5.2.3 „Laden eines Programms“ und die Assemblerdokumentation; Hinweis zum Quelltext: Für das KEP (`--ABSPR`) enthält er die drei Zeilen `;#; LEITADRESSE 00`, `beginn: 000 anfang` und `equ 02000`, jeweils mit der Kommentarzeile `;; nur für KEP` davor.
Für das BIS dürfen diese Zeilen nicht darin stehen, weil das BIS relativ zu der beim Laden eingegebenen Leitadresse lädt (Beispiel für ein Programm ab 2000: Leitadresse `212000.`, Start `102000000.`). Ausführlich: Assemblerdokumentation, Abschnitt 1.6.1a.):

```
$ cd Assembler
$ ./c82ass.sh -p Claude/BIS-Minimalprogramm -s BIS-Minimalprogramm.asm -o ../virtuelle_Geraete/Leser1 --ABSPR
$ ./c82ass.sh -p Projekt_1/namen_raten -s namen_raten.asm -o ../virtuelle_Geraete/Leser1 --ABSPR
```

Der erste Aufruf ist der Regelfall: Das Minimalprogramm ist der Grundbaustein des BIS und kommt als erstes über das KEP auf die Trommel.
Ob das Pragma `;#; LEITADRESSE 00` nötig ist, hängt von der Schreibweise des Quelltextes ab (siehe unten).
Fehlt es bei absolut geschriebenem Quelltext, läuft der Aufruf ohne Fehlermeldung durch, der Lochstreifen enthält aber falsche Adressen. Die Zeilenzahl der `.kep` unterscheidet sich mit und ohne Pragma, denn bei Kennzeichen 00 behält `--ABSPR` die führenden Nullbits der Wörter, bei
Kennzeichen 01 lässt es sie weg (eine Kontrollzahl ist keine Zahl von Zellen). Der zweite Aufruf (`namen_raten`) ist ebenfalls absolut geschrieben und trägt dasselbe Pragma mit `start` ohne Operand: Das Programm steht quasi an
der Stelle des späteren Minimalprogramms und trägt in Zelle 0000 den Sprung zu seiner Startadresse (hier 02000) ein, genau wie das Minimalprogramm.
Mit `start 02000` (ohne oder mit Pragma) fehlte Zelle 0000 im Lochstreifen (552 statt 553 Worte).
Beim BIS-Minimalprogramm setzt der Lochstreifen Zelle 0000 mit dem Sprung nach 0263 (der KEP-Sprung nach 0002 wird dadurch ersetzt); das KEP auf 0002 bis 0037 bleibt unberührt.
(nach 0002) und das KEP auf 0002 bis 0037 bleiben unberührt. Der Assembler warnt nur bei Wörtern auf den Zellen 0002 bis 0037.
Bei Pragma `LEITADRESSE 00` gibt er einen Hinweis aus („Der Quelltext gilt als absolut adressiert, es wird keine Adresse umgerechnet“), keine Warnung.
Der zweite zeigt, dass auf demselben Weg auch jedes andere absolut adressierte Programm geladen werden kann. Liegen mehrere Dateien im
Ordner des Lesers 1, rückt die nach Änderungszeit, bei Gleichstand nach Dateiname, nächste nach; für das Laden sollte deshalb nur die
gewünschte Datei dort liegen.

**Adressen und Pragma:** `--ABSPR` addiert zu jedem Wort mit Kennzeichen 01 die Ladeadresse (die Startadresse, nach
jeder `equ`-Zeile die dortige Adresse). Zwei Schreibweisen führen zu einem richtig adressierten Lochstreifen:

- **Relativ geschriebener Quelltext** (Adressen ab 0000, ohne Zelle 0000 als Sprungzelle): **kein** Pragma, `start <adresse>`.
  Das Programm wird auf `<adresse>` geladen, die Operanden werden um `<adresse>` erhöht. Für ein Programm, das über das KEP seine
  Zelle 0000 setzen soll, ist diese Schreibweise nicht geeignet (Zelle 0000 fiele aus dem Streifen).
- **Absolut geschriebener Quelltext** (Adressen stehen schon fest, z. B. `namen_raten`): Pragma `;#; LEITADRESSE 00` vor `start`,
  `start` ohne Operand. Fehlt das Pragma, wird die Blockbasis zu den schon absoluten Adressen noch einmal addiert (
  die Adressen sind dann falsch). Pragma 00 zusammen mit `start <adresse>` ungleich 0 ist falsch gemischt; der Assembler warnt (ab 1.00-028). Ein Wort auf einer Zelle 0002 bis 0037 würde das KEP überschreiben und wird gemeldet (ab 1.00-029); die Sprungzellen 0000 und 0001 sind erlaubt.

Das Laden lässt sich nachprüfen: Das Skript `testscripte/bis_ueber_kep_laden.sh` (Testdatei `Tests/BIS-laden_ueber_KEP.test`, Streifen `Lochstreifen/im_KEP-Format/BIS-Minimalprogramm/BIS-Minimalprogramm.kep`) lädt das KEP, lässt es die `.kep` von Leser 2 einlesen und beendet den Lauf mit einem Stopp-Band; ein Vergleich der Trommel mit `Tests/BIS-Minimalprogramm.test --LOADONLY` zeigt Unterschiede nur in den Zellen des KEP (Kopf des Skripts).

Auch `namen_raten` lässt sich über das KEP laden und mit `H G R` ausführen.

**Schritt 4: den GRAFIK-Interpreter starten.**

```
$ cd ..
$ ./c8205_grafik.sh --HWCHECK
```

Der Interpreter findet auf Spur 0 (0000 bis 0037) das KEP vor. Es wird am Pult über den Speicherplatz 0002 angesprungen:

```
H  G  M+  E  E  M-  K1  R
```

(`M+` = M gedrückt halten, `M-` = M loslassen, `K1` = Kanal 1, Leser 1 anwählen; Abschnitt 1.5.2.4 „Ansprung des Kleinen Eingabeprogramms“).

**Bahnsperre öffnen (nötig, sonst fehlt der Sprung auf Zelle 0000).** Der Streifen des BIS-Minimalprogramms beginnt mit dem Wort für Zelle 0000 (`240:` und `0263000.`, also `000 0263`, der Sprung zur Kennzeicheneingabe UP-LPR, Marke `lpr`). Zelle 0000 liegt auf Spur 0, und die ist durch den Bahnsperrenschalter gegen Überschreiben geschützt, solange der Hauptschalter (Kennzeichnung 0001) auf EIN steht.
Die Trommel verwirft dann dieses eine Schreiben (im Ende-Protokoll `gesperrte_schreibzugriffe: 1`); alle übrigen Worte kommen auf die Trommel, nur Zelle 0000 behält den Sprung des KEP nach 0002, und `H G R` führt nicht in das BIS. Vor dem Laden müssen die Bahnsperrenschalter also offen sein (alle sechs AUS). Im GRAFIK-Interpreter geschieht das mit dem Aufrufparameter `--BASP 000000` (sechs Ziffern in der Reihenfolge 0001, 0040, 0100, 0200, 0400, 1000; 0 = AUS). Das Pult zeigt die Schalter nicht an. Beispiel (ohne Pult-Fenster, mit Tastenfolge):

```
$ ./c8205_grafik.sh --ohne-fenster --STUMM --entwickler-tasten "H G M+ E E M- K1 R" --trommelzeit schnell --LS-LESER-TYP=FS751 --BASP 000000
```

Die Stellung wird in der Schalterdatei neben der Trommel (`Trommel/trommel.basp`, eine Zeile mit sechs Ziffern) **dauerhaft** gespeichert und gilt bei den folgenden Läufen weiter; ohne `--BASP` nimmt GRAFIK die Stellung aus dieser Datei. Der Auslieferungsstand der Datei ist `100000` (Spur 0 gesperrt). Soll das KEP nach dem Laden wieder geschützt sein, ist die Datei auf `100000` zurückzusetzen oder der nächste Lauf mit `--BASP 100000` zu starten. Der TEST-Interpreter setzt die Sperre seit 0.95-023 ebenfalls um (`--BASP`, Schreibbefehle auf gesperrte Bahnen werden verworfen und im Protokoll gezählt); `--LOADONLY` schreibt unabhängig davon.

**Schritt 5: das KEP liest den Lochstreifen.** Auf Kanal 1 liegt der binär codierte Lochstreifen mit dem Leitbefehl am Anfang (`… 240:`)
und den Programmworten (`….`). Das KEP liest den Leitbefehl, speichert ihn in der Zelle 7723 und überträgt jedes folgende Wort in die
Zelle, auf die der Leitbefehl zeigt; nach jedem Wort wird die Adresse des Leitbefehls um eine Einheit erhöht. Ein Lochbandschlußzeichen
gibt es nicht (Abschnitt 1.5.2.4 „Eingabe eines bitweise gelochten Programms“). Nach dem Lesen des Lochstreifens steht das Programm auf der Trommel; war es das Minimalprogramm, kann
damit nun mit `H G R` die Eingabe mit Kennzeichen angesprungen werden, und weitere Programme lassen sich als Objektdatei laden (Weg 2 weiter unten in diesem Abschnitt).

**Weg 2: Objektdatei über das Minimalprogramm.** Eine echte Objektdatei, wie sie der Assembler als `.obj`-Datei erzeugt, kann das
Minimalprogramm unmittelbar einlesen. Sie besteht aus Zeilen der Eingabe mit Kennzeichen (Abschnitt 1.5.2 „Eingabekennzeichen K₁ und K₂“ bis 1.5.2 „K₁ = 2“, 1.5.2.3 „Programmeingabe über das Minimalprogramm“):
Kennzeichen K₁ K₂, Adreßteil, Operationsteil, Schlußpunkt, zum Beispiel `01 0040 000.` oder `20 0000 0053.`; die Hauptleitadresse
steht als `21 …`-Zeile in der Datei oder wird vorher von Hand eingegeben. Das Minimalprogramm führt dabei die Adressenänderung
nach K₂ aus; ein relativ adressiertes Programm kann deshalb auf eine beliebige Hauptleitadresse geladen werden. Voraussetzung
ist, dass das Minimalprogramm selbst bereits auf der Trommel steht.

**Bahnsperre beim Laden eines Objektcode-Lochstreifens über das BIS-Minimalprogramm.** Jeder BIS-Objektcode-Lochstreifen (`.obj`), der **kein Baustein** ist und mit Hilfe des auf der Trommel stehenden BIS-Minimalprogramms geladen wird, wird (Festlegung des Inhabers, 06.12.2026) mit `--BASP 111111` geladen, getestet und ausgeführt; `111100` gilt nur noch für das BIS-Minimalprogramm selbst (Bänder unter 02000, also Bausteine: Ladestellung `100000`, siehe den Absatz „Bänder im BIS-Format“ unten):

```
$ ./c8205_grafik.sh <übrige Parameter> --BASP 111111
```

Die Stellung `111111` sperrt alle Zellen unter 02000 (Spuren 0000 bis 1740). Die frühere Stellung `111100` sperrte nur die Zellen 0000 bis 0377 (Bahnen 0 bis 7: Hauptschalter 0001 und Zusatzschalter 0040, 0100, 0200 EIN, 0400 und 1000 AUS) und schützte damit das KEP und das BIS-Minimalprogramm (Code in 0040 bis 0377) gegen Überschreiben durch ein falsch adressiertes Programm.
Alternativ lassen sich die Bahnsperrenschalter in der Datei `Trommel/trommel.basp` mit einem Editor auf `111111` setzen (eine Zeile, sechs Ziffern); GRAFIK übernimmt die Stellung beim Start der Trommel und behält sie bis zur nächsten Änderung.
Das Laden des BIS-Minimalprogramms selbst über das KEP braucht dagegen `--BASP 000000` (Weg 1, Schritt 4); die Stellung wird zwischen zwei GRAFIK-Starts gewechselt.

**Bänder im BIS-Format (Festlegung des Inhabers, 06.12.2026, am selben Tag ergänzt):** Jedes `.obj`-Band wird mit `--BASP 111111` getestet und ausgeführt; `111100` gilt nur noch für das BIS-Minimalprogramm selbst. Ein Band, das unter 02000 geladen wird (alle Bausteine), wird mit `--BASP 100000` geladen (nur Spur 0 gesperrt). `111111` sperrt alle Spuren 0000 bis 1740, also alle Adressen unter 02000 (Bahnen ab 02000 sind nie sperrbar); ein Band ab 02000 läuft ebenfalls unter `111111`, seine eigenen Zellen bleiben beschreibbar, ein Schreibzugriff auf eine Zelle unter 02000 wird verworfen. Ein Band ist deshalb so zu programmieren, dass es zur Laufzeit nie in eine Zelle unter 02000 schreibt; sein Hilfscode (Initialisierung, POSTCOMMAND) läuft zur Ladezeit und darf dicht am Bausteincode stehen bleiben. Umlegen mitten im Lauf ohne Neustart: `Hilfsprogramme/c8205_basp_setzen.py` (Bedien-Commander-Beschreibung, Abschnitt 7; Beispiel `Commanderablaeufe/bst2_2_nach_b25_satztest.commander`, dort bisher noch mit `111100`, auf `111111` zu ändern, sobald die Bausteine unter `111111` gezeigt sind). Alle Regeln für die Bänder im Ordner `Lochstreifen/`: Programmierhandbuch, Abschnitt 3.

#### 1.5.2 BIS-Minimalprogramm (Baustein 1.1)

Die Neuprogrammierung (Belegung, Unterprogramme, Kennzeichen, Zeichentabellen, Bahnsperre, wie programmiert) beschreibt die Datei `Aufgabenstellung_BIS-Minimalprogramm.md` im selben Ordner; Quelltext: `Assembler/Claude/BIS-Minimalprogramm/BIS-Minimalprogramm.asm` (siehe 1.5.2.5).

**Allgemeine Eingaberegeln**

- **Eingabecodes und Geräte:** Das BIS enthält Programme für die Eingabe im R 300-Code (8-Kanal-Code). Die Eingabe kann über die Tastatur, die Schreibmaschine oder die
  beiden Lochbandleser erfolgen.
- **Eingabekennzeichen:** Die Eingabeorganisation des BIS erlaubt mit Hilfe von Eingabekennzeichen die Eingabe von Worten
  unterschiedlicher Bedeutung (Befehle, Zahlen in verschiedenartiger Darstellung). Außerdem enthält das BIS Unterprogramme, die
  Zahlen eines bestimmten Typs ohne Kennzeichen einlesen (Sätze, K₁ = 8 und 9).
- **Wortmarke (WM):** Die einzugebenden Informationen werden im Allgemeinen durch eine Wortmarke abgeschlossen. Bei
  Maschinenbefehlen, Externbefehlen und Adressen wird der Punkt verwendet, bei Zahlworten kann der Punkt oder der Tabulator (Tab)
  das Wortende markieren.
  Anmerkung: Die gedruckte Originaldokumentation kann ein Tab nicht als sichtbares Zeichen
  darstellen und schreibt deshalb als Wortmarke immer den Punkt. Eine Taste gibt immer nur einen Code ein (am Bedienpult erzeugt die
  Taste WM den Tab-Code); die Software akzeptiert bei Zahlworten aber beide Codes. In diesem
  Dokument steht „." für die Wortmarke, bei Zahlworten im R 300-Code gilt Tab gleichwertig.
- **Führende Nullen** können bei Adressen, Befehlen und Zahlen im Allgemeinen weggelassen werden. Eine Ausnahme bilden die
  Externbefehle (K₁ = +).
- **Vorzeichen:** Bei der Eingabe von Zahlen in allen Darstellungen darf ein positives Vorzeichen nicht eingegeben werden. Ein
  negatives Vorzeichen kann an beliebiger Stelle, auch innerhalb der Zahl, vor der Wortmarke stehen.
- **Relative Programmierung:** Fast alle Programme werden relativ programmiert. Dadurch kann ein aufgestelltes Programm auf einen
  beliebigen Speicherbereich eingegeben werden. Man nummeriert ein Programm von der Adresse 0000 aus und markiert die Befehle, deren
  Adresse sich auf diese Anfangsadresse bezieht. Bei der Eingabe wird der Adreßteil jedes so markierten Befehls um die Adresse erhöht,
  ab der die Abspeicherung beginnt. Diese Adresse heißt beim C 8205 **Hauptleitadresse** (= 1. Leitadresse). Sie bestimmt, ab
  welcher Adresse das Programm gespeichert wird, und dient zur Adressenänderung 1. Art. Außerdem stehen acht weitere
  **Leitadressen** (2. bis 9.) zur Verfügung, die ausschließlich für die Adressenänderung 1. Art benutzt werden, z. B. als
  Anfangsadressen von Zahlenfeldern, die das Programm benötigt, und zur Parameterversorgung von Unterprogrammen.

**Bemerkungen zur Eingabe**

- **Doppelpunkt und Satzschlusszeichen (nur Satzeingabe):** Bei der Satzeingabe im R 300-Code wirkt „:“ wie die Blockmarke „BM“. Die Satzschlusszeichen
  „SM/WRZL“, „BM“ und „:“ schließen die Funktion der Wortmarke nicht ein: Vor der Satzmarke ist die Marke des letzten Wortes anzugeben.
- **Löschen:** Ein Wort und ein Satz können stets gelöscht werden, solange nicht die entsprechenden Schlusszeichen eingegeben sind. Eine Zahl, ein
  Befehl, ein Externbefehl oder eine Adresse wird mit dem Zeichen Zwischenraum „ZR“ gelöscht; ein Satz wird mit „Irrung Satz (IS)“,
  „Irrung Block (IB)“ oder dem Apostroph gelöscht. Das Irrungszeichen kann an beliebiger Stelle vor dem Schlusszeichen gegeben werden.
- **Neueingabe nach dem Löschen:** Ein gelöschter Satz beginnt immer wieder mit der ersten Zahl (auch bei K₁ = 8 und K₁ = 9). Ein Wort mit Kennzeichen wird
  dagegen mit dem ersten Kennzeichen neu eingegeben.
- **WR, GB, KB:** Im 8-Kanal-Code hat das Auftreten der Zeichen „WR“, Großbuchstaben „GB“ und Kleinbuchstaben „KB“ zwischen zwei Zahlen keine Wirkung.
  Tritt hier „ZV“ auf, so ist anschließend mit „ZR“ zu löschen.
- **ZV (Zeilenvorschub) und BM (Blockmarke):** Beide Zeichen stehen in der Kodetabelle „Tabelle 1“ (Zeilen 52 und 53, Kodetabellen 1.4). Sie haben dieselbe Eingabeadresse 072 und
  unterscheiden sich im Lochbild (ZV v u p 8 2, BM w v u 8 2) und in der Sprung-Umstellung (ZV nein, BM ja). BM ist im R 300-Code Schlusszeichen (Abschnitt 1.5.2.1 „Eingabeunterprogramme des Minimalprogramms“).

**Verhalten des BIS-Minimalprogramms bei der Eingabe** (Quelltext `BIS-Minimalprogramm.asm`, Einzelheiten Abschnitt 1.5.2.5 „Verarbeitete Kennzeichen“): Es gibt kein Hauptprogramm.
Unzulässige Zeichen als K₁ oder K₂ führen zum Sprung nach 0000 (`anfang`). ZR verwirft das gerade gelesene Wort bzw. die Adresse und gibt ein neues K₁ frei.
„Irrung Zeichen“ überspringt der Leser (Kodetabellen 1.7, Punkt 4); die davor gelesenen Ziffern bleiben. Doppelpunkt und BM sind als Zeichen nicht zugelassen. WR, GB, KB, ZV und IS gibt es auf der Bedienpulttastatur nicht; sie sind nicht vorgesehen.
Nicht umgesetzt: Satzeingabe und „IB“ (nicht in der Kodetabelle „Tabelle 1“).

###### Eingabekennzeichen K₁ und K₂

Zum Unterscheiden zwischen Adressen, Befehlen und Konstanten wurden besondere Eingabekennzeichen geschaffen. Diese Kennzeichen
K₁ und K₂ gehen jeder Eingabe über das Minimalprogramm voran. Die externe Notierung eines Befehls sieht deshalb vollständig so aus:

    K₁ K₂ a₁ a₂ a₃ a₄ BAZ

- **K₁** (erstes Kennzeichen) ist das Unterscheidungsmerkmal für die verschiedenen möglichen Arten einer Information; entsprechend
  K₁ wird das eingelesene Wort interpretiert und weiterverarbeitet. Als 1. Kennzeichen sind definiert:
  - die Ziffern 0, 1, 2, 3, 4, 5, 6, 7, 8, 9,
  - die Tastatur-Tasten B und D (nicht die SW-Tasten B und D !),
  - die Zeichen Plus (+), Zwischenraum (ZR), Schrägstrich (/), Doppelpunkt (:) und Blockmarke (BM); BM tritt nur im R 300-Lochbandcode auf.
- **K₂** (zweites Kennzeichen) kann die Werte 0 bis 9 annehmen. Bei Befehlen dient es der Adressenmodifikation 1. Art; bei K₁ = 2
  wählt es die Art der Hilfsadresse.
- Eingabekennzeichen werden **nicht abgespeichert**. Sie steuern lediglich die Eingabe. Die Übersicht aller Kennzeichen steht in der Tabelle unten.

Beschrieben sind alle Kennzeichen K₁ (Tabelle unten). Das Minimalprogramm selbst verarbeitet nur K₁ = 0, 1, 2, ZR und /; die Leseprogramme
für die übrigen Kennzeichen sind eigene Eingabebausteine und müssen vorher abgespeichert sein.

**Übersicht aller Kennzeichen K₁**:

*Tabelle 2*

| K₁ | Bedeutung | Interne Form | Externe Darstellung |
|---|---|---|---|
| 0 | Maschinenwort zur fortlaufenden Abspeicherung | Oktalwort, bis 11 Oktalziffern | `0 K₂ t₁₀ … t₀ .` (bis 11 Oktalziffern); freie Zelle: `0.` (Kurzform für `0 0 00000000000 .`, also K₂ = 0 und elf Nullen) |
| 1 | Maschinenbefehl zur sofortigen Abarbeitung | Befehl | `1 K₂ a₁ a₂ a₃ a₄ BAZ .` (= `1 K₂ t₆ … t₀ .`) |
| 2 | Adresseneingabe (K₂ = 0 Relativadresse, K₂ = 1 Hauptleitadresse, K₂ = 2 … 9 2. … 9. Leitadresse) | Adresse | `2 K₂ b₁ b₂ b₃ b₄ a₁ a₂ a₃ a₄ .` (allgemeine Form); mit b₁ … b₄ = 0: `2 K₂ a₁ a₂ a₃ a₄ .` (Kurzform) |
| 3 | Konstante als Dezimalzahl | Gleitkommazahl | `3 (-) a, b .` bzw. `3 (-) a .` |
| 4 | Konstante als Gleitkommazahl | Gleitkommazahl | `4 (-) d₁ d₂ d₃ d₄ d₅ d₆ d₇ d₈ . (-) e .` |
| 5 | Konstante als Dezimalzahl | Festkommazahl, Komma hinten (ganze Zahl) | `5 (-) d₉ d₈ d₇ d₆ d₅ d₄ d₃ d₂ d₁ d₀ .` (zehn Ziffern) |
| 6 | Konstante als Dezimalzahl, nur ganze positive | Tetradendarstellung | `6 d₇ d₆ d₅ d₄ d₃ d₂ d₁ d₀ .` |
| 7 | wie 5, höhere Lesegeschwindigkeit | wie 5 | `7 (-) d₇ d₆ d₅ d₄ d₃ d₂ d₁ d₀ .` (acht Ziffern; bei Zahlworten im R 300-Code Punkt oder Tab) |
| 8 | Dezimalzahlen im Satz (ohne Kennzeichen je Zahl) | Gleitkommazahlen | Kennzeichen nur vor dem ersten Wort (Zahlenformat wie bei K₁ = 3) |
| 9 | Dezimalzahlen im Satz (ohne Kennzeichen je Zahl) | Festkommazahlen, Komma hinten | Kennzeichen nur vor dem ersten Wort (Zahlenformat wie bei K₁ = 5) |
| + | Externbefehl (Pseudobefehl) | Internbefehl aus einer Tabelle, plus Parameter | `+ O₁ O₂ p₃ p₂ p₁ .` (bis 7 Zeichen; O₁ O₂ immer angeben; Abschnitt 1.5.2 „K₁ = +, B, D, ZR, /“, 5.1, 5.2) |
| B | Hilfsprogramm (Bedienungs- und Kontrollprogramm anspringen) | nichts wird abgespeichert | `B K₂ …`; K₂ wählt das Programm; die Programme sind in der Quelle im Abschnitt 6 beschrieben, hier nicht |
| D | Hilfsprogramm (Druck, Bereichsausschreiben, Protokollieren, Ausstanzen) | nichts wird abgespeichert | `D K₂ …` mit K₂ = 0 bis 8 (Abschnitt 1.5.2 „Hilfsprogramme D3 bis D8“) |
| ZR | Löschen | AC-Inhalt wird gelöscht | Gliederung des Lochbandes; danach neue Eingabe |
| / | Eingabe-Ende | – | steht am Ende des Lochbandes; bei eingerastetem Schalter BS bedingter Stopp |
| : | Satzschluss | – | beendet die Satzeingabe (K₁ = 8, 9) |
| BM | Blockmarke, Satzschluss | – | nur im R 300-Lochbandcode; beendet die Satzeingabe (K₁ = 8, 9) |

**Übersicht der Kennzeichen K₂:**

*Tabelle 3*

| K₂ | Bedeutung |
|---|---|
| 0 | Relativadresse bei der Adresseneingabe; bei Maschinenworten und -befehlen keine Adressenmodifikation (die angegebene Adresse ist absolut) |
| 1 | 1. Leitadresse = Hauptleitadresse; bei Maschinenworten und -befehlen Adressenmodifikation mit der 1. Leitadresse |
| 2 … 9 | 2. … 9. Leitadresse; bei Maschinenworten und -befehlen Adressenmodifikation mit der 2. … 9. Leitadresse |

K₂ = 0 bis 9 gelten sowohl bei K₁ = 0 und 1 (Adressenmodifikation des eingelesenen Wortes) als auch bei K₁ = 2 (Eingabe der
Hilfsadresse selbst).

**K₁ = 0: Eingabe eines Maschinenwortes zur fortlaufenden Abspeicherung.** Nach der Eingabe des ersten und zweiten Kennzeichens können maximal **11 Oktalziffern** t₁₀ … t₀ (z. B. ein Befehl) eingegeben
werden: `0 K₂ t₁₀ t₉ t₈ t₇ t₆ t₅ t₄ t₃ t₂ t₁ t₀ .` Nach der letzten Oktalziffer muss das Schlusszeichen Punkt „." folgen. Die Eingabe kann
mit der ersten von Null verschiedenen Ziffer beginnen. Soll in der Reihenfolge der fortlaufenden Abspeicherung eine Speicherzelle
**frei gehalten** (auf Null definiert) werden, so genügt die Darstellung `0.` (Null – Punkt): Nach der Eingabe des ersten Kennzeichens
K₁ = 0 kann sofort die Wortmarke gegeben werden.

Anmerkung: „0.“ ist umgesetzt. Es bedeutet 0000 0000 000 (kommt nur eine Null, sind die folgenden zehn Oktalziffern ebenfalls null).
K₁ = 1 oder 2 mit sofortiger Wortmarke bleibt unzulässig (Sprung nach 0000).

Die eingelesenen Oktalziffern werden ohne Konvertierung abgespeichert und, falls sie einen Internbefehl darstellen, erst später
abgearbeitet. Ob das Wort als Befehl oder als Zahl aufzufassen ist, hängt von seiner Verwendung ab; dieselbe Oktalzahl kann in einem
Programm als Befehl und als Konstante benutzt werden.

In Abhängigkeit vom zweiten Kennzeichen K₂ kann vor der Abspeicherung eine **Adressenänderung** durchgeführt werden. Sie bezieht sich
auf die Oktalstellen t₃ bis t₁₀, die damit den Adreßteil eines Maschinenwortes darstellen:
- **K₂ = 0:** Das Wort wird ohne Änderung der Oktalstellen t₃ bis t₁₀ abgespeichert. Stellt es einen Befehl dar, ist die angegebene
  Adresse absolut.
- **K₂ = 1:** Zu den Oktalstellen t₃ bis t₁₀ wird vor der Abspeicherung die Hauptleitadresse (= 1. Leitadresse) addiert.
- **K₂ = 2 … 9:** Zu den Oktalstellen t₃ bis t₁₀ wird vor der Abspeicherung die 2. … 9. Leitadresse addiert.

**K₁ = 1: Maschinenbefehl zur sofortigen Abarbeitung.** Nach Eingabe des ersten und zweiten Kennzeichens könnten bis zu 11 Oktalziffern eingegeben werden. Da das eingelesene Wort jedoch als
Befehl interpretiert wird, ist nur die Eingabe von **maximal 7 Ziffern** sinnvoll: `1 K₂ t₆ t₅ t₄ t₃ t₂ t₁ t₀ .` (= `1 K₂ a₁ a₂ a₃ a₄ BAZ .`).
Wie bei K₁ = 0 kann mit der ersten Ziffer ungleich Null begonnen werden, und nach der letzten Ziffer muss die Wortmarke Punkt
gegeben werden. Das zweite Kennzeichen K₂ hat dieselbe Bedeutung wie bei K₁ = 0.

Der Befehl (z. B. Sprungbefehl zum Start von Programmen) wird nach seiner Eingabe in einer **festen Zelle des Systems** gespeichert und
anschließend **sofort ausgeführt**. Ist der Sofortbefehl kein Sprungbefehl, geht der Rechner nach der Ausführung in den Zustand „US"
(unbedingter Stopp). Bei Betätigung der Starttaste wird die Adresse des Sofortbefehls um eins erhöht, der dadurch entstandene Befehl
sofort ausgeführt und der Rechner geht wieder in den Zustand „US". Mit der Tastenkombination „HGR" kann zur Eingabe eines neuen
ersten Kennzeichens zurückgekehrt werden. So kann z. B. durch einen Sofort-Lesebefehl der Inhalt einer Speicherzelle in den
Akkumulator gebracht und über ein Hilfsprogramm ausgegeben werden.

Anmerkung: Die „feste Zelle des Systems" ist beim KEP die Zelle 7723 (Leitbefehl). Ob das
Minimalprogramm dieselbe Zelle benutzt, sagen die vorliegenden Seiten nicht.

**K₁ = 2: Adresseneingabe (Hilfsadressen).** Die Adresseneingabe ist notwendig, um z. B. die absolute Anfangsadresse eines Programms festzulegen, die für die Abspeicherung
von Informationen verantwortlich ist. Mit Hilfe des zweiten Kennzeichens K₂ unterscheidet das Minimalprogramm, um welche Art von
Adresse es sich handelt (K₂ = 0 bis 9 sind zugelassen).

Eingegeben werden nach den beiden Kennzeichen maximal **8 Oktalziffern**, die zwei oktale Adressen darstellen:
`2 K₂ b₁ b₂ b₃ b₄ a₁ a₂ a₃ a₄ .` Führende Nullen brauchen nicht eingegeben zu werden, als Wortmarke dient der Punkt. Die 8 Oktalziffern
werden auf festen Speicherplätzen in den Oktalstellen t₃ bis t₁₀ gespeichert. Die Möglichkeit, Hilfsadressen mit 8 Ziffern einzugeben,
bietet den Vorteil, dass auch Änderungen mit den ersten vier Stellen t₁₀ t₉ t₈ t₇ einer Oktalzahl durchgeführt werden können
(vgl. K₁ = 0).

Anmerkung: Die allgemeine Form `2 K₂ b₁ b₂ b₃ b₄ a₁ a₂ a₃ a₄ .` kennt b₁ … b₄ als obere vier
Stellen. Häufig ist b₁ … b₄ = 0; dann entfallen sie als führende Nullen und die Eingabe lautet `2 K₂ a₁ a₂ a₃ a₄ .` (Kurzform, so in
der Übersichtstabelle der Quelle). Beide Darstellungen sind gleichwertig. Die Addition einer Leitadresse zu den Oktalstellen t₃ … t₁₀
erfolgt zum ganzen Maschinenwort, auch wenn b₁ … b₄ ≠ 0 ist.

Die Bedeutungen von K₂:
- **K₂ = 0, Relativadresse:** Sinnvoll ist nur die Angabe der vier Oktalziffern a₁ a₂ a₃ a₄ (`2 0 a₁ a₂ a₃ a₄ .`). Mit der
  Relativadresse kann die Abspeicherung in natürlicher Reihenfolge unterbrochen werden. Sie bewirkt einen Neuaufbau des
  Abspeicherbefehls (vgl. K₂ = 1): Die Abspeicherung wird ab der Adresse fortgesetzt, die sich aus der Summe von Hauptleit- und
  Relativadresse ergibt. Die Hauptleitadresse wird dabei nicht verändert und kann weiterhin verwendet werden. Die Relativadresse steht
  danach nicht mehr zur Verfügung.
- **K₂ = 1, Hauptleitadresse (1. Leitadresse):** Sie kann mit maximal 8 Ziffern eingegeben werden. Mit ihr wird der Abspeicherbefehl für
  die einzugebenden Worte aufgebaut. Die Speicherung beginnt bei der durch a₁ a₂ a₃ a₄ angegebenen Zelle; b₁ b₂ b₃ b₄ haben keinen
  Einfluss auf die Abspeicherung eines Wortes. Nach jeder erfolgten Eingabe eines zu speichernden Wortes wird die Adresse des
  Abspeicherbefehls um eins erhöht, sodass eine Abspeicherung in natürlicher Reihenfolge gewährleistet ist. Sie wird durch die Eingabe
  einer Relativadresse oder einer neuen Hauptleitadresse unterbrochen. Die Hauptleitadresse dient außerdem zur Adressenänderung
  1. Art: Bei einer 8-stelligen Hauptleitadresse sind bei der Eingabe von Maschinenworten Adressenänderungen nicht nur mit der
  eigentlichen Adresse eines Befehlswortes (t₆ t₅ t₄ t₃) möglich, sondern auch mit den Oktalstellen t₁₀ t₉ t₈ t₇ (vgl. K₁ = 0).
  Hauptleitadresse und Abspeicherbefehl werden in festen Zellen gespeichert; die Hauptleitadresse wird im Allgemeinen erst durch die
  Eingabe einer neuen Hauptleitadresse zerstört.
- **K₂ = 2 … 9, 2. … 9. Leitadresse:** Sie können wie die Hauptleitadresse maximal 8 Oktalziffern umfassen (`2 K₂ b₁ b₂ b₃ b₄ a₁ a₂ a₃ a₄ .`).
  Sie haben keinen Einfluss auf die laufende Speicherung von Worten und werden ausschließlich zur Adressenänderung verwendet.

###### K₁ = 3 bis 9: Konstanten und Datensätze

Die Kennzeichen K₁ = 3 … 9 dienen der Eingabesteuerung von Konstanten verschiedener Darstellungsarten. Hierbei folgt dem
Kennzeichen K₁ **kein zweites Kennzeichen**, sondern unmittelbar die jeweilige Konstante (keine Adreßrechnung). Diese Kennzeichen
verarbeitet nicht das Minimalprogramm selbst, sondern die zugehörigen Eingabebausteine.

- **K₁ = 3:** Eingabe einer Konstanten in Form einer Dezimalzahl, die intern in eine Zahl in Gleitkommadarstellung umgewandelt wird.
  Externe Darstellung: `3 (-) a, b .` bzw. `3 (-) a .`
  - Eingabezahlenbereich: |z| ≤ (1 − 10⁻⁸) · 10⁸. Nach der ersten von Null verschiedenen Ziffer dürfen höchstens noch 7 Ziffern stehen.
    Bei Zahlen mit |z| < 1 können zwischen Komma und erster von Null verschiedener Ziffer bis zu acht Nullen auftreten.
  - Die Zahl Null wird mit `3 0 .` eingegeben.
- **K₁ = 4:** Eingabe einer Zahl in Gleitkommadarstellung. Eine Gleitkommazahl umfasst maximal **14 Zeichen** (erstes Kennzeichen,
  negatives Vorzeichen der Mantisse, maximal acht Mantissenziffern, Mantissenschlusszeichen, negatives Vorzeichen des Exponenten,
  Betrag des Exponenten E, Exponentenschlusszeichen). Externe Darstellung: `4 (-) d₁ d₂ d₃ d₄ d₅ d₆ d₇ d₈ . (-) e .`
  - Ein negatives Vorzeichen des Exponenten muss vor diesem eingegeben werden.
  - Alle Gleitkommazahlen mit Ausnahme der Null sind normalisiert einzugeben, d. h. in jedem Fall muss d₁ ≠ 0 sein. Das
    Mantissenschlusszeichen kann nach der letzten Ziffer ungleich Null gegeben werden.
  - Die Null ist als `4 0 .` einzugeben. Der Eingabezahlenbereich ist wie bei K₁ = 3 |z| ≤ (1 − 10⁻⁸) · 10⁸.
- **K₁ = 5:** Eingabe einer Dezimalzahl, intern Konvertierung in eine **Festkommazahl, Komma hinten**. Es können ganze Zahlen mit
  |d| ≤ 2³¹ − 1 = 2 147 483 647 eingegeben werden. Die Eingabe umfasst maximal **13 Zeichen** (erstes Kennzeichen, negatives
  Vorzeichen, maximal 10 Dezimalziffern, Wortmarke): `5 (-) d₉ d₈ d₇ d₆ d₅ d₄ d₃ d₂ d₁ d₀ .`
  Anmerkung: Die Grenze 2³¹ − 1 bezieht sich nicht auf das Maschinenwort, sondern auf die softwareseitig
  realisierte Festkommaarithmetik des BIS.
  Anmerkung (aus der Quelle): Die Kommastellung der einzugebenden Zahl ist vom Programmierer bzw. bei der Erstellung der Daten zu
  berücksichtigen.
- **K₁ = 6:** Eingabe einer Dezimalzahl, intern Konvertierung in eine Zahl in **Tetradendarstellung**. Es können nur **ganze positive
  Zahlen** d ≤ 10⁸ − 1 eingegeben werden. Das Eingabebild umfasst maximal **10 Zeichen** (erstes Kennzeichen, maximal 8 Dezimalziffern,
  Wortmarke): `6 d₇ d₆ d₅ d₄ d₃ d₂ d₁ d₀ .` Jede Dezimalziffer wird durch eine Tetrade dargestellt und in dieser Form abgespeichert.
- **K₁ = 7:** Eingabe einer Dezimalzahl, intern Konvertierung in eine Festkommazahl, Komma hinten. Eingabezahlenbereich |d| ≤ 10⁸ − 1.
  Die Eingabe umfasst maximal **11 Zeichen** (erstes Kennzeichen, negatives Vorzeichen, maximal 8 Dezimalziffern, Wortmarke):
  `7 (-) d₇ d₆ d₅ d₄ d₃ d₂ d₁ d₀ .` Nach dem Einlesen und der Darstellung jeder Dezimalziffer durch eine Tetrade wird die Zahl in eine
  Festkommazahl, Komma hinten, konvertiert. Mit K₁ = 7 ist eine schnellere Eingabe von Festkommazahlen, Komma hinten, möglich als mit
  K₁ = 5.
- **Gemeinsame Regel für K₁ = 5, 6, 7:** Ein eventuell vorhandenes Komma wird überlesen. Die Zahl wird in jedem Falle als **ganze
  Zahl** interpretiert und in der entsprechenden Form abgespeichert.
- **K₁ = 8:** Eingabe von Dezimalzahlen im Satz (ohne Kennzeichen je Zahl; intern: Konvertierung in Gleitkommazahlen). Nach K₁ = 8
  können hintereinander Dezimalzahlen ohne erstes Kennzeichen K₁ = 3 eingelesen werden (vgl. K₁ = 3).
- **K₁ = 9:** Eingabe von Dezimalzahlen im Satz (ohne Kennzeichen je Zahl; intern: Konvertierung in Festkommazahlen, Komma hinten).
  Nach K₁ = 9 können hintereinander Dezimalzahlen ohne erstes Kennzeichen K₁ = 5 eingelesen werden (vgl. K₁ = 5).

**Regeln für die Eingabe im Satz (K₁ = 8 und 9):**
- Die einzugebenden Zahlen müssen **gleichen Typ** sein.
- Sie sind durch Punkt „." (= Wortmarke) voneinander getrennt.
- Die Abspeicherung erfolgt entsprechend der **Hauptleitadresse**, die dem Rechner vor dem ersten Kennzeichen K₁ = 8 oder 9 eingegeben
  werden muss. Sie endet mit einer Satzmarke.
- Die Satzeingabe wird im Fernschreibcode durch den Doppelpunkt (:) beendet, im R 300-Code durch Satzmarke (SM, = WRZL), Blockmarke (BM) oder Doppelpunkt (:).
- Nach der Eingabe eines dieser Zeichen ist der Rechner bereit, ein neues erstes Kennzeichen K₁ einzulesen.

**K₁ = +, B, D, ZR, /.** Das Minimalprogramm verarbeitet von diesen Kennzeichen nur ZR und / selbst; für +, B und D enthält es nur Anschlussbedingungen.

- **K₁ = + (Externbefehl):** Externbefehle sind Pseudobefehle. Sie umfassen maximal **7 Zeichen**: erstes Kennzeichen +, zwei oktale
  Ziffern O₁ O₂, maximal 3 Dezimalziffern p₁ p₂ p₃ und die Wortmarke Punkt: `+ O₁ O₂ p₃ p₂ p₁ .` Die beiden Oktalziffern müssen in
  jedem Fall angegeben werden, auch bei O₁ = 0. Bei den Parametern p₁, p₂, p₃ können führende Nullen weggelassen werden. Wird z. B. nur
  p₁ gefordert, lautet das Eingabebild `+ O₁ O₂ p₁ .` Bei der Eingabe wird der zugehörige Internbefehl aus einer Tabelle ausgesucht und
  nach Addition der Parameter p₁, p₂ und p₃ abgespeichert. Die Externbefehle mit ihren Maschinenbefehlen und Parametern stehen in Abschnitt 5.2.
- **K₁ = B, K₁ = D (Hilfsprogramme):** Mit diesen Kennzeichen werden Bedienungs- und Kontrollprogramme angesprungen. Ein zweites
  Kennzeichen unterscheidet zwischen den einzelnen Programmen. Die Beschreibung der Programme steht in einem eigenen Abschnitt der
  Quelle (nicht erfasst). Anmerkung: Die Tasten B und D am Bedienpult sind Sondertasten für den Programmbaustein-Ansprung des BIS.
- **K₁ = ZR (Löschen):** Das erste Kennzeichen ZR dient zur Gliederung des Lochbandes. Bei Eingabe von ZR wird der Inhalt des
  Akkumulators gelöscht und zu einer neuen Eingabe übergegangen. Die Verwendung von ZR beschreibt die Quelle in einem eigenen Abschnitt
  (nicht erfasst).
- **K₁ = / (Eingabe-Ende):** Dieses Zeichen steht im Allgemeinen am Ende eines Lochbandes. Bei eingerastetem Schalter „BS" geht der
  Automat in bedingten Stopp. Durch Lösen von „BS" kann die Eingabe fortgesetzt werden.

**Hilfsprogramme D3 bis D8.** Die Eingabe beginnt mit dem Kennzeichen D (Taste D der Bedienpult-Tastatur), dem zweiten Kennzeichen K₂ und den Adressen. A ist die Anfangsadresse, E die Endadresse; jede Adresse schließt mit einem Punkt.

*Tabelle 4*

| K₁ | K₂ | Information | Bedeutung | Funktion | BSt |
|---|---|---|---|---|---|
| D | 3, 4, 5 | A. E. | Bereichsausschreiben | Ausschreiben der Speicherinhalte zwischen den Adressen A und E. K₂ = 3: Befehl oder in Triaden. K₂ = 4: Gleitkommazahl, Befehl oder in Triaden. K₂ = 5: Festkommazahl, Befehl oder in Triaden. Beispiele: `D4 3100.3137.`; `D3 6054..` | K₂ = 3: 6.2; K₂ = 4: 4.2; K₂ = 5: 4.5 |
| D | 6, 7 | 0 a. b. c.<br>1<br>2<br>3 | Protokollieren | Protokollieren eines Programms ab Adresse a bis Adresse c; der Druck des AC-Inhalts nach jedem Befehl erfolgt erst ab Adresse b. Der AC-Inhalt wird gedruckt: K₂ = 6: als Gleitkommazahl oder in Triaden; K₂ = 7: als Festkommazahl oder in Triaden. Die auf K₂ folgende Ziffer bewirkt: 0: alle UP werden protokolliert; 1: UP werden nicht protokolliert; 2: BIS-UP werden nicht protokolliert; 3: alle UP, die durch den Operationsteil 025 angesprungen werden, werden nicht protokolliert. Beispiel: `D 6 2 6000.6020.6150.` | 6.1; K₂ = 6: 4.2; K₂ = 7: 4.5 |
| D | 8 | A. E. | Bereichsausstanzen | Ausstanzen der Speicherinhalte zwischen den Adressen A und E in Triaden mit K₁ = K₂ = 0 und Hauptleitadresse. Beispiel: `D 8 4200.4477.` | 4.1 |

Anmerkung (Abgleich mit Abschnitt 1.6.3 und den Seitenbildern der Quelle, Entscheidung des Inhabers vom 19.11.2026; nicht Wortlaut der Quelle): Die Angabe „4.5“ in der Spalte BSt für K₂ = 5 (D 5) und K₂ = 7 (D 7) widerspricht Abschnitt 1.6.3: D 5 und D 7 verlangen das UP „Festkommaausgabe, Variante I“, das ist B 4.4 (Ansprungzelle 7557). Maßgeblich ist B 4.4; der Wortlaut der Tabelle bleibt unverändert stehen.

Die Anschlusszellen der Hilfsprogramme (D3 bis D8 auf 403 bis 410) stehen in Abschnitt 1.6.3 „Eingabe- und Hilfsprogramme“ und 2.2.5 „Anschlusszellen der Kennzeichen K₁ = 3 bis 9, +, B und D“.

##### 1.5.2.1 Eingabeunterprogramme des Minimalprogramms

**Eingabeunterprogramme.** Bei der Eingabe mit Unterprogrammen wird von einem Hauptprogramm durch den Befehl „Sprung mit Rückkehrabsicht" zu einem Leseprogramm
gesprungen, das als Unterprogramm aufgebaut ist. Nach dem Einlesen der Information und eines die Eingabe beendenden Schlußzeichens wird
die Abarbeitung des Hauptprogrammes fortgesetzt. Die Eingabe kann über die Tastatur, das Schreibwerk oder die beiden Lochbandleser
erfolgen.

Im Minimalprogramm sind drei Eingabeprogramme enthalten, die als Unterprogramme verwendet werden können:

*Tabelle 5*

| Eingabeprogramm | Ansprungzelle |
|---|---|
| Adresseneingabe | 316 |
| Eingabe eines Wortes mit Kennzeichen | 262 |
| Eingabe eines Programmstückes | 263 |

###### Adresseneingabe

Nach dem Ansprung des Unterprogramms „Adresseneingabe" ist der Automat bereit, eine maximal achtstellige oktale
  Adreßkonstante einzulesen. Dabei kann mit der ersten Ziffer ungleich Null begonnen werden. Als Schlußzeichen muß das Zeichen Punkt „."
  eingegeben werden. Bei einer Adreßkonstante Null ist nur die Eingabe des Schlußzeichens notwendig. Die Konstante steht nach dem
  Einlesen im Akkumulator und belegt die Wortstellen z₀ bis z₂₃. Bei Verwendung dieses Eingabeunterprogrammes darf das Zeichen
  „Zwischenraum" nicht gegeben werden, da „ZR" einen Sprung zum Programm „Kennzeicheneingabe" bewirkt. In diesem Fall gibt es bei Angabe
  einer falschen Adresse keine Korrekturmöglichkeit.

###### Eingabe eines Wortes mit Kennzeichen

Bei diesem Unterprogramm erfolgt die Interpretation der einzugebenden Informationen
  entsprechend den Eingabekennzeichen K₁ und K₂. Es wird nur ein Wort in den Akkumulator eingelesen. Die Abspeicherung oder
  Weiterverarbeitung muß durch das Hauptprogramm erfolgen. Bei Eingabe einer Relativ- oder Hauptleitadresse mit 20 bzw. 21 wird nicht
  zum Hauptprogramm zurückgekehrt. Der Automat wartet dann auf die Eingabe eines neuen ersten Kennzeichens. Wird eine Leitadresse
  (2. bis 9.) eingegeben, so liest der Rechner anschließend ein weiteres Wort mit Kennzeichen ein, ehe zum Hauptprogramm zurückgekehrt
  wird.

###### Eingabe eines Programmstückes

Bei Verwendung dieses Unterprogramms wird die Regie dem im Minimalprogramm enthaltenen Programm
  für die Kennzeicheneingabe übergeben. Es können ganze Programme oder auch Datenblöcke eingegeben werden. Die Abspeicherung des
  Programmstückes erfolgt ab der durch die Hauptleitadresse angegebenen Speicherzelle. Die Hauptleitadresse kann über die Tastatur
  eingegeben werden, oder sie kann auf dem Lochband stehen.

Die Rückkehr ins Hauptprogramm ist durch Eingabe des Schlußzeichens möglich. Als Schlußzeichen werden im R 300-Code die Zeichen
Blockmarke „BM" und Doppelpunkt „:" verwendet.


Anmerkung: Die Eingabe eines Wortes mit Kennzeichen (0262) liest ein Wort und liefert es im AC; die Eingabe eines Programmstückes (0263, UP-LPR, Marke `lpr`) wiederholt das, bis das Kennzeichen `/` kommt (Abschnitt 1.5.2.5 „Die sechs Unterprogramme“). Die Unterprogramme enthalten keine Kanalanwahl: Kanal und Hauptleitadresse stellt der Aufrufer bzw. das Band ein (Bedienung `H G K1 R`, Hauptleitadresse `2 1 a₁ a₂ a₃ a₄ .`, Daten vom Lochstreifen). Aufrufe, Parameterstellen und Prüfskripte aller Unterprogramme: Abschnitt 1.6.3 „Funktionen des Minimalprogramms“.
- **Leitbefehl:** `PS` ist der mitlaufende Leitbefehl: `240` auf LA1 + RA, also auf die Zelle des nächsten Wortes; die Folgezelle `PS1` = `000 inc` zählt nach dem Speichern `RA` um 01000 weiter und baut `PS` aus `LAC` (= LA1 + 0240) und `RA` neu. `RA` ist damit nach jedem Wort aktuell. `rs0` baut `LAC` und `PS` aus `LA1` und `RA` neu (beim Eintritt, nach K₁ = 2, B und D).
- **K₁ = 0:** Das Wort (mit Adressenänderung nach K₂) wird über `PS` abgespeichert; danach wird `RA` um 01000 (eine Adresseinheit) erhöht und `PS` neu gebaut. „0.“ (K₁ = 0 und sofort die Wortmarke) speichert das Wort 0 (s. Abschnitt 1.5.2 „K₁ = 0“, Anmerkung). Die Hauptleitadresse ist Speicherort und Basis der Adressänderung K₂ = 1.
- **K₁ = 2:** K₂ = 0 setzt `RA` := Adresse (Speicherung ab Hauptleitadresse + `RA`); K₂ = 1 bis 9 setzen die Leitadressen `LA1` bis `LA9`, `LA1` ist die Hauptleitadresse; im Minimalprogramm setzt K₂ = 1 (`2 1 a .`) zusätzlich `RA` := 0 (Festlegung des Inhabers 24.11.2026), K₂ = 2 bis 9 lassen `RA` unverändert. Das gilt auch außerhalb der Programmstück-Eingabe.
- **K₁ = 1 (Sofortbefehl):** Der Befehl wird auf der Ausführungszelle `PX` ausgeführt, dahinter hält das Programm (`PX1` = `000 sx`, Stopp). Die Starttaste (R) führt den Befehl mit um 01000 erhöhter Adresse noch einmal aus und hält wieder; der Ausgang ist nur ein neuer Start mit `H G R`. Ein Sprungbefehl verlässt das Unterprogramm (so kehrt man mit einem Sofortbefehl an eine andere Stelle des Hauptprogramms zurück).
- **Abschluss einer Eingabe:** Nach der letzten Ziffer muss ein Wortende-Zeichen (Punkt, Doppelpunkt, BM oder Tab) folgen. Die Ziffernschleife prüft die Zahl der Ziffern nicht; überzählige Ziffern laufen zyklisch durch das Wort (Abschnitt 1.5.2.5 „Lage und Aufbau“).
- **Schlusszeichen:** Das Kennzeichen „/“ (Lochbandschlußzeichen) beendet UP-LPR sofort, ohne K₂ und ohne Punkt, und kehrt zum Aufrufer zurück. Doppelpunkt, BM und Tab wirken als Wortende wie der Punkt.
- **Zeichen mit besonderer Wirkung:** ZR löscht K₁, K₂ und das Wort und führt zu einem neuen K₁. Ein Komma wird überlesen. K₂ = „/“ verwirft die angefangene Eingabe und verlässt UP-LPR. `+` als K₂ wird überlesen. WR, GB, KB, ZV und IS gibt es auf der Bedienpulttastatur nicht und sind nicht enthalten.
- **Kennzeichen K₁ = 3 bis 9, +, B und D:** Das Minimalprogramm ruft sofort nach dem Lesen von K₁ die Anschlusszelle 0200 + K₁ mit `025` auf (Abschnitt 1.5.2.5 „Anschlusszellen der Kennzeichen K₁ = 3 bis 9, +, B und D“). Es liest kein K₂ und keine Ziffern; die weitere Eingabe, das Eingabeende und die Rückkehr gehören zum aufgerufenen Programm. Ein Wortende-Zeichen (Punkt, Doppelpunkt, BM, Tab) an der Stelle von K₁ speichert das Wort 0.

##### 1.5.2.2 Ausgabeunterprogramme des Minimalprogramms

Da beim C 8205 nur die Ausgabe **eines einzigen Zeichens** fest verdrahtet ist, wurden für die Ausgabe von ganzen Worten
Standardprogramme geschaffen. Dabei kann die auszugebende Information verschieden interpretiert werden.

**Ansprungzellen.** Alle Ausgabeunterprogramme sind über feste Ansprungzellen erreichbar. Außer für die im Minimalprogramm
enthaltenen Ausgabeprogramme befinden sich diese Zellen auf der Bahn 7540. Es werden die Zellen 7554 bis 7563 verwendet.

**Versorgungszelle.** Als Versorgungszelle wird bei allen Ausgabeunterprogrammen das Register R₁ benutzt. Der Aufruf des
Unterprogramms braucht nicht direkt nach der Speicherung des auszugebenden Wortes nach R₁ zu erfolgen, wenn man beachtet, daß der
Inhalt dieses Registers inzwischen nicht zerstört wird.

**Register nach der Ausgabe.** Der Inhalt des Akkumulators beim Rücksprung ist belanglos. Durch die Abarbeitung eines
Ausgabeprogrammes wird der Inhalt von R₁ nicht verändert. In den Ausgabeunterprogrammen sind keine Anwahlbefehle berücksichtigt.

**Ausgabeprogramme des Minimalprogramms.** In das Minimalprogramm sind als Unterprogramme aufgenommen (in der Quelle als häufig benutzte
Programme zum Druck von Adressen, Befehlen und Triaden bezeichnet):

*Tabelle 6*

| Ausgabeprogramm | Ansprungzelle |
|---|---|
| Triadendruck | 276 |
| Befehlsdruck | 053 |
| Adressendruck | 100 |

**Befehlsdruck** (Wortlaut sinngemäß nach der Programmieranleitung, Seitenabbild): Es werden bei diesem Druck die Wortstellen z₀ bis z₁₁ nicht
berücksichtigt, da diese für die interne Befehlsinterpretation keine Bedeutung haben. Die Befehlsadresse wird mit 4, der Operationsteil mit 3
Oktalziffern gedruckt. Zwischen dem Druck der Adresse und des Operationsteils wird ein Leerschritt ausgeführt. Beispiel: `0172 211`, `7645 442`.

Anmerkung (nicht Wortlaut der Quelle): Der zu druckende Befehl wird wie bei allen Ausgabeunterprogrammen in R₁
übergeben (nicht im AC; der Sprung mit Rückkehrabsicht belegt den AC mit dem Rückkehrbefehl). R₁ bleibt unverändert.

**Adressendruck** (Wortlaut sinngemäß nach dem Handbuch, Abschnitt 4.1.1): Gedruckt werden nur die Wortstellen z₁₂ bis z₂₃ des Maschinenwortes. Diese zwölf Dualstellen werden je drei zu einer Oktalziffer zusammengefasst und mit vier Oktalziffern ausgegeben. Beispiel: `0000` ist die kleinste, `7777` die größte mögliche Adresse.

###### Triadendruck

(Wortlaut sinngemäß nach dem Handbuch, Abschnitt 4.1.2; Ausgabe von Oktalzahlen): Das interne Wort wird als elf Oktalziffern t₁₀ t₉ … t₀ gedruckt, nach je vier Oktalziffern folgt ein Leerschritt. Beispiel: `7026 4135 071`. Ist im Maschinenwort die erste Stelle z₀ besetzt, so ist die erste gedruckte Ziffer t₁₀ ≥ 4.

##### 1.5.2.3 Programme laden

**Programmeingabe über das Minimalprogramm**

**Ansprung des Eingabeprogramms.** Das im Minimalprogramm enthaltene Eingabeprogramm für die Eingabe mit Kennzeichen kann auf
der Zelle 0000 mit Hilfe der Eingriffstasten angesprungen werden:

- (a) Schalter „H–R“ auf H drücken,
- (b) Taste G drücken,
- (c) Schalter „H–R“ auf R drücken.

Diese Folge heißt „HGR“. Nach dem Drücken von HGR wird über Zelle 0000 das Minimalprogramm angesprungen und der Rechner wartet auf die Eingabe eines ersten Kennzeichens K₁.

**Laden eines Programms: bitweise über das KEP oder Objektdatei über das Minimalprogramm.** Anmerkung: Ein Programm kann auf zwei verschiedenen Wegen auf die Trommel gelangen. Welcher Weg
möglich ist, hängt davon ab, was schon auf der Trommel steht und in welcher Form das Programm vorliegt.

**Weg 1: bitweise über das KEP.** Das Minimalprogramm steht auf einer leeren Trommel nicht zur Verfügung; es wird selbst erst mit
Hilfe des KEP geladen (Abschnitt 1.5.1). Das KEP ist deshalb die Voraussetzung des BIS. Anmerkung: Es ist
kein Bestandteil des BIS, aber dessen Voraussetzung. Weil das KEP weder Eingabekennzeichen noch Adressenänderung kennt
(Abschnitt 1.5.1), gilt für ein Programm, das über das KEP geladen werden soll:

1. **Das Programm muss absolut adressiert sein.** Jede Adresse ist die endgültige Trommeladresse. Im Assemblerquelltext heißt das:
   `start` ohne Operand und keine relativen Adressen, die erst beim Laden umgerechnet werden. Das Beispiel ist das Minimalprogramm selbst: Es ist absolut adressiert und wird mit der
   Hauptleitadresse 0 geladen.
2. **Das Programm besteht aus Leitbefehlen und aus abzuspeichernden Programmworten.** Der Leitbefehl bestimmt, wohin die folgenden
   Worte gehören (ein Transportbefehl `a₁ a₂ a₃ a₄ 240` für die fortlaufende Abspeicherung ab der Zelle a₁ a₂ a₃ a₄,
   Abschnitt 1.5.1). Ein neuer Leitbefehl ist nötig, wenn die Adressen nicht mehr fortlaufend sind. In der Quelldatei stehen
   Leitbefehle und Programmworte in Oktalschreibweise.
3. **Das KEP selbst liest nur Dualziffern.** Jede Oktalziffer wird deshalb durch ihre drei Bits ersetzt; geschrieben wird ab dem
   ersten von Null verschiedenen Bit. Der Leitbefehl endet mit „:“, jedes Programmwort mit „.“; ein Lochbandschlußzeichen gibt es
   bei der bitweisen Eingabe nicht (Abschnitt 1.5.2.4 „Eingabe eines bitweise gelochten Programms“). Beispiele:
   - Leitbefehl `0040 240` (Transport nach Zelle 0040), oktal `0040240`: Ziffernfolge `100 000 010 100 000` und das Schlußzeichen,
     also `100000010100000:`.
   - Programmwort `0001 164` (Befehl 164 mit Adreßteil 0001), oktal `00000001164`: `1001110100.`.

   Anmerkung: Diese Umsetzung nimmt der Assembler `c82ass` mit dem Schalter `--ABSPR` selbst vor. Er gibt
   das absolut adressierte Programm als Lochstreifen im binären R 300-Code aus, so wie das KEP ihn lesen kann (Leitbefehl am Anfang,
   dann die Worte; Dateiendung `.kep`), siehe Abschnitt 1.5.1, Weg 1, Schritt 3. Hinweis zum Quelltext: Für das KEP (`--ABSPR`) enthält er die drei Zeilen `;#; LEITADRESSE 00`, `beginn: 000 anfang` und `equ 02000`, jeweils mit der Kommentarzeile `;; nur für KEP` davor. Für das BIS dürfen diese Zeilen nicht darin stehen, weil das BIS relativ zu der beim Laden eingegebenen Leitadresse lädt (Beispiel für ein Programm ab 2000: Leitadresse `212000.`, Start `102000000.`). Ausführlich: Assemblerdokumentation, Abschnitt 1.6.1a.
4. **Ablauf:** KEP anspringen (Abschnitt 1.5.2.4 „Ansprung des Kleinen Eingabeprogramms“: `H G M↓ E E M↑`, Kanal anwählen, `R`), den Leitbefehl eingeben (`…:`), bei
   Eingabe über einen Lochbandleser auf „Halt“ schalten und den Kanal anwählen (Abschnitt 1.5.2.4 „Eingabe eines bitweise gelochten Programms“), dann die Worte (`….`) in der Reihenfolge
   der Adressen.

Anmerkung (Folgerung, nicht aus der Quelle): Eine Objektdatei im Kennzeichenformat (Weg 2, Abschnitt 1.5.1) ist für das KEP unbrauchbar, weil die
Kennzeichenzeilen aus Ziffern, Leerzeichen und Punkten bestehen, die das KEP als Dualziffern, Zwischenraum und Wortende liest. Aus einer solchen
Datei entstünden falsche Worte.

Anmerkung: Die praktische Ausführung von Weg 1 (Schritte 1 bis 5) und Weg 2 stehen am Ende von Abschnitt 1.5.1.

##### 1.5.2.4 Tastenkombinationen

Das Minimalprogramm ermöglicht es, mit wenigen Tastenkombinationen elementare Arbeiten am Programm auszuführen: Zellinhalte
ausdrucken, fehlerhafte Plätze korrigieren, Befehlszähler und Akkumulator ausdrucken und das Kleine Eingabeprogramm ansprechen.
Die Quelle schreibt die Tastenfolgen als Buchstabenfolgen (z. B. HGR); „H“ und „R“ stehen für die Stellungen des Schalters „H–R“.

Anmerkung (Lesehilfe, nicht Wortlaut der Quelle): In den Tastenfolgen mit M bedeutet der Pfeil ↓ „M gedrückt halten“ und ↑ „M loslassen“
(so auch in der Tastenliste zum Ansprung des KEP und in der Dokumentation des Interpreters). Die Tastenfolgen führen auf feste Einsprungzellen:
`H G R` auf Zelle 0000 (Eingabe mit Kennzeichen), `H G M↓ E M↑ R` auf Zelle 0001 (Druck von Befehlszähler und Akkumulator; dort steht ein unbedingter Sprung zum Druckprogramm) und
`H G M↓ E E M↑ R` auf Zelle 0002 (KEP). Allgemein bewirkt `H G M↓ E … E M↑ R` mit n-mal E den Sprung nach Speicherplatz n (n = 0 ohne M und E).

**Druck des Befehlszählers und Akkumulators.** Nach Programmunterbrechungen (Überlauf, Stopp usw.) ist es von Vorteil, den Befehlszählerstand und den Akkumulatorinhalt zu kennen.
Da der C 8205 hierfür keine direkte Anzeigemöglichkeit besitzt, ist im Minimalprogramm ein entsprechendes Druckprogramm enthalten.

Nach dem Ausschreiben des Befehlszählerstandes und Akkumulatorinhaltes kann die Abarbeitung des Hauptprogrammes fortgesetzt werden
(mit Ausnahme von Unterbrechungen in den Programmen „Adressendruck“, „Befehlsdruck“ und „Triadendruck“).

Vorgehen:

1. Im ersten Schritt nach der Programmunterbrechung wird mit Hilfe von HGÜE der Akkumulatorinhalt in die Zelle 7777 transportiert
   (H: Schalter H–R auf H; G: Generallöschen; Ü: Übertragstaste, stellt `7777 240` auf; E: Einzelschritt, führt den Befehl aus; Tasten s. Bedienpult).
2. Durch die Tastenkombination `H G M↓ E M↑ „SP Lösen“ R` ist anschließend das Druckprogramm anzuspringen. Vor dem Drücken von „R“ ist
   der Schalter „SP“ (einrastender Selektorschalter für den bedingten Sprung mit Rückkehrabsicht, s. Bedienpult) zu lösen.
3. Ausgegeben werden die Adresse des zuletzt abgearbeiteten Befehls und der zugehörige Akkumulatorinhalt in Triadendarstellung.
4. Danach wird die Abarbeitung des Programms fortgesetzt, oder der Automat geht in den Zustand „bedingter Stopp“, wenn der Schalter
   „BS“ eingeschaltet ist.

War der letzte im Hauptprogramm abgearbeitete Befehl ein Ausgabebefehl, so wird dieser bei Fortsetzung des Programms noch einmal ausgeführt.

Anmerkung (Lesehilfe, nicht Wortlaut der Quelle): Die Tastenfolge mit einmaligem E ist der Sprung nach Speicherplatz 1; die Ansprungzelle dieses Hilfsprogramms ist also 0001. Danach steht im Akkumulator die um 2 Einheiten erhöhte Adresse des nächsten Befehls.

**Ansprung des Kleinen Eingabeprogramms.** Das Kleine Eingabeprogramm (KEP) kann auf dem Speicherplatz 0002 angesprungen werden. Nach dem Ansprung ist manuell der
Eingabekanal anzuwählen. Die Eingabe kann über die Tastatur, die beiden Lochbandleser und die Schreibmaschine erfolgen.

Beim Ansprung des KEP sind folgende Tasten zu drücken:

*Tabelle 7*

| Schritt | Bedienung | Handhabung |
|---|---|---|
| (a) | Schalter „H–R“ | H drücken |
| (b) | Taste G | drücken |
| (c) | Taste M | gedrückt lassen |
| (d) | Taste E | zweimal anschlagen |
| (e) | Taste M | loslassen |
| (f) | K0, K1, K2 | anwählen |
| (g) | Schalter „H–R“ | R drücken |

Danach geht der Automat in den Zustand „Eingabe“ und ist zum bitweisen Einlesen über den angewählten Kanal bereit.

Anmerkung (Lesehilfe, nicht Wortlaut der Quelle): Das zweimalige E unter gehaltenem M ist der Sprung nach Speicherplatz 2. Auf 0002 beginnt das eigentliche KEP.

**Eingabe eines bitweise gelochten Programms.** Beispiel der Quelle: Das Lochband für den Baustein B 1.1 (Minimalprogramm), die Konstanteneingabespur sowie das Ansprungprogramm für
die B- und D-Programme, das bitweise gelocht ist, soll mittels KEP über Leser 1 eingegeben werden. Die angegebenen Programme belegen
die Speicherplätze 40–437. Es wird angenommen, daß der Leitbefehl nicht auf dem Lochband steht. (In der Praxis ist der Leitbefehl auf
dem Lochband enthalten.)

1. **Ansprung des KEP:** `H G M↓ E E M↑ (T) R`
2. **Aufbau des Abspeicherbefehls `40 240` als Leitbefehl** (Transport nach Zelle 40): Die interne Darstellung des Befehls ist
   `000 … … 000 100 000 010 100 000`. Beginnend mit dem ersten von Null verschiedenen Bit ist daher die Zeichenfolge
   `100 000 010 100 000 :` einzugeben. Durch das Schlußzeichen „:“ wird das im Akkumulator aufgebaute Wort zum Leitbefehl erklärt und in
   einer festen Zelle (7723) gespeichert.
3. **Eingabe über Leser 1:** Nach Eingabe des Doppelpunktes ist, um Kanal 1 anwählen zu können, auf „Halt“ zu schalten. Nach dem Drücken
   von K1 ist der Rechner bereit, das erste Wort über Leser 1 einzulesen. Nach dem Aufbau des Wortes im Akkumulator wird durch das
   Schlußzeichen Punkt „.“ der Leitbefehl `40 240` angesprungen. Er bewirkt, daß das Wort nach der Zelle 40 transportiert wird. Durch die
   anschließende Erhöhung der Adresse des Leitbefehls um eine Einheit wird die Abspeicherung des nächsten Wortes vorbereitet.

Bei der bitweisen Eingabe gibt es kein Lochbandschlußzeichen.

##### 1.5.2.5 Aufbau, Belegung, Arbeitszellen und Test

Dieser Abschnitt beschreibt das Assemblerprogramm `Assembler/Claude/BIS-Minimalprogramm/BIS-Minimalprogramm.asm`.

**Zweck.** Das BIS-Minimalprogramm ist der Grundbaustein des BIS (Baustein B 1.1, Lochband im R 300-Code). Es liest Worte mit Kennzeichen (K₁ K₂ Ziffern Wortende)
von einem angewählten Leser und legt sie ab Hauptleitadresse plus Relativadresse auf der Trommel ab. Es setzt die Hilfsadressen (Relativadresse RA,
Leitadressen LA1 bis LA9), führt Sofortbefehle aus und verteilt die Kennzeichen K₁ = 3 bis 9, +, B und D über feste Anschlusszellen an die
Eingabebausteine, die erst später geladen werden. Zusätzlich stellt es drei Druckunterprogramme und eine Adreßeingabe bereit.
Es hat kein Hauptprogramm: Kanal und Aufruf stellt der Aufrufer ein. Das Programm wurde am 28. bis 30.11.2026 vollständig neu geschrieben
(Quelltext `Assembler/Claude/BIS-Minimalprogramm/BIS-Minimalprogramm.asm`, Zeichenfestlegungen in Abschnitt 11 der `Bausteininterpretiersystem BIS/markdown-dateien/Aufgabenstellung_BIS-Minimalprogramm.md`, die auch die Anforderungen des Inhabers enthält: Speicherbereiche, Anschlusszellen, Verhalten der Eingabe, Bahnsperre, Messlatte);
Das Programm enthält keine Testanweisungen, die Tests (a bis l) liegen in `Assembler/Claude/BIS-Minimalprogramm_Test/`.

**Lage und Aufbau**

- **Code:** vollständig im Bereich 0040 bis 0377 (224 Zellen; Stand 30.11.2026: 223 belegt, frei 0360). Der Bereich gilt als Festwertbereich (read only); das Programm schreibt dort nie.
  Einzige Ausnahme sind die zehn Anschlusszellen der Kennzeichen (Abschnitt 1.5.2.5 „Anschlusszellen der Kennzeichen K₁ = 3 bis 9, +, B und D“), in die ein Baustein seinen Aufruf einträgt.
  Die Zellen liegen nach Sektoren optimiert (Nachspielmodell der Trommelzeit, `testscripte/bis_platzierung.py`), nicht nach Aufgaben geordnet; die Adresse jeder Zelle steht in der `.sym`.
- **Bahnsperre:** Alle Tests des Minimalprogramms müssen mit den Bahnsperrenschaltern BASP = 111100 bestanden werden; beim Laden gilt dagegen BASP = 000000, erst beim Starten 111100 (Aufgabenstellung Abschnitt 8; Laden mit GRAFIK und `--BASP`: Abschnitt 1.5.1). Im TEST-Modus wirkt BASP seit 0.95-023 (`--BASP=111100`); die Einhaltung von 0040 bis 0377 ist bisher durch die statische Prüfung der Speicherbefehle belegt: das Minimalprogramm schreibt zur Laufzeit nur Zellen aus 7600 bis 7777.
- **Zelle 0000:** `000 0263` (Sprung nach 0263, UP-LPR). Die Zellen 0001 bis 0037 sind freigehalten (Spur 0 gehört dem KEP). Die KEP-Konstanten dürfen lesend benutzt werden von 0014 bis 0037, Schreiben ist nicht zulässig (Aufgabenstellung Abschnitt 0); gelesen werden nur die KEP-Zellen 0020 (0), 0025 (01000) und 0037 (014000). Ein Druck von BZ und AC ist nicht enthalten.
- **Zeichentabelle** `tab` auf 0300 bis 0375 (Eingabeadresse = 0300 + Zeichencode): Die Eingabebefehle `111 tab` (K₁, K₂) und `016 tab` (Ziffernschleife) lesen ein Zeichen und addieren den Tabellenwert; Zeichen mit Sprungumstellung (ZR, `.`, `:`, BM, Tab, Komma) springen dagegen auf die Tabellenzelle und führen dort einen Befehl aus (ZR und Komma einen Sprung, die vier Wortende-Zeichen `006 k1h`).
  Die Werte der Ziffern 0 bis 7 sind d · 2²⁸ (die Ziffernschleife braucht dann keine Rechenbefehle); die Werte für 8, 9, `+`, B, D und `/` sind so gewählt, dass `616 nz_14` den Versatz 010, 011, 020, 022, 024 und 021 (mal 01000) liefert, also K₁ · 01000 für die Anschlusszelle 0200 + K₁. Die Werte von `+`, B, D und `/` haben Bit 32 gesetzt (negativ).
- **Ziffernschleife** `zs1` bis `zs3` (Eintritt der Adreßeingabe und nach K₂ ≠ 0: `eing` mit `341 wort`, das den AC löscht und V3 setzt): Das Wort bleibt im AC. Je Ziffer drei Befehle: `016 tab` (Zeichen lesen, Tabellenwert zum AC addieren, 1 Bit zyklisch links drehen; bei einem Sprungzeichen nur die Drehung) und zwei Sprungbefehle `006` (je 1 Bit links drehen); zusammen 3 Bit je Ziffer. Die Schleife prüft kein Zeichen (Festlegung des Inhabers 01.12.2026: kein Überlesen von `+` und `/`, keine Prüfung auf B, D, 8, 9). Das Wortende (Tabellenzellen 0315, 0333, 0372, 0375: `006 k1h`) dreht ein letztes Mal um 1 Bit und springt über `k1h`; zusammen mit der Drehung des Eingabebefehls steht die letzte Ziffer dann auf den Stellen t0. Die Zellen liegen nach Sektoren optimiert, nicht hintereinander (`eing`, `zs1` und `zs2` hintereinander, `zs3` einzeln).
  Sie prüft nicht: überzählige Ziffern laufen zyklisch durch das Wort. Ein Komma in den Ziffern wird über die Tabellenzelle 0373 (`kodisp`) erkannt: `016 tab` hat den AC bei dem Sprungzeichen um 1 Bit zu weit gedreht, `kodisp` dreht ihn mit zweimal `616 nz_16` um 32 Bit links (= 1 Bit zurück) und verzweigt dann nach dem Vergleicher; die Phase (K₁, K₂, Ziffern) steht im Vergleicher (V1, V2, V3).
- **Speichern** über den mitlaufenden Leitbefehl `PS` (`240` auf LA1 + RA, also auf das nächste Wort) mit der Folgezelle `PS1` = `000 inc`: nach dem Speichern zählt `inc` die Relativadresse `RA` um 01000 weiter und baut `PS` aus `LAC` (= LA1 + 0240) und `RA` neu (Umbau G, 30.11.2026). `RA` ist deshalb nach jedem Wort aktuell.
- **Unterprogrammaufruf der Anschlusszellen:** `210 c_az` bildet aus K₁ · 01000 den Befehl `025 (0200 + K₁)` (`c_az` = Befehlswort `025` mit Adresse 0200, Zelle 0345); er wird auf `PA` (K₁ = 3 bis 9, `+`) oder `PB` (B, D, `/`) ausgeführt und ruft die Anschlusszelle 0200 + K₁ auf, in der der Sprung des Bausteins steht; die Folgezellen `PA1` und `PB1` nehmen die Rückkehr auf (`000 pa_ret`, `000 rs0`).

**Start über Zelle 0000.** Der Start (zum Beispiel `H G R`) führt über 0000 nach 0263 in das Unterprogramm UP-LPR (Marke `lpr`): Es werden Wörter mit Kennzeichen fortlaufend gelesen und verarbeitet (Sofortbefehl, z. B. `1 0 2000 000 .`, Speichern, Anschlusszellen); `/` beendet es. Der leere AC nach G dient als Rückkehrwort (Sprung nach 0000).
Eine Schleife über mehrere Worte entsteht auch beim Aufruf von UP-LPR (0263) aus einem Programm. Die Rückkehr bei `/` springt auf die beim Eintritt im AC
stehende Adresse (bei `025` die Folgeadresse des Aufrufers). Beim Start von der Pultbedienung ist dieser Wert nicht festgelegt; dieser Fall ist nicht geprüft.
Anmerkung: Das Ansprungverfahren mit Taste K1 und Leseraufruf `H K1 R` nach `HGR` aus Abschnitt 1.5.2.3 „Programmeingabe über das Minimalprogramm“ gilt unverändert; der Test ruft UP-LPR aus einem Testhauptprogramm auf.

**Die sechs Unterprogramme**

*Tabelle 8*

| Anschlusszelle | Unterprogramm | Übergabe | Wirkung |
|---|---|---|---|
| 0262 | Wort mit Kennzeichen (`up2`) | Kanal vorher angewählt; Aufruf `025 0262` | Liest ein Wort K₁ K₂ Ziffern Wortende und liefert es im AC (Wort plus K₂-te Leitadresse); bei K₁ = 0 wird das Wort nicht gespeichert. Ein Wort ohne Ziffern (`0.`) liefert 0. Rückkehr über `rueck_w` bei K₁ = 0 oder `/` (bei `/` ist der AC undefiniert). Kennzeichen K₁ = 1, 2, 3 bis 9, +, B, D laufen wie in UP-LPR. Ein Baustein darf 0262 aufrufen, ohne die Rückkehr von UP-LPR zu zerstören (eigene Rückkehrzelle `rueck_w`). 0262 wird nie rekursiv aufgerufen: Ein Baustein darf 0262 nur aufrufen, solange kein Aufruf von 0262 aussteht (0262 nicht gerade selbst aktiv; Festlegung des Inhabers, 30.11.2026). |
| 0263 | UP-LPR (`lpr`) | Kanal angewählt, RA und LA gesetzt (vom Aufrufer oder mit K₁ = 2 vom Band); Aufruf `025 0263` | Programmstückeingabe: Wörter lesen und nach K₁ verarbeiten (Tabelle 9); Worte mit K₁ = 0 werden fortlaufend ab LA1 + RA gespeichert. Endet bei K₁ = `/` mit Rücksprung hinter den Aufruf. Nicht rekursiv: ein Aufruf von 0263 aus einem Baustein zerstört `rueck_kz`. |
| 0316 | Adreßeingabe (`adr_eingab`) | Aufruf `025 0316`; Leser angewählt; ohne K₁ und K₂ | Liest die Oktalziffern 0 bis 7 bis zum Wortende (bis 8 Ziffern). Ergebnis im AC: Adresse mal 01000; ein Wortende-Zeichen ohne Ziffern liefert 0. ZR verwirft nur die bisher gelesenen Ziffern. Komma, `+` und `/` sind hier nicht zulässig. |
| 0276 | Triadendruck (`et`) | Wort in R1 (7773), Schreibwerk als Kanal K2 angewählt | Druckt alle 11 Oktalziffern in Gruppen zu 4 (`0765 4321 065`). R1 bleibt unverändert. |
| 0100 | Adreßdruck | wie 0276 | Druckt die Ziffern 5 bis 8 des Wortes (Adressfeld, 4 Ziffern, `4567`). |
| 0053 | Befehlsdruck | wie 0276 | Druckt die Ziffern 5 bis 11 des Wortes (7 Ziffern, in Gruppen 4 und 3, `0765 432`). |

Die Druckunterprogramme sind eine Musterschleife (Vorlage: `Assembler/Claude/BIS-Druck_Entwurf/`): Jede Aktion nimmt ein Bit des Ablaufmusters `pm` (Bit 32 zuerst; 1 = Ziffer, 0 = Blank; Ende bei `pm` = 0). Für eine Ziffer wird die Arbeitskopie `pw` um 3 Bit gedreht (`616 nz_3`), die unterste Triade herausgelöst und daraus der Ausgabebefehl `030 <Zeichencode>` gebildet (Ziffer 1 bis 7: Code d, Ziffer 0: Code 16 = 020);
er wird auf `ex` ausgeführt, die Folgezelle `ex1` = `000 step` führt in die Schleife zurück. Ein Blank gibt `dz $zr` aus. Adreß- und Befehlsdruck drehen das Wort vorher um 12 Bit, der Triadendruck nicht. Es gibt keine Ausgabetabelle.
Die Anschlusszellen 0053, 0100 und 0276 liegen fest; die Druckcodes selbst dürfen verlegt werden. Ausnahme nach dem Quelltext (Stand 05.12.2026): Bei 0053 und 0100 beginnt das Unterprogramm in der Anschlusszelle (`240 pr`), die Zellen 0053 bis 0055 und 0100 bis 0102 gehören mit zum festen Teil (0055 = `000 ab`, 0102 = `ab`); nur bei 0276 steht ein Sprung (`000 et`).

**Verarbeitete Kennzeichen.** Nach dem Lesen von K₁ (`011 tab`, dann `616 nz_14`: K₁ · 01000) verzweigt das Minimalprogramm: K₁ = 0 (der häufigste Fall) geht sofort zu K₂ (`k2x`); K₁ = 1 und 2 setzen vorher das Sprungziel des Wortendes (`k1h` := `hb0` + K₁) und lesen dann K₂;
K₁ ≥ 3 (3 bis 9, +, B, D und `/`) springt ohne K₂ und ohne Ziffern nach `anschl`. K₂ ist 0 bis 9, `/` oder Wortende; `+` wird als K₂ überlesen. Ein Komma wird in jeder Phase überlesen (Tabellenzelle 0373, `kodisp`). Die Wortende-Zeichen sind `.`, `:`, BM und Tab; alle vier wirken wie der Punkt.
Die vollständigen Tabellen aller Zeichen je Abteilung (K₁, K₂, Ziffern, Adreßeingabe) mit Status (F = festgelegt, A = Annahme) stehen in Abschnitt 11 (11.1 bis 11.4) der `Bausteininterpretiersystem BIS/markdown-dateien/Aufgabenstellung_BIS-Minimalprogramm.md`.

*Tabelle 9*

| K₁ | Bedeutung | Wirkung im Minimalprogramm |
|---|---|---|
| 0 | Maschinenwort zur fortlaufenden Abspeicherung | K₂ = 0: Wort unverändert; K₂ = 1 bis 9: plus K₂-te Leitadresse (Adressmodifikation). Speichern über `PS` auf LA1 + RA, danach RA + 01000 (`inc`). Ein Wortende ohne Ziffern (`0.`) speichert 0. |
| 1 | Sofortbefehl | Das Wort wird wie bei K₁ = 0 gebildet, aber nicht gespeichert, sondern auf `PX` ausgeführt; dahinter hält das Programm (`PX1` = `000 sx`, Stopp). Der Start (R) führt den Befehl mit um 01000 erhöhter Adresse noch einmal aus und hält wieder; der Ausgang ist nur ein neuer Start mit `H G R`. Ein Sprungbefehl verlässt das Unterprogramm (der Rücksprung von UP-LPR wird ignoriert). |
| 2 | Hilfsadresse | Nicht speichern. Wort mal 01000 nach `RA` (K₂ = 0), nach `LA1` (K₂ = 1, zugleich `RA` := 0) oder nach `LA2` bis `LA9` (K₂ = 2 bis 9); danach baut `rs0` den Leitbefehl neu. Höchstens 8 Ziffern, ungeprüft. |
| 3 bis 9, + | Eingabebausteine | Aufruf der Anschlusszelle 0200 + K₁ (Abschnitt 1.5.2.5 „Anschlusszellen der Kennzeichen K₁ = 3 bis 9, +, B und D“); nach der Rückkehr wird der AC als Wort gespeichert, RA + 01000. |
| B, D | Hilfsprogramme, Pultprogramme | Aufruf der Anschlusszelle 0222 bzw. 0224; nach der Rückkehr wird nichts gespeichert, der Leitbefehl wird neu gebaut (`rs0`). |
| `/` | Lochbandschlußzeichen | Endet sofort, ohne K₂, ohne Punkt und ohne Speichern: Rücksprung des Aufrufers von UP-LPR (die Zelle 0221 enthält `000 ende_c`). Als K₂ verwirft `/` die angefangene Eingabe und verlässt UP-LPR ebenso. |
| ZR | Zwischenraum | Löscht K₁, K₂ und das Wort; die Eingabe beginnt wieder bei K₁ (Tabellenzelle 0312, Sprung über `zr_c`). |
| , | Komma | Wird überlesen. |
| . : BM Tab | Wortende ohne Kennzeichen | Als K₁ oder K₂ gelesen: das Wort 0 wird gespeichert (wie `0.`). |

In den Ziffern prüft die Eingabe nicht (Festlegung des Inhabers 11.11.2026): `+`, `/`, B, D, 8 und 9 haben dort keine festgelegte Wirkung, die Schleife addiert ihren Tabellenwert zum Wort. Dagegen wird `+` als K₂ überlesen (Festlegung des Inhabers 30.11.2026) und `/` ist als K₁ und als K₂ wirksam; ZR und Komma wirken in jeder Phase, auch in den Ziffern. Die Ziffern 8 und 9 sind in der Ziffernschleife unzulässig. Alle anderen Zeichen sind in der jeweiligen Abteilung nicht zulässig und werden nicht geprüft.

**Anschlusszellen der Kennzeichen K₁ = 3 bis 9, +, B und D.** Nach dem Lesen von K₁ ≥ 3 (`616 nz_14` ergibt K₁ · 01000, `330 c_3000`, `150 anschl`) bildet das Minimalprogramm in `anschl` mit `210 c_az` aus K₁ · 01000 den Befehl `025 (0200 + K₁)` (`c_az` = Wort 0200025, also `025` mit Adresse 0200, auf Zelle 0345) und führt ihn aus: Es ruft die Anschlusszelle 0200 + K₁ selbst auf. (Bis 04.12.2026 las `251 0200` den Inhalt der Anschlusszelle und führte ihn aus; ein Baustein trug deshalb `025 <UP-Beginn>` ein.)
Bei K₁ = 3 bis 9 und + geschieht das auf der Ausführungszelle `PA`; das Rückkehrwort des Aufrufs führt auf die Folgezelle `PA1` = `000 pa_ret`: der AC (Ergebnis des Bausteins) wird gemerkt, die Nullzellen und ZR werden neu belegt, der AC wird als Wort über `PS` gespeichert (RA + 01000), dann folgt das nächste Kennzeichen.
Bei K₁ = B, D und `/` (K₁ · 01000 ≥ 021000) geschieht dasselbe auf `PB`; `PB1` = `000 rs0` führt ohne Speichern zum nächsten Kennzeichen (`rs0` setzt Nullzellen, ZR und den Leitbefehl neu). Die Zelle 0221 für `/` enthält `000 ende_c` und beendet UP-LPR; sie wird wie die anderen aufgerufen, das Rückkehrwort im AC bleibt unbenutzt.
K₂, Ziffern, Eingabeende und Rückkehr gehören zum aufgerufenen Programm; das Minimalprogramm merkt nichts davon. In jeder der zehn Anschlusszellen steht nach dem Laden `.STOP <eigene Adresse>` (`020 aaaa`; bis 04.12.2026 `dbn 1`, Inhalt 0): Fehlt der Baustein, hält das Minimalprogramm beim Aufruf in der Zelle (`BZ` = Adresse + 1, im AC das Rückkehrwort `000 PA1` beziehungsweise `000 PB1`).
Ein Baustein trägt dort `000 <Beginn seines Unterprogramms>` ein, einen unbedingten Sprung und kein `025`; ein Aufruf `025` in der Zelle gäbe dem Baustein die Rückkehr in die Folgezelle der Anschlusszelle statt nach `PA1` oder `PB1`.
Ein Baustein darf die essentiellen Zellen (Abschnitt 1.5.2.5 „Essentielle Zellen“) nicht ändern; alle anderen Arbeitszellen darf er verändern, denn jeder Eintritt belegt sie neu.

*Tabelle 10*

| K₁ | Anschlusszelle | Baustein (nach Abschnitt 1.6.3 „Eingabe- und Hilfsprogramme“) |
|---|---|---|
| 3 | 0203 | B 2.1 Dezimalzahl, Umwandlung in Gleitkommazahl |
| 4 | 0204 | B 2.1 Gleitkommazahl |
| 5 | 0205 | B 2.2 Dezimalzahl, Umwandlung in Festkommazahl, Komma hinten |
| 6 | 0206 | B 2.3 Dezimalzahl bis 8 Ziffern, Umwandlung in Tetraden |
| 7 | 0207 | B 2.3 Dezimalzahl bis 8 Ziffern, Umwandlung in Festkommazahl |
| 8 | 0210 | B 2.1 Dezimalzahlen im Satz, Gleitkommazahlen |
| 9 | 0211 | B 2.2 Dezimalzahlen im Satz, Festkommazahlen |
| + (Code 020) | 0220 | B 2.5 Externbefehle |
| B (Code 022) | 0222 | Hilfsprogramme; die Zelle ergibt sich aus 0200 + 022 (die Quelle nennt für B0 bis B7 die Zellen 430 bis 437, siehe Anmerkung unter der Tabelle) |
| D (Code 024) | 0224 | Taste D der Bedienpult-Tastatur: Bedienungs- und Kontrollprogramme (die Kombinationen D3 bis D8 liegen nach der Quelle auf 403 bis 410) |

Anmerkung (nach der Quelle „Anschlußzellen“):
- **Automatisches Versorgen.** Beim Abspeichern eines Eingabebausteins B 2.1, B 2.2, B 2.3 oder B 2.5 werden die zugehörigen Anschlußzellen automatisch versorgt, wenn die Anfangsadresse vor dem Einlesen
  nicht nur als Hauptleitadresse, sondern auch als 2. Leitadresse eingegeben wird. Beispiel der Quelle für einen Baustein ab Zelle 1500: `21 1500.` und `22 1500.` vor dem Lochband.
  Die 2. Leitadresse bewirkt, dass die Anschlußzellen mit einem Sprung zum Leseprogramm gefüllt werden; so stehen nach dem Einlesen von B 2.2 in den Zellen 205 und 211 Sprünge zu den Leseprogrammen für eine Dezimalzahl und für einen Satz von Dezimalzahlen.
- **Ablauf bei einem Eingabebaustein (Beispiel K₁ = 5).** Dazu muss neben dem Minimalprogramm der Baustein B 2.2 abgespeichert sein. K₁ = 5 bewirkt einen Sprung zum Eingabeprogramm für Dezimalzahlen in B 2.2.
  Nach dem Einlesen der Zahl kehrt dieses Programm zum Minimalprogramm zurück, das die Zahl abspeichert und mit einem neuen ersten Kennzeichen weiterliest. Dem Minimalprogramm muss dafür mitgeteilt werden, wohin der Baustein abgespeichert wird (siehe Automatisches Versorgen).
  `BIS-Minimalprogramm.asm` (Änderung 17.11.2026, Festlegung des Inhabers) liest nach K₁ = 3 bis 9, +, B und D weder K₂ noch Ziffern, sondern springt sofort auf die Anschlusszelle; das angesprungene Programm übernimmt die weitere Eingabe und das Eingabeende und springt danach selbst zur Kennzeicheneingabe zurück. Wie es das tut, ist nicht Sache des Minimalprogramms.
- **Spur 0200 bis 0237.** Voraussetzung ist, dass diese Spur beim Einlesen eines Bausteins nicht gesperrt ist (Bedienungsanleitung). Alle zehn Anschlußzellen des Minimalprogramms (0203 bis 0211, 0220, 0222, 0224) liegen in dieser Spur;
  der Festwertbereich 0040 bis 0377 (Abschnitt 1.5.2.5 „Lage und Aufbau“) ist für sie also vorher freizugeben.
- **Serviceprogramme.** B 6.1, B 6.2, B 6.3 und B 4.1 werden nicht über 0200 + K₁ angeschlossen, sondern über das Ansprungprogramm für die B- und D-Programme (Zellen 0400 bis 0437), das ihre Anschlußzellen enthält:
  D3 bis D5 auf 403 bis 405 (B 6.2), D6 und D7 auf 406 und 407 (B 6.1), D8 auf 410 (B 4.1), B0 auf 430 (B 6.3). Die Kombinationen B1 bis B7 (431 bis 437) werden im BIS nicht verwendet; der Benutzer kann dort Sprungbefehle zu häufig benötigten Programmen eintragen.
  Das Programm `BIS-Minimalprogramm.asm` belegt den Bereich 0400 bis 0437 nicht und enthält dieses Ansprungprogramm nicht.
- **K₁ = B.** Die Quelle wählt das Serviceprogramm bei B über K₂ (B0 bis B7 auf 430 bis 437). Die Zelle 0222 für K₁ = B ergibt sich aus 0200 + Zeichencode.

**Arbeitszellen.** Alle Arbeitszellen liegen im Arbeitsbereich 7600 bis 7777. Das Minimalprogramm belegt 34 einzelne Zellen (Tabelle 11), liest R₁ (nur gelesen) und braucht die Nullspur in verkürzter Form (Festlegung des Inhabers, 29.11.2026; Absatz „Verkürzte Nullspur“ unten); die 16 übrigen Zellen der Spur 7640 bis 7677 sind frei für Arbeitszellen des Minimalprogramms. Der Quelltext legt die Zellen mit `abs` fest. Ihre Lage ist das Ergebnis der Platzierung (`testscripte/bis_platzierung.py`, angewendet mit `bis_platzierung_anwenden.py`) und ändert sich mit jeder Neuplatzierung.

**Tabelle 11 ist die Sperrtabelle und die einzige Stelle der Dokumentation, die Adressen der Arbeitszellen des Minimalprogramms nennt** (Festlegung des Inhabers, 01.12.2026). Alle anderen Texte nennen nur die Namen (`PS`, `RA`, `LA1` …); die Adresse steht hier oder in der `.sym`. Wer die Lage ändert, ändert nur diese Tabelle (Stand: Lage von Checkpoint 094 (Platzierung `bis_platzierung.py` BG-014, Seed 41), Entwicklungsstand 4 des Minimalprogramms, 02.12.2026; die Zeilen stammen aus der `.sym`). Die Spalte „Gesperrt für Bausteine“ ist die Sperrliste.

**Assemblieren der Bausteine (Festlegung des Inhabers, 02.12.2026):** Alle Bausteine außer B 1.1 werden immer mit `;#VERSCHIEBEGRENZE=07540` im Quelltext und mit `--BAUSTEIN` (Sperrlistenprüfung gegen diese Tabelle) assembliert; die Warnung „Arbeitsbereich“ des Assemblers beginnt dann bei 07540 (ab c82ass 1.04-023). Einzelheiten: Assemblerdokumentation 3.1g.5.

*Tabelle 11*

| Zelle | Name | Verwendung | Benutzt von | Gesperrt für Bausteine |
|---|---|---|---|---|
| 7643 | `k1h` | Sprungziel des Wortendes (Wert von `kzz`; `000 hb0` + K₁ · 01000 bei K₁ = 1, 2; in der Adreßeingabe `000 aend`) | Wortende | – |
| 7650 | `adr_rs` | Rückkehrbefehl der Adreßeingabe 0316 | Adreßeingabe | – |
| 7702 | `kzz` | Wortende bei K₁ = 0: `000 h0` in UP-LPR (speichern über `PS`), `000 ew0` im Aufruf 0262 (nur den AC liefern) | Wortanfang | – |
| 7704 | `PB` | Ausführungszelle der Anschlusszelle K₁ = B, D, `/` und des Speicherbefehls bei K₁ = 2 | K₁ = B, D, `/`, 2 | – |
| 7705 | `PB1` | Folgezelle von `PB`: `000 rs0` (nichts speichern) | K₁ = B, D, `/`, 2 | **ja** (essentiell) |
| 7710 | `ende_c` | Ziel von `/` (`000 rueck_kz` in UP-LPR, `000 ew0` im Aufruf 0262) | `/` | – |
| 7715 | `rueck_kz` | Rückkehrbefehl von UP-LPR (0263), zur Laufzeit `000 <Rückkehradresse>`; ein Sprung auf die Zelle beendet das UP | Programmstückeingabe | **ja** (essentiell) |
| 7717 | `RA` | Relativadresse (Adresse · 01000); nach jedem gespeicherten Wort + 01000; liegt auf LA1 − 1 | Speichern, K₁ = 2 | **ja** (essentiell) |
| 7720 | `LA1` | 1. Leitadresse (Wert = Adresse mal 01000); LA1 ist die Hauptleitadresse | K₁ = 0, 1, 2 | **ja** (essentiell) |
| 7721 | `LA2` | 2. Leitadresse (Wert = Adresse mal 01000) | K₁ = 0, 1, 2 | **ja** (essentiell) |
| 7722 | `LA3` | 3. Leitadresse (Wert = Adresse mal 01000) | K₁ = 0, 1, 2 | **ja** (essentiell) |
| 7723 | `LA4` | 4. Leitadresse (Wert = Adresse mal 01000) | K₁ = 0, 1, 2 | **ja** (essentiell) |
| 7724 | `LA5` | 5. Leitadresse (Wert = Adresse mal 01000) | K₁ = 0, 1, 2 | **ja** (essentiell) |
| 7725 | `LA6` | 6. Leitadresse (Wert = Adresse mal 01000) | K₁ = 0, 1, 2 | **ja** (essentiell) |
| 7726 | `LA7` | 7. Leitadresse (Wert = Adresse mal 01000) | K₁ = 0, 1, 2 | **ja** (essentiell) |
| 7727 | `LA8` | 8. Leitadresse (Wert = Adresse mal 01000) | K₁ = 0, 1, 2 | **ja** (essentiell) |
| 7730 | `LA9` | 9. Leitadresse (Wert = Adresse mal 01000) | K₁ = 0, 1, 2 | **ja** (essentiell) |
| 7733 | `pr` | Rückkehrwort der Druckunterprogramme | Druck | – |
| 7734 | `k2adr` | (RA-Adresse + K₂) · 01000: Adresse von `LAk` im Adressfeld (K₂ = 0 oder fehlend: `RA`); je Wort neu belegt | K₂, K₁ = 2 | – |
| 7740 | `PS` | Leitbefehl `240` auf LA1 + RA (nächstes Wort) | Speichern | **ja** (essentiell) |
| 7741 | `PS1` | Folgezelle von `PS`: `000 inc` (RA + 01000, PS neu) | Speichern | **ja** (essentiell) |
| 7742 | `zr_c` | Sprungziel von ZR (`000 k1`; in der Adreßeingabe `001 eing`); `rs0` und `pa_ret` setzen es neu | ZR | – |
| 7743 | `pm` | Ablaufmuster der Druckschleife (Bit 32 zuerst: 1 = Ziffer, 0 = Blank; Ende bei 0) | Druck | – |
| 7747 | `PA` | Ausführungszelle der Anschlusszelle K₁ = 3 bis 9 und `+` | K₁ = 3 bis 9, `+` | – |
| 7750 | `PA1` | Folgezelle von `PA`: `000 pa_ret` (AC speichern, nächstes Kennzeichen) | K₁ = 3 bis 9, `+` | **ja** (essentiell) |
| 7753 | `pw` | Arbeitskopie des Wortes im Druck (wird gedreht) | Druck | – |
| 7754 | `wort` | Zwischenablage des AC: `ew0` (Wort im Aufruf 0262), `h2` und `h2t` (Adresse bei K₁ = 2), `pa_ret` (Ergebnis eines Bausteins); `eing` löscht sie (`341 wort`, dabei AC := 0 und V3). Die Ziffernschleife benutzt sie nicht: das Wort bleibt dort im AC | Aufruf 0262, K₁ = 2, Anschlusszellen, `eing` | – |
| 7755 | `PX` | Ausführungszelle des Sofortbefehls (K₁ = 1) | K₁ = 1 | – |
| 7756 | `PX1` | Folgezelle von `PX`: `000 sx` (Stopp) | K₁ = 1 | **ja** (essentiell) |
| 7761 | `lak` | Wert der K₂-ten Leitadresse (0 bei K₂ = 0 oder fehlendem K₂); `k1` löscht sie bei jedem Wortanfang | Wortende | – |
| 7762 | `LAC` | LA1 + 0240 (Leitbefehl ohne RA); `rs0` baut sie neu | Speichern | **ja** (essentiell) |
| 7763 | `rueck_w` | Rückkehrbefehl des Aufrufs 0262 (eigene Zelle: ein Baustein darf 0262 aufrufen, ohne die Rückkehr von UP-LPR zu zerstören) | Aufruf 0262 | – |
| 7765 | `ex` | Ausführungszelle des Ausgabebefehls | Druck | – |
| 7766 | `ex1` | Folgezelle von `ex`: `000 step` (Rücksprung in die Druckschleife) | Druck | – |

Die Nullspur (verkürzt) liegt auf der Spur 7640 bis 7677: Die 16 Nullzellen der Lagen 16 bis 31 (7644 bis 7646, 7652 bis 7654, 7660 bis 7663, 7667 bis 7671, 7675 bis 7677; die Lage ist durch die Spur festgelegt, nicht durch die Platzierung) enthalten 0; auf ihnen liegen die Operanden der Verschiebungen `616` (`nz_3`, `nz_9`, `nz_12`, `nz_14`) und des Löschbefehls `641` (`nz_16`; Adressen in der `.sym`). Das Minimalprogramm löscht sie vor Gebrauch mit `641 nz_16`; Bausteine löschen die ganze Spur selbst (z. B. mit `441`) und sind durch sie nicht gesperrt.

**Sperrregeln** (Festlegung des Inhabers, 01.12.2026):

- **Das Minimalprogramm selbst ist frei, alle Arbeitszellen neu zu belegen.** Es hat keine Sperrliste; die Lage in Tabelle 11 ist das Ergebnis der Platzierung, nicht ihre Vorgabe. Eine Neuplatzierung ändert Tabelle 11 und sonst nichts.
- **Bausteine dürfen alle Arbeitszellen benutzen außer den gesperrten (Spalte „Gesperrt für Bausteine“), insbesondere 7777 und R₁ bis R₃.** Die übrigen Zellen der Tabelle 11 belegt das Minimalprogramm bei jedem Eintritt neu (`init`, `rs0`, `pa_ret`); ein Baustein darf sie verändern. Die Rechenbausteine zerstören nach der Quelle R₁ bis R₃.
- Die Bausteine haben keine festen Ersatzzellen: Eine Arbeitszelle eines Bausteins ist jede nicht gesperrte Zelle des Arbeitsbereichs (Einzelzellen nicht auf den Spuren 7600 und 7640), oder eine Zelle im Baustein selbst.

R₂ und R₃ benutzt das Minimalprogramm nicht, R₁ nur lesend (Übergabezelle der Druckunterprogramme). R₄ ist die Leitadresse der Satzeingabe der Bausteine (Externbefehl `+04.`, Tabelle 14); sie ist eine eigene Zelle und fällt nicht mit `LA9` zusammen (Festlegung des Inhabers, 01.12.2026: `LA9` darf von R₄ wegziehen). Nach dem Verlassen des BIS (UP-LPR endet bei `/`) ist der Wert der Arbeitszellen undefiniert, außer `RA` und `LA1` bis `LA9`: sie bleiben für den nächsten Aufruf erhalten.

**Essentielle Zellen** (Stand 01.12.2026). Essentiell, in Tabelle 11 gesperrt, sind die Arbeitszellen, die einen Bausteinaufruf überleben müssen, weil das Minimalprogramm sie nach der Rückkehr nicht neu setzt: `rueck_kz`, `PS`, `PS1`, `LAC`, `RA`, `LA1` bis `LA9`, `PA1`, `PB1` und `PX1`, zusammen 17 Zellen. Ein Baustein, den das Minimalprogramm über eine Anschlusszelle aufruft oder der UP-LPR aufruft, darf sie nicht ändern; jede andere Arbeitszelle darf er ändern, denn jeder Eintritt (`init`) belegt sie neu und `rs0` baut `LAC` und `PS` aus `LA1` und `RA` neu. Keine essentielle Zelle liegt in der Spur 7640 bis 7677. UP-LPR (0263) ist nicht rekursiv: ein Aufruf von 0263 aus einem Baustein zerstört `rueck_kz`. 0262 wird nie rekursiv aufgerufen (Festlegung des Inhabers, 30.11.2026); `rueck_w`, `kzz` und `ende_c` brauchen deshalb keinen Schutz gegen einen Aufruf von 0262 aus 0262.

**Verkürzte Nullspur (Festlegung des Inhabers, 29.11.2026).** Der Wiederholungsbefehl `616` (W-Befehl, Befehlsliste 4.1.7) wirkt nur vom Operandensektor bis zum Spurende (Sektor 023 oktal, Lage 31); wie viele Zellen er durchläuft, bestimmt also die Lage des Operanden: ein Operand auf Lage L ergibt 32 − L Schritte, und nur diese Zellen müssen 0 sein. Die Lage einer Zelle ist p = 5 · s mod 32 mit s = Sektor (Adresse mod 32); die Zellen mit Lage 16 bis 31 sind die 16 Nullzellen der Tabelle 11. Die volle Nullspur braucht nur ein Befehl, der die ganze Spur durchläuft (`441`, G-Transport mit Löschen, immer 32 Zellen, oder `616` mit einem Operanden auf Lage 0, früher `nz_32` auf 7640). Das Minimalprogramm verwendet keinen solchen Befehl mehr: Es löscht mit `641 nz_16` (W-Transport mit Löschen, 16 statt 32 Zellen), und ein Komma in den Ziffern braucht keine Rücknahme einer Drehung (die Ziffernschleife liest mit `011 tab`, `kodisp` springt bei V3 nach `zs1`); `nz_16` ist nur Operand von `641`. Die 16 freien Zellen (Lagen 0 bis 15) tragen nur Arbeitszellen, die das Minimalprogramm bei jedem Eintritt oder je Wort neu belegt. Ein Baustein darf die Spur wie bisher überschreiben und löscht sie vor Gebrauch selbst; das Minimalprogramm verlässt sich nach der Rückkehr aus einem Baustein nicht auf den Inhalt dieser Zellen. Zellen, die einen Bausteinaufruf überleben müssen oder nicht bei jedem Eintritt neu belegt werden (`rueck_kz`, `RA`, `LA1` bis `LA9`, die Rückkehr- und Sprungzellen der Anschlüsse), liegen deshalb nie in der Spur 7640 bis 7677. Welche Arbeitszellen in den freien Zellen liegen, steht in der `.sym` des Minimalprogramms.

**Belegung des Bereichs 0040 bis 0377.** Von 224 Zellen sind 220 belegt, frei sind die vier Zellen der Tabelle 12 (Stand 01.12.2026, Lage von Checkpoint 083; die freien Zellen sind Lücken der Sektorlage, wer sie nutzt, platziert neu). Fest liegen die Anschlusszellen 0053, 0100, 0262, 0263 und 0276, 0316, die Zeichentabelle `tab` ab 0300 und die zehn Anschlusszellen der Kennzeichen (0203 bis 0211, 0220, 0222, 0224):

*Tabelle 12*

| Freie Zellen | 0271, 0367, 0376, 0377 |
|---|---|

In der Zahl der belegten Zellen sind enthalten: die zehn Anschlusszellen der Kennzeichen (Inhalt `020 <eigene Adresse>`, Stopp; bis 04.12.2026 Inhalt 0, reserviert) und die Tabellenzelle 0300 (Ziffer 0, Inhalt 0). Die Zahlen dieses Abschnitts sind nicht neu gezählt: seit 05.12.2026 belegt die Konstante `c_az` zusätzlich die Zelle 0345. Laufzeitzellen, die das Programm zur Laufzeit beschreibt, liegen nicht im Programmbereich, sondern im Arbeitsbereich (Tabelle 11). Als frei zählen nur Zellen, die weder Befehl noch Konstante noch Anschlusszelle sind.

**Eingabegeschwindigkeit.** Gemessen wird im GRAFIK-Modus (Trommelzeit schnell) auf der Nulltrommel mit KEP mit dem Band `Lochstreifen/im_BIS-Format/Selbststartprogramme/geschwindigkeitstest.obj`, gelesen über UP-LPR, mit dem Skript `testscripte/bis_messen.sh`. Die Ausgabe des Skripts nennt Zeichen, Wortzeiten und Zeichen je Sekunde. Diese Zahlen ändern sich mit jedem Stand von Programm und Band und stehen deshalb nicht in der Dokumentation. Die Messlatte des Inhabers liegt bei über 130 Zeichen/s, seine Untergrenze bei 90 Zeichen/s.

*Tabelle 13*

| Vorgang | Zeichen/s |
|---|---|
| Lochbandleser 303 (Obergrenze des Lesers) | 130 |
| Lochbandleser FS751 (Obergrenze des Lesers) | 750 |

Das Programm kann nicht schneller lesen, als der Leser liefert; die Zahl des Messskripts ist die Geschwindigkeit des Programms ohne Leser. Der Durchsatz hängt von der Wortlänge ab: Je kürzer die Worte, desto größer der Anteil der langsameren Wortenden. Die Fehlerbehebung (`241 lak` je Wort) und das Überlesen von `+` zwischen den Ziffern (Wort in einer Speicherzelle, 7 statt 3 Befehle je Ziffer) haben den Durchsatz jeweils gesenkt.

**Test.** Die Tests liegen in `Assembler/Claude/BIS-Minimalprogramm_Test/`. Das Test-Minimalprogramm bindet über den Generator `gen/<Name>_gen.py` eine Kopie `BIS-Minimalprogramm_ink.asm` des Minimalprogramms ohne die Zeile `LEITADRESSE` ein; die Bänder liegen in `Test-virtuelleGeraete/Leser1/`. Aufruf: `Assembler/asm_und_test.sh Claude/BIS-Minimalprogramm_Test <Name>`; die Sollwerte stehen im Block `;#PRUEFE` des Test-Quelltextes und sind von Hand aus Abschnitt 11 der Aufgabenstellung (früher `Zeichentabellen.md`) und der `.sym` hergeleitet. Alle elf Tests (`BIS-Minimalprogramm_Test` und `_Test_b` bis `_Test_k`) sind Test wahr (Stand 01.12.2026):

- `BIS-Minimalprogramm_Test` (a): K₁ = 0 mit K₂, K₁ = 2, Komma, ZR, `/`.
- `_Test_b`: Anschlusszellen 3, 4, 5, `+`, B, D, 0316 und 0262 aus einem Baustein, Sofortbefehl (K₁ = 1).
- `_Test_c`: Wortende-Zeichen `.` `:` BM Tab, fehlendes K₁ und K₂, `+` als K₂, K₁ = 2 mit K₂ = 2, 3, 9 und ohne K₂, `/` als K₂.
- `_Test_d`: die drei Druckunterprogramme über 0100, 0053 und 0276 mit Prüfung der Schreibwerk-Ausgabe (R1 unverändert, Nullspur 0).
- `_Test_e`, `_Test_f`: K₁ = `/` direkt bei 0262, mehrere Wörter mit 0262 hintereinander, 0262 mit K₂ = 2, K₂ = 8 und 9, `+` als K₂ mit `/` danach, zwei Aufrufe von UP-LPR hintereinander (RA läuft weiter), K₁ = 1 mit Fortsetzung nach dem Start.
- `_Test_g`: ein Wortende als K₁ oder K₂ speichert das Wort 0 (Fehlerbehebung `241 lak`).
- `_Test_h`: `+` zwischen den Ziffern (am Anfang, mitten, vor dem Wortende, mehrfach, allein, bei 11 Ziffern, mit Komma gemischt, bei K₂ ≠ 0), `+` in K₂ direkt vor dem Wortende (Fehlerbehebung `330 lak`), `+` in der Adreßeingabe 0316, `/` zwischen den Ziffern.
- `_Test_i` (Test wahr seit 01.12.2026): Adreßeingabe 0316 mit 9 und 12 Ziffern; das Minimalprogramm prüft die Ziffernzahl nicht, das Wort dreht zyklisch (Aufgabenstellung 11.4); die Sollwerte 23456701001 und 56701235234 sind von Hand aus dieser Drehung hergeleitet.
- `_Test_j`: Komma in den Ziffern bei K₂ ≠ 0 (nach einer Ziffer, direkt nach K₂, vor dem Wortende).
- `_Test_k` (Test wahr seit 01.12.2026): Komma zwischen K₁ und K₂ (K₁ = 2, K₁ = 0 mit K₂ = 3, K₁ = 0 mit K₂ = 0, zwei Kommas hintereinander). Der Test sichert `331 c_neg` in `k2x`: Ohne diesen Befehl endet er mit Rückgabecode 8 (Endlosschleife) und `_Test_h` wird rot; gemessen am 01.12.2026 auf der Lage von Checkpoint 083.

**Grenzen und offene Punkte**

- Die Ziffernschleife und die Adreßeingabe prüfen die Zahl der Ziffern nicht; ein Fehler fällt am Ergebnis auf (Festlegung des Inhabers, 11.11.2026).
- In den Ziffern und in der Adreßeingabe 0316 haben `+`, `/`, B und D keine festgelegte Wirkung (die Schleife addiert ihren Tabellenwert; Entscheidung des Inhabers 01.12.2026, vorher wurden `+` und `/` dort überlesen). `+` als K₂ wird überlesen (Festlegung des Inhabers 30.11.2026).
- Ungeprüft sind K₂ = B oder D.
- Ein direkt aufgerufenes 0262 speichert ein Wort mit K₁ = 0 nicht, sondern liefert es im AC; es kehrt nur bei K₁ = 0 oder `/` zurück.
- Die Unterprogramme der festen Anschlusszellen (0053, 0100, 0262, 0263, 0276, 0316) werden nie rekursiv aufgerufen: Jedes sichert sein Rückkehrwort in einer einzigen Zelle (`pr` gemeinsam für 0053, 0100 und 0276, `rueck_kz` für 0263, `rueck_w` für 0262, `adr_rs` für 0316). Auch die Bausteine hinter den Anschlusszellen 0203 bis 0224 werden nie rekursiv aufgerufen (Festlegung des Inhabers, 30.11.2026); ein Baustein darf 0262 nur aufrufen, solange kein Aufruf von 0262 aussteht, und 0263 nie. Für UP-LPR und 0262 war das schon festgelegt, für die übrigen vier UP folgt es aus der einen Rückkehrzelle (Aufgabenstellung Abschnitt 2).


**Arbeitszellen des Minimalprogramms.** Arbeitszellen sind feste Zellen, die das Minimalprogramm als Speicher für Zwischenwerte und Zustände benutzt. Sie liegen im Arbeitsbereich
7600 bis 7777 (Definition unten). Sie sind zu unterscheiden von den Ansprungzellen (Tabellen oben, 7540 bis 7575), die nur dem Ansprung von Programmen
dienen; die Spur der Ansprungzellen gehört den anderen Bausteinen, nicht dem Minimalprogramm. Aufgenommen werden nur Zellen, die das Minimalprogramm benötigt (Ausnahme: die Register R₂ und R₃, die zusammen mit R₁ genannt werden).
Alle Zahlen sind oktal.

**Definition: Register R₁, R₂, R₃.** Die Register R₁, R₂ und R₃ sind allgemeine Arbeitszellen. Sie werden von den Programmteilen des BIS
unterschiedlich genutzt. Deshalb darf keinem Register eine feste Verwendung zugeordnet werden; die Tabelle unten nennt nur, wie ein
Register im jetzigen Stand benutzt wird, nicht wofür es bestimmt ist. Die Zuordnung von R₁ als Versorgungszelle der Ausgabeunterprogramme
(Abschnitt 1.5.2.2) gilt nur als Schnittstelle für den Augenblick des Aufrufs: Der Aufrufer legt dort den auszugebenden Wert ab, das Unterprogramm
verändert ihn nicht.

**Definition: Arbeitsbereich 7600 bis 7777.** Für das BIS stehen die vier Spuren 7600, 7640, 7700 und 7740 als Arbeitszellen zur Verfügung
(7600 … 7777, je Spur 32 Zellen, zusammen 128 Zellen). Darin liegen auch die oben genannten festen Zellen (Register, Transportzelle 7777); diese sind belegt. Die KEP-Zellen 7723 (Leitbefehl) und 7724 (Hauptleitadresse) sind es nicht: Das KEP läuft zeitlich vor dem Minimalprogramm und gibt alle Arbeitszellen frei (Festlegung des Inhabers, 02.12.2026).
(Die Quelle nennt „770“, gelesen als Spur 7700, da die vier Spuren den Bereich
7600 … 7777 lückenlos füllen.)

- **Verlegung in den Arbeitsbereich:** Arbeitszellen, die im Quelltext des Minimalprogramms mit `db` im Programmbereich angelegt sind
  (z. B. Zähler, Rückkehrbefehle, gesicherte Werte), werden stattdessen mit `abs` auf Zellen des Arbeitsbereichs gelegt. Das spart Platz
  im Kernprogramm. Ausgenommen sind Konstanten, die geladen werden müssen: Sie bleiben als `dw` im Programmbereich, weil ihr Inhalt beim
  Laden des Minimalprogramms mitgeschrieben wird.
- **Nutzung für Befehle mit BAZ B = 4, 5, 6, 7:** Die Zellen des Arbeitsbereichs dürfen auch als Zellenfeld der Gruppen- und
  Wiederholungsbefehle (G, GX, W, WX) dienen, sofern die einzelnen Zellen dabei nicht anderweitig in Benutzung sind. Diese Befehle laufen
  über aufeinanderfolgende Zellen und verändern oder lesen jede davon; eine belegte Zelle im Feld würde also zerstört bzw. falsch gelesen.
- **„In Benutzung“:** Eine Zelle gilt als in Benutzung, wenn irgendein Teil des gesamten BIS-Minimalprogramms sie belegt (also
  einschließlich KEP und aller Unterprogramme), nicht nur der Teil, der gerade abläuft. Maßgeblich für die Belegung ist die Tabelle
  unten bzw. der Quelltext `BIS-Minimalprogramm.asm`. Eine Zelle, die kein Teil des Minimalprogramms belegt, ist frei.
- **Absolute Adressen:** Die Adressen der festen Zellen (die `abs`-Symbole des Quelltextes, Tabelle unten) sind
  absolut und werden nie verschoben.

**Feste Zellen mit besonderer Bedeutung.**

*Tabelle 14*

| Zelle | Bezeichnung | Verwendung |
|---|---|---|
| 7723 | Leitbefehl des KEP | KEP: „:“ speichert den im Akkumulator aufgebauten Befehl hier (Zelle 0016); „.“ führt ihn aus (Zellen 0033 und 0034) und erhöht seine Adresse um eine Einheit (Zellen 0014 bis 0016). Beispiel: Leitbefehl `40 240` für die Abspeicherung ab Zelle 40. Das KEP läuft zeitlich vor dem BIS-Minimalprogramm und gibt alle Arbeitszellen frei (Festlegung des Inhabers, 02.12.2026): Das Minimalprogramm darf diese Zelle belegen (ob und als welche Zelle, steht in Tabelle 11); sein eigener Leitbefehl ist `PS`. |
| 7724 | Hauptleitadresse des KEP | KEP: Zelle 0023 setzt hier den Anfangswert `0014 000` (aus Zelle 0037 über Zelle 0022), weil sie beim frisch geladenen KEP noch nicht gesetzt ist. Das KEP läuft zeitlich vor dem BIS-Minimalprogramm und gibt alle Arbeitszellen frei (Festlegung des Inhabers, 02.12.2026): Das Minimalprogramm darf diese Zelle belegen (ob und als welche Zelle, steht in Tabelle 11); seine Hauptleitadresse ist `LA1`. |
| 7777 | Transportzelle für den Akkumulator / Übergabezelle | Ziel von HGÜE (aufgestellter Befehl `7777 240`, Akkumulatorinhalt wird nach 7777 transportiert). Quelle für die Ausgabe mit D0, D1, D2 und für das Druckprogramm von Befehlszähler und Akkumulator. Das BIS-Minimalprogramm benutzt 7777 nicht und schreibt nie in 7773 bis 7777: Die Druckprogramme kopieren das Wort aus R₁ nach `pw` und verschieben es dort; die Übergabe vom Aufrufer erfolgt über R₁. |
| 7773 | R₁ (Register 1) | Keine feste Verwendung (s. Definition oben). Im Assembler als `r1: abs 07773` definiert. **Das BIS-Minimalprogramm benutzt R₁ als Übergabezelle** der Druckunterprogramme (Triadendruck, Adressdruck, Befehlsdruck; `adr7773`, Abschnitt 1.5.2.2): Der Aufrufer legt das Wort in R₁ ab, das Druckprogramm kopiert es nach `pw` und arbeitet dort weiter; R₁ wird nie beschrieben. |
| 7774 | R₃ (Register 3) | Keine feste Verwendung (s. Definition oben); häufig benutzte Arbeitszelle der Programme, spart Speicher im Programmbereich. Im Assembler als `r3: abs 07774`. Das Minimalprogramm benutzt R₃ nicht. |
| 7776 | R₂ (Register 2) | Keine feste Verwendung (s. Definition oben); häufig benutzte Arbeitszelle der Programme, spart Speicher im Programmbereich. Im Assembler als `r2: abs 07776`. Das Minimalprogramm benutzt R₂ nicht. |
| 7745 | R₄ (Register 4) | Keine feste Verwendung für das Minimalprogramm. Die Bausteine B 2.1, 2.2 und 2.4 lesen hier die Leitadresse der Satzeingabe (Transportbefehl `a₁ a₂ a₃ a₄ 240`), B 2.5 setzt sie mit dem Externbefehl `+04.`. Das Minimalprogramm benutzt R₄ nicht (`LA9` liegt auf einer eigenen Zelle, Tabelle 11). |

Die Belegung des Arbeitsbereichs durch das BIS-Minimalprogramm steht in Abschnitt 1.5.2.5 „Arbeitszellen“; die Zellen 7773 und 7777 sind in der Tabelle oben beschrieben.

**Freie Zellen.** Frei sind alle Zellen des Arbeitsbereichs, die weder in Tabelle 11 stehen noch zur Nullspur gehören (Nullzellen, Absatz „Verkürzte Nullspur“); auch die KEP-Zellen 7723 und 7724 (Leitbefehl und Hauptleitadresse des KEP, Tabelle 14) sind frei, wenn Tabelle 11 sie nicht nennt, denn das KEP läuft zeitlich früher und gibt alle Arbeitszellen frei (Festlegung des Inhabers, 02.12.2026). Die Liste der freien Zellen wird nicht geführt: Sie ist das Gegenstück zu Tabelle 11 und ändert sich mit jeder Neuplatzierung; die freien Zellen zeigt die `.sym` (Ausgabe von `bis_platzierung.py`: „freie Arbeitszellen“). Von ihnen dürfen die Bausteine jede benutzen, auch 7777 und R₁ bis R₃ (Sperrregeln unter Tabelle 11); feste Ersatzzellen gibt es nicht mehr.


### 1.6 Bausteine

#### 1.6.1 Übersicht der Bausteine und Speicherbedarf

Wiedergabe der Quelle (Seiten „Aufbau der Bausteine“). Die Angaben gelten für die Ausführung im R 300-Code (8 Kanäle). Alle Zahlen sind oktal, Speicherbedarf in Zellen mit der Spurzahl (eine Spur = 32 Zellen = 40₈).

Das BIS umfasst **19 Bausteine**:

*Tabelle 15*

| Gruppe | Anzahl | Bausteine |
|---|---|---|
| Minimalprogramm | 1 | B 1.1 |
| Eingabebausteine | 5 | B 2.1 bis B 2.5 |
| Ausgabebausteine | 5 | B 4.1 bis B 4.5 |
| Rechenbausteine | 5 | B 5.1 bis B 5.5 |
| Servicebausteine | 3 | B 6.1 bis B 6.3 |

Es ist vorgesehen, das System durch weitere Bausteine zu ergänzen.

**Eingabebausteine.** Für die Eingabe von Zahlen in den verschiedenen Darstellungen mit und ohne Kennzeichen sowie für die Eingabe von Externbefehlen mit K₁ = + gibt es fünf Eingabebausteine. Die Ansprungzellen 7564 bis 7575 stehen in Abschnitt 1.6.3 „Rechen-, Ausgabe- und Satzeingabeprogramme“, die Anschlußzellen der Kennzeichen in Abschnitt 1.6.3 „Eingabe- und Hilfsprogramme“.

*Tabelle 16*

| Baustein | Inhalt | Eingabeprogramme (Kennzeichen oder Ansprungzelle) | Speicherbedarf |
|---|---|---|---|
| B 2.1 | Gleitkommazahlen und Dezimalzahlen; Dezimalzahlen werden intern in Gleitkommazahlen konvertiert | Dezimalzahl K₁ = 3; UP Dezimalzahl 7574; Gleitkommazahl K₁ = 4; UP Gleitkommazahl 7575; Dezimalzahlen ohne Kennzeichen im Satz K₁ = 8; UP Dezimalzahlen im Satz 7566; UP Gleitkommazahlen im Satz 7567 | 340 Zellen (7 Spuren) + Spur 340–377 |
| B 2.2 | Zahlen in der Darstellung Festkomma hinten (K. h.) | Dezimalzahl K₁ = 5; Dezimalzahlen ohne Kennzeichen im Satz K₁ = 9; UP Dezimalzahl ohne Kennzeichen 7573; UP Dezimalzahlen im Satz 7565 | 140 Zellen (3 Spuren) |
| B 2.3 | Festkommazahlen (Komma hinten) und Tetraden | Dezimalzahl mit höchstens 8 Ziffern ohne Vorzeichen K₁ = 6; UP dazu 7570; Dezimalzahl mit höchstens 8 Ziffern K₁ = 7; UP dazu 7571 | 100 Zellen (2 Spuren) + Spur 340–377 |
| B 2.4 | Festkommazahlen (K. h.) mit Kommainformation | UP Dezimalzahl mit Kommainformation ohne Kennzeichen 7572; UP Dezimalzahlen mit Kommainformation im Satz ohne Kennzeichen 7564 | 140 Zellen (3 Spuren) |
| B 2.5 | Externbefehle | Eingabe mit K₁ = + | 140 Zellen (3 Spuren) |

- **Konstanteneingabespur:** B 2.1 und B 2.3 verwenden Konstanten, die die Spur 340–377 belegen („Konstanteneingabespur“). Werden diese Konstanten nicht benötigt, kann die Spur anderweitig verwendet werden. Bei B 2.3 gilt: Die Programme für K₁ = 6 und das UP 7570 stellen die Zahl intern durch Tetraden dar; die Programme für K₁ = 7 und das UP 7571 wandeln sie in eine Festkommazahl um und brauchen die Konstanteneingabespur.

**Rechenbausteine.** Für die vier Gleitkomma- und zwei Festkommaoperationen gibt es fünf Bausteine. Jede Operation hat ein Programm mit und eines ohne Speicherung des Ergebnisses.

*Tabelle 17*

| Baustein | Operation | mit Speicherung | ohne Speicherung | Speicherbedarf |
|---|---|---|---|---|
| B 5.1 | Gleitkommaaddition | 7553 | 7552 | 674 Zellen (14 Spuren) |
| B 5.1 | Gleitkommasubtraktion | 7551 | 7550 | (zusammen mit der Addition) |
| B 5.2 | Gleitkommamultiplikation | 7547 | 7546 | 116 Zellen (3 Spuren) |
| B 5.3 | Gleitkommadivision | 7545 | 7544 | 176 Zellen (4 Spuren) |
| B 5.4 | Festkommamultiplikation | 7543 | 7542 | 200 Zellen (4 Spuren) |
| B 5.5 | Festkommadivision | 7541 | 7540 | 340 Zellen (7 Spuren) |

Anmerkung: Abschnitt 1.6.3 „Rechen-, Ausgabe- und Satzeingabeprogramme“ nennt dieselben Ansprungzellen und spricht von „Rückspeicherung“.

**Ausgabebausteine.** Mit den fünf Ausgabebausteinen können Zahlen in der Gleitkomma-, Festkomma- und Tetradendarstellung ausgegeben werden. Ein Baustein (B 4.1) dient der Ausgabe von Triaden auf Lochband im R 300-Lochband-Code.

*Tabelle 18*

| Baustein | Programm | Ansprung | Speicherbedarf |
|---|---|---|---|
| B 4.1 | UP Stanzen eines Wortes in Triaden | 7563 | 40 Zellen (1 Spur) |
| B 4.1 | Bereichsausstanzen | mit D8 | (im selben Baustein) |
| B 4.2 | UP Ausgabe einer Gleitkommazahl in Gleitkommaschreibweise | 7562 | 266 Zellen (6 Spuren) |
| B 4.3 | UP Ausgabe einer Gleitkommazahl in Dezimalschreibweise ohne Runden | 7560 | 400 Zellen (8 Spuren) |
| B 4.3 | UP dasselbe mit Runden | 7561 | (im selben Baustein) |
| B 4.4 | UP Ausgabe einer Festkommazahl, K. h., in Dezimalschreibweise (Variante I) | 7557 | 175 Zellen (4 Spuren) |
| B 4.5 | UP Ausgabe einer Festkommazahl, K. h., in Dezimalschreibweise ohne Runden (Variante II) | 7555 | 400 Zellen (8 Spuren) |
| B 4.5 | UP dasselbe mit Runden (Variante II) | 7556 | (im selben Baustein) |
| B 4.5 | UP Ausgabe einer Zahl in Tetradendarstellung in Dezimalschreibweise ohne Runden | 7554 | (im selben Baustein) |

**Servicebausteine**

*Tabelle 19*

| Baustein | Programm | Ansprung | Speicherbedarf |
|---|---|---|---|
| B 6.1 | Protokollprogramm | D6, D7 | 534 Zellen (11 Spuren) |
| B 6.2 | Bereichsausschreiben | D3, D4, D5 | 70 Zellen (2 Spuren) |
| B 6.3 | Vergleichsprogramm | B0 | 40 Zellen (1 Spur) |

Das Hilfsprogramm, das den Druck des Inhaltes der Zelle 7777 in den verschiedenen Darstellungen mittels D0, D1 und D2 ermöglicht, bildet keinen eigenen Baustein. Es ist in einem Ansprungprogramm für die Servicebausteine untergebracht. Dieses Ansprungprogramm belegt fest die Speicherzellen 400–437. Es ist Voraussetzung für den Ansprung aller mit Hilfe der Kennzeichen „B“ und „D“ erreichbaren Serviceprogramme (B0, D0 bis D8). Werden die Servicebausteine nicht benötigt, können die Speicherplätze 400–437 anderweitig verwendet werden.

Anmerkung (Vergleich mit der übrigen Doku, nicht Wortlaut der Quelle): Abschnitt 1.1 nennt die Länge eines Bausteins mit 67₈ bis 377₈ Speicherplätzen; die Angaben dieses Abschnitts reichen von 40₈ (B 4.1, B 6.3) bis 674₈ (B 5.1).

Anmerkung (Auskunft des Inhabers vom 22.11.2026, nicht Wortlaut der Quelle): Die Quelle nennt für das Protokollprogramm die Bezeichnungen B 6.1./5 und B 6.1./8. Es sind Teile von B 6.1, die mit gesonderten Lochstreifen getrennt nachgeladen werden können, um den resident belegten Speicher fein zu steuern. Der Speicherbedarf von 534₈ Zellen (11 Spuren) gilt für B 6.1./5 und B 6.1./8 zusammen.

**Bestandteile, Speicherbelegung und benötigte Bausteine.** P bedeutet Programm, UP Unterprogramm. Die Speicherbelegung nennt die Zellen, die ein Baustein bei der Eingabe belegt; in Klammern stehen die bei der Eingabe zu öffnenden Bahnen. „Benötigte Bausteine“ nennt die Bausteine außer B 1.1, die ein Bestandteil zusätzlich braucht.

Anmerkung (Lesehilfe, nicht Wortlaut der Quelle): Die Adressen stehen in der Schreibweise der Eingabe (Abschnitt 1.5.2 „K₁ = 0“): `00` bedeutet absolute Adressen, `01` Adressen, zu denen bei der Eingabe die Hauptleitadresse addiert wird (der Baustein ist verschiebbar).

*Tabelle 20*

| Baustein | Bestandteile | Speicherbelegung (bei Eingabe zu öffnende Bahnen) | Benötigte Bausteine |
|---|---|---|---|
| B 1.1 Minimalprogramm | P Eingabe mit K₁ = 0, 1, 2, ZR, /<br>UP E(Wort mit Kz)<br>UP E(Programmstück)<br>UP E(Adresse)<br>UP Triadenausgabe<br>UP Befehlsausgabe<br>UP Adressenausgabe<br>P Druck Befehlszähler und AC | 00 0000 – 00 0337<br>(0040 – 0377) | E(Wort mit Kz) und E(Programmstück): je nach Kz |
| B 2.1 | P Eingabe mit K₁ = 3 (Dez.-Zahl)<br>UP E(Dez.-Zahl)<br>P Eingabe mit K₁ = 4 (externe Gk-Zahl)<br>UP E(ext. Gk-Zahl)<br>P Eingabe mit K₁ = 8 (Dez.-Zahlen im Satz)<br>UP E(Dez.-Zahlen im Satz)<br>UP E(ext. Gk-Zahlen im Satz) | 01 0000 – 01 0337<br>00 0340 – 00 0377<br>(0200 – 0277) | |
| B 2.2 | P Eingabe mit K₁ = 5 (Fk10-Zahl)<br>UP E(Fk10-Zahl)<br>P Eingabe mit K₁ = 9 (Fk10-Zahlen im Satz)<br>UP E(Fk10-Zahlen im Satz) | 01 0000 – 01 0137<br>(0200 – 0277) | |
| B 2.3 | P Eingabe mit K₁ = 6 (Zahl in Tetraden)<br>UP E(Zahl in Tetraden)<br>P Eingabe mit K₁ = 7 (Fk8-Zahl)<br>UP E(Fk8-Zahl) | 01 0000 – 01 0077<br>00 0340 – 00 0377<br>(0200 – 0277) | |
| B 2.4 | UP E(Fk-Zahl mit Kommainformation)<br>UP E(Fk-Zahlen mit Kommainformation im Satz) | 01 0000 – 01 0137 | |
| B 2.5 | P Eingabe mit K₁ = + (Externbefehl) | 01 0000 – 01 0137<br>(0200 – 0277) | |
| B 4.1 | UP Triadenstanzen<br>P Bereichsausstanzen D 8 | 01 0000 – 01 0037<br>(0400 – 0437) | |
| B 4.2 | UP Gk-Ausgabe | 01 0000 – 01 0265 | |
| B 4.3 | UP Dez.-Ausgabe mit Runden<br>UP Dez.-Ausgabe ohne Runden | 01 0000 – 01 0377 | |
| B 4.4 | UP Fk-Ausgabe (Variante 1) | 01 0000 – 01 0174 | |
| B 4.5 | UP Fk-Ausgabe (Variante 2) ohne Runden<br>UP Fk-Ausgabe (Variante 2) mit Runden<br>UP Tetradenausgabe | 01 0000 – 01 0377 | |
| B 5.1 | UP Gk-Addition m. Rsp.<br>UP Gk-Addition o. Rsp.<br>UP Gk-Subtraktion m. Rsp.<br>UP Gk-Subtraktion o. Rsp. | 01 0000 – 01 0673 | |
| B 5.2 | UP Gk-Multiplikation m. Rsp.<br>UP Gk-Multiplikation o. Rsp. | 01 0000 – 01 0115 | |
| B 5.3 | UP Gk-Division m. Rsp.<br>UP Gk-Division o. Rsp. | 01 0000 – 01 0175 | |
| B 5.4 | UP Fk-Multiplikation m. Rsp.<br>UP Fk-Multiplikation o. Rsp. | 01 0000 – 01 0177 | |
| B 5.5 | UP Fk-Division m. Rsp.<br>UP Fk-Division o. Rsp. | 01 0000 – 01 0337 | |
| B 6.1 | P Protokollieren D 6 und D 7 | 01 0000 – 01 0533<br>(0400 – 0437) | D 6: B 4.2<br>D 7: B 4.5 |
| B 6.2 | P Bereichsausschreiben D 3, D 4 und D 5 | 01 0000 – 01 0067<br>(0400 – 0437) | D 4: B 4.2<br>D 5: B 4.5 |
| B 6.3 | P Vergleichen | 01 0000 – 01 0037 | je nach Kz |

Anmerkung (Abgleich mit Abschnitt 1.6.3 und den Seitenbildern der Quelle, Entscheidung des Inhabers vom 19.11.2026; nicht Wortlaut der Quelle): In der Spalte „Benötigte Bausteine“ nennen die Zeilen B 6.1 (D 7) und B 6.2 (D 5) den Baustein B 4.5. Nach Abschnitt 1.6.3 brauchen D 5 und D 7 das UP „Festkommaausgabe, Variante I“, also B 4.4 (Speicherbelegung 01 0000 – 01 0174); B 4.5 ist hier nicht gemeint. Der Wortlaut der Tabelle bleibt unverändert stehen.

#### 1.6.2 Unterprogramme des BIS (Auszug)

Die Tabellen nennen die Unterprogramme mit ihrem Einsprungbefehl, dem zugeordneten Externbefehl (Abschnitt 5.2) und dem Baustein (BSt, Nummern nach Abschnitt 1.6.1). Der Einsprungbefehl ist ein „Sprung mit Rückkehrabsicht“ (`<Ansprungzelle> 025`).

##### 1.6.2.1 Eingabeunterprogramme

(enthalten keinen Anwahlbefehl)

*Tabelle 21*

| Bezeichnung | Funktion | Einsprung | ExtBef | BSt |
|---|---|---|---|---|
| E(Wort mit Kz) | Eingabe eines Wortes nach AC, Konvertierung entsprechend Kennzeichen (Bsp.: `3-1,5.`; `5 3.`; `00 1 000.`) | `0262 025` | `+51.` | 1.1 |
| E(Programmstück) | Eingabe eines Programmstücks ab Hauptleitadresse (Bsp.: `21 3000.3 2,5.01 211.+01.BM`) | `0263 025` | `+53.` | 1.1 |
| E(Adresse) | Eingabe einer Adresse nach AC (Bsp.: `6740.`; `10.;.`) | `0316 025` | `+52.` | 1.1 |
| E(Dez.-Zahl) | Eingabe einer Dez.-Zahl nach AC, Konvertierung in Gk-Zahl (Bsp.: `−22,64407.`) | `7574 025` | `+55.` | 2.1 |
| E(ext. Gk-Zahl) | Eingabe einer externen Gk-Zahl nach AC, Konvertierung in Gk-Zahl (Bsp.: `−2307.2.`) | `7575 025` | `+54.` | 2.1 |
| E(Dez.-Zahlen im Satz) | Eingabe von Dez.-Zahlen ab Leitadresse (\*), Konvertierung in Gk-Zahlen (Bsp.: `401,3. 422,6. 470,0. SM`) | `7566 025` | `+57.` | 2.1 |
| E(ext. Gk-Zahlen im Satz) | Eingabe von externen Gk-Zahlen ab Leitadresse (\*), Konvertierung in Gk-Zahlen (Bsp.: `−897.−1. 125.−1. 102.1. BM`) | `7567 025` | `+56.` | 2.1 |
| E(Fk10-Zahl) | Eingabe einer Dez.-Zahl mit maximal 10 Ziffern nach AC, Konvertierung in Fk-Zahl, K. h. (Bsp.: `12675.`; `−2018999120.`) | `7573 025` | `+61.` | 2.2 |
| E(Fk10-Zahlen im Satz) | Eingabe von Dez.-Zahlen mit maximal 10 Ziffern ab Leitadresse (\*), Konvertierung in Fk-Zahlen, K. h. (Bsp.: `10025. 30,25. 135. SM`; das Komma wird überlesen) | `7565 025` | `+65.` | 2.2 |
| E(Fk8-Zahl) | Eingabe einer Dez.-Zahl mit maximal 8 Ziffern nach AC, Konvertierung in Fk-Zahl, K. h. (Bsp.: `355.`) | `7571 025` | `+63.` | 2.3 |
| E(Zahl in Tetraden) | Eingabe einer Dez.-Zahl mit maximal 8 Ziffern nach AC, Konvertierung in Tetradendarstellung (Bsp.: `65437100.`) | `7570 025` | `+62.` | 2.3 |

(\*) Die Leitadresse wird durch Transportbefehl in 7745 festgelegt: „a₁ a₂ a₃ a₄ 240“.

##### 1.6.2.2 Rechenunterprogramme

(R1 = 7773; R2 = 7776; R3 = 7774)

*Tabelle 22*

| Bezeichnung | Funktion | Einsprung | ExtBef | BSt |
|---|---|---|---|---|
| Fk-Multiplikation o. Rsp. | AC := R1 \* R3 \* 10^(−q) | `q000 7542 025` | `+15q.` | 5.4 |
| Fk-Multiplikation m. Rsp. | R1 := AC := R1 \* R3 \* 10^(−q) | `q000 7543 025` | `+25q.` | 5.4 |
| Fk-Division o. Rsp. | AC := R1 : R3 \* 10^(+q) | `q000 7540 025` | `+16q.` | 5.5 |
| Fk-Division m. Rsp. | R1 := AC := R1 : R3 \* 10^(+q) | `q000 7541 025` | `+26q.` | 5.5 |

Der Exponent q wird dem Unterprogramm im Einsprungbefehl auf den Wortstellen z₀ z₁ z₂ übermittelt; es ist q = 0, 1, …, 7 möglich. Die Wirkung der Unterprogramme beschreibt Abschnitt 1.6.2.4. Anmerkung (Berichtigung, nicht Wortlaut der Quelle): Bei der Division steht 10^(+q), bei der Multiplikation 10^(−q); so druckt es der Berichtigungszettel zu Seite 70 des Handbuchs (Abschnitt „2. Rechenunterprogramme“). In dieser Dokumentation stand bisher bei der Division 10^(−q); das ist berichtigt (Tabellen 22, 31 und 32).

*Tabelle 23*

| Bezeichnung | Funktion | Einsprung | ExtBef | BSt |
|---|---|---|---|---|
| Gk-Addition o. Rsp. | AC := R1 + R2 | `7552 025` | `+11.` | 5.1 |
| Gk-Addition m. Rsp. | R1 := AC := R1 + R2 | `7553 025` | `+21.` | 5.1 |
| Gk-Subtraktion o. Rsp. | AC := R2 − R1<br>R1 := − R1 | `7550 025` | `+12.` | 5.1 |
| Gk-Subtraktion m. Rsp. | R1 := AC := R2 − R1 | `7551 025` | `+22.` | 5.1 |
| Gk-Multiplikation o. Rsp. | AC := R1 × R3<br>R1 := zerstört<br>R3 := zerstört | `7546 025` | `+13.` | 5.2 |
| Gk-Multiplikation m. Rsp. | R1 := AC := R1 × R3<br>R3 := zerstört | `7547 025` | `+23.` | 5.2 |
| Gk-Division o. Rsp. | AC := R1 / R3<br>R1 := zerstört<br>R3 := zerstört | `7544 025` | `+14.` | 5.3 |
| Gk-Division m. Rsp. | R1 := AC := R1 / R3<br>R3 := zerstört | `7545 025` | `+24.` | 5.3 |

Anmerkung (Lesehilfe, nicht Wortlaut der Quelle): o. Rsp. bedeutet ohne Rückspeicherung, m. Rsp. mit Rückspeicherung.

##### 1.6.2.3 Ausgabeunterprogramme

(enthalten keinen Anwahlbefehl; R1 = 7773)

*Tabelle 24*

| Bezeichnung | Funktion | Einsprung | ExtBef | BSt |
|---|---|---|---|---|
| Adressenausgabe | Ausgabe des Adressenteils von R1 in Triaden (Bsp.: `2721`) | `0100 025` | `+32.` | 1.1 |
| Befehlsausgabe | Ausgabe des Befehlsteils von R1 in Triaden (Bsp.: `6040 211`) | `0053 025` | `+33.` | 1.1 |
| Triadenausgabe | Ausgabe von R1 in Triaden (Bsp.: `0070 4100 025`) | `0276 025` | `+31.` | 1.1 |
| Gk-Ausgabe | Ausgabe der in R1 befindlichen Gk-Zahl als externe Gk-Zahl (Bsp.: `−1500000−01`) | `7562 025` | `+34.` | 4.2 |
| Dez.-Ausgabe | Ausgabe der in R1 befindlichen Gk-Zahl als Dez.-Zahl mit V Stellen vor und N Stellen nach dem Komma (\*) (Bsp.: V = 5, N = 1 &emsp;&emsp;`21,4`) | | | |
| — ohne Runden | | `0„VN“ 7560 025` | `+35VN.` | 4.3 |
| — mit Runden | | `0„VN“ 7561 025` | `+36VN.` | 4.3 |
| Fk-Ausgabe | Ausgabe der in R1 befindlichen Fk-Zahl als Dez.-Zahl mit V Stellen vor und N Stellen nach dem Komma (\*) | | | |
| — Variante 1 | (Bsp.: V = 3, N = 4; f₉ f₈ f₇ f₆ f₅ f₄ f₃ f₂ f₁ f₀ = `0 2 4 1 0 3 6 0 0 0`; Druck von `24,1036`) | `0„VN“ 7557 025` | `+44VN.` | 4.4 |
| — Variante 2 | Die D-te Ziffer wird als erste gedruckt (\*) (Bsp.: D = 7, V = 4, N = 3; f₉ f₈ f₇ f₆ f₅ f₄ f₃ f₂ f₁ f₀ = `−0 0 0 3 2 1 3 7 1 6`) | | | |
| — — ohne Runden | Druck von `321,371−` | `„DVN“ 7555 025` | `+45DVN.` | 4.5 |
| — — mit Runden | Druck von `321,372−` | `„DVN“ 7556 025` | `+46DVN.` | 4.5 |
| Triadenstanzen | Ausgabe des in R1 befindlichen Wortes in Triaden mit K₁ = K₂ = 0 und WM = . (Bsp.: `0000004100211.`; `0020600000000.`) | `7563 025` | `+41.` | 4.1 |
| Tetradenausgabe | Ausgabe des in R1 befindlichen Wortes in Tetraden entsprechend Fk-Variante 2 | `„DVN“ 7554 025` | `+47DVN.` | 4.5 |

(\*) Die Übermittlung von D, V und N geschieht im Einsprungbefehl auf den Wortstellen:

*Tabelle 25*

| Wortstellen | Parameter |
|---|---|
| z₀ z₁ z₂ z₃ | D |
| z₄ z₅ z₆ z₇ | V |
| z₈ z₉ z₁₀ z₁₁ | N |

##### 1.6.2.4 Wirkungsweise der Rechenunterprogramme

Quelle: BIS-Handbuch, Abschnitt 3 „Rechenoperationen“ mit 3.1.1 und 3.1.2 sowie „Festkommamultiplikation, Festkommadivision“ (Wortlaut sinngemäß, nach den Seitenabbildern; die Tabellen 22 und 23 in 1.6.2.2 nennen nur Einsprung und Externbefehl).

**Allgemeines.** Beim Cellatron C 8205 sind nur die Festkommaaddition und -subtraktion verdrahtet. Festkommamultiplikation und -division sowie alle Gleitkommaoperationen sind deshalb Unterprogramme; die Standardprogramme dafür sind im BIS als Bausteine enthalten (B 5.1 bis B 5.5, Abschnitt 1.6.1). Der C 8205 hat außer dem Akkumulator kein Register im Rechenwerk; zur Parameterversorgung der offenen Unterprogramme sind deshalb drei Speicherzellen der letzten Spur als „Register“ festgelegt:

| Register | Zelle |
|---|---|
| R₁ | 7773 |
| R₂ | 7776 |
| R₃ | 7774 |

- Vor dem Aufruf eines Unterprogramms legt das Hauptprogramm die Operanden in diesen Registern ab. Der Aufruf muss nicht unmittelbar danach folgen, wenn die Registerinhalte inzwischen nicht zerstört werden.
- Damit der Programmierer sich beim Ablegen der Bausteine auf verschiedene Speicherplätze keine neuen Einsprungadressen merken muss, sind feste Ansprungzellen festgelegt: die Zellen 7540 bis 7553.
- Das Ergebnis wird entweder nur im Akkumulator übergeben oder im Akkumulator und im Register R₁ (Varianten „ohne“ und „mit Speicherung“, in den Tabellen 22 und 23 „o. Rsp.“ und „m. Rsp.“).
- **Überlauf.** Wird der interne Zahlenbereich bei einer Gleit- oder Festkommarechnung überschritten, geht das jeweilige Unterprogramm in den Zustand „Überlauf“ und der Rechner in den Zustand „unbedingter Stopp“ (die Lampen „FÜ“ und „US“ leuchten). Der Adressteil dieses Stoppbefehls steht in der Befehlsregisteranzeige und sagt, in welchem Rechenprogramm der Zahlenbereich überschritten wurde; angezeigt wird die Ansprungzelle des Programms. Beispiel: Ist bei der Gleitkommamultiplikation das Produkt größer als z = (1 − 2⁻²⁶) · 2³¹, wird die Ansprungadresse 7546 angezeigt.
- Welcher Unterprogrammaufruf des Hauptprogramms gerade abgearbeitet wurde, lässt sich mit einem Programm (zum Beispiel Bereichsausschreiben D3) aus den gespeicherten Rücksprungadressen ablesen.
- Bei Unterschreitung des Wertebereichs wird das Ergebnis zu Null definiert.

**Gleitkommaaddition und -subtraktion (Handbuch 3.1.1).** Operandenregister sind R₁ und R₂. Die vier Varianten werden über folgende Ansprungzellen erreicht:

| Variante | Ansprungzelle | Wirkung |
|---|---|---|
| (a) Addition mit Speicherung | 7553 | ⟨R₁⟩ := ⟨AC⟩ := ⟨R₁⟩ + ⟨R₂⟩ |
| (b) Addition ohne Speicherung | 7552 | ⟨AC⟩ := ⟨R₁⟩ + ⟨R₂⟩ |
| (c) Subtraktion mit Speicherung | 7551 | ⟨R₁⟩ := ⟨AC⟩ := ⟨R₂⟩ − ⟨R₁⟩ |
| (d) Subtraktion ohne Speicherung | 7550 | ⟨AC⟩ := ⟨R₂⟩ − ⟨R₁⟩ |

- Bei der Subtraktion wird zuerst der Inhalt von R₁ mit (−1) multipliziert und danach ⟨R₁⟩ und ⟨R₂⟩ addiert.
- Nach der Rechnung stehen bei (a) und (c) in R₂ der Ausgangswert und in R₁ das Ergebnis; bei (b) in R₁ und R₂ die Ausgangswerte; bei (d) in R₂ der Ausgangswert und in R₁ der mit (−1) multiplizierte Ausgangswert.
- Bei Überschreitung des Zahlenbereichs leuchten „FÜ“ und „US“, und der unbedingte Stoppbefehl trägt die Adresse 7553.
- Rücksprungadresse: bei Addition und Subtraktion mit Speicherung in Zelle 7710, ohne Speicherung in Zelle 7707. Bei den Programmen mit Speicherung steht in Zelle 7707 der Befehl `7773 240` (Transport nach Zelle 7773).

**Gleitkommamultiplikation und -division (Handbuch 3.1.2).** Versorgungszellen sind R₁ und R₃. Die vier Varianten:

| Variante | Ansprungzelle | Wirkung |
|---|---|---|
| (a) Multiplikation mit Speicherung | 7547 | ⟨R₁⟩ := ⟨AC⟩ := ⟨R₁⟩ × ⟨R₃⟩ |
| (b) Multiplikation ohne Speicherung | 7546 | ⟨AC⟩ := ⟨R₁⟩ × ⟨R₃⟩ |
| (c) Division mit Speicherung | 7545 | ⟨R₁⟩ := ⟨AC⟩ := ⟨R₁⟩ : ⟨R₃⟩ |
| (d) Division ohne Speicherung | 7544 | ⟨AC⟩ := ⟨R₁⟩ : ⟨R₃⟩ |

- Die Ausgangswerte von R₁ und R₃ bleiben in keinem Fall erhalten.
- Eine Wertebereichsüberschreitung zeigen „FÜ“ und „US“ an; in der Adressenanzeige steht bei der Multiplikation 7546, bei der Division 7544.
- Die Rücksprungadressen sind für alle vier Varianten in Zelle 7766 gespeichert.

**Festkommamultiplikation und -division (Handbuch, Abschnitt „Festkommamultiplikation, Festkommadivision“).** Bei den Festkommaoperationen wird berechnet

- Multiplikation: c = a · b · 10^(−p₁)
- Division: c = a : b · 10^(p₁)

Dabei sind a, b und c Festkommazahlen, Komma hinten (K. h.), und p₁ ist ein Korrekturfaktor. Er ist sowohl bei der Multiplikation als auch bei der Division anzugeben; es gilt 0 ≤ p₁ ≤ 7, ganzzahlig. Er steht in den unbesetzten Bits z₀ z₁ z₂ des Einsprungbefehls `754x 025` (Sprung mit Rückkehrabsicht zum Rechenprogramm). Mit p₁ lässt sich eine gedachte Kommastellung verwirklichen; bei der Division hängt die Genauigkeit des Ergebnisses von p₁ ab.

| Variante | Ansprungzelle | Wirkung |
|---|---|---|
| (a) Multiplikation mit Speicherung | 7543 | ⟨R₁⟩ := ⟨AC⟩ := ⟨R₁⟩ × ⟨R₃⟩ × 10^(−p₁) |
| (b) Multiplikation ohne Speicherung | 7542 | ⟨AC⟩ := ⟨R₁⟩ × ⟨R₃⟩ × 10^(−p₁) |
| (c) Division mit Speicherung | 7541 | ⟨R₁⟩ := ⟨AC⟩ := ⟨R₁⟩ : ⟨R₃⟩ × 10^(p₁) |
| (d) Division ohne Speicherung | 7540 | ⟨AC⟩ := ⟨R₁⟩ : ⟨R₃⟩ × 10^(p₁) |

- In den Fällen (a) und (c) bleibt R₃ erhalten, und in R₁ steht das Ergebnis. In den Fällen (b) und (d) bleiben R₁ und R₃ unverändert.
- Der Zahlenbereich ist bei beiden Operationen durch |z| ≤ 2³¹ − 1 beschränkt. Eine Überschreitung zeigen „FÜ“ und „US“ an; die Befehlsregisteranzeige nennt bei der Multiplikation die Adresse 7542, bei der Division 7540.
- Rücksprungadressen: bei den Varianten ohne Speicherung in Zelle 7741, bei den Varianten mit Speicherung in Zelle 7742. Bei Multiplikation und Division mit Speicherung steht in Zelle 7741 der Befehl `7773 240`.

Anmerkung (Abgleich, nicht Wortlaut der Quelle): Bei der Festkommadivision gilt der Faktor 10^(+p₁) (Fälle (c) und (d)), bei der Multiplikation 10^(−p₁). Das bestätigen drei Stellen des Handbuchs: dieser Abschnitt, Anlage 3 (Externbefehle des BIS: `+15q.` mit Fk 10^(−q), `+16q.` mit Fk 10^q) und der Berichtigungszettel zu Seite 70 (Abschnitt „2. Rechenunterprogramme“: Fk-Division R1 : R3 * 10^q). Die Tabellen 22, 31 und 32 dieser Dokumentation haben bei der Division früher 10^(−q) geschrieben und sind am 19.11.2026 berichtigt. Die Rücksprungzellen des Originals sind für nachprogrammierte Bausteine nicht verbindlich: Sie dürfen jede nicht gesperrte Arbeitszelle benutzen (Sperrregeln unter Tabelle 11); die Quelle sagt nichts zum gemeinsamen Gebrauch dieser Zellen.

##### 1.6.2.5 Wirkungsweise der Ausgabeunterprogramme

Quelle: BIS-Handbuch, Abschnitt 4 „Ausgabe“ mit 4.2 „Gleitkommaausgabe“, 4.3 „Festkommaausgabe“, „Tetradenausgabe“ und „Triadenausgabe auf Lochband“ (Wortlaut sinngemäß, nach den Seitenabbildern). Adressen-, Befehls- und Triadendruck (Handbuch 4.1) stehen in 1.5.2.2; die Tabelle 24 in 1.6.2.3 nennt Einsprung und Externbefehl. Versorgungszelle ist bei allen Ausgabeunterprogrammen R₁ (Abschnitt 1.5.2.2). Die Parameter stehen im Einsprungbefehl (Tabelle 25); sie heißen im Handbuch p₁ (Stellen nach dem Komma, entspricht N), p₂ (Stellen vor dem Komma, entspricht V) und p₃ (entspricht D).

###### Gleitkommaausgabe, Darstellung als Gleitkommazahl

(Handbuch 4.2.1) Ansprung auf Zelle 7562. R₁ wird als Gleitkommazahl gedruckt. Das Druckbild umfasst 11 Zeichen: das Mantissenvorzeichen (bei positivem Vorzeichen ein Leerschritt), sieben dezimale Mantissenziffern m₁ bis m₇, das Exponentenvorzeichen (bei positivem Vorzeichen ein Leerschritt) und zwei Ziffern e₁ e₂ für den Dezimalexponenten. Der Ausgabezahlenbereich stimmt mit dem internen überein. Gedruckt wird der echte, nicht der erhöhte Dezimalexponent; er kann höchstens den Wert e₁ e₂ = 10 annehmen. Der Gleitkommanull (intern alle Bits gleich Null) ist eindeutig die Schreibweise `0000000−09` zugeordnet.

###### Gleitkommaausgabe, Dezimalschreibweise

(Handbuch 4.2.2) Das als Gleitkommazahl gedeutete interne Wort wird nach der Rückkonvertierung als Dezimalzahl gedruckt. Es gibt zwei Ausführungen: Ansprung 7560 ohne Runden, 7561 mit Runden. Die Zahl der gedruckten Zeichen hängt von zwei Parametern ab, die in den unbesetzten Bits des Befehls „Sprung mit Rückkehrabsicht“ nach 7560 bzw. 7561 stehen: p₂ in den Bits z₄ z₅ z₆ z₇ (Stellen vor dem Komma), p₁ in den Bits z₈ z₉ z₁₀ z₁₁ (Stellen nach dem Komma); für beide gilt 0 ≤ p₁, p₂ ≤ 15.

- Führende Nullen werden als „Zwischenraum“ ausgegeben.
- Hat die zu druckende Zahl mehr Stellen vor dem Komma, als p₂ angibt, wird „zg“ („Zahl zu groß“) gedruckt.
- Ein positives Vorzeichen wird nicht gedruckt, ein negatives steht hinter der Zahl.
- Der Ausgabezahlenbereich stimmt wie bei der Darstellung als Gleitkommazahl mit dem internen überein.

Beispiel (die Zahl −547,13): Mit p₂ = 3, p₁ = 2 lautet das Druckbild `547,13−`. Mit p₂ = 5, p₁ = 3 lautet es `xx547,130−`, wobei x einen Leerschritt bedeutet (vor der ersten Ziffer 5 stehen zwei Leerschritte, weil p₂ = 5 ist). Mit p₂ = 1, p₁ = 2 wird „zg“ gedruckt.

###### Festkommaausgabe

(Handbuch 4.3) Das interne Wort wird als Dualzahl gedeutet und in eine Dezimalzahl umgewandelt; der Druck erfolgt in Dezimalschreibweise. Der Ausgabezahlenbereich ist gleich dem internen: |z| ≤ 2³¹ − 1 = 2 147 483 647. Das negative Vorzeichen steht am Ende der Zahl; bei positivem Vorzeichen wird ein Leerschritt ausgeführt. Die Parameter bestimmen auch die Zahl der gedruckten Zeichen. Es gibt zwei Varianten:

*Variante I (Ansprung 7557, Handbuch 4.3.1).* Zwei Parameter p₂ (Bits z₄ bis z₇, Stellen vor dem Komma) und p₁ (Bits z₈ bis z₁₁, Stellen nach dem Komma), jeweils 0 bis 15. Die Zahl muss vor der Ausgabe kommagerecht aufbereitet sein. Dazu werden die höchstens zehn ausgebbaren Dezimalziffern als d₉ d₈ d₇ d₆ d₅ d₄ d₃ d₂ d₁ d₀ durchnummeriert: p₂ bestimmt, wie viele Ziffern von d₉ ab vor dem Komma berücksichtigt werden, p₁ wie viele Ziffern nach dem Komma gedruckt werden. Bei p₂ = 5 und p₁ = 2 sind d₉ d₈ d₇ d₆ d₅ die Stellen vor dem Komma und d₄ d₃ die Stellen nach dem Komma. Voraussetzung für den kommagerechten Druck ist, dass die gedachte Kommastellung der Zahl der durch p₂ festgelegten entspricht.

- Beispiel: Die Zahl −347,15 soll mit p₂ = 5, p₁ = 2 gedruckt werden; dazu muss intern −34715000 stehen. Das Druckbild ist `xx347,15` (zwei Leerschritte vor der 3).
- Steht in R₁ die Zahl −34715000 und ist p₂ = 3, p₁ = 2, wird `xx3,47−` gedruckt; bei p₂ = 2, p₁ = 1 wird `x0,3−` gedruckt.

*Variante II (Ansprung 7555 ohne Runden, 7556 mit Runden, Handbuch 4.3.2).* Drei Parameter im Einsprungbefehl: p₃ = erste zu druckende Ziffer (Bits z₀ z₁ z₂ z₃), p₂ = Anzahl der Stellen vor dem Komma (z₄ bis z₇), p₁ = Anzahl der Stellen nach dem Komma (z₈ bis z₁₁). Werden die zehn Dezimalziffern wieder von 0 bis 9 durchnummeriert, gibt p₃ (0 ≤ p₃ ≤ 9) die höchste Ziffer an, die bei der Ausgabe berücksichtigt wird. Die kommagerechte Aufbereitung von Variante I ist hier nicht nötig.

- Beispiel: Für p₂ = 5, p₁ = 2 und die interne Festkommazahl 34715, die in der Form 347,15 ausgegeben werden soll, muss p₃ = 6 sein. Steht die Zahl intern als 34715000, muss p₃ = 9 gelten. In beiden Fällen lautet das Druckbild `xx347,15` (zwei Zwischenräume vor der 3).
- Ist die auszugebende Zahl größer, als p₃ angibt (stehen also vor der durch p₃ bestimmten Ziffer Dezimalziffern ungleich Null), wird „zg“ gedruckt. Steht zum Beispiel −34715000 in R₁ und ist p₃ ≤ 6, erfolgt für beliebiges p₂ und p₁ der Druck von „zg“.

###### Tetradenausgabe

(Ansprung 7554) Das interne Maschinenwort wird als Zahl in Tetradendarstellung gedeutet; der Druck erfolgt wie bei Variante II. Im Befehl „Sprung mit Rückkehrabsicht“ sind wie dort die drei Parameter p₃ (Bits z₀ bis z₃, erste zu druckende Ziffer), p₂ (z₄ bis z₇, Stellen vor dem Komma) und p₁ (z₈ bis z₁₁, Stellen nach dem Komma) anzugeben; für p₃ gilt 0 ≤ p₃ ≤ 7. Der Ausgabezahlenbereich ist durch z ≤ 10⁸ − 1 beschränkt und stimmt mit dem internen überein. „zg“ wird auch hier gedruckt, wenn die Zahl größer ist, als p₃ festlegt. Tritt eine Pseudotetrade auf (einer Tetrade entspricht eine Zahl z mit 10 ≤ z ≤ 15), wird „p“ ausgeschrieben.

###### Triadenausgabe auf Lochband

(Ansprung 7563) Der Inhalt von R₁ wird in einer Form gestanzt, in der er vom Rechner wieder eingelesen werden kann. Vor den 11 Triaden werden einmal das Zeichen Zwischenraum „ZR“ und die Eingabekennzeichen K₁ = 0 und K₂ = 0 ausgegeben. Es gibt zwei Ausführungen für die Lochbandausgabe im R 300-Lochbandcode und im FS-Code. Bei beiden wird das Wort durch die Wortmarke Punkt „.“ abgeschlossen.

#### 1.6.3 Ansprungzellen und Anschlussbedingungen

Das Prinzip der Anschluß- und Ansprungzellen steht in Abschnitt 1.3; die folgenden Tabellen legen die Adressen fest. Hinweise zur Benutzung der Bausteine (Versorgen der Zellen auf den Spuren 400 und 7540, Verwendung, Programmeingabe, Zelle drucken, Korrigieren) stehen in Abschnitt 1.6.4.

**Eingabe- und Hilfsprogramme (Anschlußzellen 201 bis 430).** Erläuterung der Quelle (Wortlaut sinngemäß, Seitenabbild „Anschluß- und Ansprungzellen"): Das Minimalprogramm verarbeitet die Kennzeichen K₁ = 3 bis 9 nicht selbst, sondern enthält nur die Anschlußbedingungen für die entsprechenden Leseprogramme.
Wird z. B. K₁ = 5 eingegeben, muss außer dem Minimalprogramm noch der Baustein B 2.2 abgespeichert sein. K₁ = 5 bewirkt dann einen Sprung zu dem in B 2.2 enthaltenen Eingabeprogramm für Dezimalzahlen. Nach dem Einlesen der Zahl erfolgt die Rückkehr zum Minimalprogramm; dieses speichert die Zahl ab und geht über zur Eingabe eines neuen ersten Kennzeichens.

Für die Herstellung der Anschlußbedingungen im Minimalprogramm ist notwendig, dass beim Einlesen eines Eingabebausteins B 2.1, B 2.2 oder B 2.3 bestimmte Zellen im Minimalprogramm versorgt werden. Dem Minimalprogramm muss also mitgeteilt werden, wohin der jeweilige Baustein abgespeichert wird. Als Anschlußzellen werden Speicherplätze der Spur 200–237 verwendet (nach der Quelle „Anschlußzellen“). Den Kennzeichen K₁ entsprechen im Einzelnen die Zellen der folgenden Tabelle.

Anmerkung: K₁ = D bezeichnet die Taste D der Bedienpult-Tastatur, nicht den Buchstaben D des Schreibwerks.

*Tabelle 26*

| Baustein | Programm | Anschlußzelle | Anschlußbedingung |
|---|---|---|---|
| B 2.1 | Eingabe einer Dezimalzahl (Umwandlung in Gleitkommazahl) mit K₁ = 3 | 203 | 02 4000 0253 000. |
| B 2.1 | Eingabe einer Gleitkommazahl mit K₁ = 4 | 204 | 02 4000 0213 000. |
| B 2.2 | Eingabe einer Dezimalzahl (Umwandlung in Festkommazahl, K. h.) mit K₁ = 5 | 205 | 02 4000 0114 000. |
| B 2.3 | Eingabe einer Dezimalzahl mit maximal 8 Ziffern (Umwandlung in Tetraden) mit K₁ = 6 | 206 | 02 4000 0060 000. |
| B 2.3 | Eingabe einer Dezimalzahl mit maximal 8 Ziffern (Umwandlung in Festkommazahl, K. h.) mit K₁ = 7 | 207 | 02 4000 0062 000. |
| B 2.1 | Eingabe von Dezimalzahlen (Umwandlung in Gleitkommazahlen) ohne Kennzeichen im Satz mit K₁ = 8 | 210 | 02 4000 0167 000. |
| B 2.2 | Eingabe von Dezimalzahlen (Umwandlung in Festkommazahlen, K. h.) ohne Kennzeichen im Satz mit K₁ = 9 | 211 | 02 4000 0102 000. |
| B 2.5 | Eingabe von Externbefehlen mit K₁ = + | 220 | 02 4000 0135 000. |
| – | Ansprung der Hilfsprogramme (Bedienungs- und Kontrollprogramme) mit K₁ = D (Taste D der Bedienpult-Tastatur, nicht der Buchstabe D des Schreibwerks) | 224 | |
| B 6.2 | Bereichsausschreiben mit D3 | 403 | 02 10 000. |
| B 6.2 | Bereichsausschreiben mit D4 | 404 | 02 26 000. |
| B 6.2 | Bereichsausschreiben mit D5 | 405 | 02 55 000. |
| B 6.1 | Protokollprogramm mit D6 | 406 | 02 … 000. (Wert fehlt in dieser Dokumentation) |
| B 6.1 | Protokollprogramm mit D7 | 407 | 02 144 000. |
| B 4.1 | Bereichsausstanzen mit D8 | 410 | 02 … 000. (Wert fehlt in dieser Dokumentation) |
| B 6.3 | Vergleichsprogramm mit B0 | 430 | 02 … 000. (Wert fehlt in dieser Dokumentation) |


Die Anschlusszellen 203 bis 211, 220, 222 und 224 liegen im Bereich 0040 bis 0377; das BIS-Minimalprogramm belegt sie mit `.STOP <eigene Adresse>` (Inhalt `020 aaaa`; bis 04.12.2026 `dbn 1`, Inhalt 0, Abschnitt 1.5.2.5 „Anschlusszellen der Kennzeichen K₁ = 3 bis 9, +, B und D“). Der Bereich 0400 bis 0477 mit den Anschlusszellen 403 bis 410 und 430 ist im BIS-Minimalprogramm frei.

**Rechen-, Ausgabe- und Satzeingabeprogramme (Ansprungzellen 7540 bis 7575)**

*Tabelle 27*

| Baustein | Programm | Ansprungzelle | Anschlußbedingung |
|---|---|---|---|
| B 5.5 | Festkommadivision ohne Rückspeicherung | 7540 | 02 217 000. |
| B 5.5 | Festkommadivision mit Rückspeicherung | 7541 | 02 73 000. |
| B 5.4 | Festkommamultiplikation ohne Rückspeicherung | 7542 | 02 132 000. |
| B 5.4 | Festkommamultiplikation mit Rückspeicherung | 7543 | 02 70 000. |
| B 5.3 | Gleitkommadivision ohne Rückspeicherung | 7544 | 02 134 000. |
| B 5.3 | Gleitkommadivision mit Rückspeicherung | 7545 | 02 134 000. |
| B 5.2 | Gleitkommamultiplikation ohne Rückspeicherung | 7546 | 02 34 000. |
| B 5.2 | Gleitkommamultiplikation mit Rückspeicherung | 7547 | 02 34 000. |
| B 5.1 | Gleitkommasubtraktion ohne Rückspeicherung | 7550 | 02 440 000. |
| B 5.1 | Gleitkommasubtraktion mit Rückspeicherung | 7551 | 02 56 000. |
| B 5.1 | Gleitkommaaddition ohne Rückspeicherung | 7552 | 02 140 000. |
| B 5.1 | Gleitkommaaddition mit Rückspeicherung | 7553 | 02 456 000. |
| B 4.5 | Ausgabe von Tetraden in Dezimalschreibweise ohne Runden | 7554 | 02 275 000. |
| B 4.5 | Ausgabe von Festkommazahlen in Dezimalschreibweise ohne Runden (Variante II) | 7555 | 00 27 210. |
| B 4.5 | Ausgabe von Festkommazahlen in Dezimalschreibweise mit Runden (Variante II) | 7556 | 02 14 000. |
| B 4.4 | Ausgabe von Festkommazahlen in Dezimalschreibweise (Variante I) | 7557 | 02 12 000. |
| B 4.3 | Ausgabe einer Gleitkommazahl in Dezimalschreibweise ohne Runden | 7560 | 00 27 210. |
| B 4.3 | Ausgabe einer Gleitkommazahl in Dezimalschreibweise mit Runden | 7561 | 02 156 000. |
| B 4.2 | Ausgabe einer Gleitkommazahl in Gleitkommadarstellung | 7562 | 02 100 000. |
| B 4.1 | Stanzen eines Wortes in Triaden mit K₁ = 0 | 7563 | 02 26 000. |
| B 2.4 | Eingabe von Dezimalzahlen mit Kommainformation (Umwandlung in Festkommazahlen, K. h.) im Satz ohne Kennzeichen | 7564 | 02 45 000. |
| B 2.2 | Eingabe von Dezimalzahlen (Umwandlung in Festkommazahlen, K. h.) im Satz ohne Kennzeichen | 7565 | 02 43 000. |
| B 2.1 | Eingabe von Dezimalzahlen (Umwandlung in Gleitkommazahlen) im Satz ohne Kennzeichen | 7566 | 02 267 000. |
| B 2.1 | Eingabe von Gleitkommazahlen im Satz ohne Kennzeichen | 7567 | 02 270 000. |
| B 2.3 | Eingabe einer Dezimalzahl mit maximal 8 Ziffern (Umwandlung in Tetraden) ohne Kennzeichen | 7570 | 02 14 000. |
| B 2.3 | Eingabe einer Dezimalzahl mit maximal 8 Ziffern (Umwandlung in Festkommazahl, K. h.) ohne Kennzeichen | 7571 | 02 53 000. |
| B 2.4 | Eingabe einer Dezimalzahl mit Kommainformation (Umwandlung in Festkommazahl, K. h.) ohne Kennzeichen | 7572 | 02 53 000. |
| B 2.2 | Eingabe einer Dezimalzahl (Umwandlung in Festkommazahl, K. h.) ohne Kennzeichen | 7573 | 02 121 000. |
| B 2.1 | Eingabe einer Dezimalzahl (Umwandlung in Gleitkommazahl) ohne Kennzeichen | 7574 | 02 335 000. |
| B 2.1 | Eingabe einer Gleitkommazahl ohne Kennzeichen | 7575 | 02 336 000. |

Anmerkung (Deutung, nicht aus der Quelle belegt): Die Zellen 7555 und 7560 enthalten statt eines Sprungs den Maschinenbefehl `210 0027` (Anschlußbedingung `00 27 210.`). Er läuft in die Folgezelle 7556 bzw. 7561 weiter, die den Sprung der Ausgabe mit Runden enthält. Für diese beiden Zellen gilt die Regel aus Abschnitt 1.3 (Baustein trägt nur einen unbedingten Sprung ein) also nicht.

**Funktionen des BIS-Minimalprogramms.** Quelltext `Assembler/Claude/BIS-Minimalprogramm/BIS-Minimalprogramm.asm`, Code in 0040 bis 0377 (Abschnitt 1.5.2.5 „Lage und Aufbau“). Aufruf der Unterprogramme mit `025 <Ansprungadresse>`, Rückkehr zum Aufrufer. Es gibt kein Hauptprogramm. „Prüfskript“ nennt die Tests (`Tests/BIS-Minimalprogramm.test` und die `.test`-Dateien in `Assembler/Claude/BIS-Minimalprogramm/`, Soll in `Test-Ergebnisvergleiche/`).

*Tabelle 28*

| Name | Ansprungadresse | Kurzbeschreibung | Parameterversorgung | Testscript |
|---|---|---|---|---|
| Triadendruck | 0276 | 11 Triaden des Wortes, in Gruppen zu 4 Ziffern | Wort in R1 (7773), Kanal K2 vorher angewählt | `BIS-Minimalprogramm_Test_d` |
| Adressdruck | 0100 | mittlere 4 Triaden (Adressteil) | Wort in R1 (7773), Kanal K2 angewählt | `BIS-Minimalprogramm_Test_d` |
| Befehlsdruck | 0053 | untere 7 Triaden (Befehl) | Wort in R1 (7773), Kanal K2 angewählt | `BIS-Minimalprogramm_Test_d` |
| Eingabe Wort mit Kennzeichen | 0262 | liest K1 K2 und Ziffern bis zum Wortende, liefert das Wort im AC (speichert nicht) | Eingabekanal vorher angewählt (z. B. `H G K1 R`) | `BIS-Minimalprogramm_Test_b`, `_Test_e`, `_Test_f` |
| Eingabe Programmstück (UP-LPR) | 0263 | wie 0262, Wörter fortlaufend ab Hauptleitadresse + RA; endet bei K1 = `/`; Hauptleitadresse mit `2 1 aaaa .`, Relativadresse mit `2 0 aaaa .` vom Band | wie 0262 | `BIS-Minimalprogramm_Test` bis `_Test_g` |
| Adresseneingabe | 0316 | liest bis 8 Oktalziffern mit Wortende, Ergebnis im AC | Eingabekanal angewählt; Rückkehr mit Adresse im AC | `BIS-Minimalprogramm_Test_b` |


#### 1.6.4 Benutzung der Bausteine

Wiedergabe der Quelle (Seitenbilder „Anschlußzellen“ (Fortsetzung), „Verwendung der Bausteine“ und „Bedienungshinweise“, Wortlaut sinngemäß; „Druck des Inhaltes einer beliebigen Zelle“ und „Korrektur von fehlerhaften Plätzen“ folgen dem Wortlaut der Seitenbilder). Was dieses Dokument schon an anderer Stelle enthält,
wird hier nicht wiederholt: das automatische Versorgen der Anschlußzellen 205 und 211 mit der 2. Leitadresse (Beispiel `21 1500.` und `22 1500.`), die Voraussetzung „Spur 200 bis 237 nicht gesperrt“ und die
Zellen 403 bis 410 und 430 der Serviceprogramme stehen in Abschnitt 1.5.2.5 „Anschlusszellen der Kennzeichen K₁ = 3 bis 9, +, B und D“ und in Tabelle 26 (Abschnitt 1.6.3), die Tastenfolgen für den Druck von
Befehlszähler und Akkumulator und für das KEP, auch die bitweise Eingabe über Leser 1, in Abschnitt 1.5.2.4 „Tastenkombinationen“, der Ansprung des Eingabeprogramms mit HGR in Abschnitt 1.5.2.3 „Programme laden“. Die Beschreibung der Serviceprogramme (D0 bis D8, B0) steht in Abschnitt 1.6.5.

**Anschlußzellen der Serviceprogramme und der Spur 7540 (Ergänzung).**

- Die Zellen der Serviceprogramme (D3 bis D5 auf 403 bis 405, D6 und D7 auf 406 und 407, D8 auf 410, B0 auf 430) gelten für die 5-Kanal- und die 8-Kanal-Variante gleichermaßen: **in beiden Codes werden dieselben Speicherplätze als Anschlußzellen verwendet.**
- Auch diese Zellen werden beim Einlesen der Lochbänder für die Bausteine B 6.1, B 6.2, B 6.3 und B 4.1 **automatisch gefüllt**, wenn die Anfangsadresse des Programms als Hauptleitadresse **und** als 2. Leitadresse eingegeben wird.
  Außerdem muss der **Sperrschalter für die Spur 400 geöffnet** sein (vgl. Bedienungsanleitung); die Zellen 403 bis 437 liegen auf dieser Spur.
- Die Anschlußzellen auf der **Spur 7540 bis 7577** (Ansprungzellen der Rechen-, Ausgabe- und Satzeingabeprogramme, Tabelle 27) werden **analog** versorgt: Die Angabe der Anfangsadresse des Bausteins als 2. Leitadresse bewirkt, dass die betreffende Zelle auf der Spur 7540 mit der Anschlußbedingung (im allgemeinen ein Sprung zum jeweiligen Unterprogramm) gefüllt wird.
- Die Quelle fasst alle nicht im Baustein B 1.1 enthaltenen Programme des BIS mit ihren Ansprung- beziehungsweise Anschlußzellen und den Anschlußbedingungen in einer Tabelle zusammen; in diesem Dokument sind das Tabelle 26 und Tabelle 27.

**Verwendung der Bausteine.** Bei der Programmierung mittels des Bausteininterpretiersystems ist zu berücksichtigen, dass in allen Bausteinen markierte Einzelbefehle benutzt werden. Das heißt: Durch die Verwendung eines Unterprogramms des Interpretiersystems wird ein
bestehender Vergleichszustand verändert. Demzufolge können Vergleicher nur zwischen dem Aufruf von Unterprogrammen des BIS erzeugt und abgefragt werden.

**Programmeingabe an einem Beispiel (Bedienungshinweise).** Das Eingabeprogramm des Minimalprogramms für die Eingabe mit Kennzeichen wird auf der Zelle 0000 mit den Eingriffstasten angesprungen (Schalter „H–R“ auf H, Taste G, Schalter „H–R“ auf R; Abschnitt 1.5.2.3 „Programme laden“).
Danach wartet der Automat auf die Eingabe eines ersten Kennzeichens K₁. Beispiel der Quelle: In einem Hauptprogramm (HP) werden zwei Unterprogramme verwendet, das 1. UP und das 2. UP. Das 1. UP benutzt seinerseits das 2. UP als Unterprogramm (UUP). Das HP soll ab der Zelle 3000,
das 1. UP ab der Zelle 3400 und das 2. UP ab der Zelle 3500 gespeichert werden. Das HP ist relativ auf dem Speicherplatz 0004 anzuspringen. Sind die Hilfsadressen nicht auf dem Lochband, werden sie nach dem Ansprung des Eingabeprogramms durch HGR so eingegeben (Schalter „T–S“ auf „T“):

1. **2. UP:** Eingabe der Hauptleitadresse (HLA) `21 3500.`; Einlesen des Bandes mit `H K1 R` bei Leser 1 beziehungsweise `H K2 R` bei Leser 2.
2. **1. UP:** Anwahl der Eingabetasten; Eingabe der HLA `21 3400.` und der 2. Leitadresse (LA) `22 3500.`; Einlesen des Bandes.
3. **Hauptprogramm:** Anwahl der Eingabetasten; Eingabe der HLA `21 3000.`, der 2. LA `22 3400.` und der 3. LA `23 3500.`; Einlesen des Bandes.
4. **Ansprung des Hauptprogramms:** Ist die HLA 3000 nicht zerstört, wird das Programm durch den Sofortbefehl `11 4 000.` angesprungen. Ist die HLA 3000 nicht mehr erhalten, muss ein Sprungbefehl ohne Adressenänderung, der Sofortbefehl `10 3004 000.`, gegeben werden.

**Druck des Inhaltes einer beliebigen Zelle.**

(a) Der Inhalt eines Speicherplatzes a₁ a₂ a₃ a₄ kann durch einen Sofort-Lesebefehl `10 a₁ a₂ a₃ a₄ 211.` in den Akkumulator und durch anschließendes Drücken von **HGÜE** nach der Zelle 7777 transportiert werden.
Nachdem erneut das Eingabeprogramm angesprungen wurde, kann der Inhalt von 7777 durch **D0, D1, D2** wahlweise in Triadendarstellung, als Gleitkommazahl oder als ganze Dezimalzahl ausgeschrieben werden.
Für den Druck in Gleit- beziehungsweise Dezimaldarstellung ist Voraussetzung, dass der Baustein B 4.2 beziehungsweise B 4.4 abgespeichert ist. Insgesamt ergibt sich somit ohne den Lesebefehl die Kombination:

```
H G Ü E G R D { 0 | 1 | 2 }
```

Nach dem Druck wartet der Automat auf die Eingabe des ersten Kennzeichens K₁ (mit Anwahl von Kanal 2).

(b) Der Inhalt der Zelle a₁ a₂ a₃ a₄ (a₁ a₂ a₃ a₄ ≠ 7645, 7647, 7657, 7660, 7661, 7705, 7706, 7710, 7711, 7713, 7714, 7722, 7723, 7725, 7730, 7731, 7737, 7746, 7750, 7753, 7755, 7764, 7771, 7773) kann auch mit Hilfe des Programms „Bereichsausschreiben“ ausgegeben werden. Dazu muss nach der Eingabe der Adresse a₁ a₂ a₃ a₄ eine Endadresse b₁ b₂ b₃ b₄ ≤ a₁ a₂ a₃ a₄ gegeben werden, oder nach der Eingabe von a₁ a₂ a₃ a₄ braucht lediglich zweimal das Schlußzeichen „Punkt“ gegeben zu werden. Damit ergibt sich die Kombination:

```
(HGR) D { 3 | 4 | 5 } a₁ a₂ a₃ a₄ . .
```

Bei Benutzung von D4 und D5 kommen zu den oben angegebenen nicht ausschreibbaren Zellen die Arbeitszellen der Bausteine B 4.2 beziehungsweise B 4.4 hinzu.

**Korrektur von fehlerhaften Plätzen.** Als Beispiel stehen auf den Plätzen 3010, 3011 und 3127 falsche Informationen. Das zugehörige, relativ geschriebene Programm wurde ab 3000 gespeichert. Die Korrektur kann mit Hilfe der Relativadresse (RA) durchgeführt werden:

- (a) Eingabe der HLA: `21 3000.`
- (b) Eingabe der Relativadresse (RA): `20 10.`
- (c) Eingabe der Sollinformation der Zelle 10 laut Programmformular
- (d) Eingabe der Sollinformation der Zelle 11 laut Programmformular
- (e) Eingabe der Relativadresse (RA): `20 127.`
- (f) Eingabe der Sollinformation der Zelle 127 laut Programmformular

#### 1.6.5 Serviceprogramme

Wiedergabe der Quelle (Seitenbilder „Serviceprogramme“ mit den Teilen „Druck von ⟨7777⟩“, „Bereichsausschreiben“, „Protokollprogramm“, „Bereichsausstanzen“ und „Vergleichsprogramm“, Wortlaut sinngemäß). Welche Bausteine die Programme enthalten
und wo ihre Anschlusszellen liegen, steht in Tabelle 4, in Tabelle 19 und 20 (Abschnitt 1.6.1) und in Tabelle 26 (Abschnitt 1.6.3); der Druck einer beliebigen Zelle mit HGÜE und das Bereichsausschreiben mit der Adressliste stehen auch in Abschnitt 1.6.4.
Gliederungsnummern der Quelle sind nicht übernommen.

**Allgemeines.** Serviceprogramme sind für die Testung von Programmen und für die Bedienung des Automaten gedacht. Bei der Abarbeitung eines getesteten Programms werden sie nicht benötigt, sodass sie dann nicht auf dem Speicher zu stehen brauchen.
Alle Serviceprogramme werden mittels der ersten Kennzeichen „B“ und „D“ angesprungen; die Unterscheidung erfolgt durch ein zweites Kennzeichen.

**Druck von ⟨7777⟩ (D0, D1, D2).** Mit Hilfe der Eingriffstasten (HGÜE) kann der Inhalt des Akkumulators nach der Speicherzelle 7777 transportiert werden. Durch anschließendes Drücken von D0, D1, D2 wird der Inhalt von 7777 entweder in Triadendarstellung, als Gleitkommazahl oder als ganze Dezimalzahl ausgeschrieben.
D0, D1, D2 können in beliebiger Reihenfolge hintereinander ausgeführt werden, da durch den Druck der Inhalt von 7777 nicht verändert wird. Bei Verwendung von D1 muss das UP „Gleitkommaausgabe“, bei Benutzung von D2 das UP „Festkommaausgabe, Variante I“ abgespeichert sein.

**Bereichsausschreiben (D3, D4, D5).** Es können Teile von Programmen oder auch ganze Programme, die sich auf dem Speicher befinden, ausgeschrieben werden (mit Ausnahme der durch die Druckprogramme benutzten Zellen). Das Programm druckt den Inhalt aller Zellen ab einer Anfangsadresse a₁ a₂ a₃ a₄ bis zu einer Endadresse b₁ b₂ b₃ b₄ aus.
Bei der spaltenweisen Ausgabe wird die Adresse des jeweiligen Speicherplatzes mit ausgeschrieben.

- **D3.** Nach dem Ansprung des Programms über D3 werden zwei Adressen eingegeben: `D3 a₁ a₂ a₃ a₄. b₁ b₂ b₃ b₄.` Die Ausgabe des Wortes erfolgt als Befehl, wenn die Wortstellen z₀ bis z₁₁ nicht besetzt sind, anderenfalls in Triadendarstellung.
- **D4.** Hier wird eine weitere Unterscheidung durchgeführt. Wenn das Bit z₇ (das höchste Mantissenbit einer Gleitkommazahl) besetzt ist, wird der Inhalt des Speicherplatzes als Gleitkommazahl ausgegeben. Ist z₇ = 0, so erfolgt der Druck als Befehl oder als 11-stellige Oktalzahl.
  Eingabebild: `D4 a₁ a₂ a₃ a₄. b₁ b₂ b₃ b₄.` Bei Verwendung von D4 muss das UP „Gleitkommaausgabe“ abgespeichert sein.
- **D5.** Hier werden bei der Ausgabe die Unterscheidungen Festkommazahl, Befehl und Oktalzahl gemacht. Ist das letzte Bit z₃₂ nicht besetzt, so wird der Inhalt der Speicherzelle als ganze Dezimalzahl ausgegeben.
  Eingabebild: `D5 a₁ a₂ a₃ a₄. b₁ b₂ b₃ b₄.` Bei Benutzung von D5 muss das UP „Festkommaausgabe, Variante I“ abgespeichert sein.

Hat man eine Adresse falsch eingegeben, so kann man mit Zwischenraum löschen. Anschließend ist das Hilfsprogramm erneut durch D3, D4 oder D5 anzuspringen.

**Protokollprogramm (D6, D7).** Das Protokollprogramm wird zum Testen eines Programms benötigt. Es arbeitet das vorgegebene Hauptprogramm Befehl für Befehl ab. Es wird durch D6 oder D7 angesprungen.

- **D6:** Der Inhalt des Akkumulators wird entweder als Oktalzahl oder als Gleitkommazahl gedruckt. Ist das höchste Mantissenbit z₇ besetzt, so erfolgt die Ausgabe als Gleitkommazahl, ansonsten in Triadendarstellung. Bei Ansprung durch D6 muss das UP „Gleitkommaausgabe“ abgespeichert sein.
- **D7:** Bei der Ausgabe des Akkumulatorinhaltes wird zwischen Oktalzahl und Festkommazahl unterschieden, und zwar mit Hilfe des Bits z₃₂. Ist dieses Bit nicht besetzt, so wird der Akkumulatorinhalt als ganze Dezimalzahl gedruckt. Bei Ansprung durch D7 muss das UP „Festkommaausgabe, Variante I“ abgespeichert sein.

Nach dem Ansprung durch D6 oder D7 wird durch Eingabe eines weiteren Zeichens entschieden, ob und welche Unterprogramme mit zu protokollieren sind. Es bewirkt:

- 0: alle UP werden protokolliert.
- 1: UP werden nicht protokolliert.
- 2: UP des BIS werden nicht protokolliert.
- 3: alle UP, die durch den Operationsteil 025 angesprungen werden, werden nicht protokolliert.

Danach wird die Adresse des ersten zu protokollierenden Befehls angegeben. Die folgende Eingabe von zwei weiteren Adressen legt fest, von welcher Anfangsadresse bis zu welcher Endadresse der Akkumulatorinhalt auszudrucken ist. Nachdem bis zu dieser Endadresse protokolliert worden ist, geht der Automat in den Zustand „unbedingter Stopp“.
Wird der unbedingte Stopp übergangen (zum Beispiel mit Hilfe der Starttaste, vgl. Bedienungsanleitung), kann durch Eingabe der Kennzeichen „D“ oder „B“ entschieden werden, ob der Inhalt von Speicherzellen ausgedruckt oder ob das Protokollieren fortgesetzt werden soll.
Falls das Kennzeichen „D“ eingegeben wird, erfolgt die weitere Eingabe analog zum Bereichsausschreiben. Das heißt, beim Ausschreiben bewirkt die Angabe von:

- D3: die Unterscheidung Triadendarstellung – Befehl.
- D4: die Unterscheidung Triadendarstellung – Befehl – Gleitkommazahl.
- D5: die Unterscheidung Triadendarstellung – Befehl – Festkommazahl.

Danach kann erneut eines der Kennzeichen „B“ oder „D“ eingegeben werden. Wird das Kennzeichen „B“ gegeben, so sind anschließend eine neue Anfangs- und eine neue Endadresse anzugeben. In diesem Fall wird das Protokollieren mit Ausgabe des Akkumulatorinhaltes zwischen den beiden neuen Adressen fortgesetzt.
Das Eingabebild hat damit die Gestalt:

```
D { 6 | 7 } { 0 | 1 | 2 | 3 }  a. b₁. c₁.  { D (Eingabebild Bereichsausschreiben) | B b₂. c₂. }  { D | B }  usw.
```

Dabei sind: a die Adresse des ersten zu protokollierenden Befehls, b die Adresse, ab der die Ausgabe des Akkumulatorinhaltes erfolgt, und c die Adresse, bis zu der die Ausgabe des Akkumulatorinhaltes erfolgt.

Das Protokollprogramm druckt aus:

| bei | Ausdruck |
|---|---|
| Sprungbefehlen | Zieladresse des Sprunges und Akkumulatorinhalt nach Ausführung des Sprunges |
| Anwahlbefehlen | `AW K` mit K = 0, 1 oder 2 (Anwahl von K0, K1 oder K2) |
| Eingabebefehlen | `EG B` (B = Adresse der Eingabebahn) |
| X-Befehlen | `X` |
| Sprungbefehlen mit Rückkehrabsicht | `UP a` (a = Zieladresse des Sprungbefehls) |
| Überlauf | `a` (a = Adresse des Befehls, bei dem der Überlauf eingetreten ist) |

Bei Druckbefehlen werden nur Kleinbuchstaben berücksichtigt, und nach jedem Druckbefehl wird der Akkumulatorinhalt ausgegeben. Bei bedingten Sprungbefehlen mit Rückkehrabsicht erfolgt keine Rückkehr zum Hauptprogramm, wenn der Sprung ausgeführt wird (Bedingung: Schalter „SP“ gesetzt).
Nach dem Druck von `EG B` und `X` bei Eingabe- beziehungsweise X-Befehlen geht der Rechner in unbedingten Stopp. Das Protokollieren kann mit Hilfe der folgenden Tastenkombination fortgesetzt werden:

```
„H“ „Starttaste“ E E E E G Ü E G M↓ E M↑ „SP“ setzen R
```

Es wird die Adresse des nächsten abzuarbeitenden Befehls und der durch den Eingabe- beziehungsweise X-Befehl entstandene Akkumulatorinhalt in Triadendarstellung ausgegeben.

**Bereichsausstanzen (D8).** Nach dem Ansprung des Programms durch D8 sind zwei Adressen a₁ a₂ a₃ a₄ und b₁ b₂ b₃ b₄ einzugeben. Es wird der Inhalt aller Zellen ab a₁ a₂ a₃ a₄ bis b₁ b₂ b₃ b₄ ausgestanzt. Die Ausgabe erfolgt in Triadendarstellung mit K₁ = 0 und K₂ = 0.
Nach dem Stanzen von 11 Triaden wird das Zeichen „Punkt“ als Wortmarke ausgegeben. Zwischen zwei Worten wird zweimal „ZR“ gestanzt. Die Hauptleitadresse wird als Anfangsadresse mit `21 a₁ a₂ a₃ a₄.` gelocht.
Nach Ausgabe des Inhaltes der durch die Endadresse angegebenen Speicherzelle wird das Lochbandschlußzeichen „/“ (Schrägstrich) gestanzt.
Eingabebild: `D8 a₁ a₂ a₃ a₄. b₁ b₂ b₃ b₄.` Bei Eingabe einer falschen Adresse kann mit Zwischenraum gelöscht und das Stanzprogramm mit D8 neu angesprungen werden. Die Ausgabe kann sowohl im 5-Kanal-Fernschreib-Code als auch im 8-Kanal-R-300-Code erfolgen.

**Vergleichsprogramm (B0).** Das Programm kann mit B0 oder einem Sofort-Sprungbefehl zur Anfangsadresse erreicht werden. Nach dem Ansprung des Programms ist das Eingabegerät manuell anzuwählen.
Mit Hilfe des Vergleichsprogramms wird eine über die Tastatur, das Schreibwerk oder die Lochbandleser eingegebene Information mit der zugehörigen im Speicher stehenden Information verglichen. Stimmen die Werte nicht überein, werden die Adresse des Speicherplatzes, bei dem der Unterschied auftrat,
die zugehörige Information auf dem Lochband und der Inhalt der Zelle in Triadendarstellung gedruckt, in den Spalten:

```
Adresse    Information auf dem Lochband    Information auf dem Speicher
```

Das Vergleichsprogramm speichert die eingelesenen Informationen nicht ab. Es verarbeitet nur Worte mit Eingabekennzeichen. Wenn die Hilfsadressen (zum Beispiel HLA) nicht auf dem Lochband stehen, müssen sie vor der Anwahl des Eingabegerätes eingegeben werden.
Wird der zu vergleichende Lochstreifen über Leser 1 eingelesen, so hält der Rechner nach jeder Ausgabe an. In diesem Fall ist durch die Tastenkombination `H K1 R` wieder Kanal 1 anzuwählen. Durch die Verwendung von Leser 2 kann dieser Nachteil umgangen werden.


## 2 FIPS

Für das FIPS werden spezielle Rechenunterprogramme und E/A-Unterprogramme benutzt und die (neben den allgemeinen Externbefehlen) geltenden speziellen Externbefehle. Das FIPS besteht aus einem modifizierten Minimalprogramm und den integrierten Bausteinen. Die Modifikationen gegenüber dem BIS-Minimalprogramm und die veränderten Bedeutungen der Kennzeichen K₁ = 3..9 sind nur indirekt bekannt. Im Folgenden werden die für das FIPS geltenden, geänderten Kennzeichen K₁ beschrieben.

### 2.1 Notwendige Teilprogramme und benutzte Bausteine

Da von den Festkommaoperationen nur die Addition und Subtraktion verdrahtet sind, müssen die folgenden Unterprogramme im Interpretiersystem bereitgestellt werden:

- Festkommamultiplikation (B 5.4)
- Festkommadivision (B 5.5)

Weiterhin werden Programme für die Ein- und Ausgabekonvertierung der definierten Festkommadarstellung benötigt:

- Eingabekonvertierung (B 2.2 und B 2.3)
- Ausgabekonvertierung (B 4.4 und B 4.5)

Anmerkung (nicht Wortlaut der Quelle): Die Quelle nennt die beiden Konvertierungsprogramme nur als „Eingabekonvertierungsprogramm“ und „Ausgabekonvertierungsprogramm“. Die Nummern der Bausteine sind aus Abschnitt 1.6.1 zugeordnet: B 5.4 enthält die Festkommamultiplikation, B 5.5 die Festkommadivision.
B 2.2 und B 2.3 lesen Dezimalzahlen und konvertieren sie in Festkommazahlen, Komma hinten (K₁ = 5, 7 und 9; B 2.3 liest außerdem Tetraden, K₁ = 6). B 4.4 und B 4.5 geben Festkommazahlen, Komma hinten, in Dezimalschreibweise aus (B 4.5 auch Tetraden). Die definierte Festkommadarstellung ist die FIPS-Festkommazahl (Abschnitt 1.2). B 2.4 (mit Kommainformation) gehört zum FIPS-V (Kapitel 3).


### 2.2 Kennzeichen K₁ des FIPS

Die folgenden Abschnitte geben die Seiten der Quelle zu den Kennzeichen K₁ = 0, 1, 2, 3, 4, 5, 8, WM, /, ZR, B und D wieder. Die Oktalstellen eines Wortes heißen t₀ bis t₁₀ (t₁₀ links), LA ist die Leitadresse, WM die Wortmarke.

**Nummerierung der Oktalstellen (Triaden).** Ein Maschinenwort hat 33 Bit z₀ bis z₃₂, das sind elf Triaden zu je 3 Bit (eine Triade = eine Oktalziffer). Die Triaden heißen t₁₀ bis t₀ und werden von **rechts nach links hochgezählt**: t₀ ist die rechte Stelle (z₃₀–z₃₂), t₁₀ die linke (z₀–z₂, mit dem Vorzeichenbit z₀). Die Zählung der Bit z₀, z₁, … läuft dagegen von links nach rechts. Im Befehlswort ist t₀ bis t₂ der Operationsteil, t₃ bis t₆ der Adreßteil, t₇ bis t₁₀ die vorderen vier Triaden (Adressenänderung, vgl. K₁ = 0).

| Oktalstelle (Triade) | t₁₀ | t₉ | t₈ | t₇ | t₆ | t₅ | t₄ | t₃ | t₂ | t₁ | t₀ |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Dualstellen | z₀–z₂ | z₃–z₅ | z₆–z₈ | z₉–z₁₁ | z₁₂–z₁₄ | z₁₅–z₁₇ | z₁₈–z₂₀ | z₂₁–z₂₃ | z₂₄–z₂₆ | z₂₇–z₂₉ | z₃₀–z₃₂ |
| Beispielwort dual | 011 | 101 | 000 | 111 | 010 | 110 | 011 | 101 | 001 | 100 | 111 |
| Beispielwort oktal | 3 | 5 | 0 | 7 | 2 | 6 | 3 | 5 | 1 | 4 | 7 |

*Abbildung Q5 (Seite der Quelle, selbst als Tabelle wiedergegeben): Bezeichnung der Oktal- und Dualstellen am Beispielwort 35072635147.*

**K₁ = 0: abzuspeicherndes Maschinenwort**

Eingabebild: `0 K₂ t₁₀ t₉ t₈ t₇ t₆ t₅ t₄ t₃ t₂ t₁ t₀ WM`

- Es können höchstens 11 Oktalziffern entsprechend der Triadenschreibweise eingegeben werden. Bei mehr als 11 Ziffern gehen die zuerst eingegebenen verloren.
- Die Eingabe erfolgt ohne Konvertierung. Führende Nullen brauchen nicht eingegeben zu werden.
- Ist eine Null auf einen Speicherplatz einzuschreiben, kann die kürzere Darstellung „0WM“ (K₁ = 0, K₂ = WM) verwendet werden.
- Mit K₁ = 0 können z. B. Maschinenbefehle und alphanumerische Zeichen, die entsprechend Tabelle 1 der Quelle verschlüsselt sind, eingegeben werden.
- In Abhängigkeit vom zweiten Kennzeichen K₂ wird vor der Abspeicherung eventuell eine Adressenänderung 1. Art durchgeführt. Sie bezieht sich auf die Oktalstellen t₃ bis t₁₀. Damit können z. B. bei Maschinenbefehlen auch die ersten 4 Oktalstellen einer Adressenänderung unterzogen werden.

K₂ kann die Werte 0 bis 9 annehmen (vgl. K₁ = 2):

- K₂ = 0: Das eingegebene Wort wird ohne Adressenänderung abgespeichert.
- K₂ = 1: Vor der Abspeicherung wird zu den Oktalstellen t₃ bis t₁₀ die 1. LA addiert.
- K₂ = 2: Vor der Abspeicherung wird zu den Oktalstellen t₃ bis t₁₀ die 2. LA addiert.
- …
- K₂ = 9: Vor der Abspeicherung wird zu den Oktalstellen t₃ bis t₁₀ die 9. LA addiert.

Beispiel 5 (der Quelle): Leitadressen `21 2000 2000.` (1. LA), `23 4000.` (3. LA), `24 3000 0000.` (4. LA); danach:

| Eingabe | Wirkung (Quelle) |
|---|---|
| `00 372 4570 421.` | Das Maschinenwort wird ohne Adressenänderung abgespeichert. |
| `01 13 0100 211.` | Es wird das Maschinenwort `2013 2100 211` abgespeichert. |
| `03 025.` | Es wird das Wort `4000 025` abgespeichert. |
| `04.` | Es wird das Wort `3000 0000 000` abgespeichert. |

**K₁ = 1: Sofort-Maschinenbefehl**

Eingabebild: `1 K₂ b₁ b₂ b₃ b₄ a₁ a₂ a₃ a₄ BAZ WM`

- Es können höchstens 11 Oktalziffern entsprechend der Triadenschreibweise eingegeben werden. Bei mehr als 11 Ziffern gehen die zuerst eingegebenen verloren. Die Eingabe erfolgt ohne Konvertierung. Führende Nullen brauchen nicht eingegeben zu werden (z. B. b = 0). Das zweite Kennzeichen K₂ hat dieselbe Bedeutung wie bei K₁ = 0.
- Ein Sofortbefehl wird in einer festen Zelle gespeichert und anschließend angesprungen, d. h. er wird sofort abgearbeitet. Diese Befehle werden u. a. zum Anspringen von Maschinenprogrammen (Sprungbefehl) und zum Lesen von einzelnen Zellen (Lesebefehl) verwendet.
- Wenn der Sofortbefehl kein Sprungbefehl ist, geht der Automat nach Ausführung des Befehls in den Zustand „unbedingter Stop“. Durch Drücken der Starttaste „ST“ wird derselbe Befehl mit der um eine Einheit erhöhten Adresse durchgeführt. Danach geht der Automat wieder in „unbedingten Stop“ usw. Eine Rückkehr zur Eingabe eines beliebigen ersten Kennzeichens ist durch die Schalterkombination „H G R“ möglich.
- Bemerkung: Die Darstellung „1WM“ (K₁ = 1, K₂ = WM) hat dieselbe Wirkung wie „0WM“ (s. K₁ = 0).

Beispiel 6 (der Quelle): Leitadressen `21 3000.` (1. LA), `22 3200.` (2. LA); danach:

| Eingabe | Wirkung (Quelle) |
|---|---|
| `10 2000 000.` | Sprung zur Adresse 2000 in ein Maschinenprogramm. |
| `11.` | Sprung zur Adresse 3000 in ein Maschinenprogramm. |
| `12 5 211.` | Der Inhalt der Zelle 3205 wird in den Maschinenakkumulator gebracht. |

**K₁ = 2: Hilfsadressen**

*Leitadressen.* Eingabebild: `2 K₂ b₁ b₂ b₃ b₄ a₁ a₂ a₃ a₄ WM`

- Es können höchstens 8 Oktalziffern, die zwei oktalen Adressen b = b₁b₂b₃b₄ und a = a₁a₂a₃a₄ darstellen, entsprechend der Triadenschreibweise eingegeben werden. Bei mehr als 8 Ziffern gehen die zuerst eingegebenen verloren.
- Die Eingabe erfolgt ohne Konvertierung. Führende Nullen brauchen nicht eingegeben zu werden, z. B. bei b = 0. Die 8 Oktalziffern werden auf festen Speicherplätzen in den Oktalstellen t₃ bis t₁₀ gespeichert (Abbildung Q4).

| t₁₀ | t₉ | t₈ | t₇ | t₆ | t₅ | t₄ | t₃ | t₂ | t₁ | t₀ |
|---|---|---|---|---|---|---|---|---|---|---|
| b₁ | b₂ | b₃ | b₄ | a₁ | a₂ | a₃ | a₄ | 0 | 0 | 0 |

*Abbildung Q4 (Abb. 4 der Quelle): Speicherung der Leitadresse.*

- In Abhängigkeit vom 2. Kennzeichen werden die verschiedenen Leitadressen eingestellt. Die Leitadressen werden erst durch die Eingabe entsprechender neuer Leitadressen zerstört.

*1. Leitadresse.* Eingabebild: `2 1 b₁ b₂ b₃ b₄ a₁ a₂ a₃ a₄ WM`

- Mit Hilfe der 1. Leitadresse wird der Speicherbefehl für die einzugebenden Worte in einer festen Zelle aufgebaut. Außerdem dient sie zur Adressenänderung 1. Art (s. K₁ = 0, 1, 4).
- Die Abspeicherung der einzugebenden Worte erfolgt fortlaufend in natürlicher Reihenfolge ab der in der 1. LA angegebenen Adresse a = a₁a₂a₃a₄. Dabei wird nach jeder erfolgten Eingabe die Adresse a des Speicherbefehls um eine Einheit erhöht.

Beispiel 3 (der Quelle):

| Eingabe | Wirkung (Quelle) |
|---|---|
| `21 2000.` | Die Abspeicherung der nachfolgend einzugebenden Worte erfolgt ab Zelle 2000. |
| `21 2000 3000.` | Die Abspeicherung der einzulesenden Worte beginnt ab Speicherplatz 3000. |
| `21 4100 4100.` | Die Abspeicherung der einzugebenden Worte erfolgt ab Zelle 4100. |

*2. bis 9. Leitadresse.* Eingabebilder: `2 2 b₁b₂b₃b₄ a₁a₂a₃a₄ WM` (2. LA), `2 3 …` (3. LA), … , `2 9 …` (9. LA).

- Die 2. bis 9. Leitadresse haben keinen Einfluss auf die laufende Speicherung der Informationen. Sie dienen ausschließlich der Adressenänderung 1. Art (s. K₁ = 0, 1, 4).
- Bemerkung: Mit Hilfe der Adresse b = b₁b₂b₃b₄ kann bei einem abzuspeichernden Maschinenwort eine Adressenänderung mit den vorderen 4 Triaden t₇ bis t₁₀ durchgeführt werden.

*Relativadresse.* Eingabebild: `2 0 a₁ a₂ a₃ a₄ WM`

- Bei der Relativadresse ist nur die Eingabe der Adresse a sinnvoll. Mit Hilfe dieser Adresse kann die Abspeicherung in natürlicher Reihenfolge unterbrochen werden. Sie bewirkt einen Neuaufbau des Speicherbefehls. Die Abspeicherung in natürlicher Reihenfolge wird ab der Adresse fortgesetzt, die sich aus der Addition der in der 1. LA angegebenen Adresse a und der Relativadresse ergibt. Diese Adressenaddition erfolgt oktal modulo 10 000. Die 1. LA wird dabei nicht zerstört. Die Relativadresse steht danach nicht mehr zur Verfügung.

Beispiel 4 (der Quelle): `21 4100.` (1. LA), dann `20 20.`: die Abspeicherung der nachfolgenden Worte erfolgt ab Zelle 4120. `21 2000 2000.`, dann `20 5.`: die Abspeicherung erfolgt ab Zelle 2005.

**K₁ = 3: Dezimalzahl**

Eingabebild: `3 (−) d₉ d₈ d₇ d₆ d₅ d₄ d₃ d₂ d₁ d₀ WM`

- Nach dem Kennzeichen K₁ = 3 folgt eine Dezimalzahl in üblicher Schreibweise. Bei der Eingabe wird das Komma überlesen. Die Zahl wird als ganz interpretiert. Die Kommastellung der einzugebenden Zahl ist vom Programmierer zu berücksichtigen bzw. bei der Erstellung der Daten zu beachten.
- Ein positives Vorzeichen ist zu unterdrücken. Bei einer negativen Zahl kann das Vorzeichen an beliebiger Stelle vor dem Schlusszeichen WM stehen.
- Es können ganze Zahlen aus dem Bereich |D| ≤ 2³¹ − 1 = 2 147 483 647 eingegeben werden. Bei Überschreiten des Zahlenbereiches wird die Zahl verfälscht. Eine Null kann durch die Darstellung „3WM“ (K₁ = 3, dᵢ = 0, i = 0, …, 9) eingegeben werden.
- Die Dezimalzahl wird bei der Eingabe in die im Abschnitt 1.2 der Quelle beschriebene Interndarstellung konvertiert.

Beispiel 9 (der Quelle): Die Zahlen 12,25; 0,35 und −13,3 sind mit gleicher Stellenanzahl (2 Stellen nach dem Komma) einzugeben:

| Eingabe | |
|---|---|
| `3 12,25.` | |
| `3 0,35.` | |
| `3 −13,30.` oder `3 13,30−.` oder auch `3 13−30.` | Die dritte Zahl wurde aufgefüllt. |

Die Kommas werden überlesen, sodass die Zahlen 1225; 35 und −1330 gespeichert werden.

Zusammenfassendes Beispiel (der Quelle): Es liegt ein Hauptprogramm vor, das relativ bezüglich der 1., 2. und 4. LA programmiert ist. Ab 2. LA steht ein Unterprogramm, ab 4. LA ein Zahlenfeld. Die Eingabe der Programme, Zahlen und Hilfsadressen erfolgt in der Reihenfolge (1. LA = 3000, 2. LA = 4000, 4. LA = 4300):

| Nr. | Eingabe | Bedeutung |
|---|---|---|
| 1 | `21 3000.` | 1. LA des Hauptprogramms |
| 2 | `22 4000.` | 2. LA |
| 3 | `24 4300.` | 4. LA |
| 4 | Eingabe Hauptprogramm | |
| 5 | `21 4000.` | 1. LA des UP = 2. LA des Hauptprogramms |
| 6 | Eingabe Unterprogramm | |
| 7 | `21 4300.` | 1. LA des Zahlenfeldes = 4. LA des Hauptprogramms |
| 8 | Eingabe Zahlenfeld | |

**K₁ = 4: abzuspeichernder Externbefehl**

Eingabebild: `4 K₂ S₁ S₂ I a₁ a₂ a₃ a₄ WM (p₃ p₂ p₁)`; die Klammer (p₃ p₂ p₁) ist der Operationszusatz.

- Der Operationsteil des Externbefehls besteht aus den beiden Oktalziffern S₁ und S₂. Die Stelle I trägt die Nummer des jeweiligen Indexregisters. Die Grundadresse wird durch die vier Oktalziffern a₁a₂a₃a₄ angegeben. Führende Nullen bei der Adresse dürfen nicht weggelassen werden.
- Bei einer Gruppe von Externbefehlen ist nach WM die Angabe eines Operationszusatzes notwendig. Dieser kann höchstens 3 Parameter p₁, p₂ und p₃ umfassen. Die Angaben erfolgen dabei dezimal.
- Das zweite Kennzeichen K₂ hat dieselbe Bedeutung wie bei K₁ = 0 bzw. K₁ = 1. Es gibt an, mit welcher Leitadresse eventuell vor der Abspeicherung eine Adressenänderung 1. Art erfolgt. Diese Adressenänderung wird bei den Externbefehlen so durchgeführt, dass zur Grundadresse a die in der entsprechenden Leitadresse angegebene Adresse a oktal modulo 10 000 addiert wird.
- Bei der Eingabe wird der Externbefehl in die in Abschnitt 2.3 (Abbildung Q2) angegebene interne Darstellung überführt. Dabei erfolgt auch eine Umschlüsselung des Operationscodes S₁S₂.
- Die Externbefehle werden wegen ihrer zentralen Stellung im System „FIPS I“ gesondert behandelt (s. Kapitel 3 der Quelle).
- Bemerkung: Die Darstellung „4WM“ (K₁ = 4; K₂ = WM) hat dieselbe Wirkung wie „0WM“ bzw. „1WM“: Abspeichern einer Null (s. K₁ = 0).

Beispiel (der Quelle): Leitadressen `21 3000 2000.` (1. LA) und `22 2500.` (2. LA); danach:

| Eingabe | Wirkung (Quelle) |
|---|---|
| `41 71 5 0005.` | Es wird der Externbefehl `71 5 2005` in die Interndarstellung überführt und abgespeichert. |
| `42 40 2 0000.` | Es wird der Externbefehl `40 2 2500` in die interne Darstellung überführt und abgespeichert. |
| `40 30 1 0100.` | Es wird der Externbefehl `30 1 0100` in die Interndarstellung überführt und abgespeichert. |

**K₁ = 5: Sprungbefehl extern**

Eingabebild: `5 a₁ a₂ a₃ a₄ WM b₁ b₂ b₃ b₄ WM`

- Nach dem ersten Kennzeichen K₁ = 5 sind zwei oktale Adressen a und b, jeweils durch WM abgeschlossen, einzugeben. Führende Nullen können bei der Angabe der Adressen unterdrückt werden.
- Mit Hilfe dieses Sprungbefehls kann ein Programm, das sich auf die interpretierende Abarbeitung von Extern- bzw. Maschinenbefehlen bezieht, angesprungen werden. Die Ansprungadresse wird durch die Adresse a = a₁a₂a₃a₄ bestimmt.
- Mit Hilfe der zweiten Adresse b = b₁b₂b₃b₄ kann für Testzwecke nach einem Teil der interpretierend abzuarbeitenden Befehle eine Programmunterbrechung erreicht werden. Dabei wird das laufende Programm nach der Abarbeitung des in der Zelle b gespeicherten Befehls gestoppt. Danach können über Hilfsprogramme die Inhalte von Zellen, z. B. von R und Iₙ (n = 1, …, 7), ausgeschrieben werden. Anschließend ist eine Programmfortsetzung möglich (s. Abschnitt 6.2 der Quelle). Wird keine Unterbrechung des laufenden Programms gewünscht, ist die Adresse b zu unterdrücken (b = 0).

Beispiel 8 (der Quelle):

| Eingabe | Wirkung (Quelle) |
|---|---|
| `5 2000. 2126.` | Sprung zur Adresse 2000 in ein interpretierend arbeitendes Programm. Unterbrechung des Programms nach Abarbeitung des Befehls auf 2126. |
| `5 2000. .` | Sprung zur Adresse 2000 in ein interpretierend arbeitendes Programm. |

**K₁ = 6, 7, 9: nicht belegt**

Beim FIPS sind die Kennzeichen K₁ = 6, 7 und 9 nicht belegt.

**K₁ = 8: Dezimalzahlen im Satz**

- Durch das 1. Kennzeichen K₁ = 8 wird ein Programm ausgewählt, das die hintereinanderfolgende Eingabe von Dezimalzahlen ohne Angabe eines 1. Kennzeichens ermöglicht.
- Es werden Dezimalzahlen der gleichen Darstellung wie bei K₁ = 3 eingelesen. Zur Eingabe einer Null genügt die Angabe der Wortmarke.
- Die Anfangsadresse der fortlaufenden Speicherung wird durch die Adresse a der 1. LA bestimmt. Sie ist vor dem ersten Kennzeichen K₁ = 8 zu geben.
- Die einzugebenden Zahlen können satzweise durch das Zeichen „Satzmarke/WRZL“ in der 8-Kanal-Variante und durch das Zeichen „:“ in der 5-Kanal-Variante zusammengefasst werden. Diese Zeichen schließen die Funktion der Wortmarke nicht ein.
- Ein Satz von Dezimalzahlen kann in der 8-Kanal-Version durch die Zeichen „Irrung Satz“ bzw. Apostroph „'“ und in der 5-Kanal-Version durch das Zeichen „H“ gelöscht werden. Das Irrungszeichen kann an einer beliebigen Stelle des Satzes, aber vor dem entsprechenden Satzschlusszeichen, gegeben werden.
- Ein besonderes Lochbandschlusszeichen existiert nicht. Die Rückkehr zur Eingabe eines beliebigen ersten Kennzeichens ist durch die Schalterkombination H G R möglich.

Beispiel 10 (der Quelle), wie gedruckt: Die Zahlen 18 543; 15 667; −18 241; −1226; −15; 220 sind ab 3000 zu speichern. Eingabe der 1. LA `21 3000.`, Eingabe des ersten Kennzeichens K₁ = 8, Eingabe der Zahlen (hier zu zwei Sätzen zusammengefasst):

| Eingabe | Bemerkung |
|---|---|
| `18 543.` | |
| `15 667.` | |
| `−18 241.` | |
| (Satzschlusszeichen „WRZL“ bzw. „:“) | |
| `−1 236.` | |
| `−15.` | |
| `220.` | |
| (Irrungszeichen „'“ bzw. „H“) | Der Satz wird gelöscht. |
| `−1 226.` | |
| `−15.` | |
| `220.` | |

Die Zahlen werden auf den Speicherplätzen 3000 bis 3005 gespeichert. Auf das Satzschlusszeichen des letzten Satzes kann verzichtet werden.

**K₁ = WM: Wortmarke**

Das erste Kennzeichen K₁ = WM (Punkt „.“ bzw. „Tab“ bei 8-Kanal, Punkt „.“ bei 5-Kanal) führt zum Löschen des durch den Abspeicherbefehl bestimmten Speicherplatzes. Es hat dieselbe Wirkung wie zum Beispiel die Darstellung „0WM“ (K₁ = 0, K₂ = WM; s. Abschnitt 2.2.2 der Quelle).

**K₁ = / : Lochbandschlusszeichen**

Mit Hilfe dieses Kennzeichens kann der Lochbandtransport bei der Eingabe mit Kennzeichen gestoppt werden. Beim Lesen dieses Zeichens geht der Automat, falls der Selektor „BS“ eingerastet ist, in den Zustand „bedingter Stop“. Die Eingabe wird mit der Eingabe eines ersten Kennzeichens fortgesetzt, wenn der Schalter „BS“ gelöst oder die Taste „ST“ gedrückt wird oder wenn der Schalter „BS“ nicht eingerastet war.

**K₁ = ZR: Zwischenraum**

„ZR“ als erstes Kennzeichen ist wirkungslos. Es wird überlesen. Es kann zur Gliederung des Lochbandes benutzt werden.

**K₁ = B, K₁ = D: Programme mit B- und D-Taste**

Mit Hilfe dieser Kennzeichen werden Bedienungs- und Kontrollprogramme angesprungen. Die Beschreibung dieser Programme erfolgt in dem Kapitel 6 der Quelle.

Anmerkung (Lesehilfe, nicht Wortlaut der Quelle): Die Beispielwörter zu Beispiel 5 sind nachgerechnet (`01 13 0100 211.`: 0013 0100 + 2000 2000 = 2013 2100, Rest 211; `03 025.`: 3. LA = 0000 4000; `04.`: 4. LA = 3000 0000). Die Fußnoten der Quelle zu „Maschinenbefehle“ (K₁ = 0) und „Sofort-Maschinenbefehl“ (K₁ = 1) und die „Tabelle 1“ der Quelle (Zeichenschlüssel) lagen nicht vor. Verweise wie „Abschnitt 1.2“, „Kapitel 3“, „Abschnitt 2.2.2“, „Abschnitt 6.2“ und „Kapitel 6“ in 4.2 sind Abschnittsnummern der Quelle, nicht dieses Dokuments.
Beispiel 10 (K₁ = 8) nennt im Aufgabentext −1226, im ersten Satz der Eingabe steht „−1 236.“, im zweiten „−1 226.“ (wie gelesen). In den Beispielen zu K₁ = 3 und K₁ = 8 sind die Tabellen und die Spalte „Bemerkung“ die Wiedergabe der Quellenseiten in Tabellenform.

### 2.3 Externbefehle des FIPS

Durch die Externbefehle wird im wesentlichen ein Einadressautomat mit 7 Indexregistern simuliert, obwohl eine bestimmte Gruppe von Externbefehlen praktisch die Wirkung von Zweiadressbefehlen hat (Verknüpfung zwischen Indexregister und einer Zelle des Hauptspeichers). Darüber hinaus gibt es Externbefehle, die wie (1 + 1)-Adressbefehle wirken (z. B. Schreibwerkfunktionen mit anschließendem unbedingten Sprung).

Zur Darstellung eines Externbefehls werden intern die Bits z₀ bis z₃₁ benutzt. Die Dualstelle z₃₂ ist immer mit 1 besetzt. Die Bits z₀ bis z₅ enthalten den Operationscode, die Bits z₆ bis z₈ bezeichnen die Nummer des Indexregisters Iₙ (n = 1, …, 7). Die 12 Bits z₉ bis z₂₀ enthalten die Grundadresse des Befehls. Die Bits z₂₁ bis z₃₁ nehmen bei einer Gruppe von Befehlen einen Operationszusatz (z. B. Verschiebeanweisung) auf. Dieser kann höchstens 3 Parameter enthalten (Abbildung Q2).

Bemerkung: Auch bei Befehlen ohne Operationszusatz sind die Bits z₂₁ bis z₃₁ in der internen Darstellung besetzt.

| Operationscode | Indexregister | Grundadresse | 3. Parameter | 2. Parameter | 1. Parameter | 1 |
|---|---|---|---|---|---|---|
| z₀ … z₅ | z₆ … z₈ | z₉ … z₂₀ | z₂₁ … z₂₃ | z₂₄ … z₂₇ | z₂₈ … z₃₁ | z₃₂ |

*Abbildung Q2 (Abb. 2 der Quelle): interne Darstellung eines Externbefehls des FIPS; die drei Parameter bilden den Operationszusatz.*

In der Eingabedarstellung eines Externbefehls wird der Operationscode durch zwei Oktalziffern S₁ und S₂, das Indexregister durch eine Oktalziffer I und die Grundadresse entsprechend der oktalen Adressierung durch 4 Oktalziffern a = a₁a₂a₃a₄ angegeben. Die Parameterangabe im Operationszusatz erfolgt dezimal.

Die Externbefehle werden bei ihrer Eingabe in den Automaten durch ein entsprechendes Leseprogramm in die interne Darstellung überführt. Dabei erfolgt auch eine Umschlüsselung des Operationscodes. Die Eingabedarstellung der Externbefehle ist im Abschnitt 2.2.4 bzw. 3.2 der Quelle angegeben.

### 2.4 Indexregister und Indexmodifikation

Die Indexregister haben eine Wortlänge von 33 Bits. Sie können z. B. zur Zwischenspeicherung von Adressen und Zahlen verwendet werden. Eine Gruppe von Externbefehlen ermöglicht die Verknüpfung des Inhaltes einer Speicherzelle mit dem Inhalt eines Indexregisters Iₙ (n = 1, …, 7).

Darüber hinaus kann mit Hilfe der Indexregister bei einer Anzahl von Externbefehlen eine Indexmodifikation durchgeführt werden. Dabei wird zur Grundadresse a des Externbefehls vor dessen Ausführung die in den Oktalstellen t₃ bis t₆ des Indexregisters Iₙ gespeicherte Adresse addiert. Diese Adressenaddition wird oktal modulo 10 000 ausgeführt.

Das Indexregister Iₙ ist durch seine Nummer n (n = 1, …, 7) in der Spalte I des Externbefehls anzugeben. n gleich Null besagt, dass keine Modifikation durchgeführt wird.

Bemerkung: Im weiteren Verlauf wird die modifizierte Grundadresse a eines Externbefehls mit a* bezeichnet. Die Oktalstellen t₃ bis t₆ eines Maschinenwortes werden auch als Adressenstellen bezeichnet.

Beispiel 11 (der Quelle): Indexmodifikation

| | Beispiel mit ⟨I₁⟩ | Beispiel mit ⟨I₂⟩ |
|---|---|---|
| Grundadresse a | `2000` | `2000` |
| Triadendarstellung von ⟨Iₙ⟩ | `7777 0005 011` | `7777 7776 000` |
| Indexmodifikation mit ⟨Iₙ⟩ (Adressenstellen t₃ bis t₆) | `5` | `7776` |
| modifizierte Adresse a* | `2005` | `(1) 1776` |

Die Addition der Adresse 7776 entspricht infolge der Modulo-Rechnung einer Subtraktion von 2 Einheiten.

### 2.5 Erläuterung der Externbefehle des FIPS

Zur Erläuterung der Wirkungsweise der Externbefehle werden einfache Beispiele angeführt. Dabei wurde darauf geachtet, dass kein Befehl verwendet wird, der noch nicht erklärt worden ist.

**Index der Externbefehle des FIPS (Lesehilfe, nicht Teil der Quelle)**

53 Externbefehle, nach Code geordnet (S₁S₂ = zweistelliger Code im Eingabebild). Die Zeilen gelten für diese Fassung (Karte am Dateianfang; `bis_doku_karte.py` rechnet sie neu). Suche nach dem Code: `grep -n '^\*\*S₁S₂ = 25'`.

| Code | Befehl | Eingabebild | Zeilen |
|---|---|---|---|
| 01 | Lesebefehl | `4 K₂ 1 I a₁a₂a₃a₄ WM` | 2077-2081 |
| 02 | Lesebefehl, negativ | `4 K₂ 2 I a₁a₂a₃a₄ WM` | 2100-2115 |
| 03 | Transportbefehl | `4 K₂ 3 I a₁a₂a₃a₄ WM` | 2083-2098 |
| 04 | Löschbefehl | `4 K₂ 4 I a₁a₂a₃a₄ WM` | 2117-2121 |
| 05 | Addition | `4 K₂ 5 I a₁a₂a₃a₄ WM` | 2181-2196 |
| 06 | Subtraktion | `4 K₂ 6 I a₁a₂a₃a₄ WM` | 2198-2221 |
| 07 | Konjunktion, binär | `4 K₂ 7 I a₁a₂a₃a₄ WM` | 2223-2241 |
| 10 | Vergleichen | `4 K₂ 10 I a₁a₂a₃a₄ WM` | 2243-2247 |
| 12 | Betragsbildung | `4 K₂ 12 I a₁a₂a₃a₄ WM` | 2312-2327 |
| 13 | Verschiebung links | `4 K₂ 13 I a₁a₂a₃a₄ WM v` | 2329-2353 |
| 14 | Verschiebung rechts | `4 K₂ 14 I a₁a₂a₃a₄ WM v` | 2355-2373 |
| 15 | Multiplikation | `4 K₂ 15 I a₁a₂a₃a₄ WM v` | 2375-2397 |
| 16 | Division | `4 K₂ 16 I a₁a₂a₃a₄ WM v` | 2399-2419 |
| 17 | Konjunktion, dezimal | `4 K₂ 17 I a₁a₂a₃a₄ WM p₂p₁` | 2421-2440 |
| 20 | Ausgabe einer Dezimalzahl, Variante 1 | `4 K₂ 20 I a₁a₂a₃a₄ WM p₃p₂p₁` | 2783-2822 |
| 21 | Ausgabe einer Dezimalzahl, Variante 2 | `4 K₂ 21 I a₁a₂a₃a₄ WM p₃p₂p₁` | 2824-2828 |
| 22 | Ausgabe einer Dezimalzahl, Variante 3 | `4 K₂ 22 I a₁a₂a₃a₄ WM p₃p₂p₁` | 2830-2931 |
| 23 | Ausgabe von Triaden mit Eingabekennzeichen | `4 K₂ 23 I a₁a₂a₃a₄ WM` | 2933-2965 |
| 24 | Textausgabe | `4 K₂ 24 I a₁a₂a₃a₄ WM` | 2967-3028 |
| 25 | Eingabe einer Dezimalzahl | `4 K₂ 25 I a₁a₂a₃a₄ WM` | 2638-2663 |
| 26 | Eingabe von Dezimalzahlen im Satz | `4 K₂ 26 I a₁a₂a₃a₄ WM` | 2665-2697 |
| 27 | Eingabe eines Wortes mit Kennzeichen | `4 K₂ 27 I a₁a₂a₃a₄ WM` | 2699-2724 |
| 30 | Eingabe eines Programmteiles | `4 K₂ 30 I a₁a₂a₃a₄ WM` | 2726-2745 |
| 31 | Vergleichersprung 1 | `4 K₂ 31 I a₁a₂a₃a₄ WM` | 2461-2483 |
| 32 | Vergleichersprung 2 | `4 K₂ 32 I a₁a₂a₃a₄ WM` | 2485-2502 |
| 33 | Bedingter Sprung – Registerinhalt negativ | `4 K₂ 33 I a₁a₂a₃a₄ WM` | 2504-2508 |
| 34 | Bedingter Sprung – Registerinhalt gleich Null | `4 K₂ 34 I a₁a₂a₃a₄ WM` | 2510-2514 |
| 35 | Bedingter Sprung – Registerinhalt nicht negativ | `4 K₂ 35 I a₁a₂a₃a₄ WM` | 2516-2541 |
| 36 | Überlaufsprung | `4 K₂ 36 I a₁a₂a₃a₄ WM` | 2575-2598 |
| 37 | Selektorsprung | `4 K₂ 37 I a₁a₂a₃a₄ WM` | 2600-2604 |
| 40 | unbedingter Sprung | `4 K₂ 40 I a₁a₂a₃a₄ WM` | 2442-2459 |
| 41 | Unterprogrammsprung | `4 K₂ 41 I a₁a₂a₃a₄ WM` | 3030-3057 |
| 42 | Bedingter Stop | `4 K₂ 42 I a₁a₂a₃a₄ WM` | 2606-2612 |
| 43 | Unbedingter Stop | `4 K₂ 43 I a₁a₂a₃a₄ WM` | 2614-2618 |
| 50 | Anwahl Kanal Null | `4 K₂ 50 I a₁a₂a₃a₄ WM` | 2620-2624 |
| 51 | Anwahl Kanal Eins | `4 K₂ 51 I a₁a₂a₃a₄ WM` | 2626-2630 |
| 52 | Anwahl Kanal Zwei | `4 K₂ 52 I a₁a₂a₃a₄ WM` | 2632-2636 |
| 53 | Wagenrücklauf | `4 K₂ 53 I a₁a₂a₃a₄ WM` | 2747-2753 |
| 54 | Wagenrücklauf mit Zeilenvorschub | `4 K₂ 54 I a₁a₂a₃a₄ WM` | 2755-2761 |
| 55 | Zeilenvorschub | `4 K₂ 55 I a₁a₂a₃a₄ WM` | 2763-2767 |
| 56 | Zwischenraum | `4 K₂ 56 I a₁a₂a₃a₄ WM` | 2769-2773 |
| 57 | Tabulator | `4 K₂ 57 I a₁a₂a₃a₄ WM` | 2775-2781 |
| 60 | Bedingter Sprung – Indexregisterinhalt negativ | `4 K₂ 60 I a₁a₂a₃a₄ WM` | 2543-2547 |
| 61 | Bedingter Sprung – Indexregisterinhalt gleich Null | `4 K₂ 61 I a₁a₂a₃a₄ WM` | 2549-2553 |
| 62 | Bedingter Sprung – Indexregisterinhalt nicht negativ | `4 K₂ 62 I a₁a₂a₃a₄ WM` | 2555-2573 |
| 63 | Indexregister-Vergleichen | `4 K₂ 63 I a₁a₂a₃a₄ WM` | 2306-2310 |
| 71 | Indexregister-Lesebefehl | `4 K₂ 71 I a₁a₂a₃a₄ WM` | 2123-2148 |
| 72 | Indexregister-Lesebefehl, negativ | `4 K₂ 72 I a₁a₂a₃a₄ WM` | 2167-2173 |
| 73 | Indexregister-Transportbefehl | `4 K₂ 73 I a₁a₂a₃a₄ WM` | 2150-2165 |
| 74 | Indexregister-Löschbefehl | `4 K₂ 74 I a₁a₂a₃a₄ WM` | 2175-2179 |
| 75 | Indexregister-Addition | `4 K₂ 75 I a₁a₂a₃a₄ WM` | 2249-2263 |
| 76 | Indexregister-Subtraktion | `4 K₂ 76 I a₁a₂a₃a₄ WM` | 2265-2280 |
| 77 | Indexregister-Konjunktion, binär | `4 K₂ 77 I a₁a₂a₃a₄ WM` | 2282-2304 |

**S₁S₂ = 01: Lesebefehl**

Eingabebild: `4 K₂ 1 I a₁a₂a₃a₄ WM`

Wirkung: Der Inhalt der Zelle a* wird in das Register R gebracht. Der Inhalt von a* wird nicht verändert: ⟨R⟩ := ⟨a*⟩.

**S₁S₂ = 03: Transportbefehl**

Eingabebild: `4 K₂ 3 I a₁a₂a₃a₄ WM`

Wirkung: Der Inhalt des Registers R wird in die Zelle a* transportiert. Der alte Inhalt von a* wird dabei überschrieben. Der Inhalt von R bleibt erhalten: ⟨a*⟩ := ⟨R⟩.

Beispiel 12 (der Quelle): Die Inhalte der Zellen 7741 und 7742 sind zu vertauschen. Die Zelle 7743 kann als Arbeitszelle verwendet werden. Die Befehlsfolge ist ab 2000 gespeichert.

| Laufende Adressierung | Befehl mit Eingabekennzeichen | Bemerkung |
|---|---|---|
| 2000 | `40 1 0 7741.` | ⟨R⟩ := ⟨7741⟩ |
| 2001 | `40 3 0 7743.` | ⟨7743⟩ := ⟨R⟩ |
| 2002 | `40 1 0 7742.` | ⟨R⟩ := ⟨7742⟩ |
| 2003 | `40 3 0 7741.` | ⟨7741⟩ := ⟨R⟩ |
| 2004 | `40 1 0 7743.` | ⟨R⟩ := ⟨7743⟩ |
| 2005 | `40 3 0 7742.` | ⟨7742⟩ := ⟨R⟩ |

**S₁S₂ = 02: Lesebefehl, negativ**

Eingabebild: `4 K₂ 2 I a₁a₂a₃a₄ WM`

Wirkung: Der Inhalt des Speicherplatzes a* wird mit umgekehrtem Vorzeichen in das Register R gebracht. Der Inhalt der Zelle a* bleibt erhalten: ⟨R⟩ := −⟨a*⟩.

Bemerkung: Ist bei der Zelle a* nur das Vorzeichenbit z₀ besetzt, geht der Automat in den Zustand „Überlauf“.

Beispiel 13 (der Quelle): Die in der Zelle 3000 gespeicherte Zahl D ist in die Zelle 7741 umzuspeichern. In der Zelle 7742 ist die Zahl −D bereitzustellen. Die Befehle sind ab 6000 gespeichert.

| Adresse | Befehl | Bemerkung |
|---|---|---|
| 6000 | `40 1 0 3000.` | ⟨R⟩ := D |
| 6001 | `40 3 0 7741.` | ⟨7741⟩ = D |
| 6002 | `40 2 0 3000.` | ⟨R⟩ := −D |
| 6003 | `40 3 0 7742.` | ⟨7742⟩ = −D |

**S₁S₂ = 04: Löschbefehl**

Eingabebild: `4 K₂ 4 I a₁a₂a₃a₄ WM`

Wirkung: In die Speicherzelle a* und in das Register R wird jeweils eine Null eingetragen: ⟨R⟩ := ⟨a*⟩ := 0.

**S₁S₂ = 71: Indexregister-Lesebefehl**

Eingabebild: `4 K₂ 71 I a₁a₂a₃a₄ WM`

Wirkung: Der Inhalt der Zelle a wird in das Indexregister Iₙ (n = 1, …, 7) übertragen. Der Inhalt von a wird nicht verändert: ⟨Iₙ⟩ := ⟨a⟩.

Beispiel 14 (der Quelle): Die Inhalte der Indexregister I₁ und I₂ sind zu vertauschen. Zur Zwischenspeicherung wird I₃ benutzt. Die Befehle sind ab 2000 gespeichert (vgl. Beispiel 12).

| Adresse | Befehl | Bemerkung |
|---|---|---|
| 2000 | `40 71 3 7741.` | ⟨I₃⟩ := ⟨I₁⟩ |
| 2001 | `40 71 1 7742.` | ⟨I₁⟩ := ⟨I₂⟩ |
| 2002 | `40 71 2 7743.` | ⟨I₂⟩ := ⟨I₃⟩ |

Beispiel 15 (der Quelle): Die Zahlen D₁, D₂ und D₃ sind in hintereinanderfolgenden Zellen gespeichert. Die Adresse von D₁ steht in den Adressenstellen der Zelle 7000. Die Zahlen sind umzuspeichern. Die zugehörige Anfangsadresse ist in den Adressenstellen der Zelle 7001 gespeichert. Die Befehle stehen ab 3000.

| Adresse | Befehl | Bemerkung |
|---|---|---|
| 3000 | `40 71 1 7000.` | ⟨I₁⟩ := ⟨7000⟩ |
| 3001 | `40 71 2 7001.` | ⟨I₂⟩ := ⟨7001⟩ |
| 3002 | `40 1 1 0000.` | ⟨R⟩ := D₁ |
| 3003 | `40 3 2 0000.` | |
| 3004 | `40 1 1 0001.` | ⟨R⟩ := D₂ |
| 3005 | `40 3 2 0001.` | |
| 3006 | `40 1 1 0002.` | ⟨R⟩ := D₃ |
| 3007 | `40 3 2 0002.` | |

**S₁S₂ = 73: Indexregister-Transportbefehl**

Eingabebild: `4 K₂ 73 I a₁a₂a₃a₄ WM`

Wirkung: Der Inhalt des angegebenen Indexregisters Iₙ (n = 1, …, 7) wird in die Zelle a gebracht. Der alte Inhalt von a wird dabei überschrieben. Der Inhalt des Indexregisters bleibt erhalten: ⟨a⟩ := ⟨Iₙ⟩.

Beispiel 16 (der Quelle): Die Inhalte der Zellen 2000 und 2001 sind zu vertauschen. Zur Zwischenspeicherung ist I₇ zu verwenden. Der alte Inhalt von I₇ ist zu erhalten. Die Befehle stehen ab 3000.

| Adresse | Befehl | Bemerkung |
|---|---|---|
| 3000 | `40 73 7 7000.` | Zwischenspeicherung von ⟨I₇⟩ |
| 3001 | `40 71 7 2000.` | ⟨I₇⟩ := ⟨2000⟩ |
| 3002 | `40 1 0 2001.` | ⟨R⟩ := ⟨2001⟩ |
| 3003 | `40 3 0 2000.` | |
| 3004 | `40 73 7 2001.` | ⟨2001⟩ := ⟨I₇⟩ |
| 3005 | `40 71 7 7000.` | ⟨I₇⟩ := ⟨7000⟩ |

**S₁S₂ = 72: Indexregister-Lesebefehl, negativ**

Eingabebild: `4 K₂ 72 I a₁a₂a₃a₄ WM`

Wirkung: Der Inhalt der Zelle a wird mit umgekehrtem Vorzeichen in das Indexregister Iₙ gebracht. Der Inhalt der Zelle a bleibt erhalten: ⟨Iₙ⟩ := −⟨a⟩.

Bemerkung: Ist bei der Zelle a nur das Vorzeichenbit z₀ besetzt, kommt es zum Überlauf.

**S₁S₂ = 74: Indexregister-Löschbefehl**

Eingabebild: `4 K₂ 74 I a₁a₂a₃a₄ WM`

Wirkung: In die Zelle a und in das Indexregister Iₙ wird jeweils eine Null eingetragen: ⟨a⟩ := ⟨Iₙ⟩ := 0.

**S₁S₂ = 05: Addition**

Eingabebild: `4 K₂ 5 I a₁a₂a₃a₄ WM`

Wirkung: Der Inhalt der Zelle a* wird zum Inhalt des Registers R addiert. Das Ergebnis steht in R. Der Inhalt der Zelle a* wird nicht verändert. Bei Kapazitätsüberschreitung kommt es zum Überlauf: ⟨R⟩ := ⟨R⟩ + ⟨a*⟩.

Beispiel 17 (der Quelle): Es ist die Summe der drei Zahlen D₁, D₂ und D₃ zu bilden und in I₁ zu speichern. Die Zahlen stehen in hintereinanderfolgenden Zellen. Die Anfangsadresse ist in den Adressenstellen von I₂ gespeichert.

| Adresse | Befehl | Bemerkung |
|---|---|---|
| 2000 | `40 1 2 0000.` | ⟨R⟩ := D₁ |
| 2001 | `40 5 2 0001.` | ⟨R⟩ = D₁ + D₂ |
| 2002 | `40 5 2 0002.` | ⟨R⟩ = D₁ + D₂ + D₃ |
| 2003 | `40 3 0 7741.` | ⟨I₁⟩ := ⟨R⟩ |

Die Befehlsfolge ist ab 2000 untergebracht.

**S₁S₂ = 06: Subtraktion**

Eingabebild: `4 K₂ 6 I a₁a₂a₃a₄ WM`

Wirkung: Der Inhalt der Zelle a* wird vom Inhalt des Registers R subtrahiert. Das Ergebnis steht in R. Der Inhalt von a* bleibt erhalten. Bei Kapazitätsüberschreitung kommt es zum Überlauf: ⟨R⟩ := ⟨R⟩ − ⟨a*⟩.

Beispiel 18 (der Quelle): Die Zahlen D₁, D₂, D₃ sind in hintereinanderfolgenden Zellen gespeichert. Die Anfangsadresse steht in den Adressenstellen von I₆. Es sind die Ausdrücke S = D₁ + D₂ − D₃ und −S zu bilden und in I₁ bzw. I₂ zu speichern. Die Befehle stehen ab 7000.

| Adresse | Befehl | Bemerkung |
|---|---|---|
| 7000 | `40 1 6 0000.` | ⟨R⟩ := D₁ |
| 7001 | `40 5 6 0001.` | |
| 7002 | `40 6 6 0002.` | ⟨R⟩ = D₁ + D₂ − D₃ |
| 7003 | `40 3 0 7741.` | |
| 7004 | `40 72 2 7741.` | ⟨I₂⟩ := −⟨I₁⟩ |

Beispiel 19 (der Quelle): Die in der Zelle 7000 stehende Information ist zu negieren; in alle Bits, die mit 1 besetzt sind, ist eine Null einzutragen und umgekehrt. Die Befehle sind ab 2000 gespeichert.

| Adresse | Befehl | Bemerkung |
|---|---|---|
| 2000 | `40 2 0 7000.` | ⟨R⟩ := −⟨7000⟩ |
| 2001 | `40 6 0 7001.` | |
| 2002 | `40 3 0 7000.` | |
| 7001 | `00 1.` | |

**S₁S₂ = 07: Konjunktion, binär**

Eingabebild: `4 K₂ 7 I a₁a₂a₃a₄ WM`

Wirkung: Der Inhalt des Registers R und der Inhalt der Zelle a* werden bitweise durch eine Konjunktion verknüpft. Das Ergebnis steht in R. Der Inhalt von a* wird nicht verändert: ⟨R⟩ := ⟨R⟩ ∧ ⟨a*⟩.

Beispiel 20 (der Quelle): Von dem in der Zelle 2010 stehenden Maschinenwort sollen die Oktalstellen t₇ bis t₁₀ ausgeblendet und in I₁ gespeichert werden. Die Oktalstellen t₀ bis t₆ sind ebenfalls auszublenden und in I₂ zu speichern. Als Konstante steht in 2011 die Maske M = 7777 0000 000 (Triadenschreibweise) zur Verfügung. In der Zelle 2012 ist nur das Bit z₃₂ besetzt. Die Befehlsfolge steht ab 2000.

| Adresse | Befehl | Bemerkung |
|---|---|---|
| 2000 | `40 1 0 2010.` | ⟨R⟩ := ⟨2010⟩ |
| 2001 | `40 7 0 2011.` | ⟨R⟩ := ⟨R⟩ ∧ M |
| 2002 | `40 3 0 7741.` | ⟨I₁⟩ := ⟨R⟩ |
| 2003 | `40 2 0 2011.` | ⟨R⟩ := −M |
| 2004 | `40 6 0 2012.` | |
| 2005 | `40 7 0 2010.` | |
| 2006 | `40 3 0 7742.` | |
| 2011 | `00 7777 0000 000.` | |
| 2012 | `00 1.` | |

**S₁S₂ = 10: Vergleichen**

Eingabebild: `4 K₂ 10 I a₁a₂a₃a₄ WM`

Wirkung: Der Inhalt der Zelle a* wird mit dem Inhalt des Registers R verglichen. Wenn die in a* gespeicherte Zahl größer als die im Register R gespeicherte ist, wird ein Vergleicher „VG2“ gesetzt. Andernfalls wird ein Vergleicher „VG1“ gesetzt. Der Vergleichszustand kann durch entsprechende Befehle abgefragt werden.

**S₁S₂ = 75: Indexregister-Addition**

Eingabebild: `4 K₂ 75 I a₁a₂a₃a₄ WM`

Wirkung: Der Inhalt der Zelle a wird zum Inhalt des Indexregisters Iₙ addiert. Das Ergebnis steht in Iₙ. Der Inhalt von a wird nicht verändert. Bei Kapazitätsüberschreitung kommt es zum Überlauf: ⟨Iₙ⟩ := ⟨Iₙ⟩ + ⟨a⟩.

Beispiel 21 (der Quelle): Die in hintereinanderfolgenden Zellen gespeicherten Zahlen D₁ und D₂ sind umzuspeichern. Die Adresse von D₁ ist in den Adressenstellen von I₁ gespeichert. In den Adressenstellen von I₂ befindet sich die Differenz zwischen der Anfangsadresse der umgespeicherten und der der gespeicherten Werte. Die Befehle sind ab 2000 untergebracht.

| Adresse | Befehl | Bemerkung |
|---|---|---|
| 2000 | `40 75 2 7741.` | ⟨I₂⟩ := ⟨I₂⟩ + ⟨I₁⟩ |
| 2001 | `40 1 1 0000.` | |
| 2002 | `40 3 2 0000.` | |
| 2003 | `40 1 1 0001.` | ⟨R⟩ := D₂ |
| 2004 | `40 3 2 0001.` | |

**S₁S₂ = 76: Indexregister-Subtraktion**

Eingabebild: `4 K₂ 76 I a₁a₂a₃a₄ WM`

Wirkung: Der Inhalt der Zelle a wird vom Inhalt des Indexregisters Iₙ subtrahiert. Das Ergebnis steht in Iₙ. Der Inhalt der Zelle a bleibt erhalten. Bei Kapazitätsüberschreitung entsteht Überlauf: ⟨Iₙ⟩ := ⟨Iₙ⟩ − ⟨a⟩.

Beispiel 22 (der Quelle): Die vier Zahlen D₁, D₂, D₃ und D₄ sind in den Zellen 3000 bis 3003 gespeichert. Es sollen die Werte D₁ − D₂, D₃ − D₄ und D₁ − D₂ − D₃ + D₄ gebildet und im Register R bzw. in I₁ und I₂ gespeichert werden. Die Befehle sind ab 3004 gespeichert.

| Adresse | Befehl | Bemerkung |
|---|---|---|
| 3004 | `40 1 0 3000.` | |
| 3005 | `40 6 0 3001.` | ⟨R⟩ = D₁ − D₂ |
| 3006 | `40 71 1 3002.` | |
| 3007 | `40 76 1 3003.` | ⟨I₁⟩ = D₃ − D₄ |
| 3010 | `40 3 0 7742.` | ⟨I₂⟩ := ⟨R⟩ = D₁ − D₂ |
| 3011 | `40 76 2 7741.` | ⟨I₂⟩ = D₁ − D₂ − (D₃ − D₄) |

**S₁S₂ = 77: Indexregister-Konjunktion, binär**

Eingabebild: `4 K₂ 77 I a₁a₂a₃a₄ WM`

Wirkung: Der Inhalt des Indexregisters Iₙ und der Inhalt der Zelle a werden bitweise durch Konjunktion verknüpft. Das Ergebnis steht in Iₙ. Der Inhalt von a wird nicht verändert: ⟨Iₙ⟩ := ⟨Iₙ⟩ ∧ ⟨a⟩.

Beispiel 23 (der Quelle): In der Zelle 7000 ist in den Oktalstellen t₇ bis t₁₀ die Adresse b = b₁b₂b₃b₄ gespeichert. Die Zellen 7001 und 7002 sind folgendermaßen belegt: ⟨7001⟩ = 7777 0000 000 (Triadenschreibweise), ⟨7002⟩ = 12 000. Es sollen in den Adressenstellen von I₁ die Zahl n = −10 (n okt = −12) und in den Oktalstellen t₇ bis t₁₀ von I₁ die Adresse b−1 gespeichert werden. Die Befehlsfolge steht ab 2000.

| Adresse | Befehl | Bemerkung |
|---|---|---|
| 2000 | `40 71 1 7000.` | ⟨I₁⟩ := ⟨7000⟩ |
| 2001 | `40 77 1 7001.` | ⟨I₁⟩ = b₁b₂b₃b₄ 0000 000 |
| 2002 | `40 76 1 7002.` |  |

Beispiel 24 (der Quelle): Die in den Zellen 7000 und 7002 gespeicherten Werte D₁ und D₂ sind bitweise durch Disjunktion zu verknüpfen: D₁ ∨ D₂ = (D₁ ∧ ¬D₂) + D₂. Das Ergebnis ist in I₆ zu speichern. Die Befehlsfolge steht ab 5000.

| Adresse | Befehl | Bemerkung |
|---|---|---|
| 5000 | `40 72 6 7002.` | ⟨I₆⟩ := −D₂ |
| 5001 | `40 76 6 7001.` |  |
| 5002 | `40 77 6 7000.` | ⟨I₆⟩ = D₁ ∧ ¬D₂ |
| 5003 | `40 75 6 7002.` |  |
| 7001 | `00 1.` |  |

**S₁S₂ = 63: Indexregister-Vergleichen**

Eingabebild: `4 K₂ 63 I a₁a₂a₃a₄ WM`

Wirkung: Der Inhalt der Zelle a wird mit dem Inhalt des Indexregisters Iₙ verglichen. Wenn die in der Zelle a gespeicherte Zahl größer als die im Indexregister Iₙ gespeicherte ist, wird der Vergleicher „VG2“ gesetzt. Andernfalls wird der Vergleicher „VG1“ gesetzt.

**S₁S₂ = 12: Betragsbildung**

Eingabebild: `4 K₂ 12 I a₁a₂a₃a₄ WM`

Wirkung: Es wird der Betrag der in der Zelle a* gespeicherten Zahl gebildet und ins Register R transportiert. Der Inhalt von a* bleibt erhalten: ⟨R⟩ := |⟨a*⟩|.

Beispiel 25 (der Quelle): Die Zahlen D₁, D₂, D₃, D₄ sind in hintereinanderfolgenden Zellen gespeichert. Die Adresse von D₄ ist in den Adressenstellen von I₂ gespeichert. Es ist der Ausdruck S = D₁ + |D₂| + D₃ − |D₄| zu bilden und in I₁ zu speichern. Die Befehlsfolge steht ab 2000.

| Adresse | Befehl | Bemerkung |
|---|---|---|
| 2000 | `40 12 2 7776.` | ⟨R⟩ := |D₂| |
| 2001 | `40 5 2 7775.` |  |
| 2002 | `40 5 2 7777.` | ⟨R⟩ = |D₂| + D₁ + D₃ |
| 2003 | `40 3 0 7741.` |  |
| 2004 | `40 12 2 0000.` | ⟨R⟩ := |D₄| |
| 2005 | `40 76 1 7773.` |  |

**S₁S₂ = 13: Verschiebung links**

Eingabebild: `4 K₂ 13 I a₁a₂a₃a₄ WM v`

Wirkung: Die in der Zelle a* stehende Dezimalzahl wird um v Dezimalstellen (v = 1, …, 9) links verschoben in das Register R übertragen (Multiplikation mit 10ᵛ). Bei Kapazitätsüberschreitung wird der Wert verfälscht. Eine Fehleranzeige ist nicht berücksichtigt. Der Inhalt von a* bleibt erhalten. In der Eingabedarstellung ist der Parameter p₁ = v nach WM anzugeben: ⟨R⟩ := ⟨a*⟩ × 10ᵛ.

Bemerkung: Das Eingabebild dieses Externbefehles umfaßt einschließlich WM immer 11 Zeichen.

Beispiel 26 (der Quelle): Die Zahlen D₁ = 210, D₂ = 3501 und D₃ = 990 sind in drei hintereinanderfolgenden Zellen gespeichert. Die zugehörige Anfangsadresse ist in den Adressenstellen von I₁ gespeichert. Die drei Zahlen sollen gemeinsam im Indexregister I₃ gespeichert werden. Die Befehlsfolge ist ab 5000 untergebracht.

| Adresse | Befehl | Bemerkung |
|---|---|---|
| 5000 | `40 13 1 0000. 4` | ⟨R⟩ = 210 0000 |
| 5001 | `40 5 1 0001.` | ⟨R⟩ = 210 3501 |
| 5002 | `40 13 0 7773. 3` | ⟨R⟩ = 210 3501 000 |
| 5003 | `40 5 1 0002.` | ⟨R⟩ = 210 3501 990 |
| 5004 | `40 3 0 7743.` |  |

Beispiel 27 (der Quelle): Die drei in hintereinanderfolgenden Zellen gespeicherten Zahlen D₁ = 21,5; D₂ = 5,37 und D₃ = 16,78 sind mit 2 Stellen nach dem Komma aufzusummieren. Die Kommastellung ist nur gedacht. Gespeichert sind ganze Zahlen. Die Adresse von D₁ ist in den Adressenstellen von I₆ gespeichert. Die Befehlsfolge steht ab 2000.

| Adresse | Befehl | Bemerkung |
|---|---|---|
| 2000 | `40 13 6 0000. 1` | ⟨R⟩ = 2150 |
| 2001 | `40 5 6 0001.` |  |
| 2002 | `40 5 6 0002.` |  |

**S₁S₂ = 14: Verschiebung rechts**

Eingabebild: `4 K₂ 14 I a₁a₂a₃a₄ WM v`

Wirkung: Die in der Zelle a* stehende Dezimalzahl wird um v Dezimalstellen (v = 1, …, 9) rechts verschoben in das Register R übertragen (Multiplikation mit 10⁻ᵛ). Die Verschiebung erfolgt ohne Rundung. Der Inhalt von a* bleibt erhalten. Der Parameter p₁ = v wird im Eingabebild nach WM angegeben: ⟨R⟩ := ⟨a*⟩ × 10⁻ᵛ.

Bemerkung: Das Eingabebild dieses Externbefehls umfaßt einschließlich WM immer 11 Zeichen.

Beispiel 28 (der Quelle): Mit Hilfe der Verschiebebefehle kann eine dezimale Konjunktion realisiert werden. In der Zelle 2000 ist die Dezimalzahl D = −593 469 211 gespeichert. Es soll die in den Dezimalstellen d₃ bis d₅ stehende positive Zahl z = 469 in I₂ gespeichert werden. Die Befehlsfolge ist ab 3000 gespeichert.

| Adresse | Befehl | Bemerkung |
|---|---|---|
| 2000 | `3 −593 469 211.` |  |
| 3000 | `40 14 0 2000. 3` | ⟨R⟩ = −593 469 |
| 3001 | `40 3 0 7743.` | zwischenspeichern |
| 3002 | `40 14 0 7773. 3` | ⟨R⟩ = −593 |
| 3003 | `40 13 0 7773. 3` | ⟨R⟩ = −593 000 |
| 3004 | `40 6 0 7743.` | ⟨R⟩ = 469 |
| 3005 | `40 3 0 7742.` |  |

**S₁S₂ = 15: Multiplikation**

Eingabebild: `4 K₂ 15 I a₁a₂a₃a₄ WM v`

Wirkung: Die im Register R stehende Dezimalzahl (Multiplikand) wird mit der in der Zelle a* gespeicherten Dezimalzahl (Multiplikator) vorzeichenrichtig multipliziert.
Anschließend an diese Multiplikation kann im gleichen Befehl eine Rechtsverschiebung um v Dezimalstellen (v = 0, …, 9) programmiert werden. Der Parameter p₁ = v ist entsprechend dem Eingabebild nach WM einzugeben. Die Verschiebung wird mit Runden durchgeführt.
Bei Kapazitätsüberschreitung in der einfachen Wortlänge bezüglich des Produktes ⟨R⟩ × ⟨a*⟩ × 10⁻ᵛ geht der Automat in Überlauf. Das Produkt steht nach Beendigung der Operation im Register R. Der Inhalt von a* bleibt erhalten: ⟨R⟩ := ⟨R⟩ × ⟨a*⟩ × 10⁻ᵛ.

Bemerkung: Die gedachte Kommastellung des Ergebnisses ist durch die Verschiebung zu realisieren. Das Eingabebild dieses Externbefehls umfaßt einschließlich WM immer 11 Zeichen.

Beispiel 29 (der Quelle): Die Zahlen D₁ = 185,41; D₂ = 15,667; D₃ = 182,41 und D₄ = 151,213 sind in hintereinanderfolgenden Zellen gespeichert. Die Adresse von D₄ steht in den Adressenstellen von I₄. In der Zelle 3000 ist eine 1 gespeichert. Es ist die Summe S = D₁D₂ + D₃D₄ zu bilden und in I₁ zu speichern. Die Summanden sind mit 2 Stellen nach dem Komma zu berechnen, die Summe S mit einer Stelle. Diese Stelle ist zu runden. Die Befehlsfolge steht ab 3001.

| Adresse | Befehl | Bemerkung |
|---|---|---|
| 3000 | `3 1.` |  |
| 3001 | `40 1 4 7775.` | ⟨R⟩ = 185,41 |
| 3002 | `40 15 4 7776. 3` | ⟨R⟩ = 2 904,82 |
| 3003 | `40 3 0 7741.` |  |
| 3004 | `40 1 4 7777.` | ⟨R⟩ = 182,41 |
| 3005 | `40 15 4 0000. 3` | ⟨R⟩ = 27 582,76 |
| 3006 | `40 5 0 7741.` | ⟨R⟩ = 30 487,58 |
| 3007 | `40 15 0 3000. 1` |  |
| 3010 | `40 3 0 7741.` | ⟨I₁⟩ = 30 487,6 |

**S₁S₂ = 16: Division**

Eingabebild: `4 K₂ 16 I a₁a₂a₃a₄ WM v`

Wirkung: Die im Register R stehende Dezimalzahl (Dividend) wird durch die in der Zelle a* stehende Dezimalzahl (Divisor) vorzeichenrichtig dividiert.
Vor Ausführung der Division ist es möglich, den Dividenden um v Dezimalstellen (v = 0, …, 9) nach links zu verschieben. Der Parameter p₁ = v ist entsprechend dem Eingabebild nach WM zu geben.
Bei der Verschiebung kann die Kapazität der einfachen Wortlänge überschritten werden, wenn das Produkt ⟨R⟩ × 10ᵛ durch den Divisor auf einfache Wortlänge reduziert wird.
Bei Kapazitätsüberschreitung in der einfachen Wortlänge bezüglich des Quotienten ⟨R⟩ × 10ᵛ / ⟨a*⟩ geht der Automat in Überlauf. Der Quotient steht nach Beendigung der Operation im Register R. Die letzte Quotientenstelle ist gerundet.
Der Inhalt von a* wird nicht zerstört: ⟨R⟩ := ⟨R⟩ × 10ᵛ / ⟨a*⟩.

Bemerkung: Die Genauigkeit des Ergebnisses ist durch die Verschiebung zu realisieren. Das Eingabebild dieses Externbefehls umfaßt einschließlich WM immer 11 Zeichen.

Beispiel 30 (der Quelle): In drei hintereinanderfolgenden Zellen stehen die Zahlen D₁, D₂ und D₃. Die Zahlen D₂ und D₃ besitzen 2 Stellen nach dem Komma, die Zahl D₁ eine Stelle. Die Adresse von D₂ steht in den Adressenstellen von I₂. Es ist der Quotient Q = D₁/D₂ mit 2 Stellen nach dem Komma zu berechnen und in 7000 zu speichern. Anschließend ist der Ausdruck P = 100 × Q/D₃ mit einer Stelle nach dem Komma zu bilden und in 7001 zu speichern. Die Befehlsfolge ist ab 5000 untergebracht.

| Adresse | Befehl | Bemerkung |
|---|---|---|
| 5000 | `40 1 2 7777.` | ⟨R⟩ := D₁ |
| 5001 | `40 16 2 0000. 3` |  |
| 5002 | `40 3 0 7000.` | ⟨7000⟩ = Q |
| 5003 | `40 16 2 0001. 3` |  |
| 5004 | `40 3 0 7001.` | ⟨7001⟩ = P |

**S₁S₂ = 17: Konjunktion, dezimal**

Eingabebild: `4 K₂ 17 I a₁a₂a₃a₄ WM p₂p₁`

Wirkung: Durch diesen Befehl kann eine zusammenhängende Folge von Ziffern einer Dezimalzahl D = (−)d₉d₈d₇d₆d₅d₄d₃d₂d₁d₀, die in der Zelle a* gespeichert ist, ausgeblendet werden. Zur Ausführung der Operation ist die Angabe zweier Parameter p₁ (p₁ = 0, …, 9) und p₂ (p₂ = 1, …, 9) in der Operationsergänzung notwendig. Der Parameter p₁ bestimmt die kleinste Stelle der auszublendenden Ziffernfolge. Der Parameter p₂ gibt die Anzahl der auszublendenden Ziffern an.

Im Ergebnis der Operation wird die Zahl Z = (−) d_(p₁+p₂−1) … d_(p₁) in der Zelle 7735 gespeichert. Im Register R steht sie um 8 Dualstellen links verschoben (Speichern in den Adressenstellen). Eventuelle Kapazitätsüberschreitung wird dabei nicht angezeigt.

Das Vorzeichen der ausgeblendeten Zahl Z stimmt mit dem Vorzeichen der Dezimalzahl D überein. Der Inhalt von a* bleibt erhalten.

Bemerkung: Das Eingabebild dieses Externbefehls umfaßt einschließlich WM immer 12 Zeichen.

Beispiel 31 (der Quelle): Eine in der Zelle 7000 gespeicherte Dezimalzahl enthält in den Dezimalstellen d₅ bis d₈ eine Information, die in einem bestimmten Zusammenhang die Adresse b darstellt. Es ist der Inhalt der Zelle b in das Indexregister I₅ zu übertragen. Die Befehlsfolge ist ab 7006 gespeichert.

| Adresse | Befehl | Bemerkung |
|---|---|---|
| 7006 | `40 17 0 7000. 45` | ⟨R⟩ := b₁b₂b₃b₄ 000 (Triadenschreibweise) |
| 7007 | `40 3 0 7741.` |  |
| 7010 | `40 1 1 0000.` | ⟨R⟩ := b |
| 7011 | `40 3 0 7745.` |  |

**S₁S₂ = 40: unbedingter Sprung**

Eingabebild: `4 K₂ 40 I a₁a₂a₃a₄ WM`

Wirkung: Es wird ein Sprung zur Adresse a* durchgeführt, d. h., die Programmabarbeitung wird mit dem in der Zelle a* gespeicherten Befehl fortgesetzt. Mit Hilfe dieses Befehls kann eine in der natürlichen Reihenfolge ablaufende Befehlsfolge unterbrochen werden: ⟨PZ⟩ := a*.

Beispiel 32 (der Quelle): In den Zellen 3003 und 3004 stehen die beiden Zahlen D₁ und D₂, in den Zellen 3010 und 3011 die beiden Zahlen D₃ und D₄. Alle Zahlen besitzen zwei Stellen nach dem Komma. Es sind die Ausdrücke S₁ = D₁D₂ + D₃ und S₂ = S₁ + D₄ zu bilden und in den Zellen 7000 und 7001 zu speichern. Die Rechnung ist mit 2 Stellen nach dem Komma durchzuführen. Zur Speicherung der Befehlsfolge stehen die noch freien Zellen zwischen 3000 und 3013 zur Verfügung.

| Adresse | Befehl | Bemerkung |
|---|---|---|
| 3000 | `40 1 0 3003.` |  |
| 3001 | `40 15 0 3004. 2` | ⟨R⟩ = D₁D₂ mit 2 Stellen |
| 3002 | `40 40 0 3005.` |  |
| 3005 | `40 5 0 3010.` |  |
| 3006 | `40 3 0 7000.` | ⟨7000⟩ = S₁ |
| 3007 | `40 40 0 3012.` |  |
| 3012 | `40 5 0 3011.` |  |
| 3013 | `40 3 0 7001.` | ⟨7001⟩ = S₂ |

**S₁S₂ = 31: Vergleichersprung 1**

Eingabebild: `4 K₂ 31 I a₁a₂a₃a₄ WM`

Wirkung: Bei dem vorliegenden Befehl handelt es sich um einen bedingten Sprungbefehl. Es wird nur dann ein Sprung zur Adresse a* ausgeführt, wenn der Vergleicher „VG1“ gesetzt ist. Andernfalls wird in der natürlichen Reihenfolge weitergearbeitet. Durch die Abfrage des Vergleichszustandes wird der gesetzte Vergleicher nicht zerstört. Es ist eine wiederholte Abfrage möglich: ⟨PZ⟩ := a* / VG1.

Beispiel 33 (der Quelle): Die fünf Zahlen D₁, D₂, …, D₅ befinden sich in hintereinanderfolgenden Zellen. Die Adresse von D₂ ist in den Adressenstellen von I₄ gespeichert. Die Kommastellung ist bei allen Zahlen dieselbe. Wenn D₁ größer oder gleich D₅ ist, soll der Ausdruck S₁ = D₁ + D₂ − D₃ + D₄ − D₅ gebildet und in der Zelle 6 (relativ) gespeichert werden. Andernfalls ist der Ausdruck S₂ = D₁ + D₂ − D₃ + D₄ + D₅ zu bilden und in der Zelle 0 (relativ) zu speichern. Die Befehlsfolge ist relativ, beginnend bei 1, programmiert.

| Adresse | Befehl | Bemerkung |
|---|---|---|
| 0 | `0.` |  |
| 1 | `40 1 4 7777.` | ⟨R⟩ := D₁ |
| 2 | `40 10 4 0003.` | D₅ verglichen mit D₁ |
| 3 | `40 5 4 0000.` |  |
| 4 | `40 6 4 0001.` |  |
| 5 | `41 40 0 0007.` |  |
| 6 | `0.` |  |
| 7 | `40 5 4 0002.` |  |
| 10 | `41 31 0 0014.` |  |
| 11 | `40 5 4 0003.` |  |
| 12 | `41 3 0 0000.` |  |
| 14 | `40 6 4 0003.` |  |
| 15 | `41 3 0 0006.` |  |

**S₁S₂ = 32: Vergleichersprung 2**

Eingabebild: `4 K₂ 32 I a₁a₂a₃a₄ WM`

Wirkung: Wenn der Vergleicher „VG2“ gesetzt ist, erfolgt ein Sprung zur Adresse a*. Andernfalls wird in der natürlichen Reihenfolge weitergearbeitet: ⟨PZ⟩ := a* / VG2.

Beispiel 34 (der Quelle): Die Zahlen von 1 bis 100 sind zu summieren und in I₂ und I₃ zu speichern: S = Σₙ₌₁¹⁰⁰ n. In den Zellen 7000 und 7001 stehen die Konstanten 1 und 100. Die Befehlsfolge ist relativ programmiert.

| Adresse | Befehl | Bemerkung |
|---|---|---|
| 7000 | `3 1.` |  |
| 7001 | `3 100.` |  |
| 0000 | `40 74 1 7742.` | n := 0; s := 0 (⟨I₁⟩ = n / ⟨I₂⟩ = S) |
| 1 | `40 75 1 7000.` | n := n + 1 |
| 2 | `40 63 1 7001.` | 100 verglichen mit n |
| 3 | `40 75 2 7741.` | S := S + n |
| 4 | `41 32 0 0001.` | Sprung bei 100 > n |
| 5 | `40 71 3 7742.` |  |

**S₁S₂ = 33: Bedingter Sprung – Registerinhalt negativ**

Eingabebild: `4 K₂ 33 I a₁a₂a₃a₄ WM`

Wirkung: Bei diesem bedingten Sprungbefehl erfolgt ein Sprung zur Adresse a*, wenn der Inhalt des Registers R kleiner als Null ist (z₀ = 1): ⟨PZ⟩ := a* / ⟨R⟩ < 0.

**S₁S₂ = 34: Bedingter Sprung – Registerinhalt gleich Null**

Eingabebild: `4 K₂ 34 I a₁a₂a₃a₄ WM`

Wirkung: Ist der Inhalt des Registers R gleich Null, erfolgt ein Sprung zur Adresse a*. Andernfalls wird die natürliche Reihenfolge der Befehlsabarbeitung fortgesetzt: ⟨PZ⟩ := a* / ⟨R⟩ = 0.

**S₁S₂ = 35: Bedingter Sprung – Registerinhalt nicht negativ**

Eingabebild: `4 K₂ 35 I a₁a₂a₃a₄ WM`

Wirkung: Es wird ein Sprung zur Adresse a* ausgeführt, wenn der Inhalt des Registers R größer oder gleich Null ist. Andernfalls wird die natürliche Befehlsfolge fortgesetzt: ⟨PZ⟩ := a* / ⟨R⟩ ≥ 0.

Beispiel 35 (der Quelle): In den Zellen 3000 bis 3002 sind die Zahlen D₁, D₂ und D₃ mit 2 Stellen nach dem Komma gespeichert. Wenn D₁ = 0 ist, soll der Ausdruck S = |D₃| gebildet werden; wenn D₁D₂ (D₁ ≠ 0) größer oder gleich Null ist, soll S = D₁D₂ − D₃ und bei D₁D₂ kleiner als Null soll S = D₁D₂ + D₃ berechnet und in I₁ gespeichert werden:

- S = |D₃| für D₁ = 0
- S = D₁D₂ − D₃ für D₁D₂ ≥ 0 (D₁ ≠ 0)
- S = D₁D₂ + D₃ für D₁D₂ < 0

Die Rechnung ist mit 2 Stellen nach dem Komma durchzuführen. Die Befehlsfolge steht ab 3003.

| Adresse | Befehl | Bemerkung |
|---|---|---|
| 3003 | `40 1 0 3000.` | ⟨R⟩ := D₁ |
| 3004 | `40 34 0 3012.` | P { D₁ = 0 } |
| 3005 | `40 15 0 3001. 2` |  |
| 3006 | `40 35 0 3014.` | P { D₁D₂ ≥ 0 } |
| 3007 | `40 5 0 3002.` | ⟨R⟩ = D₁D₂ + D₃ |
| 3010 | `40 3 0 7741.` | ⟨I₁⟩ = S |
| 3012 | `40 12 0 3002.` | ⟨R⟩ := |D₃| |
| 3013 | `40 40 0 3010.` |  |
| 3014 | `40 6 0 3002.` | ⟨R⟩ = D₁D₂ − D₃ |
| 3015 | `40 40 0 3010.` |  |

**S₁S₂ = 60: Bedingter Sprung – Indexregisterinhalt negativ**

Eingabebild: `4 K₂ 60 I a₁a₂a₃a₄ WM`

Wirkung: Bei diesem bedingten Sprungbefehl wird ein Sprung zur Adresse a ausgeführt, wenn der Inhalt des im Befehl angegebenen Indexregisters Iₙ (n = 1, …, 7) negativ ist (z₀ = 1). Andernfalls wird in der natürlichen Reihenfolge weitergearbeitet: ⟨PZ⟩ := a / ⟨Iₙ⟩ < 0.

**S₁S₂ = 61: Bedingter Sprung – Indexregisterinhalt gleich Null**

Eingabebild: `4 K₂ 61 I a₁a₂a₃a₄ WM`

Wirkung: Wenn der Inhalt des im Befehl angegebenen Indexregisters Iₙ (n = 1, …, 7) gleich Null ist, erfolgt ein Sprung zur Adresse a. Wenn dies nicht der Fall ist, wird die Befehlsabarbeitung in der natürlichen Reihenfolge fortgesetzt: ⟨PZ⟩ := a / ⟨Iₙ⟩ = 0.

**S₁S₂ = 62: Bedingter Sprung – Indexregisterinhalt nicht negativ**

Eingabebild: `4 K₂ 62 I a₁a₂a₃a₄ WM`

Wirkung: Es wird ein Sprung zur Adresse a ausgeführt, wenn der Inhalt des Indexregisters Iₙ (n = 1, …, 7) größer oder gleich Null ist. Andernfalls wird die natürliche Reihenfolge fortgesetzt: ⟨PZ⟩ := a / ⟨Iₙ⟩ ≥ 0.

Beispiel 36 (der Quelle): Die Zahlen k₀, k₁, …, kₙ sind hintereinanderfolgend ab 3000, die Zahlen l₀, l₁, …, lₙ hintereinanderfolgend ab 3100 gespeichert. Es ist der Ausdruck S = k₀l₀ + k₁l₁ + … + kₙlₙ = Σᵢ₌₀ⁿ kᵢlᵢ zu bilden. Die Zahlen kᵢ sind mit 2 Stellen nach dem Komma, die Zahlen lᵢ mit 3 Stellen gespeichert. Die Summanden und die Summe S sind mit 2 Stellen nach dem Komma zu berechnen. S ist in 2011 zu speichern. Der Parameter n steht in den Adressenstellen von I₁. In den Adressenstellen der Zelle 2010 ist eine Eins gespeichert. Die Befehlsfolge ist ab 2000 gespeichert.

| Adresse | Befehl | Bemerkung |
|---|---|---|
| 2000 | `40 74 2 0000.` | S := 0 |
| 2001 | `40 1 1 3000.` |  |
| 2002 | `40 15 1 3100. 3` | ⟨R⟩ := kᵢlᵢ |
| 2003 | `40 75 2 7773.` | S := S + kᵢlᵢ |
| 2004 | `40 76 1 2010.` | i := i − 1 |
| 2005 | `40 62 1 2001.` | P (i ≥ 0) |
| 2006 | `40 73 2 2011.` |  |
| 2010 | `00 1 000.` |  |
| 2011 | `0.` |  |

**S₁S₂ = 36: Überlaufsprung**

Eingabebild: `4 K₂ 36 I a₁a₂a₃a₄ WM`

Wirkung: Bei diesem bedingten Sprungbefehl wird ein Sprung zur Adresse a* ausgeführt, wenn der vorhergehende Befehl ein Additions- oder Subtraktionsbefehl bzw. ein „Negativ-Lesen“ ist, der zur Kapazitätsüberschreitung führte. Bei den Externbefehlen gilt dies für die Befehle mit dem Operationscode S₁S₂ = 02/05/06/72/75/76.

Wenn durch diese Befehle kein Überlauf entsteht, wird die Befehlsabarbeitung in der natürlichen Reihenfolge fortgesetzt: ⟨PZ⟩ := a* / Ü.

Beispiel 37 (der Quelle): In den Zeilen 3015 bis 3020 sind die Zahlen D₁, D₂, D₃, D₄ gespeichert. Wenn die Summation von D₁ und D₂ zur Kapazitätsüberschreitung führt, soll der Ausdruck S = D₁10⁻¹ + D₂10⁻¹ + D₃ + D₄ gebildet werden, wobei die Verschiebung ohne Runden durchzuführen ist. Andernfalls ist S = D₁ + D₂ + D₃ + D₄ zu berechnen. Die Summe S ist in 3021 zu speichern. Die Befehlsfolge ist ab 3000 gespeichert.

| Adresse | Befehl | Bemerkung |
|---|---|---|
| 3000 | `40 1 0 3015.` | ⟨R⟩ := D₁ |
| 3001 | `40 5 0 3016.` |  |
| 3002 | `40 36 0 3007.` | P { Überlauf } |
| 3003 | `40 5 0 3017.` |  |
| 3004 | `40 5 0 3020.` |  |
| 3005 | `40 3 0 3021.` | ⟨3021⟩ := S |
| 3007 | `40 14 0 3015. 1` |  |
| 3010 | `40 3 0 3014.` | zwischenspeichern |
| 3011 | `40 14 0 3016. 1` |  |
| 3012 | `40 5 0 3014.` |  |
| 3013 | `40 40 0 3003.` |  |
| 3014 | `0.` |  |

**S₁S₂ = 37: Selektorsprung**

Eingabebild: `4 K₂ 37 I a₁a₂a₃a₄ WM`

Wirkung: Es handelt sich um einen bedingten Sprungbefehl, dessen Ausführung von der Stellung des Selektors „SP“ abhängig ist. Wenn der Selektor „SP“ eingerastet ist, wird ein Sprung zur Adresse a* ausgeführt. Andernfalls wird die Befehlsabarbeitung in der natürlichen Reihenfolge beibehalten: ⟨PZ⟩ := a* / SP.

**S₁S₂ = 42: Bedingter Stop**

Eingabebild: `4 K₂ 42 I a₁a₂a₃a₄ WM`

Wirkung: Der Befehl führt zum Stop der Befehlsabarbeitung, wenn der Selektor „BS“ gesetzt ist.

Die Programmabarbeitung wird mit einem unbedingten Sprung zur Adresse a* fortgesetzt, wenn der Selektor „BS“ gelöst wird oder wenn er nicht gesetzt war bzw. wenn die Starttaste „ST“ gedrückt wird: ⟨PZ⟩ := a* / BS.

**S₁S₂ = 43: Unbedingter Stop**

Eingabebild: `4 K₂ 43 I a₁a₂a₃a₄ WM`

Wirkung: Der Befehl bewirkt einen Stop der Befehlsabarbeitung. Dieser Zustand kann nur durch Betätigen der Starttaste „ST“ oder mit Hilfe der Funktionstasten und -schalter beseitigt werden (s. Heft 3 Bedienungsanleitung). Beim Löschen des Stopzustandes mit Hilfe der Starttaste oder der Tasten- und Schalterkombination „HMR“ bzw. „HÜR“ wird die Programmabarbeitung mit einem unbedingten Sprung zur Adresse a* fortgesetzt. Bei der Kombination „HGR“ gelangt man zur Eingabe eines ersten Kennzeichens K₁: ⟨PZ⟩ := a* / Stop.

**S₁S₂ = 50: Anwahl Kanal Null**

Eingabebild: `4 K₂ 50 I a₁a₂a₃a₄ WM`

Wirkung: Es erfolgt eine Anwahl des Kanals Null (Internanwahl). Der Rechner ist dadurch vorbereitet, bei der Aufstellung eines Eingabebefehls Informationen über die Tastatur des Bedienungspultes oder über das Schreibwerk entgegenzunehmen. Die Unterscheidung erfolgt durch den Schalter „T-SW“ (s. Heft 3 Bedienungsanleitung). Die Programmabarbeitung wird mit einem Sprung zur Adresse a* fortgesetzt: ⟨PZ⟩ := a* / AW 0.

**S₁S₂ = 51: Anwahl Kanal Eins**

Eingabebild: `4 K₂ 51 I a₁a₂a₃a₄ WM`

Wirkung: Die Anwahl des Kanals 1 bewirkt, daß bei der Abarbeitung eines Eingabebefehls die Informationen vom Rechner nur über den Leser 1 entgegengenommen werden können. Bei der Abarbeitung eines Ausgabebefehls erfolgt eine Ausgabe auf Lochband. Die Programmabarbeitung wird mit einem Sprung zur Adresse a* fortgesetzt: ⟨PZ⟩ := a* / AW 1.

**S₁S₂ = 52: Anwahl Kanal Zwei**

Eingabebild: `4 K₂ 52 I a₁a₂a₃a₄ WM`

Wirkung: Der Befehl ermöglicht es, bei Aufstellung eines Eingabebefehls die Informationen über den Leser 2 einzulesen. Ein Ausgabebefehl bezieht sich auf das Schreibwerk. Die Programmabarbeitung wird mit einem Sprung zur Adresse a* fortgesetzt: ⟨PZ⟩ := a* / AW 2.

**S₁S₂ = 25: Eingabe einer Dezimalzahl**

Eingabebild: `4 K₂ 25 I a₁a₂a₃a₄ WM`

Wirkung: Durch diesen Befehl wird vom Rechner eine Dezimalzahl in üblicher Schreibweise eingelesen und in die Zelle a* übertragen. Bei der Eingabe wird das Komma überlesen. Die Zahl wird als ganz interpretiert. Die Kommastellung der einzugebenden Zahl ist vom Programmierer zu berücksichtigen bzw. bei der Erstellung der Daten zu beachten. Die Zahl ist durch WM abzuschließen. Ein positives Vorzeichen ist zu unterdrücken. Bei einer negativen Zahl kann das Vorzeichen an beliebiger Stelle vor dem Schlußzeichen WM gegeben werden.

Somit ist folgende Eingabedarstellung möglich: D = (−) d₉d₈d₇d₆d₅d₄d₃d₂d₁d₀ WM

Für die Darstellung einer Null genügt die Angabe der WM. Es können Zahlen aus dem Bereich |D| ≤ 2³¹ − 1 eingegeben werden. Bei Überschreiten dieses Bereiches wird die Zahl verfälscht (vgl. 2.2.6 der Quelle). Die Dezimalzahl wird bei der Eingabe in die im Abschnitt 1.2 der Quelle beschriebene Interndarstellung konvertiert: ⟨a*⟩ := ED.

Bemerkung: Zur Eingabesteuerung wird das Register R nicht benutzt. Die Anwahl eines Eingabegerätes muß gesondert erfolgen.

Beispiel 40 (der Quelle): Die Zahlen k₀, k₁, …, kₙ und l₀, l₁, …, lₙ sind auf verschiedenen Lochbändern abgelocht. Es ist der Ausdruck S = k₀l₀ + k₁l₁ … + kₙlₙ = Σᵢ₌₀ⁿ kᵢlᵢ zu bilden und in I₁ zu speichern. Bei den Zahlen kᵢ sind 2 Stellen nach dem Komma berücksichtigt, bei den Zahlen lᵢ 3 Stellen. Die kᵢ sind über den Leser 2, die lᵢ über den Leser 1 einzugeben. Es ist jeweils ein Paar (kᵢ, lᵢ) einzugeben. Die Summanden und die Summe S sind mit 2 Stellen nach dem Komma zu berechnen. Das Programm ist relativ programmiert.

| Adresse | Befehl | Bemerkung |
|---|---|---|
| 0 | `40 74 1 0000.` | S := 0 |
| 1 | `41 52 0 0002.` | AW 2 |
| 2 | `40 25 0 7773.` | ⟨R⟩ := kᵢ |
| 3 | `41 51 0 0004.` | AW 1 |
| 4 | `40 25 0 7742.` | ⟨I₂⟩ := lᵢ zwischenspeichern |
| 5 | `40 15 0 7742. 3` | ⟨R⟩ = kᵢlᵢ |
| 6 | `40 75 1 7773.` | S := S + kᵢlᵢ |
| 7 | `41 40 0 0001.` |  |

Bemerkung: Nach dem Verarbeiten des letzten Paares bleibt der Rechner im Eingabehalt stehen, da keine Zahl mehr bereitgestellt ist.

**S₁S₂ = 26: Eingabe von Dezimalzahlen im Satz**

Eingabebild: `4 K₂ 26 I a₁a₂a₃a₄ WM`

Wirkung: Durch diesen Befehl können Dezimalzahlen entsprechend der Darstellung im Abschnitt 3.2.39 der Quelle (S₁S₂ = 25) vom Rechner eingelesen und in den Hauptspeicher übertragen werden.
Die Speicherung der Zahlen erfolgt fortlaufend ab der Zelle a*. Zur Beendigung der Eingabe stehen in der 8-Kanal-Variante drei Marken (Satzmarke „SM/WRZL“, Blockmarke „BM“, Doppelpunkt „:“) und in der 5-Kanal-Variante eine Marke (Doppelpunkt „:“) zur Verfügung.
Alle Marken sind gleichberechtigt. Keine ist einer anderen übergeordnet.
Diese Schlußzeichen schließen die Funktion von WM nicht ein. Die Fortsetzung des Programmes nach dem Einlesen eines Satzes ist in Abhängigkeit von der Schlußmarke folgendermaßen bestimmt (der Eingabebefehl stehe in der Zelle b):

- 8-Kanal: Bei Abschluß des Satzes durch „SM“ wird das Programm mit dem Befehl in der Zelle b + 1 fortgesetzt, bei Abschluß durch „BM“ oder „:“ mit dem Befehl in der Zelle b + 2.
- 5-Kanal: Das Programm wird mit dem Befehl in der Zelle b + 1 fortgesetzt.

Ein Satz von Dezimalzahlen kann in der 8-Kanal-Variante durch die Zeichen „Irrung Satz“, „Irrung Block“, Apostroph „'“ und in der 5-Kanal-Variante durch das Zeichen „H“ gelöscht werden. Ein Irrungszeichen kann an einer beliebigen Stelle eines Satzes, aber vor dem entsprechenden Satzschlußzeichen, gegeben werden: ⟨a* + i⟩ := ES.

Bemerkung: Zur Eingabesteuerung wird das Register R nicht benutzt. Die Anwahl eines Eingabegerätes muß gesondert erfolgen.

Beispiel 41 (der Quelle): Auf einem Lochband sind n Sätze zu je drei Zahlen kᵢ, lᵢ, mᵢ (i = 1, …, n) abgelocht. Es ist der Ausdruck S = k₁l₁/m₁ + k₂l₂/m₂ + … + kₙlₙ/mₙ = Σᵢ₌₁ⁿ kᵢlᵢ/mᵢ zu bilden und in der Zelle 6000 zu speichern.
Die Zahlen kᵢ und mᵢ sind mit 2 Stellen nach dem Komma abgelocht, die Zahlen lᵢ mit 3 Stellen. Die Zwischenwerte und die Summe S sind auf 2 Stellen genau zu berechnen. Ein Satz wird durch die Marke „SM“ abgeschlossen.
Als Schlußzeichen der n Sätze wird „BM“ verwendet. Zur Eingabe wird der Leser 2 benutzt. Das Beispiel bezieht sich auf die 8-Kanal-Variante. Die Befehlsfolge ist ab 7001 gespeichert.

| Adresse | Befehl | Bemerkung |
|---|---|---|
| 7001 | `40 52 0 7002.` | AW 2 |
| 7002 | `40 74 4 0000.` | S := 0 |
| 7003 | `40 26 0 7741.` | ES |
| 7004 | `40 40 0 7007.` |  |
| 7005 | `40 73 4 6000.` | ⟨6000⟩ := S |
| 7006 | `40 43 0 0000.` |  |
| 7007 | `40 1 0 7741.` | ⟨R⟩ := kᵢ |
| 7010 | `40 15 0 7742. 3` |  |
| 7011 | `40 16 0 7743. 2` |  |
| 7012 | `40 75 4 7773.` | S := S + kᵢlᵢ/mᵢ |
| 7013 | `40 40 0 7003.` |  |

**S₁S₂ = 27: Eingabe eines Wortes mit Kennzeichen**

Eingabebild: `4 K₂ 27 I a₁a₂a₃a₄ WM`

Wirkung: Der Befehl ermöglicht die Eingabe eines Wortes mit Eingabekennzeichen für K₁ = 0 bis K₁ = 5. Die Eingabeorganisation wurde im Abschnitt 2.2 der Quelle dargestellt.

Worte mit Kennzeichen K₁ = 0, 3, 4 werden in die jeweilige Interndarstellung konvertiert und in der Zelle a* gespeichert.

Ein Sofortbefehl (K₁ = 1, K₁ = 5) wird ausgeführt.

Eine Adressenänderung 1. Art ist nur bei bereitgestellten Leitadressen möglich. Die 2. bis 9. Leitadresse können vor einem Wort mit K₁ = 0, 1, 3, 4, 5 gegeben werden. Die Eingabe der Relativadresse und der 1. LA ist verboten, wenn das nachfolgende einzugebende Wort gespeichert werden soll.

Bemerkung: Zur Eingabesteuerung wird das Register R nicht benutzt. Die Anwahl eines Eingabegerätes muß gesondert erfolgen.

Beispiel 42 (der Quelle): Die Aufgabenstellung unterscheidet sich von der des Beispieles 40 dadurch, daß die Zahlen kᵢ in Triadenschreibweise mit den entsprechenden Eingabekennzeichen (K₁ = 0, K₂ = 0) vorliegen. Das Programm ist relativ programmiert.

| Adresse | Befehl | Bemerkung |
|---|---|---|
| 0 | `40 74 1 0000.` | S := 0 |
| 1 | `41 52 0 0002.` | AW 2 |
| 2 | `40 27 0 7773.` | Eingabe Wort mit Kennzeichen |
| 3 | `41 51 0 0004.` | AW 1 |
| 4 | `40 25 0 7742.` | ED |
| 5 | `40 15 0 7742. 3` |  |
| 6 | `40 75 1 7773.` | S := S + kᵢlᵢ |
| 7 | `41 40 0 0001.` |  |

**S₁S₂ = 30: Eingabe eines Programmteiles**

Eingabebild: `4 K₂ 30 I a₁a₂a₃a₄ WM`

Wirkung: Durch diesen Befehl wird die Regie der im 2. Kapitel (der Quelle) beschriebenen Eingabeorganisation übergeben. Es können Informationen mit Eingabekennzeichen entsprechend der dort angeführten Organisation eingegeben werden, z. B. Leitadressen, Zahlen, Programmteile.

Bei der Eingabe von abzuspeichernden Worten müssen die benötigten Leitadressen bereitgestellt sein. Dies kann durch die Eingabe der Leitadressen mit K₁ = 2 vor Eingabe der abzuspeichernden Worte erfolgen.

Die Adresse a* stellt die Adresse a der 1. LA dar. Sie wird bei der Eingabe einer neuen 1. LA überschrieben. Die Programmabarbeitung wird mit dem Befehl in der Zelle b + 1 fortgesetzt, wenn der Befehl „Eingabe eines Programmteiles“ in b gespeichert ist und als 1. Kennzeichen K₁ = „BM“ (Blockmarke) oder K₁ = „:“ bei der 8-Kanal-Version bzw. K₁ = „:“ bei der 5-Kanal-Version gegeben wird.

Bemerkung: Zur Eingabesteuerung wird das Register R nicht benutzt. Die Anwahl eines Eingabegerätes muß gesondert erfolgen.

Beispiel 43 (der Quelle): Zur Speicherung eines Programmes steht nur eine Spur, z. B. die Zellen 3000 bis 3037 (oktal), zur Verfügung. Das Programm ist auf einem Lochband zu Blöcken von je 30 Worten (dezimal) abgelocht. Ein Block ist durch das 1. Kennzeichen K₁ = „:“ abgeschlossen. Eine Adressenänderung 1. Art soll nur mit Hilfe der Adresse a der 1. LA durchgeführt werden. Die Eingabe erfolgt über den Leser 1. In den Zellen 3000 und 3001 sind folgende Befehle gespeichert:

| Adresse | Befehl | Bemerkung |
|---|---|---|
| 3000 | `40 51 0 3001.` | AW 1 |
| 3001 | `40 30 0 3002.` | Eingabe eines Programmteiles |

Nach der Anwahl des Lesers 1 erfolgt die Eingabe eines Blockes durch den Befehl in der Zelle 3001. Nach der Übertragung in die Zellen 3002 bis 3037 wird dieser, beginnend mit dem Befehl in 3002, abgearbeitet. Wenn der letzte auszuführende Befehl eines Blockes ein unbedingter Sprung zur Zelle 3000 ist, wird anschließend der nächste Block eingelesen und danach abgearbeitet usw. Das Programm muß bei diesem Verfahren weitgehend gestreckt programmiert sein. Der Anwahlbefehl in der Zelle 3000 muß bei der Programmierung entsprechend berücksichtigt werden.

**S₁S₂ = 53: Wagenrücklauf**

Eingabebild: `4 K₂ 53 I a₁a₂a₃a₄ WM`

Wirkung: Bei Anwahl des Schreibwerkes wird ein Wagenrücklauf ohne Zeilenvorschub durchgeführt. Bei Anwahl des Stanzers wird sowohl in der 8-Kanal- als auch in der 5-Kanal-Version das entsprechende Zeichen des externen R 300-Codes gestanzt. Die Befehlsabarbeitung wird mit einem unbedingten Sprung zur Adresse a* fortgesetzt: ⟨PZ⟩ := a* / WR.

Bemerkung: Zur Ausführung eines „WR“ muß der Wagen mindestens 3 Stellen vom linken Randsteller entfernt stehen.

**S₁S₂ = 54: Wagenrücklauf mit Zeilenvorschub**

Eingabebild: `4 K₂ 54 I a₁a₂a₃a₄ WM`

Wirkung: Bei Anwahl des Schreibwerkes wird ein Wagenrücklauf mit Zeilenvorschub durchgeführt. Bei Anwahl des Stanzers wird sowohl in der 8-Kanal- als auch in der 5-Kanal-Version das entsprechende Zeichen des externen R 300-Codes gestanzt. Die Befehlsabarbeitung wird mit einem unbedingten Sprung zur Adresse a* fortgesetzt: ⟨PZ⟩ := a* / WRZL.

Bemerkung: Zur Ausführung eines „WRZL“ muß der Wagen mindestens 3 Stellen vom linken Randsteller entfernt stehen.

**S₁S₂ = 55: Zeilenvorschub**

Eingabebild: `4 K₂ 55 I a₁a₂a₃a₄ WM`

Wirkung: Bei Anwahl des Schreibwerkes wird ein Zeilenvorschub durchgeführt. Bei Anwahl des Stanzers wird sowohl in der 8-Kanal- als auch in der 5-Kanal-Version das entsprechende Zeichen des externen R 300-Codes gestanzt. Die Befehlsabarbeitung wird mit einem unbedingten Sprung zur Adresse a* fortgesetzt: ⟨PZ⟩ := a* / ZL.

**S₁S₂ = 56: Zwischenraum**

Eingabebild: `4 K₂ 56 I a₁a₂a₃a₄ WM`

Wirkung: Bei Anwahl des Schreibwerkes wird ein Leerschritt ausgeführt. Bei Anwahl des Stanzers wird sowohl in der 8-Kanal- als auch in der 5-Kanal-Version das entsprechende Zeichen des externen R 300-Codes gestanzt. Die Befehlsabarbeitung wird mit einem unbedingten Sprung zur Adresse a* fortgesetzt: ⟨PZ⟩ := a* / ZR.

**S₁S₂ = 57: Tabulator**

Eingabebild: `4 K₂ 57 I a₁a₂a₃a₄ WM`

Wirkung: Bei Anwahl des Schreibwerkes wird ein Tabulatorsprung durchgeführt. Bei Anwahl des Stanzers wird sowohl in der 8-Kanal- als auch in der 5-Kanal-Version das entsprechende Zeichen des externen R 300-Codes gestanzt.

Die Programmabarbeitung wird mit einem unbedingten Sprung zur Adresse a* fortgesetzt: ⟨PZ⟩ := a* / Tab.

**S₁S₂ = 20: Ausgabe einer Dezimalzahl, Variante 1**

Eingabebild: `4 K₂ 20 I a₁a₂a₃a₄ WM p₃p₂p₁`

Wirkung: Der Inhalt der Zelle a* wird als Dezimalzahl D = (−) d₉d₈d₇d₆d₅d₄d₃d₂d₁d₀ interpretiert. In der Operationsergänzung ist die Angabe dreier Parameter notwendig. Sie dienen der Druckaufbereitung. Der Parameter p₁ (p₁ = 0, 1, …, 9) gibt die erste auszugebende Dezimalstelle d_(p₁) an, p₂ (p₂ = 1, …, 9) bestimmt die Anzahl der Stellen vor und p₃ (p₃ = 0, …, 7) die Anzahl der Stellen nach dem Komma.

Die auszugebende Zahl wird gerundet. Bei der Ausgabe werden die durch die Angabe der Parameter ausgeschlossenen Dezimalstellen nicht berücksichtigt. Das Vorzeichen der auszugebenden Zahl ist durch das Vorzeichen der Dezimalzahl D bestimmt. Es wird am Ende einer Zahl gegeben. Bei einer positiven Zahl wird ein Leerschritt ausgeführt. Vornullen werden durch Zwischenräume ersetzt. Bei Zahlen, die betragsmäßig kleiner als 1 sind, wird mit „0,“ begonnen.

Der Inhalt der Zelle a* wird nicht zerstört.

Bemerkung: Die Rundung wird mit der Dezimalzahl D durchgeführt. Dabei kann es zur Kapazitätsüberschreitung und damit zum Überlauf kommen. Zur Ausgabesteuerung wird das Register R nicht benutzt. Eine Umschaltung auf kleine Buchstaben ist nicht berücksichtigt.

Die Anwahl eines Ausgabegerätes muß gesondert erfolgen.

Bei angewähltem Stanzer wird die Zahl sowohl in der 8-Kanal- als auch in der 5-Kanal-Variante im R 300-Code gestanzt.

Das Eingabebild dieses Externbefehls umfaßt einschließlich WM immer 13 Zeichen.

Beispiel 44 (der Quelle): In der Zelle 2016 ist die Zahl D₁ = −1234560097; in der Zeile 2017 die Zahl D₂ = 18099998 gespeichert. Die Dezimalstellen d₆ bis d₉ und d₀ bis d₃ der Zahl D₁ sind mit 2 Stellen nach dem Komma auszudrucken; die Dezimalstellen d₅ und d₆ von D₁ und die Dezimalstellen d₆ bis d₉ sowie d₂ bis d₅ der Zahl D₂ sind mit einer Stelle nach dem Komma auszudrucken. Außerdem ist die in der Dezimalstelle d₀ von D₂ gespeicherte Ziffer als Zehnerstelle einer Zahl aufzufassen und mit 2 Stellen nach dem Komma auszudrucken. Die Zahlen sind untereinander zu schreiben.

Die Befehlsfolge ist ab 2000 gespeichert.

| Adresse | Befehl | Bemerkung |
|---|---|---|
| 2000 | `40 52 0 2001.` | AW 2 |
| 2001 | `40 54 0 2002.` | WRZL |
| 2002 | `40 20 0 2016.229` | Druck 1 2 , 3 5 – |
| 2003 | `40 54 0 2004.` |  |
| 2004 | `40 20 0 2016.223` | Druck (ZR) 0 , 9 7 – |
| 2005 | `40 54 0 2006.` |  |
| 2006 | `40 20 0 2016.116` | Druck 4 , 6 – |
| 2007 | `40 54 0 2010.` |  |
| 2010 | `40 20 0 2017.139` | Druck (ZR) (ZR) 1 , 8 (ZR) |
| 2011 | `40 54 0 2012.` |  |
| 2012 | `40 20 0 2017.135` | Druck 1 0 0 , 0 (ZR) |
| 2013 | `40 54 0 2014.` |  |
| 2014 | `40 20 0 2017.220` | Druck 8 0 , 0 0 (ZR) |
| 2015 | `40 43 0 0000.` |  |
| 2016 | `3 −1234560097.` |  |
| 2017 | `3 18099998.` |  |

**S₁S₂ = 21: Ausgabe einer Dezimalzahl, Variante 2**

Eingabebild: `4 K₂ 21 I a₁a₂a₃a₄ WM p₃p₂p₁`

Wirkung: Bis auf die Unterdrückung der Rundung hat dieser Befehl dieselbe Wirkung wie der oben bei S₁S₂ = 20 beschriebene Befehl „Ausgabe einer Dezimalzahl / Variante 1“.

**S₁S₂ = 22: Ausgabe einer Dezimalzahl, Variante 3**

Eingabebild: `4 K₂ 22 I a₁a₂a₃a₄ WM p₃p₂p₁`

Wirkung: Gegenüber dem bei S₁S₂ = 20 beschriebenen Befehl „Ausgabe einer Dezimalzahl / Variante 1“ ergeben sich folgende Änderungen:

a) Bei einer positiven Zahl wird der Leerschritt am Ende der Zahl unterdrückt.

b) Eine Zahl wird durch „WM“ abgeschlossen. In der 8-Kanal-Variante wird dabei das Zeichen „Tab“, in der 5-Kanal-Variante das Zeichen Punkt „.“ verwendet.

Bemerkung: Bei Ausgabe auf Lochband wird die Zahl in einer Form gestanzt, in der sie ohne Eingabekennzeichen wieder vom Rechner eingelesen werden kann.

In der 5-Kanal-Variante wird dieser Befehl durch ein Zusatzprogramm, das auf beliebig freie Speicherplätze gebracht werden kann, realisiert. In diesem Fall ist nur die Ausgabe auf Lochband sinnvoll.

Beispiel 45 (der Quelle): Die im Beispiel 41 angegebene Aufgabe wird erweitert. Die Zahlen kᵢ, lᵢ, mᵢ und der Ausdruck Sᵢ = kᵢlᵢ/mᵢ eines Satzes sollen jeweils in einer Zeile ausgedruckt werden. Dabei sind sie durch einen Tabulatorsprung zu trennen. Nach dem Druck von Sᵢ ist ein WRZL durchzuführen. Die Summe S ist in der Spalte Sᵢ zu drucken. Außerdem ist sie mit WM auszustanzen. Die Zahlen kᵢ mögen max. 3 Stellen vor dem Komma besitzen, die Zahlen lᵢ und mᵢ max. 2 Stellen. Außerdem seien die Zahlen mᵢ ≥ 1. Die Summe S überschreite nicht 6 Stellen vor dem Komma.

Das aufgestellte Programm bezieht sich auf die 8-Kanal-Variante. Es ist relativ programmiert. Notation: Externbefehle (FIPS-Befehle); dieselbe Aufgabe in Maschinenbefehlen steht anschließend als Beispiel 49.

| Adresse | Befehl | Bemerkung |
|---|---|---|
| 0 | `41 52 0 0001.` | AW 2 |
| 1 | `41 54 0 0002.` | WRZL |
| 2 | `40 74 4 0000.` | S := 0 |
| 3 | `40 26 0 7741.` | ES |
| 4 | `41 40 0 0015.` |  |
| 5 | `41 57 0 0006.` | Tab |
| 6 | `40 73 4 6000.` | ⟨6000⟩ := S |
| 7 | `41 57 0 0010.` | Tab |
| 10 | `41 57 0 0011.` | Tab |
| 11 | `40 21 0 7744.267` | Druck S |
| 12 | `41 51 0 0013.` | AW 1 |
| 13 | `40 22 0 7744.267` | Stanzen S |
| 14 | `40 43 0 0000.` |  |
| 15 | `40 1 0 7741.` | ⟨R⟩ := kᵢ |
| 16 | `40 22 0 7773.234` | Druck kᵢ und Tab |
| 17 | `40 15 0 7742.3` |  |
| 20 | `40 22 0 7742.324` | Druck lᵢ und Tab |
| 21 | `40 16 0 7743.2` |  |
| 22 | `40 22 0 7743.223` | Druck mᵢ und Tab |
| 23 | `40 75 4 7773.` | S := S + Sᵢ |
| 24 | `40 21 0 7773.267` | Druck Sᵢ |
| 25 | `41 54 0 0003.` | WRZL |

Beispiel 49 (der Quelle), in Maschinenbefehlen: Die im Beispiel 45 gegebene Aufgabe ist in der Maschinensprache zu programmieren. Das Programm leistet dasselbe wie das in Externbefehlen (FIPS-Befehlen) notierte Programm des Beispiels 45; die Adressen beginnen wie dort bei 0.

| Adresse | Maschinenbefehl | Bemerkung |
|---|---|---|
| 0 | `00 4500 030.` | AW 2 |
| 1 | `00 6000 241.` | S := 0 |
| 2 | `00 2720 030.` | WRZL |
| 3 | `01 64 211.` | ⟨AC⟩ := 00 7741 240 |
| 4 | `00 7706 240.` |  |
| 5 | `00 163 025.` | ES |
| 6 | `01 20 000.` |  |
| 7 | `00 1550 030.` | Tab |
| 10 | `00 6000 211.` |  |
| 11 | `00 1550 030.` |  |
| 12 | `00 7774 240.` | ⟨7774⟩ := S |
| 13 | `00 1550 030.` |  |
| 14 | `00 1051 025.` | Druck S |
| 15 | `00 4600 030.` | AW 1 |
| 16 | `00 1211 025.` | Stanzen S |
| 17 | `00 020.` | Stop |
| 20 | `00 7741 211.` |  |
| 21 | `00 7773 240.` | ⟨7773⟩ := kᵢ |
| 22 | `00 7774 240.` |  |
| 23 | `01 60 211.` | ⟨AC⟩ := 00 2150. |
| 24 | `00 7753 240.` | p₁ := 4 |
| 25 | `00 7626 642.` | p₂ := 3 / p₃ := 2 |
| 26 | `00 1211 025.` | Druck kᵢ |
| 27 | `00 7742 211.` |  |
| 30 | `00 7774 240.` | ⟨7774⟩ := lᵢ |
| 31 | `01 63 211.` | ⟨AC⟩ := 00 144. |
| 32 | `00 7626 642.` | p₂ := 2 / p₃ := 3 |
| 33 | `00 1211 025.` | Druck lᵢ |
| 34 | `01 63 211.` | ⟨AC⟩ := 00 2106. |
| 35 | `00 7753 240.` | v = p₁ := 3 |
| 36 | `00 654 025.` |  |
| 37 | `00 7773 240.` | ⟨R⟩ = kᵢ lᵢ |
| 40 | `01 61 211.` | ⟨AC⟩ := 00 104. |
| 41 | `00 7612 642.` | p₂ := 2 / p₃ := 2 |
| 42 | `00 7743 211.` |  |
| 43 | `00 7774 240.` | ⟨7774⟩ := mᵢ |
| 44 | `00 1211 025.` | Druck mᵢ |
| 45 | `01 41 215.` |  |
| 46 | `00 7753 240.` | v := 2 |
| 47 | `00 637 025.` | ⟨R⟩ = Sᵢ |
| 50 | `00 7774 240.` |  |
| 51 | `00 6000 210.` |  |
| 52 | `00 6000 240.` | S := S + Sᵢ |
| 53 | `01 62 211.` | ⟨AC⟩ := 00 2316. |
| 54 | `00 7753 240.` | p₁ := 7 |
| 55 | `00 7626 642.` | p₂ := 6 / p₃ := 2 |
| 56 | `00 1051 025.` | Druck Sᵢ |
| 57 | `01 2 000.` |  |
| 60 | `00 2150.` |  |
| 61 | `00 104.` |  |
| 62 | `00 2316.` |  |
| 63 | `00 3106.` |  |
| 64 | `00 7741 240.` |  |

Anmerkung (Lesehilfe, nicht Wortlaut der Quelle): Adressen und Wörter sind oktal, die Bemerkungen stehen wie im Bild der Quelle. Das Programm wurde nicht nachgerechnet und nicht im Interpreter getestet. Auffällig ist, daß die Bemerkungen zu den Zellen 31 und 34 „⟨AC⟩ := 00 144.“ und „00 2106.“ lauten, die von beiden Zellen (`01 63 211.`) angesprochene Zelle 63 aber `00 3106.` enthält; so steht es in der Quelle.

**S₁S₂ = 23: Ausgabe von Triaden mit Eingabekennzeichen**

Eingabebild: `4 K₂ 23 I a₁a₂a₃a₄ WM`

Wirkung: Durch diesen Befehl wird der Inhalt der Zelle a* in Form von 11 aufeinanderfolgenden Triaden ausgegeben. Je drei duale Wortstellen sind dabei zu einer Oktalziffer zusammengefaßt. Es werden die Eingabekennzeichen K₁ = 0 und K₂ = 0 mit ausgegeben. Ein Wort wird durch „WM“ abgeschlossen. In der 8-Kanal-Variante wird dabei das Zeichen „Tab“ und in der 5-Kanal-Variante das Zeichen Punkt „.“ verwendet.

Bemerkung: Zur Ausgabesteuerung wird das Register R nicht benutzt. Die Anwahl eines Ausgabegerätes muß gesondert erfolgen. Bei Ausgabe auf Lochband wird das Wort in einer Form gestanzt, in der es wieder vom Rechner eingelesen werden kann. In der 5-Kanal-Variante wird dieser Befehl durch ein Zusatzprogramm realisiert. Dieses Programm kann auf beliebig freie Speicherplätze gebracht werden. In diesem Fall ist nur die Ausgabe auf Lochband sinnvoll.

Beispiel 46 (der Quelle): Die im Beispiel 41 angegebene Aufgabe wird folgendermaßen erweitert:

Die Teilsummen Sᵢ = kᵢlᵢ/mᵢ sind in Triadenschreibweise auszustanzen.

Die Summe S ist mit 6 Stellen vor und 2 Stellen nach dem Komma auszudrucken. Zur Eingabe wird der Leser 1 benutzt. Das Programm ist relativ ab 1 programmiert.

| Adresse | Befehl | Bemerkung |
|---|---|---|
| 1 | `41 51 0 0002.` | AW 1 |
| 2 | `40 74 4 0000.` | S := 0 |
| 3 | `42 26 0 0000.` | ES |
| 4 | `41 40 0 0012.` |  |
| 5 | `41 52 0 0006.` | AW 2 |
| 6 | `40 73 0 6000.` | ⟨6000⟩ := S |
| 7 | `41 54 0 0010.` | WRZL |
| 10 | `40 21 0 7744.267` | Druck S |
| 11 | `40 43 0 0000.` |  |
| 12 | `42 1 0 0000.` | ⟨R⟩ := kᵢ |
| 13 | `42 15 0 0001.3` |  |
| 14 | `42 16 0 0002.2` |  |
| 15 | `40 23 0 7773.` | Stanzen Sᵢ |
| 16 | `40 75 4 7773.` | S := S + Sᵢ |
| 17 | `41 40 0 0003.` |  |

Bemerkung: Die Speicherzellen für die Zahlen eines Satzes werden durch die 2. LA bestimmt.

**S₁S₂ = 24: Textausgabe**

Eingabebild: `4 K₂ 24 I a₁a₂a₃a₄ WM`

Wirkung: Der Befehl ermöglicht die Ausgabe von alphanumerischen Zeichen, die entsprechend der Textdarstellung des FIPS (Abschnitt 1.2, Abbildung Z9; in der Quelle Abschnitt 1.4) aufbereitet sind.

Die Adresse a* gibt das erste zu entschlüsselnde Textwort an. Nach dessen Verarbeitung wird der Inhalt des darauffolgenden Speicherplatzes als Textwort interpretiert usw.

Als Ausgabeende wird die Kombination „77“ gewertet.

Bemerkung: Zur Ausgabesteuerung wird das Register R nicht benutzt. Die Anwahl eines Ausgabegerätes muß gesondert erfolgen. Beim Stanzen erfolgt die Codierung der Zeichen im R 300-Code.

Beispiel 47 (der Quelle): Auf einem Lochband sind n Sätze zu je drei Zahlen kᵢ, lᵢ, mᵢ (i = 1, …, n) abgelocht. Dabei stellt kᵢ eine Artikelnummer – ganze Zahl, max. 9 Stellen –, lᵢ eine Menge in kg – 3 Stellen nach dem Komma, max. 3 Stellen vor dem Komma – und mᵢ den zugehörigen Einzelpreis in M – 2 Stellen nach dem Komma, max. 3 Stellen vor dem Komma – dar. Ein Satz ist durch die Satzmarke „SM“ abgeschlossen.

Als Schlußzeichen der n Sätze wird das Zeichen Blockmarke „BM“ verwendet. (Das Beispiel bezieht sich auf die 8-Kanal-Version.) Die Artikelnummer, die Menge, der Einzelpreis und der Gesamtpreis Sᵢ = lᵢmᵢ eines Satzes sind jeweils in einer Zeile auszudrucken. Außerdem ist die Summe S = Σᵢ₌₁ⁿ lᵢmᵢ in der letzten Spalte anzugeben.

Der Gesamtpreis Sᵢ und die Summe S sind mit 2 Stellen nach dem Komma zu berechnen und mit 7 Stellen vor und 2 Stellen nach dem Komma zu drucken. Im Kopf der Tabelle sind die Bezeichnungen „Artikelnummer“, „Menge/kg“, „Einzelpreis/M“ und „Gesamtpreis/M“ anzugeben. Die Summe S ist durch den Druck von „Summe“ zu kennzeichnen.

Die Befehlsfolge steht ab 2000. Die alphanumerischen Zeichen sind ab 2020 bzw. 2035 gespeichert. Zur Eingabe wird der Leser 2 benutzt.

| Adresse | Befehl | Bemerkung |
|---|---|---|
| 2000 | `40 52 0 2001.` | AW 2 |
| 2001 | `40 24 0 2020.` | Druck des Kopfes |
| 2002 | `40 74 4 0000.` | S := 0 |
| 2003 | `40 26 0 7741.` | ES |
| 2004 | `40 40 0 2010.` |  |
| 2005 | `40 24 0 2035.` | Druck von Schlußstrich und „Summe“ |
| 2006 | `40 21 0 7744.278` | Druck S |
| 2007 | `40 43 0 0000.` |  |
| 2010 | `40 1 0 7742.` | ⟨R⟩ := lᵢ |
| 2011 | `40 22 0 7741.098` | Druck kᵢ und Tab |
| 2012 | `40 15 0 7743.3` | ⟨R⟩ = lᵢmᵢ |
| 2013 | `40 22 0 7742.335` | Druck lᵢ und Tab |
| 2014 | `40 75 4 7773.` | S := S + Sᵢ |
| 2015 | `40 22 0 7743.234` | Druck mᵢ und Tab |
| 2016 | `40 21 0 7773.278` | Druck Sᵢ |
| 2017 | `40 54 0 2003.` |  |

Die Textzellen (je ein Wort mit fünf Zeichen):

| Adresse | Wort | Zeichen |
|---|---|---|
| 2020 | `00 32 37 21 57 51.` | WRZL GB A KB r |
| 2021 | `00 63 31 42 25 43.` | t i k e l |
| 2022 | `00 45 64 44 44 25.` | n u m m e |
| 2023 | `00 51 75 37 44 57.` | r Tab GB M KB |
| 2024 | `00 25 45 27 25 61.` | e n g e / |
| 2025 | `00 42 27 75 37 25.` | k g Tab GB E |
| 2026 | `00 57 31 45 71 25.` | KB i n z e |
| 2027 | `00 43 47 51 25 31.` | l p r e i |
| 2030 | `00 62 61 37 44 75.` | s / GB M Tab |
| 2031 | `00 27 57 25 62 21.` | G KB e s a |
| 2032 | `00 44 63 47 51 25.` | m t p r e |
| 2033 | `00 31 62 61 37 44.` | i s / GB M |
| 2034 | `00 57 32 72 77 00.` | KB WRZL ZL 77 |
| 2035 | `00 75 75 75 37 20.` | Tab Tab Tab GB = |
| 2036 | `00 20 20 20 20 20.` | = = = = = |
| 2037 | `00 20 20 20 20 32.` | = = = = WRZL |
| 2040 | `00 75 75 62 57 64.` | Tab Tab S KB u |
| 2041 | `00 44 44 25 15 75.` | m m e : Tab |
| 2042 | `00 77 00 00 00 00.` | 77 |

**S₁S₂ = 41: Unterprogrammsprung**

Eingabebild: `4 K₂ 41 I a₁a₂a₃a₄ WM`

Wirkung: Im Indexregister I₇ wird ein Externbefehl „unbedingter Sprung zur Adresse b + 1“ (40 0 b + 1) aufgebaut. b + 1 stellt dabei den um eine Einheit erhöhten Inhalt des Pseudozählers dar. Der Befehl „Unterprogrammsprung“ steht dabei in der Zelle b.

Nach Aufbau des Befehls in I₇ erfolgt ein unbedingter Sprung zur Adresse a*.

⟨I₇⟩ := ⟨PZ⟩ + 1

⟨PZ⟩ := a*

Beispiel 48 (der Quelle): Mit Hilfe dieses Befehls kann eine Unterprogrammtechnik realisiert werden. Der in der Zelle a* gespeicherte Befehl stellt den ersten abzuarbeitenden Befehl des Unterprogramms dar. Eine Rückkehr in das Hauptprogramm ist möglich, wenn als letzter Befehl des Unterprogramms der aufgebaute Befehl „unbedingter Sprung zur Adresse b + 1“ ausgeführt wird.

Wird der Inhalt von I₇ durch das Unterprogramm nicht zerstört, kann dieser als letzter abzuarbeitender Befehl des Unterprogramms interpretiert werden. Der vorletzte Befehl muß dann ein unbedingter Sprung zur Zelle 7747 sein.

Wird im Unterprogramm der Inhalt von I₇ zerstört, z. B. bei verschachtelten Unterprogrammen, muß der aufgebaute Sprungbefehl vorher gerettet werden. Dies kann durch Umspeichern des Indexregisterinhaltes in eine Zelle a erfolgen (Externbefehl S₁S₂ = 73). Der Anschluß an das Hauptprogramm ergibt sich, indem als letzter Befehl des Unterprogramms der Inhalt von a interpretiert wird.

Anmerkung (Lesehilfe, nicht Wortlaut der Quelle): Die Quelle schreibt die Operationsziffern S₁S₂ = 01 bis 05 im Eingabebild als „1“ bis „5“ (führende Null weggelassen; die Beispiele schreiben ebenso `40 1 0 7741.`). Die Bemerkungen der Beispiele 14 bis 16 stehen wie gedruckt.
Das Beispiel 11 ist von Hand nachgerechnet: 2000 + 0005 = 2005; 2000 + 7776 = 11776, modulo 10 000 gleich 1776. Die Gliederungsnummern der Quelle (1., 2., 2.1, 2.2, 3.2.10 bis 3.2.53) sind durch 2.4 und 2.5 ersetzt; die Befehle stehen hier mit ihrem Operationscode S₁S₂ als fett gesetzter Einstieg.
Beispiele 17 bis 48 sind nicht im Interpreter getestet.
Die Beispielnummern 38 und 39 gibt es in der Quelle nicht (die Zählung springt von 37 auf 40). Verweise der Quelle auf eigene Nummern (2.2, 2.2.6, 1.2, 3.2.39, „Heft 3 Bedienungsanleitung“) stehen als Verweise auf die Quelle.
In den Bildern der Befehlsfolgen zeigen Pfeile die Sprünge (z. B. Beispiele 32, 33, 37); sie sind nicht übernommen, die Sprungadressen stehen in den Befehlen. Beispiel 37: „In den Zeilen 3015 bis 3020“ wie gedruckt.
In Beispiel 44 sind die Indizes der Dezimalstellen klein gedruckt; die Parameter der Befehlsfolge bestätigen die Lesung (2016.229: d₉ bis d₆; 2016.223: d₃ bis d₀; 2016.116: d₆, d₅; 2017.139: d₉ bis d₆; 2017.135: d₅ bis d₂; 2017.220: d₀), ebenso steht „in der Zeile 2017“ wie gedruckt.
In der Befehlsfolge von Beispiel 44 stehen im Druckbild die Bemerkungen der Zellen 2001 und 2002 vertauscht („Druck 1 2 , 3 5 –“ in der Zeile 2001, „WRZL“ in der Zeile 2002); hier nach den Operationscodes zugeordnet (54 = WRZL, 20 = Druck). In S₁S₂ = 21 und 22 stehen statt der Abschnittsnummer 3.2.48 der Quelle die Verweise „bei S₁S₂ = 20“;
der Abschnitt 1.4 der Quelle (Textdarstellung des FIPS, bei S₁S₂ = 24) ist als „Textdarstellung“ in Abschnitt 1.2 wiedergegeben (mit Abbildung Z9). In S₁S₂ = 20 steht der Satz „Es wird am Ende einer Zahl gegeben.“ wie gedruckt (Bild geprüft; gemeint vermutlich das Vorzeichen). Beispiel 20 (Zählung der Oktalstellen siehe 2.2;
t₀ ist die rechte, t₁₀ die linke Stelle; Beispielrechnung, nicht Wortlaut der Quelle): Für ⟨2010⟩ = 23411167341 ist t₇ bis t₁₀ = 2341 und t₀ bis t₆ = 1167341. Die Maske M = 77770000000 trifft t₇ bis t₁₀: ⟨I₁⟩ = 23410000000. Die Gegenmaske ist 00007777777: ⟨I₂⟩ = 00001167341. In Beispiel 20 steht „t₀ bis t₆“;
in S₁S₂ = 76 druckt die Quelle den Registerindex als „Iₙ₁“, hier als Iₙ übernommen (Druckbild, kein Index gemeint).

### 2.6 Erläuterung der Unterprogramme des FIPS

Die Unterprogramme des FIPS werden vom Hauptprogramm mit einem Eingabebild aufgerufen (Wort mit Befehl `025`, Sprung mit Rückkehrabsicht, vgl. 1.6.2). Operanden und Parameter stehen in Versorgungszellen. Jedes Unterprogramm ist mit Eingabebild, Versorgungszellen und Wirkung beschrieben.

Anmerkung (Einordnung, nicht Wortlaut der Quelle): Die Unterprogramme sind hier mit eigener Nummerierung UP 1 bis UP 13 geführt (Eingabe UP 1 bis UP 4, Rechnen UP 5 bis UP 9, Ausgabe UP 10 bis UP 13). Die Abschnittsnummern der Quelle (3.2.39, 4.3.1 usw.) sind keine Nummern dieses Dokuments; die zugehörigen Externbefehle stehen in 2.5 unter „S₁S₂ = …“. Zeichen wie `ED`, `ES` und `⟨a + i⟩` sind in der Quelle so geschrieben (ED = eingelesene Dezimalzahl in Interndarstellung, ES = Eingabe im Satz; Deutung, die Quelle erklärt sie an dieser Stelle nicht).

**Eingabeprogramme**

**UP 1: Eingabe einer Dezimalzahl**

Eingabebild: `00 254 025 WM`

Versorgungszelle: keine

Wirkung: Vom Rechner wird eine Dezimalzahl in üblicher Schreibweise eingelesen. Nach dem Rücksprung steht diese, in die Interndarstellung konvertiert, im Maschinenakkumulator AC. Die Eingabedarstellung und der Zahlenbereich sind bei S₁S₂ = 25 (Abschnitt 2.5; in der Quelle 3.2.39) angegeben.

⟨AC⟩ := ED

**UP 2: Eingabe von Dezimalzahlen im Satz**

Eingabebild: `00 163 025 WM` (8-Kanal), `00 165 025 WM` (5-Kanal)

Versorgungszelle: `7706 00 a₁a₂a₃a₄ 240`

Wirkung: Durch diesen Befehl können Dezimalzahlen in üblicher Schreibweise vom Rechner eingelesen und in den Hauptspeicher übertragen werden. Die Speicherung der Zahlen erfolgt fortlaufend ab der Zelle a = a₁a₂a₃a₄. Zu diesem Zweck muß der Speicherplatz 7706 vorher mit einem entsprechenden Abspeicherbefehl gefüllt worden sein. Die Eingabedarstellung und die Fortsetzung des Hauptprogramms bei Eingabeende sind bei S₁S₂ = 26 (Abschnitt 2.5; in der Quelle 3.2.40) angegeben.

⟨a + i⟩ := ES

Bemerkung: Der Abspeicherbefehl wird nach der Eingabe eines Wortes jeweils um eine Einheit in der Adresse erhöht.

**UP 3: Eingabe eines Wortes mit Kennzeichen**

Eingabebild: `00 213 025 WM` (8-Kanal), `00 222 025 WM` (5-Kanal)

Versorgungszellen: keine

Wirkung: Der Befehl ermöglicht die Eingabe eines Wortes mit Eingabekennzeichen für K₁ = 0 bis K₁ = 5. Die Eingabeorganisation wurde im Abschnitt 1.5.2 dargestellt. Worte mit Kennzeichen K₁ = 0, 3, 4 stehen nach dem Rücksprung, in die jeweilige Interndarstellung konvertiert, im Maschinenakkumulator AC. Eine mögliche Adressenänderung 1. Art ist bei S₁S₂ = 27 (Abschnitt 2.5; in der Quelle 3.2.41) beschrieben.

**UP 4: Eingabe eines Programmteiles**

Eingabebild: `00 234 025 WM` (8-Kanal), `00 142 025 WM` (5-Kanal)

Versorgungszellen:

| Zelle | Inhalt |
|---|---|
| 7721 | 1. LA |
| 7722 | 2. LA |
| … | … |
| 7731 | 9. LA |

Wirkung: Durch diesen Befehl wird die Regie dem im Abschnitt 1.5.2 beschriebenen „Eingabeprogramm“ übergeben.
Es können Informationen mit Eingabekennzeichen entsprechend der dort angeführten Organisation eingegeben werden, z. B. Zahlen, Programmteile, Leitadressen. Bei der Eingabe von abzuspeichernden Worten müssen die benötigten Leitadressen bereitgestellt sein.
Dies kann durch das Hauptprogramm durch Füllen der Versorgungszellen erfolgen oder durch Eingabe der Leitadressen mit K₁ = 2 vor Eingabe der abzuspeichernden Worte. Die Programmfortsetzung ist bei S₁S₂ = 30 (Abschnitt 2.5; in der Quelle 3.2.42) beschrieben.

**Rechenprogramme**

Beim C 8205 sind nur die Festkommaaddition und -subtraktion sowie Multiplikationen mit einer Zweierpotenz (binäre Links- und Rechtsverschiebungen) und eine bitweise Konjunktion verdrahtet. Die Multiplikation und Division müssen durch Unterprogramme realisiert werden. Dies trifft bei der im System „FIPS I“ verwendeten Zahlendarstellung auch für Verschiebungen um eine Zehnerpotenz bzw. für die Konjunktion mit einer Dezimalzahl zu.

Vor Aufruf solcher Unterprogramme sind die Operanden und die zugehörigen Parameterangaben vom Hauptprogramm in die Versorgungszellen abzuspeichern. Der Aufruf eines Unterprogrammes braucht nicht direkt nach dem Füllen der Versorgungszellen zu erfolgen, wenn man beachtet, daß deren Inhalte inzwischen nicht zerstört werden.

Bemerkung: Durch die Abarbeitung der Rechenunterprogramme werden die Inhalte der zugehörigen Versorgungszellen i. a. nicht zerstört. Eine Ausnahme bildet die Konjunktion.

**UP 5: Verschiebung links**

Eingabebild: `00 764 025 WM`

Versorgungszellen:

| Zelle | Inhalt |
|---|---|
| 7774 | D, Dezimalzahl |
| 7753 | v, Verschiebung |

Wirkung: Die in der Zelle 7774 stehende Dezimalzahl D wird um v Dezimalstellen (v = 1, …, 9) links verschoben in den Maschinenakkumulator AC übertragen (Multiplikation mit 10^v). Der Parameter v ist in den Dualstellen z₂₈ bis z₃₁ der Zelle 7753 anzugeben (z. B. Eingabe als ganze Zahl). Die anderen Dualstellen können beliebig besetzt sein. Bei Kapazitätsüberschreitung wird das Wort verfälscht. Eine Fehleranzeige ist nicht berücksichtigt.

⟨AC⟩ := ⟨7774⟩ × 10^v

**UP 6: Verschiebung rechts**

Eingabebild: `00 1024 025 WM`

Versorgungszellen:

| Zelle | Inhalt |
|---|---|
| 7774 | D, Dezimalzahl |
| 7753 | v, Verschiebung |

Wirkung: Die in der Zelle 7774 stehende Dezimalzahl D wird um v Dezimalstellen (v = 1, …, 9) rechts verschoben in den Maschinenakkumulator übertragen (Multiplikation mit 10^(−v)). Die Verschiebung erfolgt ohne Rundung. Der Parameter v ist in den Dualstellen z₂₈ bis z₃₁ der Zelle 7753 anzugeben. Die anderen Dualstellen können beliebig besetzt sein.

⟨AC⟩ := ⟨7774⟩ × 10^(−v)

**UP 7: Multiplikation**

Eingabebild: `00 654 025 WM`

Versorgungszellen:

| Zelle | Inhalt |
|---|---|
| 7773 | Multiplikand |
| 7774 | Multiplikator |
| 7753 | Verschiebung v |

Wirkung: Die in der Zelle 7773 stehende Dezimalzahl wird mit der in der Zelle 7774 gespeicherten Dezimalzahl vorzeichenrichtig multipliziert.
Anschließend an diese Multiplikation kann eine Rechtsverschiebung um v Dezimalstellen (v = 0, …, 9) durchgeführt werden. Der Parameter v ist in den Dualstellen z₂₈ bis z₃₁ der Zelle 7753 anzugeben. Die anderen Dualstellen können beliebig besetzt sein.
Die Verschiebung wird mit Runden durchgeführt. Bei Kapazitätsüberschreitung in der einfachen Wortlänge bezüglich des Produktes ⟨7773⟩ × ⟨7774⟩ × 10^(−v) geht der Automat in Überlauf. Das Produkt steht nach Beendigung der Operation in AC.

⟨AC⟩ := ⟨7773⟩ × ⟨7774⟩ × 10^(−v)

Bemerkung: Der Verschiebeparameter muß auch bei v = 0 angegeben werden. Das Programm benutzt u. a. die Plätze 7600 bis 7637 als Arbeitszellen.

**UP 8: Division**

Eingabebild: `00 637 025 WM`

Versorgungszellen:

| Zelle | Inhalt |
|---|---|
| 7773 | Dividend |
| 7774 | Divisor |
| 7753 | Verschiebung v |

Wirkung: Die in der Zelle 7773 stehende Dezimalzahl wird durch die in der Zelle 7774 gespeicherte Dezimalzahl vorzeichenrichtig dividiert. Vor Ausführung der Division ist es möglich, den Dividenden um v Dezimalstellen (v = 0, …, 9) nach links zu verschieben.
Der Verschiebeparameter v ist in den Dualstellen z₂₈ bis z₃₁ der Zelle 7753 anzugeben. Die anderen Dualstellen können beliebig besetzt sein.
Bei Kapazitätsüberschreitung in der einfachen Wortlänge bezüglich des Quotienten ⟨7773⟩ × 10^v / ⟨7774⟩ geht der Automat in Überlauf. Der Quotient steht nach der Operation in ⟨AC⟩. Die letzte Dezimalstelle ist gerundet.

⟨AC⟩ := ⟨7773⟩ × 10^v / ⟨7774⟩

Bemerkung: Der Verschiebeparameter muß auch bei v = 0 angegeben werden. Das Programm benutzt u. a. die Plätze 7600 bis 7637 als Arbeitszellen.

**UP 9: Konjunktion dezimal**

Eingabebild: `00 1236 025 WM`

Versorgungszellen:

| Zelle | Inhalt |
|---|---|
| 7774 | D, Dezimalzahl |
| 7753 | p₁, kleinste auszublendende Dezimalstelle |
| 7612 | p₂, Anzahl der auszublendenden Ziffern |

Wirkung: Durch diesen Befehl kann eine zusammenhängende Folge von Ziffern der in der Zelle 7774 gespeicherten Dezimalzahl D = (−) d₉d₈ … d₁d₀ ausgeblendet werden. Der Parameter p₁ (p₁ = 0, …, 9) bestimmt die kleinste Stelle der auszublendenden Zahl.
Er ist in den Dualstellen z₂₈ bis z₃₁ der Zelle 7753 anzugeben. Der Parameter p₂ (p₂ = 1, …, 9) gibt die Anzahl der auszublendenden Ziffern an. Er ist in den Dualstellen z₂₈ bis z₃₁ der Zelle 7612 anzugeben.
Die anderen Dualstellen der Zellen 7753 und 7612 können beliebig besetzt sein. Im Ergebnis der Operation wird die Zahl Z = (−) d(p₁ + p₂ − 1) … d(p₁) in der Zelle 7735 gespeichert. In AC steht sie um 8 Dualstellen links verschoben.
Eventuelle Kapazitätsüberschreitung wird dabei nicht angezeigt. Das Vorzeichen der ausgeblendeten Zahl stimmt mit dem Vorzeichen der Dezimalzahl D überein.

Bemerkung: Nach Abarbeitung des Unterprogrammes steht in der Zelle 7753 der Parameter p₂.

**Ausgabeprogramme**

Beim C 8205 ist nur die Ausgabe eines einzigen Zeichens verdrahtet. Für die Ausgabe von Worten unterschiedlichster Bedeutung sind spezielle Ausgabeprogramme notwendig. Diese können durch einen entsprechenden Unterprogrammaufruf ausgewählt werden.

Vor Aufruf solcher Unterprogramme sind das auszugebende Wort und die zugehörigen Parameterangaben vom Hauptprogramm in die Versorgungszellen abzuspeichern. Der Aufruf eines Unterprogrammes braucht nicht direkt nach dem Füllen der Versorgungszellen zu erfolgen, wenn man beachtet, daß deren Inhalte inzwischen nicht zerstört werden. Die Anwahl eines Ausgabegerätes ist in den Programmen nicht enthalten.

Bemerkung: Durch die Abarbeitung der Unterprogramme werden die Inhalte der zugehörigen Versorgungszellen nicht zerstört.

**UP 10: Ausgabe einer Dezimalzahl, Variante 1**

Eingabebild: `00 1144 025 WM`

Versorgungszellen:

| Zelle | Inhalt |
|---|---|
| 7774 | D, Dezimalzahl |
| 7753 | p₁, erste auszugebende Dezimalstelle |
| 7612 | p₂, Anzahl der Stellen vor dem Komma |
| 7636 | p₃, Anzahl der Stellen nach dem Komma |

Wirkung: Der Inhalt der Zelle 7774 wird als Dezimalzahl interpretiert. Zur Druckaufbereitung ist die Angabe von drei Parametern notwendig. p₁ (p₁ = 0, …, 9) belegt die Dualstellen z₂₈ bis z₃₁ der Zelle 7753; p₂ (p₂ = 1, …, 10) belegt die Dualstellen z₂₈ bis z₃₁ der Zelle 7612. Der Parameter p₃ (p₃ = 0, …, 7) ist in den Stellen z₂₉ bis z₃₁ der Zelle 7636 zu speichern. Die Belegung der übrigen Dualstellen ist ohne Bedeutung. Das Ausgabebild ist bei S₁S₂ = 20 (Abschnitt 2.5; in der Quelle 3.2.48) angegeben.

Bemerkung: Die Inhalte der Zellen 7612 und 7636 werden durch die Abarbeitung der Unterprogramme Multiplikation und Division (UP 7, UP 8) zerstört.

**UP 11: Ausgabe einer Dezimalzahl, Variante 2**

Eingabebild: `00 1051 025 WM`

Versorgungszellen:

| Zelle | Inhalt |
|---|---|
| 7774 | D, Dezimalzahl |
| 7753 | p₁, erste auszugebende Dezimalstelle |
| 7612 | p₂, Anzahl der Stellen vor dem Komma |
| 7636 | p₃, Anzahl der Stellen nach dem Komma |

Wirkung: Bis auf die Unterdrückung der Rundung hat dieser Befehl dieselbe Wirkung wie der im vorhergehenden Abschnitt beschriebene Befehl (UP 10). Siehe auch S₁S₂ = 21 (Abschnitt 2.5).

**UP 12: Ausgabe einer Dezimalzahl, Variante 3**

Eingabebild: `00 1211 025` (8-Kanal), `00 7641 025` (5-Kanal)

Versorgungszellen:

| Zelle | Inhalt |
|---|---|
| 7774 | D, Dezimalzahl |
| 7753 | p₁, erste auszugebende Dezimalstelle |
| 7612 | p₂, Anzahl der Stellen vor dem Komma |
| 7636 | p₃, Anzahl der Stellen nach dem Komma |

Wirkung: Die Unterschiede in der Wirkung dieses Befehls gegenüber der Wirkung des Befehls „Ausgabe einer Dezimalzahl, Variante 1“ (UP 10) sind bei S₁S₂ = 22 (Abschnitt 2.5; in der Quelle 3.2.50) angegeben.

**UP 13: Ausgabe von Triaden mit Eingabekennzeichen**

Eingabebild: `00 335 025` (8-Kanal), `00 7642 025` (5-Kanal)

Versorgungszelle: 7774, auszugebendes Wort

Wirkung: Der Inhalt der Zelle 7774 wird in Form von 11 aufeinanderfolgenden Triaden, versehen mit den Eingabekennzeichen K₁ = 0 und K₂ = 0 und dem Schlußzeichen „WM“, ausgegeben. Weitere Erläuterungen sind bei S₁S₂ = 23 (Abschnitt 2.5; in der Quelle 3.2.51) angegeben.

Anmerkung (Lesehilfe, nicht Wortlaut der Quelle): Die Seiten der Quelle lagen als Bilder vor. Die Gruppenüberschriften „Eingabeprogramme“, „Rechenprogramme“ und „Ausgabeprogramme“ sind zum Teil ergänzt („Rechenprogramme“ und „Ausgabeprogramme“ stehen so in der Quelle, „Eingabeprogramme“ nicht im vorliegenden Ausschnitt). Die Eingabebilder von UP 12 und UP 13 sind in der Quelle ohne „WM“ gedruckt, die der übrigen Unterprogramme mit „WM“. Die Unterprogramme sind nicht im Interpreter getestet.

## 3 FIPS-V

- Das FIPS-V arbeitet nicht mit Maschinenbefehlen, sondern realisiert einen eigenen Pseudobefehlssatz.

**Befehlsmodifikation.** Jeder Befehl belegt analog den Maschinenbefehlen die Triaden t₃ bis t₆ mit der Adresse; in Triade t₈ wird stets die Anweisung zur Befehlsmodifikation M verschlüsselt und in t₇ dazu die Nummer des Indexregisters angegeben. Für M = 0 oder 4 wird der Befehl vor der Abarbeitung nicht verändert.

Häufig soll die Abarbeitung eines Befehles, insbesondere dessen Operandenadresse, von bestimmten Parametern abhängen. Eine Änderung der abgespeicherten Befehle ist jedoch sehr unübersichtlich und speicherplatzaufwendig. Eine qualitativ bessere Lösung bietet die Befehlsmodifikation, bei der die Wirkung des Befehles verändert wird, ohne daß der abgespeicherte Befehl beeinflußt wird.

Dies erfolgt über die Adressensubstitution, bei der im Befehl nicht die Operandenadresse, sondern die Adresse des Platzes, in der die Operandenadresse als Parameter bereitgestellt wird, angegeben wird, oder über die Adressenänderung, bei der zur programmierten Grundadresse der Inhalt eines der acht sogenannten Indexregister vor Ausführung des eigentlichen Befehles addiert wird. Der Inhalt des Indexregisters kann dabei gleichzeitig für den nächsten Aufruf verändert werden.

Standardbefehle und Sonderbefehle können durch die Befehlsmodifikation jedoch in ihrer Wirkung auch außerhalb der Adressenstellen völlig verändert werden. Insbesondere kann im modifizierten Befehl wiederum eine Befehlsmodifikation angewiesen werden.

Zuerst wird stets eine programmierte Substitution ausgeführt. War außerdem eine Adressenänderung und/oder ein Transport der Adressenstellen zum Indexregister programmiert oder ist die Triade M in der programmierten Zelle entsprechend belegt, werden diese anschließend mit dem neugebildeten Befehlswort ausgeführt.

Bei der Beschreibung der einzelnen Befehle wird außer bei Summenbefehlen stets von der Befehlsstruktur nach Ablauf der Modifikationen ausgegangen, da nur diese für den Ablauf maßgebend ist. In der Strukturdarstellung wird jede Triade durch einen Buchstaben oder eine Ziffer gekennzeichnet, angegebene Ziffern sind bei dem jeweiligen Befehl zwingend vorgeschrieben. B repräsentiert den Inhalt des Pseudobefehlsregisters. In den Abläufen bedeutet & die logische Konjunktion.

Die fünf Fälle der Befehlsmodifikation sind im Folgenden mit (1) bis (5) nummeriert.

**(1) Substitution (M = 1, 3, 5 oder 7).** Bei der Substitution wird die im Befehl stehende Operandenadresse durch deren Inhalt ersetzt, wenn in der adressierten Zelle nur die Adressenstellen ungleich Null sind. Sind Triaden auch außerhalb der Adressenstellen in der durch den Befehl bezeichneten Zelle ungleich Null, so werden diese zum Grundbefehl addiert und können so auch weitere Befehlsmodifikationen bewirken. Ablauf:

- a) Löschung der Adressenstellen und des Substitutionsbit im Befehlsregister: `B := B & 7767 0000 777.`
- b) Addition des Inhaltes der adressierten Zelle: `B := B + ⟨a⟩`
- c) erneute Entschlüsselung des modifizierten Befehles

**(2) Adressenänderung (M = 2).** Der Inhalt des Indexregisters I wird zum Grundbefehl addiert.
Bleibt dabei Triade t₁₀ kleiner 4, wird M gelöscht und zur Befehlsentschlüsselung zurückgekehrt, andernfalls werden z₀ und z₆ gelöscht und ebenfalls zur Befehlsentschlüsselung zurückgekehrt (Mehrfachänderungen). Sind im angegebenen Indexregister nur Adressenstellen ungleich Null, wird also lediglich diese Adresse zu der programmierten Befehlsadresse addiert.
Ein evtl. Überlauf aus dem Adressenbereich ändert nur I (evtl. noch für Sprungbedingung maßgebend) und bleibt im übrigen unberücksichtigt. Ablauf:

- a) Addition des Inhaltes von I in das Befehlsregister: `B := B + ⟨I⟩`
- b) wenn t₁₀ kleiner 4, Löschen von M: `B := B & 7707 7777 777.`
- c) Löschen von z₀ und z₆: `B := B & 3737 7777 777.`
- d) erneute Entschlüsselung des modifizierten Befehles

**(3) Registertransport (M = 4).** Der Registertransport stellt zwar keine Befehlsmodifikation dar, steht aber damit in engem Zusammenhang. Es werden die Adressenstellen des (evtl. modifizierten) Befehles in das durch I bezeichnete Indexregister transportiert.

**(4) Adressenänderung und Registertransport (M = 6).** Zunächst wird eine Adressenänderung durch Addition des Indexregisterinhaltes ausgeführt.
Bleibt dabei die Triade t₁₀ kleiner 4, werden die so gebildeten Adressenstellen nach I transportiert, „M“ gelöscht und zur Befehlsentschlüsselung zurückgekehrt.
Auch bei Überlauf der Adressenstellen erfolgt der Registertransport in das programmierte Indexregister.
Wurde t₁₀ jedoch gleich oder größer 4, werden außer den Adressenstellen auch die neugebildete Indexregisternummer und t₁₀ = 4 nach dem programmierten Indexregister transportiert.
Da dann bei der Rückkehr in das Entschlüsselungsprogramm nur die höchsten bit von t₈ und t₁₀ gelöscht werden, erfolgt gewöhnlich Mehrfachmodifikation. Ablauf:

- a) Addition des Inhaltes von I in das Befehlsregister: `B := B + ⟨I⟩`
- b) wenn t₁₀ gleich oder größer 4, weiter bei f), sonst
- c) Registertransport: `⟨I⟩ := B & 0000 7777 000.`
- d) Löschen der Triade „M“: `B := B & 7707 7777 777.`
- e) Rückkehr zur Entschlüsselung
- f) Registertransport: `⟨I⟩ := B & 4007 7777 000.`
- g) Löschen von z₀ und z₆: `B := B & 3737 7777 777.`
- h) Rückkehr zur Entschlüsselung

**(5) Einfache Anwendungen der Befehlsmodifikation.**

- a) Gruppenweise Zusammenfassung von Daten auf Grund einer Schlüsselnummer: Die Schlüsselnummer wird, evtl. mit einem Faktor multipliziert, in die Adressenstellen eines Indexregisters eingegeben. Im Adreßteil des Befehles wird die zur Gruppe 0 gehörige Operandenadresse und in „M“ eine 2 (Adressenänderung) programmiert. Die Operation wird mit der um die (evtl. multiplizierte) Schlüsselnummer erhöhten Adresse ausgeführt.
- b) Ausführung gleichartiger Operationen (z. B. Löschen) mit einer arithmetischen Folge von Operanden: Nach erstmaliger Ausführung der Operation in Verbindung mit Registertransport (Transport des Anfangswertes nach I) wird die Operation nochmals, jedoch mit M = 6 (Adressenänderung + Registertransport) und soviel Adresseneinheiten, wie bei jedem Schritt addiert werden sollen, programmiert.
  Anschließend kann sofort ein Sprung zur erneuten Ausführung dieses Befehles gegeben werden, bis die Operation mit allen Operanden durchgeführt wurde.
  Ist die Schrittweite ein Parameter, wird mit M = 7 und Adressierung der Parameterzelle vorher Substitution angewiesen.
- c) Rücksprung nach Abarbeitung eines Unterprogrammes nach der in Zelle a gespeicherten Adresse: Als letzter Befehl des Unterprogrammes wird ein Sprung mit Adresse a und M = 1 ausgeführt. Stellt Zelle a ein Indexregister dar, kann der Rücksprung auch mit M = 2 und a = 0000 programmiert werden.

**Standardbefehle.** Die Standardbefehle bilden die Grundlage des Systems FIPS-V. Es ist möglich, ausschließlich mit Standardbefehlen zu programmieren. Sie sind gekennzeichnet durch t₀ kleiner 4 und t₂ kleiner 4. In Triade t₀ wird die Grundoperation verschlüsselt:

| t₀ | Grundoperation | t₀ | Grundoperation |
|---|---|---|---|
| 0 | Leerbefehl | 4 | Division |
| 1 | Addition | 5 | Eingabe |
| 2 | Subtraktion | 6 | Ausgabe |
| 3 | Multiplikation | 7 | Sprung |

Die arithmetischen Operationen stellen Verknüpfungen der Inhalte der Pseudoregister R und AC dar, das Ergebnis steht in AC. Die Bedeutung der Triaden t₁, t₂, t₉ und t₁₀ hängt von der Grundoperation ab. Für t₀ = 0 bis 4 ist sie einheitlich. Die Standardbefehle sind im Folgenden mit (1) bis (8) nummeriert, die Unterpunkte von Eingabe und Ausgabe mit Buchstaben.

**Standardbefehl (1): Leerbefehl.** Struktur: `V S M I a₁a₂a₃a₄ W T 0.` Ablauf:

- a) Transporte vom Hauptspeicher nach R und AC: T = 0 oder 4 kein Transport; T = 1 oder 5 Transport vom Hauptspeicher nach AC; T = 2 oder 6 Transport vom Hauptspeicher nach R; T = 3 oder 7 Transport vom Hauptspeicher nach AC und R. Die Interpretation des Inhaltes der Zelle a und evtl. a + 1° erfolgt entsprechend der angegebenen Wortlänge W (0 Füllwort, 1 Miniwort, 2 Normalwort, 3 Doppelwort).
- b) Verschiebung: Der Inhalt von AC wird um S Dezimalstellen entsprechend V verschoben (V = 0 Rechtsverschiebung; 1 Rechtsverschiebung mit Rundung, war die größte abgeschnittene Dezimalziffer größer oder gleich 5, wird zur verschobenen Zahl eine 1 addiert; 2 Linksverschiebung; 3 Linksverschiebung und Betragsbildung). Überlaufanzeige erfolgt, wenn ein Betrag größer 0,720575940379279359 · 10¹⁸ verschoben werden soll oder infolge mindestens zweimaliger Linksverschiebung ein Betrag größer 1,152921500580315100 · 10¹⁸ auftritt.
- c) Transport von AC zum Hauptspeicher: T = 0, 1, 2 oder 3 kein Transport; T = 4, 5, 6 oder 7 Transport von AC zum Hauptspeicher entsprechend W. Wird der durch W vorgegebene Wertebereich überschritten, erfolgt im allgemeinen Überlaufanzeige:

| W | Wortlänge | Wertebereich von AC | Dezimalwert |
|---|---|---|---|
| 0 | Füllwort | 0 ≤ AC < 2¹² | 4,096 · 10³ |
| 1 | Miniwort | AC < 2²⁰ | 1,048576 · 10⁶ |
| 2 | Normalwort | AC < 2³² | 4,294967296 · 10⁹ |
| 3 | Doppelwort | AC < 2⁴⁴ | 1,7592186044416 · 10¹³ |

- Die Angabe der Pseudoadressen 0000 bis 0007 bewirkt einen Transport von AC um 9 Dualstellen linksverschoben in das durch die Adresse bezeichnete Indexregister. Damit werden in AC stehende Dezimalzahlen in Adresseneinheiten konvertiert. Bei Betrag von AC größer 4096 erfolgt Überlaufanzeige, ein negatives Vorzeichen hat keinen Einfluß. „W“ kann dabei beliebig angegeben werden.
- Bei Füllwort, Miniwort und Transport mit Pseudoadressen wird kein Überlauf angezeigt, wenn die entsprechenden Beträge ganzzahlige Vielfache von 2¹² sind. Dieser Fall ist jedoch sehr unwahrscheinlich.
- Transporte zum Hauptspeicher mit Adressen innerhalb der Befehlsfolge des Systems mit Ausnahme der Pseudoadressen führen zu Überlauf.
- Transporte von Normalworten laufen wesentlich rascher als von Füllworten, Miniworten und Doppelworten ab. Ist deshalb bei Transport eines Miniwortes das zugehörige Füllwort noch nicht belegt (z. B. bei Eingaben), wird zweckmäßig der Transport zum Hauptspeicher als Normalwort programmiert.
- d) Aufruf des nächsten Befehles

**Standardbefehl (2): Addition.** Struktur: `V S M I a₁a₂a₃a₄ W T 1.` Ablauf: a) Transporte vom Hauptspeicher nach AC und R gemäß T und W; b) Addition: `AC := AC + R`; c) Verschiebung gemäß V und S; d) Transport von AC zum Hauptspeicher gemäß T und W; e) Aufruf des nächsten Befehles. Codierungen und Einzelheiten wie bei Leerbefehl.

**Standardbefehl (3): Subtraktion.** Struktur: `V S M I a₁a₂a₃a₄ W T 2.` Ablauf: a) Transporte vom Hauptspeicher nach AC und R; b) Subtraktion: `AC := AC − R`; c) Verschiebung; d) Transport von AC zum Hauptspeicher; e) Aufruf des nächsten Befehles. Codierungen und Einzelheiten wie der Leerbefehl.

**Standardbefehl (4): Multiplikation.** Struktur: `V S M I a₁a₂a₃a₄ W T 3.` Ablauf: a) Transporte vom Hauptspeicher nach AC und R; b) Multiplikation: `AC := AC × R`; c) Verschiebung; d) Transport von AC zum Hauptspeicher; e) Aufruf des nächsten Befehles. Codierungen und Einzelheiten wie bei Leerbefehl. Durch Rechtsverschiebung werden die Kommawerte der Faktoren und des Produktes berücksichtigt: `S := K_AC + K_R − K_P.`

**Standardbefehl (5): Division.** Struktur: `V S M I a₁a₂a₃a₄ W T 4.` Ablauf:

- a) Transporte vom Hauptspeicher nach AC und R
- b) Verschiebung: Durch die Verschiebung von AC vor Ausführung der Division wird der geforderte Kommawert des Ergebnisses realisiert: `S := K_Q − K_AC + K_R`, für positive S Linksverschiebung.
- c) Division: `AC := AC / R`. Der resultierende Betrag von AC muß kleiner 2³² sein, sonst erfolgt Überlauf. Divisionsresultate größerer Genauigkeit können durch Rückmultiplikation und Division der Differenz mit größerer Zahl von Linksverschiebungen realisiert werden (Systemunterprogramm).
- d) Transport von AC zum Hauptspeicher
- e) Aufruf des nächsten Befehles

Codierungen und Einzelheiten wie bei Leerbefehl.

**Standardbefehl (6): Eingabe.** Die Eingabe hat drei Formen: (6a) Wort, (6b) Satz 1, (6c) Satz 3.

**(6a) Eingabe Wort.** Struktur: `0 AW M I a₁a₂a₃a₄ W T⁺ 5.` Ablauf:

- a) Anwahl entsprechend Anwahlinformation (AW = 0 Anwahl Kanal 0; 1 Anwahl Kanal 1; 2 Anwahl Kanal 2; 3 wirkungslos, bisherige Anwahl bleibt erhalten; 4 Ausgabe „.“ auf dem bereits angewählten Kanal; 5 verboten; 6 Ausgabe „Tab“ auf dem bereits angewählten Kanal; 7 Ausgabe „WRZL“ auf dem bereits angewählten Kanal). Im allgemeinen werden bei Eingabe nur die Anwahlinformationen 0 bis 3 sinnvoll sein.
- b) Eingabe des Dezimalwortes x nach AC. Beträge größer 1,152921488500234239 · 10¹⁸ führen zu Überlauf. W hat dabei keinen Einfluß.
- c) für T⁺ = 3 oder 7 Transport AC nach R
- d) Transport AC zum Hauptspeicher wie bei Leerbefehl
- e) Aufruf des nächsten Befehles

Wurde statt eines Dezimalwortes eine Marke (darunter wird in diesem Abschnitt „Sm“, „Bm“, „.:“, „IS“, „IB“ oder „,'“, aber nicht die Wortmarke verstanden) eingegeben, ergeben sich folgende Besonderheiten:

- „WRZL“ hat die gleiche Wirkung wie die Zeichenfolge „–.“
- „Bm“: Die evtl. voranstehenden Ziffern werden als Dezimalzahl nur nach AC eingegeben, R und die programmierte Hauptspeicherzelle bleiben unverändert. Es wird anschließend nicht der nächste, sondern der übernächste Befehl aufgerufen.
- „.:“ hat die gleiche Wirkung wie „Bm“.
- „IS“, „IB“ und „,'“ wirken wie „––“, also Löschung des bisher eingegebenen Dezimalwortes und erneuter Eingabebeginn.

**(6b) Eingabe Satz 1.** Struktur: `1 AW M I a₁a₂a₃a₄ 2 4 5.` Ablauf:

- a) Anwahl wie bei Eingabe Wort
- b) `A := a`
- c) Einlesen eines Wortes; wenn Marke, weiter bei f), wenn Betrag größer 4,294967289 · 10⁹, Überlauf, sonst
- d) Abspeicherung des eingelesenen Wortes als Normalwort in Zelle A
- e) `A := A + 1°`, weiter bei c)
- f) wenn Marke „WRZL“: Abspeicherung „0–.“ in Zelle A, Aufruf des nächsten Befehles; wenn Marke „Bm“: Aufruf des übernächsten Befehles; wenn Marke „.:“: Aufruf des übernächsten Befehles; „IS“, „IB“ oder „,'“: Rückkehr zu Punkt b)

AC wird durch die Eingabe im Satz verfälscht. Tritt ein A = I7 auf, erfolgt Stopp mit Überlaufanzeige. Die Eingabe im Satz erfolgt schneller als die wortweise Eingabe.

**(6c) Eingabe Satz 3.** Struktur: `3 AW M I a₁a₂a₃a₄ 2 4 5.` Diese Satzeingabe ist mit der Satzeingabe 1 bis auf die Wirkung der Marke „.:“ identisch. Ablauf:

- a) bis e) siehe (6b)
- f) wenn Marke „WRZL“, Abspeicherung „0–.“ in Zelle A, Aufruf des nächsten Befehles; wenn Marke „Bm“, Aufruf des übernächsten Befehles; wenn Marke „IS“ oder „IB“ oder „,'“, Rückkehr zu b); wenn Marke „.:“, weiter bei g)
- g) Einlesen eines Wortes
- h) Konvertierung in Adresseneinheiten r
- i) `A := a + r`, weiter bei c)

Mit Satzeingabe 3 können somit Speicherbereiche, die nicht geändert werden sollen, übergangen werden, oder Werte zwecks Korrektur erneut übersprochen werden. Wurde der betreffende Speicherbereich vor der Eingabe gelöscht, brauchen Folgen von Nullen nicht einzeln eingegeben werden.

**Standardbefehl (7): Ausgabe.** Die Ausgabe hat fünf Teile: (7a) Aufbau des Druckregisters, (7b) Wort, (7c) Satz 1, (7d) Satz 3, (7e) Text.

**(7a) Aufbau des Druckregisters.** Die Druckregister enthalten alle Druckaufbereitungsinformationen. Die Auswahl erfolgt durch die Triade D in jedem Druckbefehl. Der Inhalt des Druckregisters wird wie ein Systembefehl durch 11 Triaden dargestellt. Aufbau: `V S 0 0 Z₁Z₂ 0 N 0 0 SZ.` Die Wirkung der Verschiebeinformation V und S stimmt mit dem Leerbefehl überein. Verschiebeanweisungen sind bei Satzausgabe wirkungslos.

Die zweiziffrige Oktalzahl Z gibt die Zahl der Ziffern vor dem Komma an, Vornullen werden durch „ZR“ ersetzt. Wird der durch Z festgelegte Wertebereich überschritten, wird die vollständige Zahl, beginnend mit der ersten von Null verschiedenen Ziffer, ausgegeben. Bei der Eingabe kann auch Z = 8 oder 9 angegeben werden. Ab Z = 10 ist jedoch die oktale Verschlüsselung (Z₁Z₂) zu beachten.

N (0 bis 8) gibt die Zahl der Stellen nach dem Komma an. Bei N = 0 wird kein Komma ausgegeben. Vornullen werden eine Stelle vor dem Komma und nach dem Komma als Nullen ausgegeben, bei N = 0 wird mindestens eine Ziffer ausgegeben. Z + N darf dezimal 17 nicht übersteigen. Werden Dezimalzahlen nur zur Zwischenspeicherung auf Lochband ausgegeben, wird Z = 0 und N = 0 empfohlen, um redundante Zeichen zu vermeiden.

Am Ende einer Zahl wird grundsätzlich „–“ ausgegeben, außerdem kann ein durch SZ codiertes Schlußzeichen ausgegeben werden:

| SZ | Bedeutung | SZ | Bedeutung |
|---|---|---|---|
| 0 | Anwahl Kanal 0 | 4 | Ausgabe „.“ |
| 1 | Anwahl Kanal 1 | 5 | Ausgabe „ZR“, wenn AC nicht negativ |
| 2 | Anwahl Kanal 2 | 6 | Ausgabe „Tab“ |
| 3 | wirkungslos | 7 | Ausgabe „WRZL“ |

**(7b) Ausgabe Wort.** Struktur: `0 AW M I a₁a₂a₃a₄ W D 6.` Ablauf: a) Anwahl wie bei Eingabe Wort; b) wenn Adresse a ungleich Null, Transport vom Hauptspeicher nach AC entsprechend „W“; c) Verschiebung wie bei Leerbefehl; d) Ausgabe von AC entsprechend den in D stehenden Druckparametern, AC bleibt erhalten; e) Aufruf des nächsten Befehles.

**(7c) Ausgabe Satz 1.** Struktur: `1 AW M I a₁a₂a₃a₄ 2 D 6.` Ablauf:

- a) Anwahl wie bei Eingabe Wort
- b) `A := a`
- c) `x := ⟨A⟩`
- d) wenn x = „0–.“, weiter bei g), sonst
- e) Ausgabe x entsprechend den in D angegebenen Parametern
- f) `A := A + 1°`, weiter bei c)
- g) Ausgabe „WRZL“
- h) Aufruf des nächsten Befehles

AC wird bei Satzausgabe verfälscht.

**(7d) Ausgabe Satz 3.** Struktur: `3 AW M I a₁a₂a₃a₄ 2 D 6.` Ablauf:

- a) Anwahl wie bei Eingabe Wort
- b) `A := a`
- c) `x := ⟨A⟩`
- d) wenn x = „0–.“, weiter bei g), wenn x = „0.“, weiter bei i), sonst
- e) Ausgabe x entsprechend den in D angegebenen Parametern
- f) `A := A + 1°`, weiter bei c)
- g) Ausgabe „WRZL“
- h) Aufruf des nächsten Befehles
- i) `A := A + 1°`
- j) `x := ⟨A⟩`
- k) wenn x = „0.“, weiter bei i), sonst
- l) Ausgabe „.:“
- m) `x := A − a` mit Konvertierung in eine Dezimalzahl
- n) Ausgabe x entsprechend den in D angegebenen Parametern, weiter bei c)

AC wird bei Satzausgabe verfälscht. „Ausgabe Satz 3“ dient vor allem der Ausgabe umfangreicher Datenmengen mit zahlreichen Nullen zur Zwischenspeicherung auf Lochband. Ein derartiges Band kann nach Löschung des betreffenden Speicherbereiches mit dem Befehl „Satzeingabe 3“ wieder eingelesen werden.

**(7e) Ausgabe Text.** Struktur: `2 AW M I a₁a₂a₃a₄ 0 0 6.` Ablauf:

- a) Anwahl wie bei Eingabe Wort
- b) `x := ⟨a⟩`
- c) `Z := 0`
- d) t₁₀t₉ von x in Verschlüsselung des Ausgabe-Halt-Befehles konvertieren
- e) war t₁₀t₉ = 77, Aufruf des nächsten Befehles, sonst
- f) Ausführung Ausgabe-Halt-Befehl
- g) Linksverschiebung von x um 6 bit
- h) `Z := Z + 1`
- i) wenn Z kleiner 5, weiter bei d), sonst
- j) `a := a + 1°`, weiter bei b)

**Standardbefehl (8): Sprungbefehl.** Struktur: `H 0 M I a₁a₂a₃a₄ A B 7.` Ablauf:

- a) Prüfen Sprungbedingung B: B = 0 unbedingt; B = 1 AC ≥ 0, aber nicht 0−.; B = 2 AC = 0. oder 0−.; B = 3 AC ≤ 0 einschließlich 0−.; B = 4 Selektor „SP“ gesetzt; B = 5 ⟨I⟩ = 0; B = 6 ⟨I⟩ = 16; B = 7 ⟨I⟩ ≤ 16
- b) wenn Bedingung erfüllt und Sprungart A = 0 oder 1 oder Bedingung nicht erfüllt und Sprungart A = 2 oder 3, weiter bei d), sonst
- c) Aufruf des nächsten Befehles
- d) wenn A = 1 oder 3, `I7 := PZ + 1°`
- e) wenn H = 2, Stopp, wenn Selektor „BS“ gesetzt; wenn H = 3, unbedingter Stopp (werden durch „Start“ übergangen)
- f) `PZ := a`
- g) Aufruf des nächsten Befehles PZ

A = 1 oder 3 ermöglicht durch automatische Bereitstellung des um eine Adresseneinheit erhöhten Pseudobefehlszählers in I7 den Aufruf eines Systemunterprogrammes, die Rückkehr in das Hauptprogramm erfolgt durch einen Sprung mit Adresse 0000, M = 2 und I = 7. Wird I7 vom Unterprogramm verändert (z. B. durch Aufruf eines weiteren Unterprogrammes), muß die Rücksprungadresse vorher in eine Arbeitszelle umgespeichert werden.
Die Rückkehr in das Hauptprogramm erfolgt dann durch Substitution der Sprungadresse. Die Pseudosprungadresse 0000 führt zum Großen Eingabeprogramm, so daß Programmteile eingelesen oder System-Sofortbefehle abgearbeitet werden können.
Ein Anwahlwechsel erfolgt dabei nicht. Die Rückkehr in das gespeicherte Systemprogramm erfolgt z. B. mit 1. KZ „.:“ (Sprung zu der in I7 gespeicherten Adresse).

Anmerkung (der Quelle): AC = 0−. entsteht niemals durch Rechenoperationen (Ausnahme: Addition 0−. + 0−.) oder Rechtsverschiebungen. Der Wert „0−.“ kennzeichnet intern die Satzmarke.

**Summenbefehle.** Summenbefehle erlauben nicht nur die Einsparung von Befehlen durch Beibehaltung des Inhaltes von R und AC, sondern laufen vor allem wesentlich rascher als die entsprechenden Standardbefehle ab. Summenbefehle werden nur mit Normalworten ausgeführt. Als Befehlsmodifikation ist nur die Adressenänderung zugelassen, und diese wirkt ausschließlich auf die Adressenstellen.

**Summenbefehl (1): Addition.** Codierung: `4 0 M I a₁a₂a₃a₄ 2 4 1.` Ablauf: a) wenn M ≥ 2, `a* := a + ⟨I⟩`, sonst `a* := a`; b) `⟨a*⟩ := ⟨a*⟩ + AC`; c) Aufruf des nächsten Befehles.

**Summenbefehl (2): Subtraktion.** Codierung: `4 0 M I a₁a₂a₃a₄ 2 4 2.` Ablauf: a) wenn M ≥ 2, `a* := a + ⟨I⟩`, sonst `a* := a`; b) `⟨a*⟩ := ⟨a*⟩ − AC`; c) Aufruf des nächsten Befehles.

**Sonderbefehle.** Sonderbefehle werden nach der üblichen Befehlsmodifikation auf Maschinenbefehle zurückgeführt. Sie können mit dem Maschinenakkumulatorinhalt „0“ oder als Verknüpfungen der Inhalte der Indexregister mit den adressierten Operanden angewiesen werden. Eine Interpretation der Operanden als Dezimalzahlen (Normalworte) erfolgt nur für positive Werte, da Maschinenbefehle eine Verschlüsselung negativer Werte in Komplementdarstellung voraussetzen.

Sonderbefehle sind durch t₂ größer oder gleich 4 gekennzeichnet. Sie dürfen die Spuren 7540 bis 7577 und 7700 bis 7777 als Arbeitsspuren benutzen. Der Inhalt dieser Spuren wird durch den Aufruf weiterer Sonderbefehle nicht verändert.

**Sonderbefehl (1): ohne Beeinflussung der Indexregister.** Struktur: `0 0 M I a₁a₂a₃a₄ b₁b₂b₃.` Ablauf: a) `b := B − 0000 0000 300.`; b) `ac := 0`; c) Ausführung b; d) Aufruf des nächsten Befehles. (b = Maschinenbefehl, ac = Inhalt Maschinenakkumulator)

**Sonderbefehl (2): mit Beeinflussung der Indexregister.** Struktur: `2 I⁺ M I a₁a₂a₃a₄ b₁b₂b₃.` Ablauf: a) `b := B − 0000 0000 300.`; b) `ac := ⟨I⁺⟩`; c) Ausführung b; d) `⟨I⁺⟩ := ac`; e) Aufruf des nächsten Befehles.

**Sonderbefehl (3): Liste ausgewählter Sonderbefehle.** Die Anwendung nachstehender Sonderbefehle ist ohne Kenntnis der Maschinensprache möglich. Sie sind mit (3a) bis (3f) nummeriert.

**(3a) Stoppbefehle.**

- `0 0 M I a₁a₂a₃a₄ 4 2 0.` unbedingter Stopp
- `0 0 M I a₁a₂a₃a₄ 4 6 0.` Stopp, wenn Selektor „BS“ gesetzt

Da bei diesen Stopp-Befehlen im Gegensatz zu den Stoppanweisungen im Standard-Sprungbefehl die Adresse in der Operationsregisteranzeige (Lampenfeld) angezeigt wird, ist eine Kennzeichnung der einzelnen Stopp-Stellen möglich. Die Adresse a hat keinen weiteren Einfluß, die Programmabarbeitung wird mit „Start“ fortgesetzt.

**(3b) Löschbefehle.**

- `0 0 M I a₁a₂a₃a₄ 5 4 0.` Löschen Zelle
- `0 0 M I a₁a₂a₃a₄ 7 4 0.` Löschen Spur

Eine Spur beinhaltet die Adressen xx00 bis xx37 oder xx40 bis xx77. In „Löschen Spur“ kann eine beliebige Zelle der Spur angegeben werden, es wird stets die gesamte Spur gelöscht.

**(3c) Ausgabe Zeichen.** `0 0 M I a₁a₂a₃a₄ 4 3 6.` a stellt bei diesem Befehl keine Adresse, sondern die Schlüsselnummer des auszugebenden Zeichens dar. Der Befehl kann auch zur Anwahl eines Kanales benutzt werden: a = 4700 Anwahl Kanal 0; a = 4600 Anwahl Kanal 1; a = 4500 Anwahl Kanal 2. Bei der Ausgabe eines Zeichens erfolgt kein vorheriger Anwahlwechsel. Schlüsselliste: Tab. 1 der Quelle.

**(3d) Transport Indexregistereinheit nach a.** `2 I⁺ M I a₁a₂a₃a₄ 5 4 0.` Der Inhalt des Indexregisters I⁺ wird nach Zelle a transportiert, der Indexregisterinhalt bleibt erhalten.

**(3e) Transport Indexregisterinhalt nach a.** `2 I⁺ M I a₁a₂a₃a₄ 5 1 1.` Der Inhalt von a wird nach I⁺ transportiert.

**(3f) Addition Spur.**

- `2 I⁺ M I a₁a₂a₃a₄ 7 1 1.` `⟨I⁺⟩ := Summe Spur`
- `2 I⁺ M I a₁a₂a₃a₄ 7 1 0.` `⟨I⁺⟩ := Summe Spur + ⟨I⁺⟩`

Bei Auftreten negativer Zahlen oder bei Überlauf (dessen Anzeige unterdrückt wird) erfolgt nur eine formale Addition, z. B. zur Bildung eines Kontrollwertes.

![FIPS-V, Pseudobefehlssatz: Standardbefehle, Summenbefehle, Sonderbefehle](../../markdown-dateien/abbildungen/C8205-Abb-FIPSV_Befehlssatz.png)

*Abbildung FV1: FIPS-V, Pseudobefehlssatz: I. Standardbefehle, II. Summenbefehle, III. Sonderbefehle (Auswahl); nach dem Seitenabbild der Quelle nachgezeichnet.*

Erläuterung der Befehlsteile des Pseudobefehlssatzes (nach der Quelle; die Codes stehen in den Spalten V, S, M, I, Adresse, W, T der Abbildung FV1):

| Teil | Bedeutung |
|---|---|
| **A** | Sprungart |
| **AW** | Anwahl bzw. SW-Wagenoperation vor Eingabe und Ausgabe |
| **B** | Sprungbedingung |
| **D** | Nr. des Druckregisters, das die Druckparameter enthält (Aufbau siehe unten) |
| **H** | Halt vor Sprungausführung (bei nicht ausgeführtem Sprung wirkungslos) |
| **I** | Nr. des Indexregisters für Befehlsmodifikation und Sprungbedingung B |
| **I⁺** | Nr. des Indexregisters bei Abarbeitung von Sonderbefehlen |
| **M** | Befehlsmodifikation |
| **M⁺** | Befehlsmodifikation bei Summenbefehlen |
| **S** | Stellenzahl bei dezimaler Verschiebung |
| **T** | Transportanweisung (entsprechend W) |
| **T⁺** | Transportanweisung bei Eingabe Wort |
| **V** | Verschiebeanweisung um S Dezimalstellen |
| **W** | Wortlänge bei Transporten von und zu dem Hauptspeicher |

**Sprungart A**

| A | Bedeutung |
|---|---|
| 0 | Sprung, wenn Bedingung B erfüllt |
| 1 | wie 0 und I7 := PZ + 1° |
| 2 | Sprung, wenn Bedingung B nicht erfüllt |
| 3 | wie 2 und I7 := PZ + 1° |

**Sprungbedingung B**

| B | Bedeutung | B | Bedeutung |
|---|---|---|---|
| 0 | unbedingt | 4 | Selektor „SP“ gesetzt |
| 1 | AC ≥ 0 | 5 | ⟨I⟩ = 0 |
| 2 | AC = 0 oder 0− | 6 | ⟨I⟩ = 16 |
| 3 | AC ≤ 0 | 7 | ⟨I⟩ ≤ 16 |

**Halt H** (vor der Sprungausführung)

| H | Bedeutung |
|---|---|
| 0 | kein Stopp |
| 2 | Stopp, wenn Selektor „BS“ gesetzt |
| 3 | Stopp |

**Anwahl AW** (vor Eingabe und Ausgabe)

| AW | Bedeutung | AW | Bedeutung |
|---|---|---|---|
| 0 | AW Tastatur | 4 | Ausgabe „Punkt“ |
| 1 | AW Leser 1 und Stanzer | 5 | verboten |
| 2 | AW Leser 2 und Schreibwerk | 6 | Ausgabe „Tab“ |
| 3 | wirkungslos | 7 | Ausgabe „WRZL“ |

**Druckregister D** (Aufbau der Druckparameter, elf Stellen)

| V | S | 0 | 0 | Z₁ | Z₂ | 0 | N | 0 | 0 | SZ |
|---|---|---|---|---|---|---|---|---|---|---|

| Teil | Bedeutung |
|---|---|
| **V** | Verschiebeanweisung (nur vor Ausgabe Wort wirksam) |
| **S** | Stellenzahl der Verschiebung V |
| **Z** | Zahl der Stellen vor dem Komma (für Z > 9 oktal codieren) |
| **N** | Zahl der Stellen nach dem Komma (0 bis 8) |
| **SZ** | Schlusszeichen; SZ = 5: Ausgabe „ZR“, wenn AC ≥ 0, sonst SZ wie AW |

**Befehlsmodifikation M** (bei Summenbefehlen M⁺)

| M | Bedeutung | M | Bedeutung |
|---|---|---|---|
| 0 | keine Modifikation | 4 | Registertransport |
| 1 | Substitution | 5 | 1, dann 4 |
| 2 | Änderung | 6 | 2, dann 4 |
| 3 | 1, dann 2 | 7 | 1, dann 2, dann 4 |

| M⁺ (Summenbefehle) | Bedeutung |
|---|---|
| 0 | keine Modifikation |
| 2 | Adressenänderung |

**Transportanweisung T** (entsprechend W)

| T | Bedeutung | T | Bedeutung |
|---|---|---|---|
| 0 | kein Transport | 4 | ⟨a⟩ := AC nach Op und V |
| 1 | AC := ⟨a⟩ vor Op und V | 5 | 1 und 4 |
| 2 | R := ⟨a⟩ vor Op und V | 6 | 2 und 4 |
| 3 | 1 und 2 | 7 | 1 und 2 und 4 |

**Transportanweisung bei Eingabe Wort T⁺**

| T⁺ | Bedeutung |
|---|---|
| 1 | Eingabe Wort nach AC |
| 3 | 1, dann R := AC |
| 5 | 1, dann ⟨a⟩ := AC entsprechend W |
| 7 | 1, dann R := AC, dann ⟨a⟩ := AC entsprechend W |

**Verschiebeanweisung V** (um S Dezimalstellen)

| V | Bedeutung |
|---|---|
| 0 | Rechtsverschiebung ohne Rundung |
| 1 | Rechtsverschiebung mit kaufmännischer Rundung |
| 2 | Linksverschiebung |
| 3 | Linksverschiebung und Betragsbildung |

**Wortlänge W** (bei Transporten von und zu dem Hauptspeicher)

| W | Bedeutung |
|---|---|
| 0 | Füllwort 0 ≤ x < 4096 |
| 1 | Miniwort 6stellig |
| 2 | Normalwort 9/10stellig |
| 3 | Doppelwort 13stellig |

In einer Zelle stehen 1 Füllwort und 1 Miniwort; ein Doppelwort und 1 Miniwort belegen 2 benachbarte Zellen.


**Überlaufanzeigen.** Die Befehle des FIPS-V führen Fehlerprüfungen aus und signalisieren einen Fehler mit dem Flag FÜ; dabei brennt die rote Lampe „FÜ“. Die Überlaufanzeige wird verursacht durch:

1. Transport zum Hauptspeicher und (a) Überschreitung des durch die Wortlänge vorgegebenen Zahlenbereiches oder (b) modifizierte Adressen im Bereich des Systems
2. Verschiebungen, wenn der zulässige Wert vor der Verschiebung überschritten ist oder durch Linksverschiebungen der zulässige Bereich überschritten wird
3. Eingaben mit Überschreitung der Eingabebereiche
4. Eingabe von Ziffern nach Eingabe des negativen Vorzeichens
5. Erreichung der in I7 stehenden Abspeicheradresse bei Satzeingabe
6. Multiplikationsresultate außerhalb des Zahlenbereiches
7. Divisionsresultate außerhalb der Grenzen des Normalwortes
8. Eingabe K = 6 oder 7 oder 9 bei Programmeingabe

Bei 1. bis 6. steht in der Operationsregisteranzeige des Automaten im Operationsteil 000 und im Adreßteil PZ, bei 7. zur besseren Unterscheidung Operation 004 und Adresse 0000 und bei 8. alles Nullen. Nach einem Überlauf muß das Programm erneut angesprungen werden.

**Übergang von der Abarbeitung von Systembefehlen zu Maschinenbefehlen und umgekehrt.** Aus Zeitgründen ist oft die Einfügung von Maschinenbefehlsfolgen in Systemprogramme zweckmäßig. Besonders trifft das auf die Verwendung vorliegender Standardunterprogramme (z. B. für elementare mathematische Funktionen) zu. Werden die Besonderheiten der Parameterbereitstellung des betreffenden Unterprogrammes beachtet, kann dieses mit dem Sonderbefehl

`0 0 M I a₁a₂a₃a₄ 4 2 7.`

aufgerufen werden. Nach Abarbeitung führt das Unterprogramm zwangsläufig wieder in das Systemprogramm zurück. Soll der Maschinenakkumulatorinhalt ac nach Rücksprung in einem Indexregister I⁺ gespeichert werden, muß

`2 I⁺ M I a₁a₂a₃a₄ 4 2 7.`

programmiert werden.

Wird das Maschinen-Unterprogramm nur von Systembefehlen aufgerufen, kann die Abspeicherung der Rücksprungadresse im UP entfallen, wenn als letzter Maschinenbefehl ein Sprung nach Zelle 7604 programmiert wird.

Ein Übergang von Systembefehlen zu Maschinenbefehlen ist auch mit dem Sonderbefehl

`0 0 M I a₁a₂a₃a₄ 4 0 7.`

möglich.

Steht dann als letzter Maschinenbefehl in Zelle c: `0331 025.`, wird ab Zelle c + 1° die Abarbeitung der Systembefehle fortgesetzt.

Die Maschinenprogramme dürfen die Arbeitsspuren 7540–7577, 7640–7677 und 7700–7737 des Systemes benutzen.

Als Maschinenunterprogramm stehen in FIPS v zur Verfügung:

| Maschinenunterprogramm | Ansprungzelle | Rücksprungzelle |
|---|---|---|
| Eingabe Oktalwort nach ac | 0422 | 7745 |
| Eingabe Adresse nach ac | 0263 | 7655 |
| Eingabe Dezimalwort nach ac | 0713 | 7745 |

(Grenzwert wie bei 1. KZ = 3)

Anmerkung (Angabe des Inhabers, nicht Wortlaut der Quelle): „1. KZ = 3“ bedeutet „Erstes Kennzeichen gleich drei“, also K₁ = 3.

Weitere UP würden eine unrationelle Parameterversorgung bedingen und sind deshalb nicht vorgesehen. Durch ein universelles Unterprogramm

| Zelle | Wort | Bemerkung |
|---|---|---|
| 0000 | `00 7602 270.` | PZ := 0 |
| 01 | `>1°< 210.` | RS + 1° |
| 02 | `00 7750 240.` | |
| 03 | `>1°< 220.` | RS |
| 04 | `00 335 000.` | |

wird statt dessen nur das auf den UP-Aufruf folgende Wort als Systembefehl interpretiert (Eingabe im Satz ist dabei nicht zugelassen, bei Eingabe Wort darf „Sm“ nicht auftreten). Bei wiederholtem Aufruf ohne dazwischenliegenden Übergang zur interpretierenden Abarbeitung kann das universelle UP bei Platz 0001 angesprungen werden. Das universelle UP kann auf beliebige freie Plätze gespeichert werden.

Damit können Systembefehle in ein Maschinenprogramm eingebaut werden.

Anmerkung (nicht Wortlaut der Quelle): Die Sonderbefehle mit Op 4 0 7 und 4 2 7 stehen in Abbildung FV1, Tabelle III, als „Sprung im Maschinenprogramm“ und „UP-Sprung im Maschinenprogramm“ (Form `0 0 M I Adresse W T Op`). Die Form `2 I⁺ M I a₁a₂a₃a₄ 4 2 7.` steht dort nicht. Die Zeichen „>1°<“ in den Zeilen 0001 und 0003 des universellen Unterprogramms sind wie gedruckt übernommen.

**Programmbeispiel: Bestandsrechnung.** Das Formular „Beispiel Bestandsrechnung“ (Blatt 1 von 1) der Quelle zeigt ein FIPS-V-Programm. Es steht im Kopf des Formulars unter „Bemerkungen“: „2. LA Anfang Speicherbereich“, „Mengen und Werte nach Gruppen saldiert“, „3. LA Gesamtsumme“. Die Zeilennummern sind oktal. Jede Zeile ist ein Wort aus K₁ K₂, vier Stellen V S M I, Adresse und drei Stellen W T Op; die Spalten R und AC geben an, was dort nach der Zeile steht (M = Menge, P = Preis, W = Wert, M ges. und W ges. = Gesamtsummen).

Die Quelle erläutert das Beispiel in ihrem Abschnitt „Programmierbeispiele“ (Bestandsrechnung) so: Von einem Lochstreifen sind jeweils Artikelgruppennummer, Menge (2 Kommastellen) und Einzelpreis (3 Kommastellen) einzulesen. Mengen und ausgerechnete Werte (2 Kommastellen) sind getrennt nach Artikelgruppen und insgesamt zu saldieren. Das Lochband wird mit einer Blockmarke abgeschlossen, danach sind die Summen je Artikelgruppe mit Satzausgabe 3 auf Lochband auszustanzen. Anschließend ist eine formale Kontrollsumme durch Spuraddition zu bilden und ebenfalls auszustanzen.

Vor Beginn des Arbeitsganges wird das entsprechende Lochband des Vortages eingelesen. Die Kontrollsumme ist zu prüfen, bei Fehler Stopp. Die Gesamtsummen Mengen und Werte sollen als Doppelworte ständig gespeichert bleiben. Die Gruppennummern liegen im Bereich 0 bis 509. Wird eine größere Nummer erkannt, erfolgt deren Ausdruck und Stopp. Nach „Start“ werden Menge und Wert einer Sammelnummer 510 zugerechnet.

Das Programm ist relativ programmiert, der Beginn des Summenbereiches (Anfangsadresse A₀) wird mit der 2. Leitadresse bezeichnet. Die Gesamtsummen werden relativ zur 3. Leitadresse auf den Plätzen 0 und 2 gespeichert. Im Anhang der Quelle ist die Befehlsfolge noch einmal zusammenhängend dargestellt.

Die Quelle gliedert das Programm in die Teile a) bis i) (die Zeilennummern sind die der Tabelle FV1):

| Teil | Inhalt | Zeilen |
|---|---|---|
| a) | Löschen Speicherbereich vor Satzeingabe 3 | 00 bis 03 |
| b) | Eingabe Satz (Satzeingabe 3 über Leser 1) | 04 |
| c) | Bildung Kontrollsumme | 05 bis 07 |
| d) | Einlesen Kontrollsumme und Vergleich | 10, 11 |
| e) | Bereitstellung max. Gruppennummer | 12 |
| f) | Einlesen Gruppennummer (Eingabe Nr. über Leser 2 nach I1; Sprung, der durch „Bm“ übergangen wird) | 13, 14 |
| g) | Ausdruck und Korrektur bei Nr. größer 509 | 24 bis 26 |
| h) | Eingabe Menge und Wert mit Summenbildung | 27 bis 36 |
| i) | Ablauf nach Eingabe „Bm“ (Ausgabe Satz 3 auf Lochband, Kontrollsumme, Stopp) | 13, 15 bis 23 |

*Tabelle FV1: Programmbeispiel Bestandsrechnung (Wiedergabe des Formulars)*

| Nr. | K₁ K₂ | V S M I | Adresse | W T Op | R | AC | Bemerkungen |
|---|---|---|---|---|---|---|---|
| 00 | `02` | `0041` | `0000` | `740` |  |  | I1 := A°, Löschen 1. Spur |
| 01 | `02` | `0046` | `1740` | `000` |  |  | I6 := A + 1740° (dez. 992) |
| 02 | `00` | `0061` | `0040` | `740` |  |  | I1 := I1 + 40°, Löschen Spur i |
| 03 | `01` | `0001` | `0002` | `267` |  |  | Sprung, wenn nicht I1 = I6 |
| 04 | `02` | `3100` | `0000` | `245` |  |  | Satzeingabe 3 über Leser 1 |
| 05 | `02` | `2241` | `0000` | `711` |  |  | I1 := A°, I2 := Summe Spur |
| 06 | `00` | `2261` | `0040` | `710` |  |  | I1 := A + 40°, I2 := I2 + Summe Spur |
| 07 | `01` | `0001` | `0006` | `267` |  |  | Sprung, wenn nicht I1 = I6 |
| 10 | `00` | `0100` | `7766` | `255` |  |  | I6 := Kontrollsumme von Leser 1 |
| 11 | `01` | `3002` | `0000` | `267` |  |  | Sprung mit Stopp, wenn nicht I2 = I6 |
| 12 | `00` | `0046` | `0775` | `000` |  |  | I6 := 775° (dez. 509) |
| 13 | `00` | `0200` | `0001` | `255` |  |  | Eingabe Nr. über Leser 2 nach I1 (Eingabe „Bm“: weiter beim übernächsten Befehl) |
| 14 | `01` | `0000` | `0024` | `007` |  |  | Sprung, der durch „Bm“ übergangen wird |
| 15 | `02` | `3100` | `0000` | `206` |  |  | Ausgabe Satz 3 auf Lochband |
| 16 | `02` | `2241` | `0000` | `711` |  |  | I1 := A°, Summieren 1. Spur in I2 |
| 17 | `02` | `0046` | `1740` | `000` |  |  | I6 := A + 1740° |
| 20 | `00` | `2261` | `0040` | `710` |  |  | I1 := I1 + 40°, summieren i-te Spur in I2 |
| 21 | `01` | `0001` | `0020` | `267` |  |  | Sprung, wenn nicht I1 = I6 |
| 22 | `00` | `0100` | `7762` | `206` |  |  | Ausgabe Kontrollsumme auf LB |
| 23 | `01` | `3000` | `0000` | `007` |  |  | unbedingter Stopp, nach „Start“ erneuter Ablauf des Programmes (z. B. nächste Abteilung) |
| 24 | `01` | `0001` | `0027` | `077` |  |  | Sprung, wenn Nr. ≤ 509 |
| 25 | `00` | `0700` | `0000` | `016` |  |  | Ausgabe Nr. (nach WRZL) |
| 26 | `00` | `0041` | `0776` | `460` |  |  | bed. Stopp, Korrektur Nr. := 510 |
| 27 | `00` | `0200` | `0000` | `035` | M | M | Eingabe Menge M nach AC u. R |
| 30 | `02` | `4021` | `0000` | `241` | M | M | M (Nr.) := M (Nr.) + M |
| 31 | `03` | `0000` | `0000` | `351` | M | M ges. | M ges. := M ges. + M |
| 32 | `00` | `0200` | `0000` | `015` | M | P | Eingabe Preis nach AC |
| 33 | `00` | `1300` | `0000` | `003` | M | W | AC := P × M, 3 Stellenabstreichungen, kaufm. Rundung |
| 34 | `02` | `4021` | `1000` | `241` | M | W | W (Nr.) := W (Nr.) + AC |
| 35 | `03` | `0000` | `0002` | `361` | W ges. | W ges. | W ges. := W ges. + W |
| 36 | `01` | `0000` | `0013` | `007` |  |  | Sprung zum Einlesen nächste Nr. |

Anmerkung (Lesehilfe, nicht Wortlaut der Quelle): Die Spalten des Formulars sind in der Vorlage nicht beschriftet. Die Aufteilung in K₁ K₂, V S M I, Adresse und W T Op ist aus Abbildung FV1 und den Bemerkungen gelesen.
Die Kennzeichen 00 bis 03 sind K₁ = 0 (Maschinenwort) mit K₂ = 0 bis 3: K₂ = 1 addiert die Hauptleitadresse LA1 (Sprungziele und Stopp-Rücksprung relativ zum Programmanfang), K₂ = 2 die Leitadresse LA2 (Anfang des Speicherbereichs, im Kopf „2. LA“) und K₂ = 3 die Leitadresse LA3 (Gesamtsumme, im Kopf „3. LA“); K₂ = 0 lässt die Adresse unverändert.
Die Bemerkungen entsprechen der Erläuterung der Quelle (Sprung bzw. Stopp, wenn nicht I1 = I6 bzw. I2 = I6; „≦ 509“ in Zeile 24 als „≤ 509“). Die Indexregister sind über Pseudoadressen und Zellen erreichbar: Die Adresse 0001 in Zeile 13 ist die Pseudoadresse des Indexregisters I1 (Transport nach I1, Abschnitt Standardbefehl (1), Pseudoadressen 0000 bis 0007);
7766 (Zeile 10: Eingabe der Kontrollsumme nach I6) und 7762 (Zeile 22: Ausgabe der Kontrollsumme aus I2) sind nach den Bemerkungen die Zellen von I6 und I2 (Lage 7760 + k). „°“ kennzeichnet oktale Zahlen wie in der Quelle; 775° ist dezimal 509 (Zeile 12), 776° dezimal 510 (Zeile 26), 1740° dezimal 992 = 31 · 32 (eine Spur hat 40° = 32 Zellen).

*Tabelle FV2: Programmbeispiel Bestandsrechnung, Befehle nach Abbildung FV1 (Lesehilfe, nicht Wortlaut der Quelle)*

| Nr. | Befehl nach Abbildung FV1 |
|---|---|
| 00 | Löschen Spur (Sonderbefehl 740); M = 4: Registertransport I1 := Adresse |
| 01 | Leerbefehl (000); M = 4: I6 := Adresse |
| 02 | Löschen Spur; M = 6: Adressenänderung mit ⟨I1⟩, dann Registertransport I1 := Adresse |
| 03, 07, 21 | Sprung (A = 2, B = 6, Op 7) mit I = 1: Sprung, wenn nicht ⟨I1⟩ = 16 (I6 enthält die Endadresse) |
| 04 | Eingabe Satz 3 (V = 3, W = 2, T = 4, Op 5), AW = 1: Leser 1 |
| 05, 16 | Sonderbefehl ⟨I⁺⟩ := Summe Spur (711) mit V = 2, I⁺ = 2; M = 4: I1 := Adresse |
| 06, 20 | Sonderbefehl ⟨I⁺⟩ := Summe Spur + ⟨I⁺⟩ (710), I⁺ = 2; M = 6: I1 := I1 + Adresse |
| 10 | Eingabe Wort (Op 5), AW = 1 (Leser 1), T⁺ = 5: nach AC, dann ⟨a⟩ := AC (W = 2, Normalwort), a = 7766 (I6) |
| 11 | Sprung mit H = 3 (Stopp vor der Sprungausführung), B = 6, I = 2 |
| 12 | Leerbefehl; M = 4: I6 := Adresse |
| 13 | Eingabe Wort, AW = 2: Leser 2, T⁺ = 5, W = 2; a = 0001 (Pseudoadresse I1: Nummer nach I1); bei Marke „Bm“ wird der übernächste Befehl (Zeile 15) aufgerufen |
| 14, 36 | Sprung unbedingt (A = 0, B = 0) |
| 15 | Ausgabe Satz 3 (V = 3, W = 2, T = D = 0, Op 6), AW = 1: Leser 1 und Stanzer |
| 17 | Leerbefehl; M = 4: I6 := Adresse |
| 22 | Ausgabe Wort (V = 0, W = 2, D = 0), AW = 1; a = 7762 (I2, Kontrollsumme) |
| 23 | Sprung unbedingt mit H = 3: Stopp |
| 24 | Sprung (A = 0, B = 7): Sprung, wenn ⟨I1⟩ ≤ ⟨I6⟩ |
| 25 | Ausgabe Wort (W = 0, D = 1), AW = 7: zuerst Ausgabe „WRZL“, dann Ausgabe von AC (Nummer) nach Druckregister 1; Adresse 0000: kein Transport |
| 26 | Stopp bedingt (460) mit Markierung 0776; M = 4: I1 := Markierung |
| 27 | Eingabe Wort, AW = 2, T⁺ = 3: nach AC, dann R := AC |
| 30, 34 | Summenbefehl Addition (V = 4, Op 1; W = 2, T = 4), M⁺ = 2 (Adressenänderung), I = 1 |
| 31, 35 | Addition (Op 1) mit Doppelwort (W = 3); T = 5 (AC := ⟨a⟩ vor Op, ⟨a⟩ := AC nach Op) bzw. T = 6 (R := ⟨a⟩ vor Op, ⟨a⟩ := AC nach Op) |
| 32 | Eingabe Wort, AW = 2, T⁺ = 1: nach AC |
| 33 | Multiplikation (Op 3), V = 1, S = 3: Rechtsverschiebung um 3 Dezimalstellen mit kaufmännischer Rundung |


Die verwendeten Druckregister haben folgende Belegung (Quelle):

| Druckregister | Wort | Bedeutung |
|---|---|---|
| 7630 (D = 0) | `00000000004` | Ausgabe ohne „ZR“ und Komma, SZ = „.“ |
| 7631 (D = 1) | `00000300003` | Ausgabe 3 Stellen ohne Komma und SZ |

Anmerkung (Lesehilfe, nicht Wortlaut der Quelle): Die Zuordnung der Druckregister zu D = 0 und D = 1 ist aus den Zeilen 22 (D = 0) und 25 (D = 1) und den Adressen 7630 und 31 gelesen; die elf Oktalstellen sind aus den gedruckten Resten „7630 00 4.“ und „31 00 300 003.“ nach dem Aufbau V S 0 0 Z₁Z₂ 0 N 0 0 SZ ergänzt (Z = 3, N = 0, SZ = 3 bzw. SZ = 4).

**Programmbeispiel: Toleranzprüfung.** Im Automaten werden fortlaufend ab 2. Leitadresse Sollinformationen gespeichert. Auf weiteren Lochbändern stehen zugehörige Istwerte (gleiche Kommawerte). Positionen, die nicht belegt sind, werden durch „.:“ und Angabe der Nummer der nächstfolgenden Position gekennzeichnet. Die Bänder werden mit „Sm“ abgeschlossen. Ein Ausdruck von Soll- und Istwert, Prozentsatz und Positionsnummer erfolgt bei Abweichungen größer n % (Genauigkeit 1 Kommastelle, n = Parameter, gespeichert in I6). Der Arbeitsspeicher beginnt ab 3. Leitadresse.

*Tabelle FV3: Programmbeispiel Toleranzprüfung (Wiedergabe der Quelle)*

| Nr. | K₁ K₂ | V S M I | Adresse | W T Op | Bemerkungen |
|---|---|---|---|---|---|
| 00 | `02` | `1100` | `0000` | `245` | Eingabe Sollwerte (Satz 1) |
| 01 | `00` | `0000` | `7761` | `540` | I1 := 0 |
| 02 | `03` | `0200` | `0000` | `255` | Eingabe Istwert oder „.:“ |
| 03 | `01` | `0000` | `0006` | `007` | Sprung nach Eingabe Istwert |
| 04 | `00` | `0200` | `0001` | `255` | I1 := neue Nr. (Adresseneinheit) – Fortsetzung nach Eingabe „.:“ – |
| 05 | `01` | `0000` | `0002` | `007` |  |
| 06 | `01` | `0000` | `0024` | `027` | P (AC = 0) |
| 07 | `02` | `0021` | `0000` | `222` | D := Istwert − Sollwert |
| 10 | `00` | `3300` | `7762` | `244` | d := \|D / Sollwert\|, 3 KoSt |
| 11 | `01` | `0002` | `0022` | `077` | P (d ≤ n) |
| 12 | `02` | `0721` | `0000` | `216` | Druck Sollwert nach WRZL |
| 13 | `03` | `0300` | `0000` | `216` | Druck Istwert |
| 14 | `00` | `2300` | `0000` | `004` | Istwert / Sollwert, 3 KoSt |
| 15 | `00` | `0300` | `0000` | `026` | Druck Prozent |
| 16 | `00` | `0000` | `1740` | `436` | Druck „%“ |
| 17 | `01` | `0000` | `0026` | `020` | R := 2⁹ (als Füllwort) |
| 20 | `00` | `0000` | `7761` | `214` | AC := I1 / 2⁹ |
| 21 | `00` | `0300` | `0000` | `026` | Druck Nr. |
| 22 | `00` | `0061` | `0001` | `000` | I1 := I1 + 1° |
| 23 | `01` | `0000` | `0002` | `007` |  |
| 24 | `01` | `0000` | `0007` | `017` | P (AC = 0 +.) |
| 25 | `01` | `3000` | `0000` | `007` | Stopp bei Sm |
| 26 | `03` |  |  |  | Datenwort `123456—.`; Eingabe Miniwort für anderen Programmteil als Normalwort |
|  | `51` | `0100` | `0026` | `055` | Eingabebefehl für Füllwort nach h + 26° |
|  |  |  |  |  | Datenwort `512.` (= 2⁹) |

Druckregister (Quelle: „10 Stellen ohne Komma, SZ = „Tab““ und „3 Stellen vor, 1 Stelle nach dem Komma, SZ wirkungslos“):

| Druckregister | Wort | Bedeutung |
|---|---|---|
| 7631 (D = 1) | `00001200006` | 10 Stellen ohne Komma, SZ = „Tab“ |
| 7632 (D = 2) | `00000301003` | 3 Stellen vor, 1 Stelle nach dem Komma, SZ wirkungslos |

Lesart (Angabe des Inhabers): In Zeile 26 ist „3“ das Eingabekennzeichen K₁K₂ = 03 und „123456—.“ ein Datenwort. In der Zeile darunter ist „51“ das K₁K₂ (keine Zeilennummer); es folgen V S M I = 0100, Adresse 0026 und W T Op = 055. „512.“ ist ein Datenwort (= 2⁹), das in der Quelle ohne Zeilennummer und ohne K₁K₂ unter dem Befehl steht. „Sm“ bedeutet Satzmarke (Angabe des Inhabers): Die Bänder werden mit einer Satzmarke abgeschlossen, Zeile 25 stoppt bei einer Satzmarke.

**Programmbeispiel: Inventurauswertung.** Je Position sollen Karteibestand, aufgenommener Bestand, Artikel-Nr. und bei Abweichung die Schlüsselnummer der Ursache im Satz eingelesen werden.
Es sind, getrennt nach Schlüsselnummern der Ursache und Artikelgruppen, die Zahl der Positionen mit Abweichungen und die Differenzen zu summieren. Die Artikelgruppe ergibt sich aus der Artikelnummer durch Abstreichen der zwei letzten Stellen.
Infolge des vorgegebenen Wertebereiches sind die Differenzsummen als Doppelworte und die Positionszahlen als Miniworte zu speichern. Der gespeicherte Bereich ist nach Eingabe aller Daten zu stanzen.
Vor Beginn der Arbeit ist der entsprechende Streifen des vorhergehenden Durchlaufes einzulesen.
Ab 2. LA sind die Summen zu speichern, die Arbeitszellen beginnen ab 3. LA. Die 4. LA gibt den Beginn des Speicherbereiches Artikelgruppe (AG) an. Das Ende des Summenspeicherbereiches ist durch die 6. LA (= I6) anzuzeigen.

Anmerkung (der Quelle): Dient der Lochstreifen nur der Zwischenspeicherung, kann ein beliebiger Speicherinhalt formal als Folge von Normalworten interpretiert und entsprechend schneller ausgestanzt (auch durch Satzausgabe) und wieder eingelesen werden (nur mit „Eingabe Wort“ wegen Überlauf), doch ist der Inhalt des Streifens dann nur durch den C 8205 lesbar. Hier wurde deshalb davon kein Gebrauch gemacht.

*Tabelle FV4: Programmbeispiel Inventurauswertung (Wiedergabe der Quelle)*

| Nr. | K₁ K₂ | V S M I | Adresse | W T Op | Bemerkungen |
|---|---|---|---|---|---|
| 00 | `02` | `0141` | `0001` | `255` | I1 := A + 1°, Einlesen 1. Wort |
| 01 | `00` | `0321` | `7777` | `355` | Eingabe Doppelwort |
| 02 | `00` | `0361` | `0002` | `255` | I1 := I1 + 2°, Eing. Miniwort als Normalwort oder Bm |
| 03 | `01` | `0000` | `0001` | `007` |  |
| 04 | `03` | `0047` | `0005` | `000` | I7 := Grenzwert für Eing. Satz |
| 05 | `03` | `1200` | `0000` | `245` | Eingabe Satz oder Bm |
| 06 | `01` | `0000` | `0016` | `007` |  |
| 07 | `02` | `0141` | `0001` | `106` | I1 := A + 1°, Ausgabe 1. Miniwort |
| 10 | `02` | `0100` | `0000` | `306` | Ausgabe 1. Doppelwort |
| 11 | `00` | `0361` | `0002` | `106` | I1 := I1 + 2°, Ausgabe Miniwort |
| 12 | `00` | `0321` | `7777` | `306` | Ausgabe Doppelwort |
| 13 | `01` | `0001` | `0011` | `077` | P (I1 ≤ I6) |
| 14 | `00` | `0000` | `3520` | `436` | Ausgabe Bm |
| 15 | `01` | `3000` | `0000` | `007` | Stopp |
| 16 | `03` | `0000` | `0000` | `220` | R := Karteibestand |
| 17 | `03` | `0000` | `0001` | `252` | D := aufgen. Best. − Karteibest. |
| 20 | `01` | `0000` | `0005` | `027` | P (D = 0) |
| 21 | `03` | `0000` | `0003` | `231` | AC := 2 Nr. |
| 22 | `00` | `0000` | `0001` | `240` | I1 := 2 Nr. (Adr. Einh.) |
| 23 | `03` | `0200` | `0002` | `210` | AG := Artikelnummer / 100 |
| 24 | `00` | `0000` | `7610` | `221` | AC := 2 AG (in 7610 steht der Betrag von AC kleiner 2³²) |
| 25 | `00` | `0000` | `0002` | `240` | I2 := 2 AG (Adr. Einh.) |
| 26 | `03` | `0000` | `0001` | `220` | R := D |
| 27 | `02` | `0021` | `0000` | `351` | D (Nr.) := D (Nr.) + D |
| 30 | `04` | `0022` | `0000` | `351` | D (AG) := D (AG) + D |
| 31 | `01` | `0000` | `0035` | `220` | R := 1 |
| 32 | `02` | `0021` | `0001` | `151` | Z (Nr.) := Z (Nr.) + 1 |
| 33 | `04` | `0022` | `0001` | `151` | Z (AG) := Z (AG) + 1 |
| 34 | `01` | `0000` | `0005` | `007` |  |
| 35 | `03` |  |  |  | Datenwort `1.` (Konstante 1, Zeile 31 liest sie mit Adresse 0035) |

Druckregister: 7630 = `00000000004` (SZ = „.“; Quelle: „7630 00 4.“).

Anmerkung (Lesehilfe, nicht Wortlaut der Quelle): In beiden Beispielen lässt die Quelle führende Nullen und unbenutzte Felder weg (z. B. „01 6 007.“ für K₁ K₂ = 01, Adresse 0006, W T Op = 007; stehen zwei Zahlen zwischen K₁ K₂ und W T Op, sind es V S M I und Adresse). Die Tabellen FV3 und FV4 füllen auf vier Stellen auf; Spalten und Aufteilung sind aus der Lage gelesen.
Die Druckregisterwörter sind nach dem Aufbau `V S 0 0 Z₁Z₂ 0 N 0 0 SZ` aus den gedruckten Resten ergänzt (z. B. „00 1200 006.“: Adresse 1200 = Z₁Z₂ 12 (dezimal 10), N = 0, SZ = 6). Die Pseudoadresse 7761 und die Zelle 7762 sind I1 und I2 (wie im Beispiel Bestandsrechnung). „2 Nr.“ und „2 AG“ stehen in den Bemerkungen der Quelle und sind Kommentar; sie sind wie gedruckt wiedergegeben.
„Bm“ bedeutet Blockmarke (Angabe des Inhabers): Zeile 14 gibt eine Blockmarke aus (Operation 436 gibt das Zeichen aus, dessen Ausgabe-Adresse in der Adresse steht: 3520 = Ausgabe-Adresse 352x der Blockmarke BM, x = 0; entsprechend 1740 = 174x für „%“ in der Toleranzprüfung, Zeile 16; Kodetabellen, Tabelle 1), die Zeilen 02 und 05 verzweigen bei Eingabe einer Blockmarke.
Eine einzelne Zahl hinter der Zeilennummer (Zeile 26 der Toleranzprüfung, Zeile 35 der Inventurauswertung) ist das Eingabekennzeichen K₁K₂ eines Datenworts.

## 4 GIPS

Leider liegen zum Gleitkommainterpretiersystem GIPS nur lückenhafte Dokumentationen vor. So sind für das GIPS nur die Rechenunterprogramme und E/A-Unterprogramme bekannt und die (neben den allgemeinen Externbefehlen) geltenden speziellen Externbefehle. Das GIPS besteht aus einem modifizierten Minimalprogramm und den integrierten Bausteinen. Einzige bekannte Modifikation gegenüber dem BIS-Minimalprogramm sind die veränderten Bedeutungen der Kennzeichen K₁ = 3..9, aber auch dafür liegt keine Dokumentation vor.

### 4.1 Notwendige Teilprogramme und benutzte Bausteine

Das GIPS benutzt die Bausteine B 1.1 und die Bausteine der notwendigen Teilprogramme. Weil Gleitkommaoperationen nicht verdrahtet sind, werden die folgenden Unterprogramme in das Interpretiersystem aufgenommen:

- Gleitkommaaddition (B 5.1)
- Gleitkommasubtraktion (B 5.1)
- Gleitkommamultiplikation (B 5.2)
- Gleitkommadivision (B 5.3)

Darüber hinaus werden Programme für die Ein- und Ausgabekonvertierung der internen Gleitkommadarstellung benötigt:

- Eingabekonvertierung (B 2.1)
- Ausgabekonvertierung (B 4.2 und B 4.3)

Anmerkung (nicht Wortlaut der Quelle): Die Nummern der Bausteine sind aus Abschnitt 1.6.1 zugeordnet: B 5.1 enthält Addition und Subtraktion, B 5.2 die Multiplikation, B 5.3 die Division (Gleitkomma); B 2.1 liest Dezimal- und Gleitkommazahlen und konvertiert Dezimalzahlen intern in Gleitkommazahlen; B 4.2 gibt eine Gleitkommazahl in Gleitkommaschreibweise aus, B 4.3 in Dezimalschreibweise (ohne und mit Runden).

### 4.2 Aufbau eines Pseudobefehls des GIPS

Das Gleitkommainterpretiersystem GIPS arbeitet nicht mit Maschinenbefehlen, sondern realisiert einen eigenen Pseudobefehlssatz.

Die Abarbeitung eines GIPS-I-Programms zeigt Abbildung G1: Das Programm besteht aus den Externbefehlen und dem Datenspeicherbereich; der Pseudobefehlszähler wird nach jedem Externbefehl um 1° erhöht. Das GIPS-I-System übernimmt den Aufruf des Externbefehls, arbeitet ihn mit dem entsprechenden Unterprogramm interpretierend ab, entnimmt die Parameter (Programmkonstante und -variable) und gibt die Ergebnisse auf dem vom Externprogramm vorgegebenen Speicherplatz zurück.

![Abarbeitung von GIPS-I-Programmen](../../markdown-dateien/abbildungen/C8205-Abb-GIPS_Ablauf.png)

*Abbildung G1: Abarbeitung von GIPS-I-Programmen (nachgezeichnet nach Bild 8 der Quelle).*

Anmerkung (nicht Wortlaut der Quelle): Der Absatz vor der Abbildung beschreibt die Pfeile des Bildes in Worten; die Quelle gibt die Abbildung ohne Text wieder. „Nach jedem Externbefehl“ ist aus dem Zählerkasten „+ 1°“ gelesen.

Ein Pseudobefehl, auch Externbefehl genannt, hat folgenden Aufbau:

| 4 K₂ | X₁ X₂ | I | a₁ a₂ a₃ a₄ |
|---|---|---|---|
| Kennzeichen | Operationsteil | Indexregisterangabe | Adressteil |
| KZ | OP | IR | Adresse |

Die 4 als erstes Kennzeichen gibt darüber Auskunft, dass es sich um einen Externbefehl handelt. Das erste Kennzeichen dient zur Steuerung bei der Eingabe des Befehls; die interne Interpretation bzw. Verarbeitung des eingelesenen Wortes richten sich nach diesem Kennzeichen. So bedeutet 0 als erstes Kennzeichen einen abzuspeichernden Maschinenbefehl, K₁ = 3 die Eingabe einer Dezimalzahl zur Umwandlung in eine Gleitkommazahl usw.

Das zweite Kennzeichen K₂ gibt im Zusammenhang mit einzugebenden Leitadressen Auskunft über während der Eingabe auszuführende Adressenrechnungen. Dies sei hier nur der Vollständigkeit wegen erwähnt.

### 4.3 Befehlsgruppen der Externbefehle des GIPS

Die Programmierung von Rechenprogrammen mittels Externbefehlen wird an zwei einfachen Beispielen demonstriert (Abschnitt 4.4). Zunächst werden die in den Programmen vorkommenden Externbefehle in ihrer Wirkungsweise erläutert. Benötigt werden

- Rechenbefehle
- Indexbefehle
- Sprungbefehle
- Anwahlbefehle
- Ein- und Ausgabebefehle
- Befehle für Schreibmaschinenfunktionen

**Befehlsgruppe Rechenbefehle X₁ = 1**

Eingabebild: `4 K₂ 1 X₂ I Adresse`

Ist für I eine der Ziffern 1 bis 7 gesetzt, so wird mit dem angegebenen Indexregister-Inhalt das gesamte Externbefehlsmaschinenwort durch Addition verknüpft. Wenn I = 0, erfolgt keine Adressenmodifikation. In der nachfolgenden Tabelle wird von den interessierenden Befehlen nur immer die jeweilige Besetzung für X₂ vervollständigt und die Wirkung des Befehls angegeben. Unter ⟨a⁺⟩ ist der Inhalt der modifizierten Adresse zu verstehen.

| Befehlsgruppe | Art | Darstellung | Wirkung |
|---|---|---|---|
| Rechenbefehle, X₁ = 1 | Löschbefehl | `10 I ADR` | ⟨a⁺⟩ := ⟨R⟩ := 0 |
| | Gleitkommaaddition | `11 I ADR` | ⟨R⟩ := ⟨R⟩ + ⟨a⁺⟩ |
| | Gleitkommasubtraktion | `12 I ADR` | ⟨R⟩ := ⟨R⟩ − ⟨a⁺⟩ |
| | Gleitkommamultiplikation | `13 I ADR` | ⟨R⟩ := ⟨R⟩ · ⟨a⁺⟩ |
| | Gleitkommadivision | `14 I ADR` | ⟨R⟩ := ⟨R⟩ : ⟨a⁺⟩ |
| | Transportbefehl | `16 I ADR` | ⟨a⁺⟩ := ⟨R⟩. Der Inhalt des Registers R wird zur angegebenen Adresse transportiert. |
| | Lesebefehl | `17 I ADR` | ⟨R⟩ := ⟨a⁺⟩. Der Inhalt der angegebenen Adresse wird in das Register R überführt. |
| Indexbefehle, X₁ = 2 | Festkommaaddition | `21 I ADR` | ⟨I⟩ := ⟨I⟩ + ADR |
| | Festkommasubtraktion | `22 I ADR` | ⟨I⟩ := ⟨I⟩ − ADR |
| | Registerlesebefehl | `26 I ADR` | ⟨I⟩ := ADR |
| Sprungbefehle, X₁ = 3 | Unbedingter Sprung | `30 I ADR` | PZ := a⁺. Das Programm wird an der angegebenen Stelle a⁺ fortgesetzt. |
| Indexsprünge, X₁ = 4 | Registerinhalt gleich Null? | `44 I ADR` | Ist der Inhalt des angegebenen Indexregisters Null, wird zur angegebenen ADR gesprungen; sonst ist der Befehl ohne Wirkung. |
| Anwahlbefehle, X₁ = 5 | Anwahl des Kanals 2 | `52 I ADR` | Die Ein-/Ausgabe über die am Kanal 2 angeschlossenen peripheren Geräte ist möglich. |
| Eingabebefehle, X₁ = 6 | Eingabe eines Wortes mit Kennzeichen | `62 I ADR` | Es wird ein Wort mit Kennzeichen über den angewählten Kanal eingelesen. |
| | Eingabe von Dezimalzahlen im Satz | `64 I ADR` | Ein Satz von Zahlen wird eingelesen und ab der angegebenen Adresse a⁺ abgespeichert. |
| Ausgabebefehle, X₁ = 7 | Druckvorbereitung | `70 I VN` | Durch diesen Befehl wird angegeben, wieviele Stellen vor bzw. nach dem Komma ausgegeben werden sollen. |
| | Druck als Dezimalzahl | `71 I ADR` | Unter Beachtung der Kanalwahl und der Druckvorbereitung wird der Inhalt von a⁺ als Dezimalzahl ausgegeben. |

*Tabelle G1*

Anmerkung (Lesehilfe, nicht Wortlaut der Quelle): Die Quelle gibt die Tabelle in einzelnen Abschnitten je Befehlsgruppe wieder; hier stehen sie in einer Tabelle mit der Spalte „Befehlsgruppe“. Die Befehle für Schreibmaschinenfunktionen sind in Abschnitt 5.1 aufgeführt (Anwahlbefehle und Schreibmaschinenfunktionen).

### 4.4 Beispiele

**Beispiel 1: e := a + b(3d − c)**

Für die arithmetische Anweisung

e := a + b(3d − c)

ist ein Programm in GIPS I zu schreiben. Das Programm ist ab Speicherplatz 4000 zu speichern. Für den Test sind die Werte a = 4,12; b = 0,427; c = 16,23; d = 17,4 zu setzen und ebenso wie die Konstante 3 mit dem Programm einzulesen. Das Ergebnis e ist nach Speicherplatz 4013 zu transportieren.

**Programm:**

| Speicherplatzadresse | Externbefehl | ⟨R⟩ | Erläuterung |
|---|---|---|---|
| 4000 | `4 0 17 0 4012` | 3,0 | Lesebefehl |
| 4001 | `4 0 13 0 4011` | 3,0·d | GK-Multiplikation |
| 4002 | `4 0 12 0 4010` | 3d−c | GK-Subtraktion |
| 4003 | `4 0 13 0 4007` | b(3d−c) | GK-Multiplikation |
| 4004 | `4 0 11 0 4006` | a+b(3d−c) | GK-Addition |
| 4005 | `4 0 16 0 4013` | | Transport |
| 4006 | `3 4,12` | | a |
| 4007 | `3 0,427` | | b |
| 4010 | `3 16,23` | | c |
| 4011 | `3 17,4` | | d |
| 4012 | `3 3,0` | | Konstante |
| 4013 | beliebig | | e nach Abarbeitung des Programms |

*Tabelle G2*

Eine Besonderheit dieses Programms besteht darin, dass das Ergebnis e nach der Rechnung noch auf dem Speicher steht. Man will aber in den meisten Fällen das Ergebnis sichtbar ausgegeben, in der Regel gedruckt haben. Das Programm wäre also noch durch eine Kanalanwahl und durch Druckbefehle zu vervollständigen. Weiterhin wird man die Werte a, b, c, d als Variable im Satz ohne Kennzeichen einlesen. In diesem Sinne vervollständigt hat das Programm folgendes Aussehen:

| Speicherplatzadresse | Externbefehl | ⟨R⟩ | Erläuterung |
|---|---|---|---|
| 4000 | `4 0 52 0 0000` | | Kanalanwahl |
| 4001 | `4 0 64 0 4013` | | Einlesen der Werte a, b, c, d nach 4013, 4014, 4015, 4016 |
| 4002 | `4 0 17 0 4012` | 3 | |
| 4003 | `4 0 13 0 4016` | 3d | |
| 4004 | `4 0 12 0 4015` | 3d−c | |
| 4005 | `4 0 13 0 4014` | b(3d−c) | |
| 4006 | `4 0 11 0 4013` | a+b(3d−c) | |
| 4007 | `4 0 16 0 4017` | | |
| 4010 | `4 0 70 0 43` | | Druckbild: zzzz,zzz |
| 4011 | `4 0 71 0 4017` | | Druck von e als Dezimalzahl |
| 4012 | `3 3,0` | | |
| 4013 | | | a |
| 4014 | | | b |
| 4015 | | | c |
| 4016 | | | d |
| 4017 | | | e |

*Tabelle G3*

Die im Satz einzulesenden Werte sind ohne Kennzeichen K₁, müssen aber am Ende mit der Satzmarke (WRZL) versehen werden.

**Beispiel 2: Arithmetisches Mittel mit Indexregistern**

Für die Berechnung des einfachen arithmetischen Mittels

Aₘ = (1/n) · Σ aᵢ, i = 1 bis n

ist ein Programm mit modifizierten Adressen zu erarbeiten. Die Werte a₁, …, aₙ sind im Satz einzulesen. Die Abspeicherung soll ab Adresse 4000 erfolgen. Für die Berechnung des Wertes Aₘ ist n als Gleitkommazahl und für die Zyklen als Adressenzahl vorzugeben. Die Zahl 4000 ist mit dem Programm ebenfalls in Adresseneinheiten genau wie eine Adresseneins (1°) einzulesen. Das Programm soll ab Adresse 3000 gespeichert werden.

**Programmablaufplan:**

Anmerkung (Lesehilfe, nicht Wortlaut der Quelle): Der Programmablaufplan der Quelle (Ablaufplan mit Schleife) ist hier als Tabelle wiedergegeben; „j“ und „n“ an der Verzweigung sind „ja“ und „nein“.

| Schritt | Inhalt des Programmablaufplans |
|---|---|
| 1 | START; Eingabe E(aᵢ, i(1), n, n_gk) |
| 2 | Aₘ := 0 |
| 3 | i := n |
| 4 | Schleife: Aₘ := aᵢ + Aₘ |
| 5 | P{i = 0}? bei nein (n): i := i − 1 und zurück zu Schritt 4 |
| 6 | bei ja (j): Aₘ := Aₘ/n |
| 7 | Ausgabe Dr(Aₘ); STOPP |

*Tabelle G4*

Das dazugehörige Programm hat folgendes Aussehen:

| Speicherplatzadresse | K₁ K₂ OP | I | ADR | ⟨R⟩ | Erläuterung |
|---|---|---|---|---|---|
| 3000 | `4 0 52` | 0 | 0000 | | Kanalwahl 2 |
| 3001 | `4 0 61` | 0 | 3025 | | Einlesen n als FK |
| 3002 | `4 0 62` | 0 | 3026 | | Einlesen n als GK |
| 3003 | `4 0 64` | 0 | 4000 | | Einlesen aᵢ im Satz |
| 3004 | `4 0 26` | 1 | 3025 | | ⟨I1⟩ := n |
| 3005 | `4 0 26` | 2 | 3023 | | ⟨I2⟩ := 4000 000 |
| 3006 | `4 0 10` | 0 | 3027 | | Aₘ := 0 |
| 3007 | `4 0 17` | 2 | 0000 | aᵢ | |
| 3010 | `4 0 11` | 0 | 3027 | aᵢ + Aₘ | |
| 3011 | `4 0 16` | 0 | 3027 | | Aₘ := aᵢ + Aₘ |
| 3012 | `4 0 44` | 1 | 3016 | | ⟨I1⟩ = 0? |
| 3013 | `4 0 22` | 1 | 3024 | | ⟨I1⟩ := ⟨I1⟩ − 1° |
| 3014 | `4 0 21` | 2 | 3024 | | ⟨I2⟩ := ⟨I2⟩ + 1° |
| 3015 | `4 0 30` | 0 | 3007 | | |
| 3016 | `4 0 17` | 0 | 3027 | Aₘ | |
| 3017 | `4 0 14` | 0 | 3026 | Aₘ/n | |
| 3020 | `4 0 16` | 0 | 3027 | | Aₘ := Aₘ/n |
| 3021 | `4 0 70` | 0 | 43 | | Druckvorbereitung |
| 3022 | `4 0 71` | 0 | 3027 | | Ausgabe |
| 3023 | `0 0 4000 000` | | | | Abspeicheradresse |
| 3024 | `0 0 1 000` | | | | Adresseneins |
| 3025 | | | | | n_Fk |
| 3026 | | | | | n_Gk |
| 3027 | | | | | Aₘ |

*Tabelle G5*

Die eigentliche Adressenmodifikation in diesem Beispiel wird mit dem Befehl auf Platz 3007 durchgeführt. Es wird hierbei der Inhalt des Indexregisters 2 (I2) mit dem Inhalt der ADR 3007 addiert. Da später im auf 3014 abgespeicherten Befehl der Indexregisterinhalt von I2 um eine Adresseneinheit (1 an bestimmter Stelle der FK-Zahl) erhöht wird, der zuvor mit der Anfangsadresse der abgespeicherten a-Werte (in diesem Fall mit 4000 durch den auf 3005 abgespeicherten Befehl) versehen wurde, führt die Indexmodifikation in jedem Zyklus zur Entnahme des richtigen Wertes vom Datenspeicherbereich.

Die Abbruchbedingung für den Zyklus wurde ebenfalls mittels Indexregister formuliert. Zu diesem Zweck wurde n als FK-Zahl (ADR-Einheit) vom Datenband vorgegeben und in jedem Zyklus um 1° verringert (Befehl 3013). Die Summierung wird im Programm mit dem höchsten Wert aₙ bis zum kleinsten Wert a₁ durchgeführt. Ist der kleinste Wert (= ⟨4000⟩) abgearbeitet, so erfolgt durch den Test ⟨I1⟩ = 0? und dessen positive Beantwortung der Sprung zur ADR 3016 und die weitere Bearbeitung der Summe mittels Division durch n und anschließender Ausgabe.

Dieser Einblick in die Programmierung mittels Externbefehlen veranschaulicht den notwendigen Aufwand. Für nahezu jeden erforderlichen Teilschritt ist ein entsprechender Befehl erforderlich. Eine in der problemorientierten Programmiersprache PS 2 geschriebene Anweisung für das Beispiel 1 (in der Quelle „Beispiel 1.1“) mag den wesentlich geringeren Aufwand verdeutlichen. Für die in 4000 bis 4005 geschriebenen Befehle lässt sich folgende Anweisung formulieren:

E := A + B ∗ (3,0 ∗ D − C);

Der geringere Aufwand ist unschwer zu erkennen.

## 5 Externbefehle der Interpretiersysteme

### 5.1 Externbefehle

Bei einem derartigen Interpretiersystem treten naturgemäß bestimmte Maschinenbefehle sehr häufig auf. Um den Schreibaufwand zu reduzieren, wird gewissen Maschinenbefehlen ein sogenannter Externbefehl zugeordnet, der durch das Eingabekennzeichen K₁ = + charakterisiert wird (beim GIS auch K₁ = k möglich). Auf K₁ folgt die Kodierung des Externbefehls. Diese legt einen Maschinenbefehl fest, der bei der Eingabe des Externbefehls aus einer Liste herausgesucht und dann auch gespeichert wird. Im allgemeinen handelt es sich hierbei um Sprünge mit Rückkehrabsicht in bereitgestellte Unterprogramme.

Anmerkung (nicht Wortlaut der Quelle): „GIS“ bedeutet Gleitkommainterpretiersystem und ist gleichbedeutend mit GIPS (Kapitel 4); die Quellenseite erklärt die Abkürzung nicht. Die Übersicht der Externbefehle mit den zugeordneten Maschinenbefehlen steht in diesem Dokument in Abschnitt 5.2.

**Allgemeine Externbefehle.** In dieser Gruppe werden die Externbefehle zusammengefaßt (Übersicht über die BIS-Externbefehle einschließlich zugehöriger Maschinenbefehle s. Anlage 3), die nicht unmittelbar für die Gleitkomma- bzw. Festkommarechnung benötigt werden.

**Anwahlbefehle und Schreibmaschinenfunktionen**

- `+70.` Anwahl Kanal 0
- `+71.` Anwahl Kanal 1
- `+72.` Anwahl Kanal 2
- `+73.` Wagenrücklauf mit Zeilenvorschub
- `+74.` Zeilenvorschub
- `+75.` Tabulator
- `+76.` Zwischenraum

**Eingabebefehle**

- `+51.` Eingabe eines Wortes mit Kennzeichen nach AC
- `+52.` Eingabe einer Adresse nach AC
- `+53.` Eingabe eines Programmstücks

**Transportbefehle**

Für die Benutzung der Unterprogramme des Interpretiersystems (Ein- und Ausgabe, Arithmetik) sind eine Reihe fester Versorgungszellen definiert worden.

- 7773 = R1
- 7776 = R2
- 7774 = R3
- 7745 = R4

Diese können mit Hilfe der folgenden Externbefehle mit dem Inhalt des Akkumulators gefüllt werden.

- `+01.` ⟨R1⟩ := ⟨AC⟩
- `+02.` ⟨R2⟩ := ⟨AC⟩
- `+03.` ⟨R3⟩ := ⟨AC⟩
- `+04.` ⟨R4⟩ := ⟨AC⟩

**Ausgabebefehle**

- `+31.` Ausgabe von ⟨R1⟩ in Triaden
- `+32.` Ausgabe Adressenteil von ⟨R1⟩ in Triaden
- `+33.` Ausgabe Befehlsteil von ⟨R1⟩ in Triaden
- `+41.` Ausgabe von ⟨R1⟩ in Triaden mit K₁ K₂ = 00 und Wortmarke „.“

**Beispiel:** Das folgende sehr einfache Programmstück demonstriere die Verwendung der Externbefehle.

*Tabelle 29*

| Sp | Nr. | KZ Adr. Op. | AC | Bemerkungen |
|---|---|---|---|---|
| | 0 | `+71.` | | Anwahl Kanal 1 |
| | 1 | `+51.` | | E (Wort mit Kennzeichen) |
| | 2 | `+01.` | | R1 := AC |
| | 3 | `+72.` | | Anwahl Kanal 2 |
| | 4 | `+73.` | | WRZV |
| | 5 | `+31.` | | Triaden-Ausgabe (R1) |
| | 6 | `+71.` | | Anwahl Kanal 1 |
| | 7 | `+41.` | | Stanzen (R1) |
| | 10 | `01 1 000.` | | |

Auf einem Lochband, das in Leser 1 einzulegen ist, mögen mehrere externe Wörter mit den dazugehörigen Eingabekennzeichen stehen. Das obige Programm veranlaßt das Einlesen von jeweils einem Wort, schreibt das sich ergebende interne Wort in Triaden über Schreibwerk aus und stanzt dieses anschließend in Triaden auf Lochband, versehen mit K₁ = K₂ = 0 und Wortmarke „.“.

Anmerkung (Lesehilfe, nicht Wortlaut der Quelle): Die Tabelle gibt das handschriftlich ausgefüllte Formular der Quelle wieder; die Spalten Sp und AC und die weiteren Formularzeilen unter Nr. 10 sind dort leer.
WRZV steht für „Wagenrücklauf mit Zeilenvorschub“ (`+73.`). In der Zeile Nr. 10 steht `01 1 000.` (K₁ = 0, K₂ = 1, Wort `0001 000`): ein unbedingter Sprung (Operationscode 000) nach Zelle 0001, mit der Hauptleitadresse als Adressenmodifikation (Abschnitt 1.5.2, Tabelle 3). In der Quelle zeigt ein Pfeil von dieser Zeile zurück zur Zeile Nr. 1 (`+51.`): Das Programm liest, schreibt und stanzt Wort für Wort in einer Schleife.

**Externbefehle für Gleitkommarechnung.** Neben den Externbefehlen für die Ansteuerung der Gleitkommarechenunterprogramme gehören zu dieser Gruppe auch die Externbefehle für die Ein- und Ausgabekonvertierung der Gleitkommadarstellung.

**Rechenbefehle ohne Rückspeicherung**

- `+11.` ⟨AC⟩ := ⟨R1⟩ + ⟨R2⟩
- `+12.` ⟨AC⟩ := ⟨R2⟩ − ⟨R1⟩; ⟨R1⟩ := −⟨R1⟩
- `+13.` ⟨AC⟩ := ⟨R1⟩ * ⟨R3⟩; beim BIS ⟨R1⟩, ⟨R3⟩ zerstört
- `+14.` ⟨AC⟩ := ⟨R1⟩ / ⟨R3⟩; beim BIS ⟨R1⟩, ⟨R3⟩ zerstört
- `+17.` ⟨AC⟩ := ⟨R1⟩ − ⟨R2⟩; nur im GIS vorhanden

**Rechenbefehle mit Rückspeicherung**

- `+21.` ⟨R1⟩ := ⟨AC⟩ := ⟨R1⟩ + ⟨R2⟩
- `+22.` ⟨R1⟩ := ⟨AC⟩ := ⟨R2⟩ − ⟨R1⟩
- `+23.` ⟨R1⟩ := ⟨AC⟩ := ⟨R1⟩ * ⟨R3⟩; beim BIS ⟨R3⟩ zerstört
- `+24.` ⟨R1⟩ := ⟨AC⟩ := ⟨R1⟩ / ⟨R3⟩; beim BIS ⟨R3⟩ zerstört
- `+27.` ⟨R1⟩ := ⟨AC⟩ := ⟨R1⟩ − ⟨R2⟩; nur im GIS vorhanden

**Eingabebefehle**

Die Konvertierung erfolgt in allen Fällen in die interne Gleitkommadarstellung.

- `+54.` Eingabe einer externen Gleitkommazahl
- `+55.` Eingabe einer Dezimalzahl
- `+56.` Eingabe von externen Gleitkommazahlen im Satz
- `+57.` Eingabe von Dezimalzahlen im Satz

Vor den einzugebenden Zahlen stehen keine Kennzeichen.

**Ausgabebefehle**

Der Inhalt von R1 wird als interne Gleitkommadarstellung aufgefaßt.

- `+34.` Ausgabe von ⟨R1⟩ als externe Gleitkommazahl
- `+35VN.` Ausgabe von ⟨R1⟩ als Dezimalzahl ohne Runden
- `+36VN.` Ausgabe von ⟨R1⟩ als Dezimalzahl mit Runden

V, N gewünschte Anzahl von Dezimalstellen vor bzw. nach dem Komma.

### 5.2 Externbefehle des BIS (BSt 2.5)

Jedem Externbefehl ist ein Maschinenbefehl zugeordnet. Bei der Eingabe mit K₁ = + wird er aus der Liste des Bausteins B 2.5 herausgesucht und abgespeichert (Abschnitt 1.5.2 „K₁ = +, B, D, ZR, /“). Die zugehörigen Unterprogramme stehen in Abschnitt 1.6.2. Wie ein Externbefehl vom Lochstreifen bis zum Funktionsbaustein abläuft, zeigt am Beispiel `+73.` die Datei `Funktionale Nachprogrammierung BIS-Bausteine.md` (selber Ordner), Unterabschnitt „Aufrufkette am Beispiel +73.“. Die Spalte „Zugeordneter Maschinenbefehl“ steht in der Schreibweise der Quelle: Adressteil und Operationsteil, davor gegebenenfalls ein Parameterwort (`q000`, `0„VN“`, `„DVN“`, `„M“`).

Anmerkung (Lesehilfe, nicht Wortlaut der Quelle): Gk bedeutet Gleitkomma, Fk Festkomma; R1, R2 und R3 sind die Register 7773, 7776 und 7774 (Abschnitt 1.5.2.5 „Arbeitszellen des Minimalprogramms“).

**Zweck und Umsetzung.** Ohne Externbefehle müsste der Programmierer die Adressen der benutzten Register (R1 bis R4) und die Ansprungadressen der Standardprogramme kennen. Externbefehle (Pseudobefehle) nehmen ihm das ab. Die Umwandlung in den echten Maschinenbefehl geschieht bei der Eingabe mit K₁ = +: Das Minimalprogramm sucht den Maschinenbefehl zu O₁ O₂ aus der Tabelle heraus, addiert den Parameterteil und speichert das Ergebnis. Im gespeicherten Programm stehen nur die Maschinenbefehle, keine Externbefehle mehr.

**Eingabebild.** `+ O₁ O₂ p₃ p₂ p₁ .` mit höchstens drei Parametern. O₁ und O₂ sind Oktalziffern und müssen immer beide angegeben werden (`+89.` ist kein Externbefehl); bei den Parametern dürfen führende Nullen entfallen.

**Lage der Parameter im Maschinenbefehl.** Jeder Parameter p_i (i = 1, 2, 3) ist eine Dezimalziffer 0 bis 9 und wird als Tetrade abgelegt; die Ziffern 8 und 9 sind zulässig (`+46982.`). Die drei Tetraden belegen die ersten zwölf Dualstellen des Befehlswortes, der Maschinenbefehl steht in z12 bis z32:

```
 z0 … z3   z4 … z7   z8 … z11   z12 … z32
    p₃        p₂        p₁      Maschinenbefehl
```

Bei +15, +16, +25 und +26 gibt es nur den Parameter p₁ = q (0 bis 7); er steht als Triade in z0 bis z2, also als führende Oktalziffer des Wortes (`q000 …`). Mehr Parameter als vorgesehen: die zuerst eingegebenen gehen verloren; bei q ≥ 8 wird der Befehl verfälscht. Als Externbefehl lassen sich nur die Ziffern 0 bis 9 eingeben; Werte über 9 (V, N und M gehen nach Tabelle 37 bis 15) gibt es nur in der internen Darstellung des Befehls, dann ist sie bei der Programmierung zu benutzen.

In der Schreibweise `0„VN“` (und `„DVN“`, `„M“`) ist die führende 0 die Tetrade p₃ = 0, V und N (je 0 bis 15) sind die Tetraden p₂ und p₁. Die Operationsziffern O₁ O₂ wählen den Befehl: O₁ die Gruppe (0 Transporte, 1 und 2 Rechnen, 3 und 4 Ausgabe, 5 und 6 Eingabe, 7 Anwahl), O₂ den Befehl in der Gruppe.

Anmerkung (Lesehilfe, nicht Wortlaut der Quelle; von Hand gerechnet, nicht im Interpreter geprüft): `+4412.` (p₂ = 1, p₁ = 2) ergibt die zwölf Bits 0000 0001 0010, oktal `0022`, gespeichert wird `0022 7557 025`. `+153.` (p₁ = 3) ergibt die führende Oktalziffer 3, gespeichert wird `3000 7542 025`.

**Transporte**

*Tabelle 30*

| Externbefehl | Zugeordneter Maschinenbefehl | Funktion |
|---|---|---|
| `+01.` | `7773 240` | R1 := AC |
| `+02.` | `7776 240` | R2 := AC |
| `+03.` | `7774 240` | R3 := AC |
| `+04.` | `7745 240` | 7745 := AC |

**Rechenbefehle ohne Rückspeicherung**

*Tabelle 31*

| Externbefehl | Zugeordneter Maschinenbefehl | Funktion |
|---|---|---|
| `+11.` | `7552 025` | AC := R1 + Gk R2 |
| `+12.` | `7550 025` | AC := R2 − Gk R1 |
| `+13.` | `7546 025` | AC := R1 × Gk R3 |
| `+14.` | `7544 025` | AC := R1 / Gk R3 |
| `+15q.` | `q000 7542 025` | AC := R1 * Fk R3 * Fk 10^(−q) |
| `+16q.` | `q000 7540 025` | AC := R1 : Fk R3 * Fk 10^(+q) |
| `+17.` | — | AC := R1 − Gk R2; nur im GIS vorhanden |

**Rechenbefehle mit Rückspeicherung**

*Tabelle 32*

| Externbefehl | Zugeordneter Maschinenbefehl | Funktion |
|---|---|---|
| `+21.` | `7553 025` | R1 := AC := R1 + Gk R2 |
| `+22.` | `7551 025` | R1 := AC := R2 − Gk R1 |
| `+23.` | `7547 025` | R1 := AC := R1 × Gk R3 |
| `+24.` | `7545 025` | R1 := AC := R1 / Gk R3 |
| `+25q.` | `q000 7543 025` | R1 := AC := R1 * Fk R3 * Fk 10^(−q) |
| `+26q.` | `q000 7541 025` | R1 := AC := R1 : Fk R3 * Fk 10^(+q) |
| `+27.` | — | R1 := AC := R1 − Gk R2; nur im GIS vorhanden |

Anmerkung (Einordnung, nicht Wortlaut der Quelle): `+17.` und `+27.` stehen in Abschnitt 5.1 unter den Rechenbefehlen, sind aber „nur im GIS vorhanden“ (GIS = GIPS, Kapitel 4). Sie gehören nicht zu den Externbefehlen des BIS; ein zugeordneter Maschinenbefehl ist in der Quelle nicht angegeben (Strich in Tabelle 31 und 32). Beide rechnen R1 − R2 (`+17.` ohne, `+27.` mit Rückspeicherung); `+12.` und `+22.` rechnen dagegen R2 − R1.

**Ausgabebefehle**

*Tabelle 33*

| Externbefehl | Zugeordneter Maschinenbefehl | Funktion |
|---|---|---|
| `+31.` | `0276 025` | Ausgabe R1 in Triaden |
| `+32.` | `0100 025` | Ausgabe Adressenteil R1 in Triaden |
| `+33.` | `0053 025` | Ausgabe Befehlsteil R1 in Triaden |
| `+34.` | `7562 025` | Ausgabe Gk-Zahl in R1 als externe Gk-Zahl |
| `+35VN.` | `0„VN“ 7560 025` | Ausgabe Gk-Zahl in R1 als Dez.-Zahl o. R. |
| `+36VN.` | `0„VN“ 7561 025` | Ausgabe Gk-Zahl in R1 als Dez.-Zahl m. R. |
| `+41.` | `7563 025` | Ausgabe R1 in Triaden mit K₁ = K₂ = 0 und WM = . |
| `+42.` | `7576 025` | \* |
| `+43.` | `7577 025` | \* |
| `+44VN.` | `0„VN“ 7557 025` | Ausgabe Fk-Zahl in R1 (Var. 1) als Dez.-Zahl |
| `+45DVN.` | `„DVN“ 7555 025` | Ausgabe Fk-Zahl in R1 (Var. 2) als Dez.-Zahl o. R. |
| `+46DVN.` | `„DVN“ 7556 025` | Ausgabe Fk-Zahl in R1 (Var. 2) als Dez.-Zahl m. R. |
| `+47DVN.` | `„DVN“ 7554 025` | Ausgabe Tetr.-Darst. in R1 als Dez.-Zahl o. R. |

**Eingabebefehle**

*Tabelle 34*

| Externbefehl | Zugeordneter Maschinenbefehl | Funktion |
|---|---|---|
| `+51.` | `0262 025` | Eingabe eines Wortes mit Kennzeichen |
| `+52.` | `0316 025` | Eingabe einer Adresse |
| `+53.` | `0263 025` | Eingabe eines Programmstücks |
| `+54.` | `7575 025` | Eingabe einer externen Gk-Zahl; Konvertierung in Gk-Zahl |
| `+55.` | `7574 025` | Eingabe einer Dez.-Zahl; Konvertierung in Gk-Zahl |
| `+56.` | `7567 025` | Eingabe von externen Gk-Zahlen; Konvertierung in Gk-Zahlen |
| `+57.` | `7566 025` | Eingabe von Dez.-Zahlen im Satz; Konvertierung in Gk-Zahlen |

**Eingabebefehle**

*Tabelle 35*

| Externbefehl | Zugeordneter Maschinenbefehl | Funktion |
|---|---|---|
| `+61.` | `7573 025` | Eingabe einer Dez.-Zahl (10 Ziffern); Konvertierung in Fk-Zahl |
| `+62.` | `7570 025` | Eingabe einer Dez.-Zahl; Konvertierung in Tetr.-Darst. |
| `+63.` | `7571 025` | Eingabe einer Dez.-Zahl (8 Ziffern); Konvertierung in Fk-Zahl |
| `+64M.` | `„M“ 7572 025` | Eingabe einer Dez.-Zahl (mit Kommainformation); Konvertierung in Fk-Zahl |
| `+65.` | `7565 025` | Eingabe von Dez.-Zahlen im Satz (10 Ziffern); Konvertierung in Fk-Zahlen |
| `+66M.` | `„M“ 7564 025` | Eingabe von Dez.-Zahlen im Satz (mit Kommainformation); Konvertierung in Fk-Zahlen |

**Anwahlbefehle und Schreibmaschinenfunktionen**

*Tabelle 36*

| Externbefehl | Zugeordneter Maschinenbefehl | Funktion |
|---|---|---|
| `+70.` | `4700 030` | Anwahl Kanal 0 |
| `+71.` | `4600 030` | Anwahl Kanal 1 |
| `+72.` | `4500 030` | Anwahl Kanal 2 |
| `+73.` | `2720 030` | Wagenrücklauf mit Zeilenvorschub |
| `+74.` | `1720 030` | Zeilenvorschub |
| `+75.` | `1550 030` | Tabulator |
| `+76.` | `0320 030` | Zwischenraum |

Die Parameter können die folgenden Werte annehmen:

*Tabelle 37*

| Parameter | Werte |
|---|---|
| V, N | 0(1)15 |
| D | 0(1)9 |
| M | 1(1)15 |
| q | 0(1)7 |

Anmerkung (Lesehilfe, nicht Wortlaut der Quelle): „0(1)15“ bedeutet: von 0 bis 15 in Schritten von 1.

Anmerkung (Wortstellen der Parameter; Zusammenfassung aus Tabelle 25 in 1.6.2.2 und „Lage der Parameter im Maschinenbefehl“ am Anfang von 5.2): q steht als Triade auf z₀ z₁ z₂ (nur bei +15, +16, +25, +26). D steht auf z₀ bis z₃ (Tetrade p₃), V auf z₄ bis z₇ (Tetrade p₂), N auf z₈ bis z₁₁ (Tetrade p₁). M steht allein auf z₈ bis z₁₁ (Tetrade p₁); p₃ und p₂ sind 0 (Schreibweise `„M“`).

Anmerkung (Abgleich mit dem BIS-Handbuch, Abschnitt „Externbefehle“, Abb. 7 und Übersichtstabellen; nicht Wortlaut der Quelle von 5.2): Das BIS-Handbuch enthält dieselben Externbefehle mit denselben Maschinenbefehlen und beschreibt Parameter, Tetraden und Triade wie oben. Es weicht an drei Stellen von den Tabellen 30 bis 37 ab; alle drei sind geklärt (Auskunft des Projektinhabers und Anlagen 2 bis 4 sowie Berichtigungszettel zu Seite 70 des Handbuchs, 19.11.2026):

- **+16q. und +26q. (geklärt, Tabellen berichtigt):** Das Handbuch nennt die Festkommadivision mit dem Faktor 10^(+q) (R1 : R3 × 10^q), die Tabellen 31 und 32 hatten 10^(−q). Richtig ist 10^(+q): Berichtigungszettel zu Seite 70 und Anlage 3 des Handbuchs, ebenso der Abschnitt „Festkommamultiplikation, Festkommadivision“ (wiedergegeben in 1.6.2.4: Multiplikation c = a · b · 10^(−p₁), Division c = a : b · 10^(p₁)). Tabellen 22, 31 und 32 sind berichtigt. Bei +15q. und +25q. (10^(−q)) stimmen alle Stellen überein.
- **+12. (geklärt):** Das Handbuch druckt als Maschinenbefehl `7550 250`; das ist ein Druckfehler, richtig ist `7550 025` wie in Tabelle 31 (Auskunft des Projektinhabers, 19.11.2026).
- **+17., +27., +42., +43. (geklärt):** `+42.` und `+43.` stehen in Anlage 3 des Handbuchs mit den Maschinenbefehlen `7576 025` und `7577 025` und mit „\*“ in der Spalte Funktion, wie in Tabelle 33; eine Fußnote zum „\*“ ist in den Seitenbildern nicht abgebildet. `+17.` und `+27.` stehen in Anlage 3 nicht (nur im GIS vorhanden, siehe Tabellen 31 und 32).

Anmerkung (Abgleich mit den Anlagen 2 bis 4 des Handbuchs, Seitenbilder vom 19.11.2026; nicht Wortlaut der Quelle): Anlage 3 „Externbefehle des BIS (BSt 2.5)“ stimmt in allen Externbefehlen, Maschinenbefehlen, Funktionen und Parameterbereichen (V, N 0(1)15; D 0(1)9; M 1(1)15; q 0(1)7) mit den Tabellen 30 bis 37 überein; Anlage 4 (Unterprogramme des BIS, 1. Eingabeunterprogramme) stimmt in Einsprung, Externbefehl und Bausteinnummer mit Tabelle 21 überein. Anlage 2 „Eingabekennzeichen des BIS (Übersicht)“ nennt je Kennzeichen den Baustein: K₁ = 0, 1, 2, ZR und / B 1.1; K₁ = 3, 4, 8 B 2.1; K₁ = 5, 9 B 2.2; K₁ = 6, 7 B 2.3; K₁ = + B 2.5; D 0 bis 2 B 1.1 (Ausgabe als Gleitkommazahl B 4.2, als Festkommazahl B 4.5); D 3 bis 5 B 6.2; D 6 und 7 B 6.1; D 8 B 4.1. Das stimmt mit Tabelle 4 (D-Kennzeichen), der Zuordnung der Anschlusszellen in 1.5.2.5 und Tabelle 26 überein.

Als weiteres Beispiel nennt das Handbuch seinen Abschnitt 9.3 (hier nicht erfasst); die ausführliche Beschreibung der Internbefehle steht dort in den Abschnitten 2.2, 3 und 4 und im Heft „Anleitung zur Programmierung in der Maschinensprache“.

### 5.3 Beispiele

Die Beispiele zu den Externbefehlen und Gleitkommaunterprogrammen stehen hier zusammen. Sie sind mit eigener Nummerierung (Beispiel A bis C) geführt; die Nummern der Quelle (z. B. „Beispiel 1“ in 5.2.1) sind keine Nummern dieses Dokuments. Das Beispiel in 5.1 (Tabelle 29) bleibt bei der Einführung der Externbefehle.

**Beispiel A: Gleitkomma-Externbefehle, z = x² − y**

Auf einem Lochband mögen eine gewisse Anzahl Zahlenpaare (x, y) stehen (Dezimalzahlen). Es soll jeweils z = x² − y gebildet werden. Anhand dieser einfachen Aufgabe werde das Arbeiten mit den Gleitkommaunterprogrammen gezeigt. Die Zahlenpaare des in Leser 2 einzulegenden Lochbandes werden einzeln eingelesen. Über Schreibwerk wird eine Tabelle der x, y und z gedruckt.

*Tabelle 38*

| Nr. | KZ Adr. Op. | AC | R1 | R2 | R3 | Bemerkungen |
|---|---|---|---|---|---|---|
| 0 | `+72.` |  |  |  |  | Anwahl Kanal 2 |
| 1 | `+73.` |  |  |  |  | WRZV |
| 2 | `+55.` | x |  |  |  | E(x) |
| 3 | `+01.` | ″ | x |  |  |  |
| 4 | `+03.` | ″ | ″ |  | x |  |
| 5 | `+34.` | ″ | ″ |  | ″ | A(x) |
| 6 | `+13.` | x² | (zerstört) |  | (zerstört) |  |
| 7 | `+02.` | ″ | ″ | x² | ″ | R2 := x² |
| 10 | `+55.` | y | ″ | ″ | ″ | E(y) |
| 11 | `+01.` | ″ | y | ″ | ″ |  |
| 12 | `+34.` |  | ″ | ″ | ″ | A(y) |
| 13 | `+22.` | x² − y | x² − y | ″ | ″ | R1 := x² − y |
| 14 | `+34.` |  | ″ | ″ | ″ | A(x² − y) |
| 15 | `01 1 000.` |  |  |  |  | Sprung zurück nach Nr. 1 |

Anmerkung (Lesehilfe, nicht Wortlaut der Quelle): Die Tabelle gibt das handschriftlich ausgefüllte Formular der Quelle wieder (die leere Spalte Sp und die weiteren Formularzeilen sind nicht übernommen); die Nummern sind oktal.
„″“ steht für die Wiederholungszeichen der Quelle (Inhalt unverändert gegenüber der Zeile darüber), „(zerstört)“ für die in der Quelle durchgestrichenen Einträge von R1 und R3 nach `+13.` (vgl. 5.1: beim BIS sind R1 und R3 nach der Multiplikation zerstört). Die Externbefehle sind in 5.2 erklärt: `+72.` Anwahl Kanal 2, `+73.` Wagenrücklauf mit Zeilenvorschub, `+55.` Eingabe einer Dezimalzahl (Konvertierung in Gk-Zahl) nach AC, `+01.`/`+02.`/`+03.` Transport von AC nach R1/R2/R3, `+34.` Ausgabe der Gk-Zahl in R1 als externe Gk-Zahl, `+13.` Gk-Multiplikation ohne Rückspeicherung, `+22.` Gk-Subtraktion mit Rückspeicherung (R1 := AC := R2 − R1). Nachvollzogen (von Hand, nicht im Interpreter geprüft): `+13.` bildet AC := R1 × R3 = x · x = x²;
nach `+02.` steht x² in R2; nach `+55.`, `+01.` steht y in R1; `+22.` liefert R2 − R1 = x² − y in AC und R1. Der Befehl `01 1 000.` springt zurück zu Nr. 1 (Pfeil in der Quelle), so daß die Zahlenpaare nacheinander verarbeitet werden.

**Beispiel B: Umwandlung von Polar- in kartesische Koordinaten**

Anmerkung (Fußnote der Quelle zu den Beispielen in 5.2): Bei den nachfolgenden Programmen wurde dem Gesichtspunkt der Verständlichkeit für den Leser weitgehend Rechnung getragen. An einigen Stellen sind noch Änderungen möglich, die zu einer Verkürzung der Programme führen.

Beispiel 1 der Quelle (Abschnitt 5.2.1): In der x-y-Ebene sei ein Punkt P durch seinen Abstand r vom Nullpunkt des Koordinatensystems und durch den Winkel phi (im Bogenmaß), den die Verbindungsstrecke Punkt/Nullpunkt mit der x-Achse bildet, gegeben (Bild 6 der Quelle).

Man stelle ein Maschinenunterprogramm auf, das zu gegebenem (r, phi) die zugehörigen kartesischen Koordinaten (x, y) ermittelt (Programmablaufplan Bild 7 der Quelle). Für die Berechnung von x und y nach

x = r * cos (phi)

y = r * sin (phi)

benutze man ein sin-cos-Unterprogramm, dem der Winkel phi in R1 übergeben werden muß. Das Ergebnis wird im Akkumulator bereitgestellt.

Anmerkung (Lesehilfe, nicht Wortlaut der Quelle): Bild 6 zeigt den Punkt P mit Abstand r vom Nullpunkt, dem Winkel phi zur x-Achse und den Koordinaten x und y. Bild 7 (Programmablaufplan, hier als Tabelle wiedergegeben) hat den Ablauf:

*Tabelle 39*

| Schritt | Inhalt des Programmablaufplans |
|---|---|
| 1 | Beginn B; Eingabegrößen r, phi |
| 2 | Parameter phi; Unterprogramm cos; Ergebnis c |
| 3 | x := r * c |
| 4 | Parameter phi; Unterprogramm sin; Ergebnis s |
| 5 | y := r * s |
| 6 | Ausgabegrößen x, y; Ende E |

**Programm:**

*Tabelle 40*

| Nr. | KZ Adr. Op. | ⟨AC⟩ | Bemerkungen |
|---|---|---|---|
| 0 | `01 5 000.` |  | Sprung über Parameter |
| 1 | `0.` |  | Versorgung r |
| 2 | `0.` |  | Versorgung phi |
| 3 | `0.` |  | Ergebnis x |
| 4 | `0.` |  | Ergebnis y |
| 5 | `01 26 240.` |  | Stellung Rücksprung |
| 6 | `01 2 211.` | phi | x := r * cos(phi) (Nr. 6 bis 15) |
| 7 | `+01.` | ″ |  |
| 10 | `02 025.` | cos(phi) |  |
| 11 | `+01.` | ″ |  |
| 12 | `01 1 211.` | r |  |
| 13 | `+03.` | ″ |  |
| 14 | `+13.` | r * cos |  |
| 15 | `01 3 240.` | ″ |  |
| 16 | `01 2 211.` | phi | y := r * sin(phi) (Nr. 16 bis 25) |
| 17 | `+01.` | ″ |  |
| 20 | `03 025.` | sin(phi) |  |
| 21 | `+01.` | ″ |  |
| 22 | `01 1 211.` | r |  |
| 23 | `+03.` | ″ |  |
| 24 | `+13.` | r * sin |  |
| 25 | `01 4 240.` | ″ |  |
| 26 | `0.` |  | Rücksprung |

**Parameterversorgung:**

- ⟨01 0001⟩ = r, Gleitkommazahl
- ⟨01 0002⟩ = phi, Gleitkommazahl

**Ergebnisübermittlung:**

- ⟨01 0003⟩ = x, Gleitkommazahl
- ⟨01 0004⟩ = y, Gleitkommazahl

**Einsprung:** `01 0000 025.`

**Programmeingabe:**

1. Stellen Hauptleitadresse
2. Stellen 2. Leitadresse = Einsprungadresse cos
3. Stellen 3. Leitadresse = Einsprungadresse sin
4. Eingabe Programm

Anmerkung (Lesehilfe, nicht Wortlaut der Quelle): Die Tabelle gibt das handschriftlich ausgefüllte Formular der Quelle wieder (die leere Spalte Sp und die leere Zeile unter Nr. 26 sind nicht übernommen); die Nummern sind oktal, „″“ steht für die Wiederholungszeichen der Quelle (Inhalt unverändert gegenüber der Zeile darüber). Die Klammern der Quelle um Nr. 6 bis 15 und Nr. 16 bis 25 stehen in der Spalte Bemerkungen.
Nach der Programmeingabe der Quelle bedeutet K₂ = 1 die Hauptleitadresse, K₂ = 2 die 2. Leitadresse (cos) und K₂ = 3 die 3. Leitadresse (sin); `01 2 211.` holt damit ⟨01 0002⟩ = phi nach AC, `02 025.` und `03 025.` rufen cos und sin als Unterprogramme auf (Sprung mit Rückkehrabsicht). Die Zellen Nr. 1 bis 4 sind Platz für r, phi, x und y. Nr. 5 speichert den Inhalt von AC bei Einsprung (Deutung: das Rückkehrwort, vgl. 1.5.2) in Nr. 26, das als Rücksprung abgearbeitet wird.
Von Hand nachvollzogen (nicht im Interpreter geprüft): `+01.` setzt R1 := AC, `+03.` setzt R3 := AC, `+13.` bildet AC := R1 × R3; also steht nach Nr. 14 r * cos(phi) in AC und nach Nr. 15 in Zelle ⟨01 0003⟩, nach Nr. 24 und 25 entsprechend r * sin(phi) in ⟨01 0004⟩. Die Unterprogramme cos und sin selbst sind nicht Teil des Beispiels.

**Beispiel C: Arithmetisches Mittel**

Beispiel 4a der Quelle: Programmablaufplan Bild 10. Der Mittelwert ma = s / n der Zahlen x₁ bis xₙ wird als Maschinenunterprogramm berechnet; die Summe s wird in einer Schleife gebildet.

Anmerkung (Lesehilfe, nicht Wortlaut der Quelle): Bild 10 (Programmablaufplan, hier als Tabelle wiedergegeben) hat den Ablauf:

*Tabelle 41*

| Schritt | Inhalt des Programmablaufplans |
|---|---|
| 1 | Beginn B; Eingabegrößen n, xᵢ (i = 1(1)n) |
| 2 | i := 0; s := 0 |
| 3 | Schleife P: s := s + x(i+1); i := i + 1; Sprung nach P, wenn i < n |
| 4 | sonst (nicht P): ma := s / n |
| 5 | Ausgabegröße ma; Ende E |

**Parameterversorgung:**

- ⟨01 0001⟩ = n, Gleitkommazahl
- ⟨01 0002⟩ = n, Adresseneinheiten
- ⟨01 0003⟩ = ⟩x₁⟨, Adresseneinheiten

**Ergebnisübermittlung:** Beim Rücksprung ist ⟨AC⟩ = ⟨R1⟩ = ma, Gleitkommazahl.

**Einsprung:** `01 0000 025.`

**Programm:**

*Tabelle 42*

| Nr. | KZ Adr. Op. | ⟨AC⟩ | Bemerkungen |
|---|---|---|---|
| 0 | `01 4 000.` |  | Sprung über Parameter |
| 1 | `0.` |  | n, Gk-Zahl |
| 2 | `0.` |  | n, Adr.-Einh. |
| 3 | `0.` |  | ⟩x₁⟨, Adr.-Einh. |
| 4 | `01 25 240.` |  | Stellen Rücksprung |
| 5 | `01 27 241.` | 0 | i := 0 |
| 6 | `+01.` |  | s := 0 |
| 7 | `01 3 211.` | ⟩x₁⟨ | s := s + x(i+1) (Nr. 7 bis 13) |
| 10 | `01 027 210.` | ⟩x(i+1)⟨ |  |
| 11 | `00 251.` | x(i+1) |  |
| 12 | `+02.` |  |  |
| 13 | `+21.` | s + x(i+1) |  |
| 14 | `01 27 211.` | i | i := i + 1 (Nr. 14 bis 16) |
| 15 | `01 26 210.` | i + 1 |  |
| 16 | `01 27 240.` |  |  |
| 17 | `01 2 330.` |  | P{i < n} (Nr. 17 bis 21) |
| 20 | `01 22 150.` |  |  |
| 21 | `01 7 000.` |  |  |
| 22 | `01 1 211.` | n | ma := s / n (Nr. 22 bis 24) |
| 23 | `+03.` |  |  |
| 24 | `+24.` |  |  |
| 25 | `0.` |  | Rücksprung |
| 26 | `00 1 000.` |  | 1 Adresseneinheit |
| 27 | `0.` |  | Arbeitszelle i |

Anmerkung (Lesehilfe, nicht Wortlaut der Quelle): Die Tabelle gibt das handschriftlich ausgefüllte Formular der Quelle wieder (die leere Spalte Sp, die leeren Zeilen und die Nummern 0 und 1 nach Nr. 27 sind nicht übernommen); die Nummern sind oktal.
Die durchgestrichene Null der Handschrift ist als 0 gelesen.
Die geschweiften Klammern der Quelle um Nr. 7 bis 13, 14 bis 16, 17 bis 21 und 22 bis 24 stehen in der Spalte Bemerkungen; die Pfeile der Quelle zeigen, daß Nr. 21 (`01 7 000.`) zurück nach Nr. 7 springt und Nr. 20 (`01 22 150.`) nach Nr. 22. „⟩x₁⟨“ und „⟩x(i+1)⟨“ sind in der Quelle so geschrieben; gemeint ist (Deutung) die Adresse von x₁ bzw. von x(i+1) in Adresseneinheiten, die in Nr. 10 durch Addition von i (Zelle 27) gebildet wird.
Die Zelle 26 enthält die Konstante 1 Adresseneinheit, die Zelle 27 die Arbeitszelle i. Nr. 4 legt (wie in Beispiel B) das Rückkehrwort in Zelle 25 ab. Von Hand nachvollzogen anhand der Bemerkungen und der Spalte AC (nicht im Interpreter geprüft; die Operationscodes 150, 251 und 330 sind nicht gegen die Befehlsliste gedeutet): `+02.` und `+21.` bilden R2 := AC und R1 := AC := R1 + R2, also s := s + x(i+1); nach `+03.` steht n in R3, `+24.` liefert R1 := AC := R1 / R3 = s / n.
