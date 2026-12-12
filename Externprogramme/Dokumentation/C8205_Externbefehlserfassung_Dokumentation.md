# Externbefehlserfassung (BIS) – Beschreibung

Version: 0.01-063

Stand: 23.11.2026 · Status: **Skript 0.01-012 geschrieben und getestet** (`Externprogramme/Scripte/externbefehlspruefung.py`); Erfassungsprogramm 0.01-002 (`externbefehlserfassung.py`, Abschnitt 11)

Die **Externbefehlserfassung** besteht aus zwei Python-Programmen: der **Externbefehlspruefung** (Skript ohne Fenster, Abschnitte 3 bis 10) und
dem Fenster-Editor **Externbefehlserfassung** (Abschnitt 11). Die Prüfung prüft und gibt Externbefehle des BIS aus, und zwar im
R300-Code als Lochstreifen im BIS-Objektcodeformat (Eingabe mit Kennzeichen, Format des BIS-Minimalprogramms).

Die Abschnitte 1 bis 3 und 4.1 (mit den Berichtigungen vom 19.11.2026) sowie die Antworten auf die Fragen 1 und 2 (Abschnitt 8) sind die Festlegungen des Projektinhabers. Alles, was dieses Dokument darüber hinaus
liest, ableitet oder vorschlägt, steht im Abschnitt 4.2 und in den Tabellen von Abschnitt 5 als **Lesart**; offene Fragen
sammelt Abschnitt 8.

## 1 Zweck

Das Programm arbeitet analog zum Assembler `c82ass`: Es liest eine Textdatei (Quellprogramm), prüft sie und schreibt
einen binär codierten R300-Lochstreifen, den das BIS-Minimalprogramm (Ansprung 0262, „Eingabe mit Kennzeichen“) einlesen
kann. Das Format der Ausgabe ist dasselbe wie die `.obj`-Datei des Assemblers (Assemblerdokumentation 3.1 und 6.2,
„K1K2-ladefähiger Objektcode“).

## 2 Ordnerstruktur

```
Externprogramme/
    Dokumentation/     diese Beschreibung
    Projekte/          je Projekt ein Ordner <name>/ mit <name>.ext (Quellprogramm), <name>.soll (von Hand hergeleiteter
                       Bandtext), <name>.png (Vorlage, falls vorhanden) und den erzeugten <name>.obj und <name>.lst
    Scripte/           externbefehlspruefung.py (das Programm), test_externbefehlspruefung.py (Tests),
                       externbefehlserfassung.py (Fenster-Editor, Abschnitt 11), test_externbefehlserfassung.py (Tests),
                       testdaten/ (.obj des Assemblers als Vergleich)
```

## 3 Aufruf

Die Aufrufparameter entsprechen denen des Assemblers:

| Parameter | Bedeutung |
|---|---|
| `-p <Projektpfad>` | Projektverzeichnis; dort liegt das Quellprogramm, dorthin kommen die Ausgabedateien |
| `-s <Quellprogramm>` | Datei mit den BIS-Externbefehlen (im Projektverzeichnis) |

Lesart (in Anlehnung an `c82ass`):

| Punkt | Vorschlag |
|---|---|
| Endung des Quellprogramms | `.ext` (auch `.ebf` wird noch gefunden); darf bei `-s` entfallen |
| `-p` relativ | zuerst relativ zum aktuellen Verzeichnis, sonst relativ zu `Externprogramme/Projekte/` |
| Ausgabe | `<name>.obj` (R300-Lochstreifen, Abschnitt 6) und `<name>.lst` (Listing mit Prüfmeldungen) im Projektverzeichnis |
| Rückgabecode | 0 fehlerfrei (Warnungen erlaubt) · 16 Fehler im Quellprogramm · 2 Aufruf oder Datei falsch |
| Bei einem Fehler | keine `.obj`-Datei; eine ältere wird gelöscht (wie beim Assembler: eine unvollständige Datei könnte sonst versehentlich geladen werden) |

### 3a Aufruf über `externbefehl.sh`

`Bausteininterpretiersystem BIS/Scripte/externbefehl.sh` startet die Externbefehlserfassung von überall (kopierbar oder linkbar, z. B. nach `~/bin/ebf`;
den Projektstamm mit `Externprogramme/Scripte/` findet es selbst). Es ruft je nach Schalter den Fenster-Editor (Abschnitt 11) oder die Prüfung (Abschnitt 10) auf.

| Aufruf | Wirkung |
|---|---|
| `externbefehl.sh -p <Projekt> -s <Quelle>` | Fenster-Editor mit dem Quellprogramm (`-e`, `--erfassen`, Vorgabe) |
| `externbefehl.sh -p <Projekt> -s <Quelle> -c` (auch `--pruefen`, `--COMPILE`) | **kein Fenster**: `externbefehlspruefung.py` prüft und schreibt `<Quelle>.obj` und `<Quelle>.lst` in den Projektordner |
| `externbefehl.sh <Projekt> [<Quelle>]` | freie Argumente (erstes = Projekt, zweites = Quelle); `<Projekt>` darf auch der Pfad einer `.ext`-, `.obj`-, `.lst`- oder `.soll`-Datei sein, dann entfällt `<Quelle>` |
| `externbefehl.sh -h` | Hilfe (der Kommentarkopf des Skripts) |

Schalter und Optionen dürfen in beliebiger Reihenfolge stehen. `<Projekt>` ist ein Projektname (Ordner unter `Externprogramme/Projekte/`) oder ein Pfad zu einem
Projektordner; `<Quelle>` darf ohne Endung `.ext` stehen. Rückgabecode wie bei der Prüfung (0, 16, 2). Beispiel (die Ausgabe ist die der Prüfung):

```
externbefehl.sh -p ./Externprogramme/Projekte/schulungsbeispiel11 -s schulungsbeispiel11.ext -c
0 Fehler, 0 Warnungen · schulungsbeispiel11.obj geschrieben (211 Zeichen)
```

### 3b Aufruf unter Windows (`externbefehl.bat`) und Python-Starter (`externbefehl.py`)

`Bausteininterpretiersystem BIS/Scripte/externbefehl.py` enthält die Logik von `externbefehl.sh` in Python und läuft unter Linux, macOS und Windows mit denselben Aufrufen, Schaltern und Rückgabecodes wie in Abschnitt 3a (z. B. `python externbefehl.py -c <Projekt>`). Unter Windows startet `externbefehl.bat` es (Python: Umgebungsvariable `PYTHON`, sonst `py -3`, sonst `python`), z. B. `externbefehl.bat -p <Projekt> -s <Quelle> -c`. Unterschied zur `.sh`: Der Starter sucht den Projektstamm zuerst aufwärts vom eigenen Ort (die Suche „über den eigenen Ort“ der `.sh` greift nur eine Ebene über ihrem Ordner); er findet ihn daher auch, wenn er mit einem Projektnamen aus einem fremden Verzeichnis aufgerufen wird. Die Programme `externbefehlserfassung.py` und `externbefehlspruefung.py` selbst sind vom Betriebssystem unabhängig (Kodierung UTF-8, Zeilenende LF in `.obj`, `.lst` und `.ext`, Pfade mit `os.path`).

Prüfstand: `externbefehl.py` gegen `externbefehl.sh` mit 15 Aufrufen unter Linux verglichen (gebildete Argumente, Meldungen und Rückgabecode gleich); `externbefehl.bat` ist unter Windows noch nicht geprüft.

## 4 Aufbau der Datei mit BIS-Externbefehlen

### 4.1 Definition des Inhabers (Wortlaut)

Der Text ist so übernommen, wie der Inhaber ihn geliefert hat, auch mit seinen Schreibfehlern (fehlende spitze Klammern,
doppeltes `|`). Das `|` in der ersten Zeile steht für das Zeilenende. Berichtigt hat der Inhaber am 19.11.2026 die Zeile
„bei 4“ (das `e` entfällt) und die Regel `e`; die Berichtigungen und Antworten stehen unter dem Block.

```
<zeile>[| <zeile> ... ]
<ziffer>         ::= 0 1 2 3 4 5 6 7 8 9
<oktalziffer>    ::= 0 1 2 3 4 5 6 7
<zahl>           ::= ziffer>[ ... <ziffer>]
zeile            ::= <zeilennummer><zeilenrest> | <kommentar>
kommentar        ::= beliebiger Text in ascii-Zeichen (deutsch) bis Zeilenende, max. 255 Zeichen
<trennzeichen    ::= <leerzeichen>|<tabulator>[<leerzeichen>|<tabulator> [ ... ]]
zeilennummer     ::= <oktalziffer>[<oktalziffer>[<oktalziffer>[<oktalziffer>]]]<trennzeichen>
zeilenrest       ::= 0. |
                     0<kz2><trennzeichen><befehlsteil><befehlsabschluss>[<trennzeichen>][<trennzeichen>;<kommentar>] |
                     <kennzeichenteil>[<trennzeichen><befehlsteil>|<befehlsabschluss>[<trennzeichen>][<trennzeichen>;<kommentar>]
kennzeichenteil  ::= <kz1>[<kz2>]
kz2              ::= <ziffer>
kz1              ::= +|3|4|5|6|7|20
befehlsabschluss ::= .
befehlsteil      ::= kennzeichenabhängige Folgen von <ziffer> | <trennzeichen> | , | -
                     bei 0<kz2>:   <adresse>[<trennzeichen>]<operationsteil>
                     bei +     :   <BIS-Externbefehl>
                     bei 3     :   [-][<trennzeichen]<zahl>[,<zahl>]
                     bei 4     :   [-][<trennzeichen]<zahl>[.[<trennzeichen][-][<trennzeichen][<trennzeichen]<zahl>]
                     bei 5     :   [-]<zahl>
                     bei 6     :   <zahl>
                     bei 7     :   [-]<zahl>
operationsteil   ::= <oktalziffer><oktalziffer><oktalziffer>   gemäß Einzelbefehlsliste
e                ::= 0..32
BIS-Externbefehl ::= <oktalziffer><oktalziffer>[ ... <oktalziffer> ]          gemäß Tabelle der BIS-Externbefehle
```

Berichtigungen und Antworten des Inhabers (19.11.2026):

- **Kennzeichen 4:** Das `e` entfällt; es sollte nur zeigen, dass die Folgeziffern der Exponent sind. Der Exponent ist die
  `<zahl>` nach dem Mantissenpunkt, davor darf ein `-` stehen; sein Wert liegt zwischen 0 und 32 (`e ::= 0..32`).
- **Dezimalzeichen (Berichtigung des Inhabers, 19.11.2026):** Die Kennzeicheneingabe des BIS lässt bei Kennzeichen 4 **kein Komma** zu. Mantisse und
  Exponent sind durch den Punkt (Mantissenschlusszeichen) getrennt: `4 1.1.` ist Mantisse 1, Exponent 1 (nicht `4 1,1.`). Die Grafiken
  (Vorlagen) zeigen das richtig, und die `.ext` übernimmt es unverändert. Das Komma gibt es nur bei Kennzeichen 3 (`3 1,57.`). Das Skript weist
  `4 1,1.` als Fehler zurück (Test `test_kz4`).
- **Ziffern in Gruppen (Annahme aus Schulungsbeispiel 6):** Die Vorlage schreibt Datenworte in Vierergruppen, z. B. `00 3777 7777 777.` und
  `00 4000 0000 0.`. Bei Kennzeichen 0 gliedern Trennzeichen nur die Ziffern: bei mehr als zwei Teilen müssen alle Teile außer dem letzten genau
  4 Ziffern haben, der letzte 1 bis 4; die Ziffern werden zusammengesetzt und wie die verkürzte Darstellung behandelt (1 bis 11 Ziffern, links mit
  Nullen auf 11 aufgefüllt, die letzten 3 sind der Operationsteil). Band: `0037777777777.` und `00400000000.`. Zweite zulässige Gruppierung (Schulungsbeispiel 45, Zeile 0043 `00 222 7561 025.`):
  genau drei Teile **Rest | Adresse | Operationsteil** mit Rest 1 bis 4 Ziffern, Adresse genau 4, Operationsteil genau 3 Ziffern (Skript 0.01-011);
  Band `002227561025.` (Rest `222` = Parameter V = 9, N = 2 des Druckbefehls zum UP 7561, Annahme nach dem Text der Vorlage „9 Stellen vor, 2 Stellen nach dem Komma“).
  Andere Gruppierungen (`01 1 2 3.`) bleiben ein Fehler.
- **Kennzeichen:** Es gelten nur die der Definition (`0` mit K2, `+`, `3`, `4`, `5`, `6`, `7`, `20`).
- **Externbefehl:** Die Operationsziffern O1 O2 sind Oktalziffern (0 bis 7). Die Parameter p_i dahinter sind Dezimalziffern 0 bis 9 (je Parameter eine
  Tetrade, BIS-Handbuch „Externbefehle“, Abb. 7); nur bei `+15`, `+16`, `+25`, `+26` ist der eine Parameter q eine Triade und darf nur 0 bis 7 sein
  (8 oder 9 würde ihn verfälschen). Beispiele der Schulung: `+46982.` (D V N = 9, 8, 2), `+46780.`.
- **Parameter der Externbefehle:** Je Parameterbuchstabe (q, V, N, D, M) ein 4-Bit-Feld, also eine Ziffer (Grafik der Originaldoku: D = z0 bis z3,
  V = z4 bis z7, N = z8 bis z11). Das Skript prüft Anzahl der Ziffern, den Wertebereich je Buchstabe (Tabelle 37) und bei der Fk-Ausgabe die Beziehung
  von D, V und N (Abschnitt 7). Nicht geprüft wird die Lage des Parameters M im Befehlswort. **Lage von M:** M steht allein auf der Tetrade p₁, also auf z8 bis z11 wie N (p₃ und p₂ sind 0); Rechnung und Beispielwort `+643.` = `0003 7572 025` in `Assembler/Dokumentation/C8205_BIS_Bausteinmakros_Uebersicht.md`, Abschnitt 5; BIS-Dokumentation: Anmerkung „Wortstellen der Parameter“ unter Tabelle 37.
- **BIS-Tabelle:** Das `*` bei `+42.` und `+43.` ist ein Fehler der Tabelle und entfällt.

Zusätzliche Regeln des Inhabers (19.11.2026, mit der Beispielgrafik „Schulungsbeispiel 3“, Abschnitt 9):

- **Kommentar ohne Semikolon:** In den Beispielen steht rechts neben der Definition die Spalte `<AC>` (Akkumulatorinhalt) und dann
  die Spalte „Bemerkungen“, meist ohne `;`. Ein Kommentar im rechten Teil einer Zeile gilt auch ohne `;` als erkannt, wenn der linke Teil
  eine gültige, mit `.` abgeschlossene Definition ergibt, danach genügend Freiraum folgt und der Text unter der Spalte `<AC>` steht.
- **Verkürzte Darstellung:** Verkürzte Darstellungen, die mit dem `<befehlsabschluss>` abgeschlossen sind, gelten als links mit Nullen
  auf höchstens 11 Oktalziffern aufgefüllt. Bei Externbefehlen gilt je Parameterbuchstabe **eine Ziffer** (ein 4-Bit-Feld); führende Nullen
  dürfen entfallen (`+3612.` ist `+36` mit V = 1, N = 2).

**Regeln für die Erfassung von Externbefehlen in Beispielprogrammen** (Stand 19.11.2026, gelten für jedes neue Schulungsbeispiel):

1. **Schreibweise:** `+`, dann die zwei Oktalziffern des Externbefehls, dann unmittelbar die Parameterziffern, dann der Punkt, genau wie in der Vorlage gedruckt (`+46982.`, `+3612.`, `+643.`). Ein Leerzeichen hinter dem `+` (wie im Druck `+ 643.`) ist erlaubt, innerhalb der Ziffern keines. Nichts auffüllen, nichts ergänzen.
2. **Parameter:** je Parameterbuchstabe **eine Ziffer** (4-Bit-Feld, Grafik der Originaldoku: D = z0 bis z3, V = z4 bis z7, N = z8 bis z11), **rechtsbündig**: die letzte Ziffer ist der letzte Buchstabe, links fehlende Buchstaben sind 0. Höchstens 3 Ziffern, mindestens 1; nur bei `+15q.`, `+16q.`, `+25q.`, `+26q.` darf `q = 0` ganz entfallen (`+15.`, Schulungsbeispiel 46: „Korrekturfaktor p₁ gleich Null“). `+3612.` ist V = 1, N = 2 (nicht V = 12).
3. **Wertebereich als Externbefehl:** D, V, N je 0 bis 9; M 1 bis 9; q 0 bis 7. Größere Werte (bis 15) gibt es nur intern, nie als Externbefehl.
4. **Fk-Ausgabe:** bei `+44VN.` gilt V + N ≤ 10, bei `+45DVN.`, `+46DVN.`, `+47DVN.` gilt V + N ≤ D + 1 (Abschnitt 7).
5. **Nicht erfassen:** `+17.` und `+27.` (nur GIS); `+42.` und `+43.` stehen ohne Parameter, das `*` der Tabelle entfällt. Ein Externbefehl mit Parametern braucht mindestens eine Parameterziffer, außer `q = 0` bei `+15.`, `+16.`, `+25.`, `+26.`.
6. **Nach dem Erfassen:** Skript laufen lassen, im Listing (`.lst`) die Zeilen „Parameter der Externbefehle“ mit der Vorlage vergleichen (D, V, N, M, q wie gedruckt zerlegt, Bemerkung der Vorlage als Gegenprobe, z. B. `+267.` bei „· 10^7“ ist q = 7); der Bandtext wird von Hand gegen die Vorlage hergeleitet (`.soll`).

### 4.2 Lesart

Die Lesart ist so gewählt, dass sie die Definition 4.1 nicht einschränkt, wo diese eindeutig ist, und wo sie es nicht ist,
dem Ausdruck der Beispielprogramme folgt. Dessen Spalten sind: Zeilennummer, Kennzeichen K1K2, Adreßteil, Operationsteil mit Punkt (die
Wortmarke schließt das Wort ab), Akkumulatorinhalt `<AC>` und Bemerkung. `<AC>` und Bemerkung sind nur Erläuterung und gehen nicht auf das Band.
Der Ausdruck ist kein Speicherabzug: Die Zelle liegt erst nach dem Laden fest (Zeilennummer unten, Kennzeichen K1K2 in BIS 1.5.2, Tabelle 3).
Was daran Annahme ist, steht in Abschnitt 8.

**Zeilen.** Eine Zeile ist eine Befehlszeile, eine Kommentarzeile oder leer.

- Eine **Befehlszeile** beginnt mit der Zeilennummer (1 bis 4 Oktalziffern), dann mindestens ein Leerzeichen oder
  Tabulator, dann das Kennzeichen und der Befehlsteil. Erkannt wird sie daran, dass auf die Zeilennummer ein Trennzeichen
  und danach eine Ziffer oder `+` folgt. Ist sie erkannt, gilt die Grammatik streng: ein Fehler darin ist ein Fehler und
  wird nicht als Kommentar gelesen.
- Jede andere nicht leere Zeile ist ein **Kommentar** (höchstens 255 Zeichen). Beginnt eine solche Zeile mit einer Ziffer,
  meldet das Programm eine Warnung, damit ein Tippfehler in der Zeilennummer (etwa `0O12`) nicht stumm zum Kommentar wird.
- Nach der Wortmarke `.` darf Leerraum folgen und danach ein Zeilenkommentar `;` (das `;` steht nach einem Trennzeichen).
  **Ohne `;`** gilt als Kommentar, was nach einer Wortmarke folgt, die eine gültige Definition abschließt, wenn davor mindestens
  4 Leerzeichen oder Tabulatoren stehen (Annahme, Abschnitt 8) und, falls vorher eine Kopfzeile mit `<AC>` kam (`; <AC>   Bemerkungen`),
  der Text in oder rechts von der Spalte dieser Kopfzeile beginnt (bei `; <AC>` zählt die Spalte des `;`). Bei weniger Freiraum
  gehört der Rest zur Definition (so bleibt `4 5. - 7.` ein Befehl) oder ist ein Fehler. Eine Zeile mit Kommentar ohne `;`
  steht nur dort, wo die Wortmarke eine gültige Definition abschließt: `+99.      x` bleibt ein Fehler.

**Zeilennummer.** Sie ist die relative Adresse der Zelle, wie die erste Spalte des Ausdrucks: die Zelle liegt
nach dem Laden bei Hauptleitadresse + Zeilennummer. Sie zählt mit jedem Wort, das gespeichert wird, um eins weiter;
eine Zeile mit Kennzeichen `20` setzt sie neu und speichert nichts. Weicht eine Zeilennummer von der laufenden
Relativadresse ab, ist das eine Warnung, kein Fehler (Antwort des Inhabers, Abschnitt 8, Frage 1). Die Zeile mit Kennzeichen `20` speichert nichts und wird nicht gegen die Relativadresse geprüft.

**Kennzeichen.** `0` + `kz2`, `+`, `3`, `4`, `5`, `6`, `7` und `20`. Andere Kennzeichen (1, 21 bis 29, 8, 9, B, D, ZR, `/`)
kommen in der Definition nicht vor und sind ein Fehler. Das Eingabe-Ende `/` hängt das Programm selbst an das Band an.

**Trennzeichen** (Leerzeichen, Tabulator) gliedern nur die Quelle. Sie stehen **nie** auf dem Band: Das Zeichen
Zwischenraum ZR löscht beim BIS-Minimalprogramm das gerade gelesene Wort (BIS-Dokumentation 1.5.2, Tabelle 2).

## 5 Kennzeichen, Prüfung und Ausgabe

Die Spalte „Band“ zeigt den Text, der als Lochstreifen ausgegeben wird (Abschnitt 6). Zahlenbereiche stammen aus der
BIS-Dokumentation 1.5.2 („K1 = 3 bis 9“).

| Kennzeichen | Form in der Quelle (nach der Zeilennummer) | Prüfung | Band |
|---|---|---|---|
| `0.` | `0.` | – (freie Zelle, Nullwort) | `0.` |
| `0 K2` | `0K2 <adresse> <op>.` | K2 = 0 bis 9; Adresse 1 bis 8 Oktalziffern; Operationsteil genau 3 Oktalziffern (alle 512 Codes 000 bis 777 sind belegt); ohne Trennzeichen zwischen Adresse und Operationsteil sind es 1 bis 11 Ziffern, links mit Nullen auf 11 aufgefüllt (verkürzte Darstellung); die letzten 3 sind der Operationsteil | `0 K2 aaaa ooo .` ohne Leerzeichen; die Adresse wird bis auf 4 Stellen mit Nullen aufgefüllt (wie beim Assembler: `010007000.`) |
| `20` | `20 <adresse>.` | Adresse 1 bis 8 Oktalziffern; speichert nichts, setzt die Relativadresse | `20 aaaa .` ohne Leerzeichen |
| `+` | `+<extern>.` | die ersten zwei Ziffern (O1 O2, Oktalziffern) müssen ein Externbefehl aus Abschnitt 7 sein; die Parameterziffern danach sind Ziffern 0 bis 9, bei `+15`, `+16`, `+25`, `+26` nur 0 bis 7; danach je Parameterbuchstabe **eine Ziffer** (4-Bit-Feld), also höchstens 3 Parameterziffern; führende Nullen dürfen entfallen, mindestens 1 Ziffer (Abschnitt 8, Frage 2); die Parameterwerte werden je Buchstabe gegen den Bereich der Tabelle 37 geprüft (Abschnitt 7) | `+ O1 O2 p… .` |
| `3` | `3 [-] z[,z].` | Ziffern; höchstens 8 Ziffern ab der ersten von Null verschiedenen; ganzer Teil höchstens 8 Stellen; bei \|z\| < 1 höchstens 8 Nullen nach dem Komma; Null als `3 0.` | `3 [-] z[,z] .` |
| `4` | `4 [-] z [. [-] z].` | Mantisse höchstens 8 Ziffern, erste Ziffer nicht 0 (Ausnahme: Null als `4 0.`); Exponent (die Zahl nach dem Mantissenpunkt) 0 bis 32 | `4 [-] mantisse . [-] exponent .` (Null: `4 0 .`) |
| `5` | `5 [-] z.` | höchstens 10 Ziffern, Betrag höchstens 2 147 483 647 | `5 [-] z .` |
| `6` | `6 z.` | nur ganze positive Zahl, höchstens 8 Ziffern | `6 z .` |
| `7` | `7 [-] z.` | höchstens 8 Ziffern | `7 [-] z .` |

Für `5`, `6` und `7` kennt die Definition kein Komma; die BIS-Eingabe überliest eines, das Programm weist es ab.

## 6 Ausgabe: der Lochstreifen

Das Format ist das der `.obj`-Datei des Assemblers (Assemblerdokumentation 3.1, 6.2; Probe an einer vom Assembler erzeugten
Datei):

- binär codierter R300-Lochstreifen, **je Zeichen eine Zeile aus acht Ziffern 0 und 1** in der Spurfolge `w v u p 8 4 2 1`
  (1 = gelocht), ungerade Lochzahl, Zeilenende `\n`; Kodetabelle 1, Lage Klbuch (alle hier vorkommenden Zeichen stehen
  in der Lage Klbuch, es gibt keine Umschaltung),
- der Text der Wörter folgt **ohne Leerzeichen und ohne Zeilenende** unmittelbar aufeinander (SatzMarke/WRZL würde das
  Minimalprogramm als zusätzliches Wort 0 speichern),
- das **letzte Zeichen ist `/`** (Eingabe-Ende),
- die Datei kann unmittelbar in den Ordner des Lochbandlesers gelegt werden; zurück in Text wandelt
  `Hilfsprogramme/c8205_lochstreifen_umwandlung.py` mit `--IN-TXT`.

Geprüft ist das für alle Projekte durch den Test `test_alle_projekte_obj_ist_reines_band` (Scripte/test_externbefehlspruefung.py): Die
geschriebene `.obj` wird zurückgewandelt und enthält nur Ziffern, `+`, `-`, `,`, `.` und ein einziges `/` am Ende; jedes Wort endet mit `.`; keine
Zeilennummer, kein Trennzeichen, kein Zeilenende (WRZL), kein `;` und kein Kommentar; der Bandtext ist gleich dem von Hand geleiteten `.soll`.

Laden im Simulator: Wie das BIS-Minimalprogramm eine `.obj` mit Kennzeichen liest, zeigt `testscripte/bis_band_laden_und_starten.sh`; das Setzen
und Addieren der 2. Leitadresse (K1 = 2 mit K2 = 1 bis 9) prüfen die Tests `Assembler/Claude/BIS-Minimalprogramm/BIS-Minimalprogramm_kz_*.test`. Der Lauf eines von der
Externbefehlspruefung erzeugten Bandes im Simulator ist noch nicht getestet; der Betriebsablauf von der `.ext` bis zum Lauf steht in Abschnitt 6a.

Lochbilder der Zeichen (Auswahl): `+` 00100000 · `.` 00111011 · `/` 01100001 · Ziffern `0` 00010000, `1` 00000001,
`7` 00000111.

## 6a Vom `.ext` zum Lauf: Bausteine, Band, Leitadressen, Start

Dieser Abschnitt beschreibt den Betriebsablauf eines Programms mit Externbefehlen am Beispiel `schulungsbeispiel11` (Nullstellen, Abschnitt 9).
Die Reihenfolge stammt vom Projektinhaber (23.11.2026); das Laden der UP und die Leitadressen 2 und 3 (Schritte 4 bis 7) hat der Inhaber am 23.11.2026 ergänzt; die Reihenfolge ist an Anhang B geprüft.
**Der Ablauf ist noch nicht im Simulator gelaufen**: B 2.5 und die Funktionsbausteine liegen erst als Vorlagen vor (Funktionale Nachprogrammierung BIS-Bausteine, „Vorlagen“).

**Welche Bausteine das Programm braucht.** Das Band von `schulungsbeispiel11` enthält die Externbefehle `+01.`, `+02.`, `+03.` (B 2.5 allein: Transport des AC nach R1, R2, R3),
`+55.` (Eingabe einer externen Gleitkommazahl, B 2.1), `+12.` (Gk-Subtraktion, B 5.1) und `+24.` (Gk-Division mit Rückspeicherung, B 5.3). Geladen sein müssen also
B 2.5, B 2.1, B 5.1 und B 5.3. Die Zuordnung Externbefehl → Baustein steht in Tabelle 001 der „Funktionalen Nachprogrammierung BIS-Bausteine“; bei einem anderen Programm
entscheiden dessen Externbefehle, ob die Gleitkommabausteine, die Festkommabausteine (B 5.4, B 5.5, B 4.4, B 4.5) oder beide dazugehören.

**Reihenfolge.**

| Schritt | Eingabe | Wirkung |
|---|---|---|
| 1 | Rechner vorbereiten: KEP laden, mit dem KEP das BIS-Minimalprogramm (B 1.1) laden | das BIS liest danach Wörter mit Kennzeichen (Anhang B; BIS-Dokumentation 1.5.1 und 1.5.2.3) |
| 2 | mit dem Minimalprogramm B 2.5 laden, dann je nach Programm die Funktionsbausteine (hier B 2.1, B 5.1, B 5.3) | B 2.5 belegt die Anschlusszelle 0220 (K₁ = `+`); jeder Funktionsbaustein trägt beim Laden seine Ansprungzellen 7540 bis 7575 (`075xy`) ein (Wort `aaaa 025`) |
| 3 | `externbefehl.sh -p ./Externprogramme/Projekte/schulungsbeispiel11 -s schulungsbeispiel11.ext -c` (Abschnitt 3a) | schreibt `schulungsbeispiel11.obj` (211 Zeichen) und `.lst` in den Projektordner; die `.obj` kommt in den Ordner des Lochbandlesers 1 (GRAFIK: `virtuelle_Geraete/Leser1/`, TEST-Interpreter: `Test-virtuelleGeraete/Leser1/`) |
| 4 | `214000.  224000.` (Tastatur), Taste **K1**, Lochstreifen UP f(x), Taste **K0** | Hauptleitadresse 4000 für das UP (liegt ab 4000) und 2. Leitadresse := 4000 (der Aufruf `02 0 025.` des Programms führt dorthin); danach Kanal Leser 1, das UP wird gelesen, K0 wählt die Tastatur wieder an |
| 5 | `215000.  235000.` (Tastatur), Taste **K1**, Lochstreifen UP f′(x), Taste **K0** | ebenso: UP f′(x) ab 5000, 3. Leitadresse := 5000 (Aufruf `03 0 025.`) |
| 6 | `213000.` (Tastatur), Taste **K1**, Lochstreifen `schulungsbeispiel11.obj`, Taste **K0** | Hauptleitadresse 3000: das Programm wird ab 3000 abgelegt; Wörter mit K₂ = 1 werden um 3000, Wörter mit K₂ = 2 und 3 um 4000 und 5000 verschoben |
| 7 | `103000000.` (Sofortbefehl, K₁ = 1, K₂ = 0: absolute Adresse 3000, Operationsteil 000) | Sprung nach 3000, das Programm läuft; im Beispiel endet es mit Stopp (Zelle 0030, relativ) |

**Reihenfolge der Schritte 4 bis 6.** Das Programm (Schritt 6) muss **nach** dem Setzen der Leitadressen 2 und 3 geladen werden (die UP-Bänder selbst dürfen auch danach kommen, Variante B): Das BIS rechnet die Leitadresse beim Laden in jedes Wort mit K₂ = 2 oder 3 ein (Anhang B, „Laden einer `.obj`“, Tabelle „Verarbeitung je Wort“). Würde das Programm zuerst geladen, wäre LA2 = LA3 = 0
(auf leerer Trommel ohne Anfangswert), und die Aufrufe `02 0 025.` und `03 0 025.` gingen nach 0000 + 0. **Variante B** (Inhaber, 23.11.2026): alle Leitadressen zuerst, das Programm vor den UP:

```
213000.  224000.  235000.
K1   <Lochstreifen schulungsbeispiel11.obj>   K0
214000.  224000.
K1   <Lochstreifen UP f(x)>   K0
215000.  235000.
K1   <Lochstreifen UP f'(x)>  K0
103000000.
```

Hier stehen LA2 = 4000 und LA3 = 5000 schon vor dem Programmband; die Wiederholung `224000.` und `235000.` bei den UP-Bändern ist unschädlich. Die Hauptleitadresse (`21aaaa.`) ändert sich dabei je Band.
Die Bausteine (Schritt 2) müssen vor dem Band geladen sein, weil B 2.5 den
Maschinenbefehl beim Lesen von `+55.`, `+12.` usw. aus der Ansprungzelle des Bausteins holt und eine leere Zelle ohne Prüfung übernimmt (ein fehlender Baustein fällt erst im Lauf auf).
Schritt 7 ist wie bei jedem BIS-Objektprogramm der Start mit Sofortbefehl; bei anderer Hauptleitadresse H heißt er `10 H 000 .` (Anhang B: Beispiel 2000, `212000.` und `102000000.`).
Die Leitadressen 2 und 3 bleiben beim Laden weiterer Programme erhalten (nur `2 k a .` ändert sie); die Hauptleitadresse gilt jeweils bis zur nächsten Zeile `21`.

**Was im Band steht.** Die Zeilen `02 0 025.` und `03 0 025.` des Programms (`020000025.` und `030000025.` im Band) rufen das UP an Leitadresse 2 und 3 (Relativadresse 0000, Operationsteil `025`
= Unterprogrammaufruf). Ohne die Leitadressen aus den Schritten 4 und 5 gingen diese Aufrufe nach 0000 + 0. Die Externbefehle sind im Band keine Maschinenwörter; B 2.5 bildet daraus beim Lesen die Maschinenbefehle
(Abschnitt 7 und Funktionale Nachprogrammierung BIS-Bausteine, „Aufgabe des Bausteins 2.5“).

**Festlegungen und Annahmen.** „K1“ ist die Taste K1 (Kanalanwahl Leser 1) und „K0“ die Tastatur (BIS-Dokumentation 1.5.2.4); die UP f(x) und f′(x) sind eigene Programme des Anwenders und nicht Teil von `schulungsbeispiel11`. Die Reihenfolge UP vor Programm ist aus Anhang B hergeleitet, im Simulator nicht verprobt. Der Lauf des Beispiels wird erst nach der Programmierung von B 2.5 und der Funktionsbausteine getestet (geplant:
Testdatei `Tests/pj2-bis_*.test` mit Trommel, die KEP, Minimalprogramm und Bausteine enthält, Leser 1 mit den Bändern, Prüfung der Ergebniszellen).

## 7 Externbefehle des BIS (Baustein B 2.5)

Definition, Zweck, Lage der Parameter im Maschinenbefehl (Abb. 7) und die Tabelle aller Externbefehle mit Maschinenbefehl und Funktion
(Tabellen 30 bis 37) stehen **nur** in der BIS-Dokumentation, Abschnitt 5.2
(`Bausteininterpretiersystem BIS/markdown-dateien/C8205-Interpreter-BIS.md`). Sie werden hier nicht wiederholt. Dieser Abschnitt
hält nur fest, was das Skript davon prüft und wie es sie auf das Band bringt.

**Ziffern.** Die Operationsziffern O1 O2 hinter dem `+` sind Oktalziffern und müssen ein Externbefehl der Tabelle in 5.2 sein; `+89.` ist ein
Fehler. Die Parameterziffern dahinter sind 0 bis 9, auch 8 und 9 (`+46982.`); nur bei `+15`, `+16`, `+25` und `+26` ist der eine Parameter q
eine Triade und darf nur 0 bis 7 sein (8 oder 9 würde ihn verfälschen). Werte über 9 gibt es nur in der internen Darstellung (BIS 5.2).
Auf dem Band stehen die Ziffern wie geschrieben, ohne Füllnullen.

**Anzahl und Werte.** Die Externbefehlspruefung prüft die Parameter je Buchstabe exakt (Tabelle 37 der BIS-Dokumentation, Grafik der Originaldoku): Nach den zwei
Ziffern des Externbefehls **1 bis n Ziffern** folgen, n = Anzahl der Parameterbuchstaben des Befehls, je Buchstabe ein 4-Bit-Feld
(D = z0 bis z3, V = z4 bis z7, N = z8 bis z11 des Einsprungbefehls; führende Nullen dürfen entfallen; Abschnitt 8, Frage 2). Mehr Ziffern als vorgesehen gehen im BIS verloren; das Skript weist sie als Fehler ab.

| Parameterbuchstaben | Befehle | Ziffern nach dem Code (1 bis Höchstzahl) |
|---|---|---|
| keine | alle übrigen | 0 |
| q | 15, 16, 25, 26 | 1 |
| M | 64, 66 | 1 |
| V N | 35, 36, 44 | 2 |
| D V N | 45, 46, 47 | 3 |

**Wertebereich je Buchstabe (als Externbefehl).** Die Ziffern stehen rechtsbündig: die letzte Ziffer gehört zum letzten Buchstaben, links fehlende
Buchstaben sind 0 (`+46982.` D = 9, V = 8, N = 2; `+4682.` ist D = 0, V = 8, N = 2; `+3612.` V = 1, N = 2; `+362.` V = 0, N = 2).

| Buchstabe | Bedeutung | Tabelle 37 (intern) | als Externbefehl geprüft |
|---|---|---|---|
| D | Ziffer, die bei der Fk-Ausgabe (Variante 2) zuerst gedruckt wird | 0 bis 9 | 0 bis 9 |
| V | Stellen vor dem Komma | 0 bis 15 | 0 bis 9 |
| N | Stellen nach dem Komma | 0 bis 15 | 0 bis 9 |
| M | Kommainformation | 1 bis 15 | 1 bis 9 (M = 0 ist ein Fehler) |
| q | Zehnerpotenz bei Fk-Multiplikation/-Division | 0 bis 7 | 0 bis 7 (Triade) |

Größere Werte (V, N, M bis 15) gibt es nur in der internen Darstellung.

**Beziehung von D, V und N bei der Fk-Ausgabe (aus der Grafik der Originaldoku gefolgert).** Die Zahl in R1 hat die zehn Ziffern f9 bis f0.
- **Variante 1 (`+44VN.`):** Gedruckt werden von links V Stellen vor und N Stellen nach dem Komma (Beispiel V = 3, N = 4: aus `0241036000` wird `24,1036`). Es muss **V + N ≤ 10** sein.
- **Variante 2 (`+45DVN.`, `+46DVN.`, `+47DVN.`):** Die D-te Ziffer, also f(D−1), wird als erste gedruckt; V zählt die Vorzeichenstelle mit, gedruckt werden V − 1 Ziffern vor und N nach dem Komma, die letzte ist f(D − V − N + 1)
  (Beispiel D = 7, V = 4, N = 3: f6 bis f1 = `321,371`, dazu das Vorzeichen). Diese Ziffer muss existieren: **V + N ≤ D + 1**.
- Das Skript weist Verstöße als Fehler ab. Alle Beispiele der Schulung halten die Regel ein, die meisten genau mit Gleichheit (z. B. `+46982.`: 8 + 2 = 10 = 9 + 1). Die Regel ist **gefolgert, nicht wörtlich belegt** (Annahme, Abschnitt 8).
- Nicht geprüft werden die Lage von M im Befehlswort und Beziehungen bei `+35.` und `+36.` (Gk-Dezimalausgabe; die Quellen nennen keine).

Das Listing (`.lst`) führt für jeden Externbefehl mit Parametern die Zerlegung auf, z. B. `Zeile 16: +46982. = D=9 V=8 N=2`.

**Sonderfälle.** `+17.` und `+27.` stehen in der BIS-Dokumentation 5.1, sind aber „nur im GIS vorhanden“ und haben keinen Maschinenbefehl; das
Programm weist sie als Externbefehle des BIS ab. `+42.` und `+43.` sind Externbefehle ohne Parameter (das `*` der Tabelle entfällt, Abschnitt 4.1).
Alle anderen Zweiziffernfolgen sind unbekannt und ein Fehler.

## 8 Annahmen und offene Fragen

Antworten des Inhabers (19.11.2026) auf die zwei offenen Fragen:

1. **Zeilennummer:** Eine abweichende Zeilennummer ist eine **Warnung** (kein Fehler, keine entfallende Prüfung), wie in der Lesart angegeben.
2. **Parameterziffern:** **Je Parameterbuchstabe ein 4-Bit-Feld, also eine Ziffer** (Klarstellung des Inhabers mit der Grafik der Originaldoku,
   19.11.2026; sie ersetzt die frühere Fassung „2 Ziffern je Buchstabe“, die der BIS-Dokumentation 1.5.2 und 5.2 widersprach): Die Wortstellen
   z0 bis z3 tragen D, z4 bis z7 V und z8 bis z11 N, zusammen die drei Parameterziffern p3 p2 p1. Zulässig sind 1 bis n Ziffern (q, M: 1; V N: 1 bis 2;
   D V N: 1 bis 3); führende Nullen dürfen entfallen. `+ 3612.` ist `+36` mit V = 1 und N = 2. Die Ziffern kommen unverändert auf das Band. Die
   Parameterziffern dürfen 8 und 9 sein (Abschnitt 7 „Ziffernbereich“), nur bei `+15`, `+16`, `+25`, `+26` gilt 0 bis 7. Der einzelne Parameter M (`+64M.`, `+66M.`) steht rechtsbündig auf p1, also auf z8 bis z11.

Annahmen, mit denen das Skript gebaut ist, solange nichts anderes festgelegt ist:

0. **Beziehung D, V, N (Fk-Ausgabe):** V + N ≤ 10 bei `+44`, V + N ≤ D + 1 bei `+45` bis `+47`, gefolgert aus der Grafik der Originaldoku (Abschnitt 7); alle 16 verschiedenen Parameterfolgen der Schulungsbeispiele erfüllen sie. Mindestens eine Parameterziffer ist verlangt (`+35.` ohne Ziffer ist ein Fehler).

1. **Zeilennummer = relative Zellenadresse** (wie die erste Spalte des Ausdrucks), Abweichung = Warnung (Antwort 1). Die Zeile mit
   Kennzeichen `20` wird nicht geprüft.
2. **`kz1 = 20`** gelesen als K1 = 2, K2 = 0 (Relativadresse setzen) mit dem Befehlsteil `<adresse>` (1 bis 8 Oktalziffern),
   wie `20 aaaa.` im Objektcode.
3. **Kennzeichen 4:** Fehlt der Exponent-Teil, bedeutet das Exponent 0 (Band `… . 0 .`). Das `-` vor dem Exponenten zählt
   nicht zum Wert 0 bis 32. Die Mantissenprüfung (höchstens 8 Ziffern, erste Ziffer nicht 0) stammt aus der
   BIS-Dokumentation 1.5.2, nicht aus der Definition. Null ist nur als `4 0.` zulässig, bei Kennzeichen 3 nur als `3 0.`.
4. Die **Endung `.ext`** (extrahierte, geprüfte Abschrift) und die Ausgabedatei `<name>.lst` sind Vorschläge; das Skript nutzt sie so.
5. **Trennzeichen:** Nach `0<kz2>` ist ein Trennzeichen Pflicht (Grammatik); nach `+`, `3` bis `7` und `20` ist es freigestellt
   (`0000 +71.` im Beispiel hat keines). Das `;` des Zeilenkommentars muss nach einem Trennzeichen stehen (`+71.;x` ist ein Fehler).
6. Ein Quellprogramm ohne einen einzigen Befehl ist ein Fehler (Rückgabecode 16).
7. **Kommentar ohne Semikolon:** „genügend großer Freiraum“ ist als mindestens 4 Leerzeichen oder Tabulatoren gelesen
   (`MIN_FREIRAUM` im Skript). Die Spalte `<AC>` ist die der letzten Kopfzeile mit `<AC>`; die Beispielgrafik ist proportional gesetzt,
   die Quelle ist es nicht, also zählt die Spalte des Zeichens.
8. **Verkürzte Darstellung:** gilt für die Folge aus Adresse und Operationsteil ohne Trennzeichen (1 bis 11 Oktalziffern, links
   aufgefüllt). Mit Trennzeichen bleibt der Operationsteil genau 3 Ziffern; die Adresse darf kurz sein (`02 0 025.`).
9. In der Beispielgrafik steht zwischen `+` und der Ziffernfolge ein Leerzeichen (`+ 72.`); das ist als Trennzeichen erlaubt und
   kommt nie auf das Band.

Offene Fragen: keine. Annahme dazu: ein Externbefehl mit Parameterbuchstaben braucht mindestens 1 Parameterziffer (`+35.` ohne Ziffer ist ein Fehler); Ausnahme `q = 0` bei `+15.`, `+16.`, `+25.`, `+26.` (Schulungsbeispiel 46, die Vorlage druckt `+ 15.` und nennt p₁ = 0; für die übrigen Befehle ist ein Entfallen aller Ziffern nicht belegt).

## 9 Beispiel

Quellprogramm (Tabelle 29 der BIS-Dokumentation, dazu eine Dezimalzahl, eine Gleitkommazahl, eine Festkommazahl und eine freie Zelle):

```
; Wort mit Kennzeichen lesen, in Triaden ausschreiben und stanzen
0000  +71.            ; Anwahl Kanal 1
0001  +51.            ; Eingabe eines Wortes mit Kennzeichen
0002  +01.            ; R1 := AC
0003  +72.            ; Anwahl Kanal 2
0004  +73.            ; Wagenrücklauf mit Zeilenvorschub
0005  +31.            ; Ausgabe R1 in Triaden
0006  +71.            ; Anwahl Kanal 1
0007  +41.            ; Stanzen R1
0010  01 0001 000.    ; Sprung nach Zelle 0001 (mit Hauptleitadresse)
0011  3 -12,5.        ; Dezimalzahl -12,5 (wird Gleitkommazahl)
0012  4 12345678.-3.  ; Gleitkommazahl, Mantisse 12345678, Exponent -3
0013  5 100.          ; Festkommazahl 100
0014  0.              ; freie Zelle
```

Text auf dem Band (ein einziger Strom, ohne Leerzeichen und Zeilenende):

```
+71.+51.+01.+72.+73.+31.+71.+41.010001000.3-12,5.412345678.-3.5100.0./
```

Die Datei `<name>.obj` enthält davon je Zeichen eine Zeile aus acht Ziffern, beginnend mit

```
00100000      +
00000111      7
00000001      1
00111011      .
```

und endend mit `01100001` für `/`.

### Beispielprojekte

Jedes Beispiel ist ein Projekt unter `Projekte/<name>/`. Die `.ext` ist die aus der Vorlage (Grafik) übertragene und geprüfte Abschrift;
die `.soll` enthält den Bandtext, den ich von Hand aus der Vorlage hergeleitet habe (nicht aus der Skriptausgabe). Der Test läuft alle
Projekte durch: 0 Fehler, 0 Warnungen und Bandtext gleich `.soll`.

| Projekt | Vorlage | Befehle | Ergebnis |
|---|---|---|---|
| `beispiel` | Tabelle 29 der BIS-Dokumentation, dazu Zahlen und freie Zelle (Abschnitt 9) | 13 | 0 Fehler, 0 Warnungen |
| `schulungsbeispiel1` | C 8205 Schulungsbeispiel 1, Seite 1: Maximum von drei Zahlen | 9 | 0 Fehler, 0 Warnungen |
| `schulungsbeispiel2` | C 8205 Schulungsbeispiel 2, Seite 2: größter gemeinsamer Teiler (Euklidischer Algorithmus) | 13 | 0 Fehler, 0 Warnungen |
| `schulungsbeispiel3` | C 8205 Schulungsbeispiel 3, Seite 3: Tabellierung von f(x) = sin x | 21 | 0 Fehler, 0 Warnungen |
| `schulungsbeispiel4` | C 8205 Schulungsbeispiel 4, Seiten 4 und 5 (Blatt 1 und 2): Tabellierung von x², √x, e^x | 35 | 0 Fehler, 0 Warnungen |
| `schulungsbeispiel5` | C 8205 Schulungsbeispiel 5, Seite 6: Funktionsberechnung y = x^n/n! | 24 | 0 Fehler, 0 Warnungen |
| `schulungsbeispiel6` | C 8205 Schulungsbeispiel 6, Seite 7: Wurzelberechnung y = √x (x > 0) | 27 | 0 Fehler, 0 Warnungen |
| `schulungsbeispiel7` | C 8205 Schulungsbeispiel 7, Seiten 8 und 9 (Blatt 1 und 2): Funktionsberechnung y = sin x | 34 | 0 Fehler, 0 Warnungen |
| `schulungsbeispiel8` | C 8205 Schulungsbeispiel 8, Seiten 10 und 11 (Blatt 1 und 2): Funktionsberechnung y = e^x | 50 | 0 Fehler, 0 Warnungen |
| `schulungsbeispiel9` | C 8205 Schulungsbeispiel 9, Seiten 12 und 13 (Blatt 1 und 2): Funktionsberechnung y = ln x | 52 | 0 Fehler, 0 Warnungen |
| `schulungsbeispiel10` | C 8205 Schulungsbeispiel 10, Seite 14 (Blatt 1): Berechnung des Wertes eines Polynoms | 28 | 0 Fehler, 0 Warnungen |
| `schulungsbeispiel11` | C 8205 Schulungsbeispiel 11, Seite 15 (Blatt 1): Berechnung von Nullstellen | 29 | 0 Fehler, 0 Warnungen |
| `schulungsbeispiel12` | C 8205 Schulungsbeispiel 12, Seite 16 (Blatt 1): Summenberechnung | 14 | 0 Fehler, 0 Warnungen |
| `schulungsbeispiel13` | C 8205 Schulungsbeispiel 13, Seiten 17 und 18 (Blatt 1 und 2): Vertauschung zweier Zahlenfelder | 35 | 0 Fehler, 0 Warnungen |
| `schulungsbeispiel14` | C 8205 Schulungsbeispiel 14, Seite 19 (Blatt 1): Umspeichern eines Zahlenfeldes | 18 | 0 Fehler, 0 Warnungen |
| `schulungsbeispiel15` | C 8205 Schulungsbeispiel 15, Seite 20 (Blatt 1): Skalarprodukt | 30 | 0 Fehler, 0 Warnungen |
| `schulungsbeispiel16` | C 8205 Schulungsbeispiel 16, Seite 21 (Blatt 1): Maximum eines Zahlenfeldes | 21 | 0 Fehler, 0 Warnungen |
| `schulungsbeispiel17` | C 8205 Schulungsbeispiel 17, Seiten 22 und 23 (Blatt 1 und 2): Ordnen eines Zahlenfeldes | 47 | 0 Fehler, 0 Warnungen |
| `schulungsbeispiel18` | C 8205 Schulungsbeispiel 18, Seiten 24 und 25 (Blatt 1 und 2): Sortierung Datenpaare | 53 | 0 Fehler, 0 Warnungen |
| `schulungsbeispiel19` | C 8205 Schulungsbeispiel 19, Seite 26 (Blatt 1): Eingabe einer Adresse im R-300-Code (mit Kennzeichen 20) | 15 | 0 Fehler, 0 Warnungen |
| `schulungsbeispiel20` | C 8205 Schulungsbeispiel 20, Seite 27 (Blatt 1): Eingabe einer Dezimalzahl (Umwandlung in Tetradenzahl) im R 300-Code (mit Kennzeichen 20) | 20 | 0 Fehler, 0 Warnungen |
| `schulungsbeispiel21` | C 8205 Schulungsbeispiel 21, Seite 28 (Blatt 1): Eingabe einer Dezimalzahl (Umwandlung in Festkommazahl) im R-300-Code (mit Kennzeichen 20) | 27 | 0 Fehler, 0 Warnungen |
| `schulungsbeispiel22` | C 8205 Schulungsbeispiel 22, Seiten 29 und 29a (Blatt 1 und 2): Eingabe einer Dezimalzahl (Umwandlung in Festkommazahl) im SER-Code | 36 | 0 Fehler, 0 Warnungen |
| `schulungsbeispiel23` | C 8205 Schulungsbeispiel 23, Seiten 30 und 31 (Blatt 1 und 2): Ausschreiben des Inhaltes eines Lochbandes | 38 | 0 Fehler, 0 Warnungen |
| `schulungsbeispiel24` | C 8205 Schulungsbeispiel 24, Seite 32 (Blatt 1): Ausgabe einer Oktalzahl im R-300-Code | 26 | 0 Fehler, 0 Warnungen |
| `schulungsbeispiel25` | C 8205 Schulungsbeispiel 25, Seiten 33 und 34 (Blatt 1 und 2): Ausgabe einer Festkommazahl im R-300-Code | 53 | 0 Fehler, 0 Warnungen |
| `schulungsbeispiel26` | C 8205 Schulungsbeispiel 26, Seite 35 (Blatt 1): Fakturierung 1 | 12 | 0 Fehler, 0 Warnungen |
| `schulungsbeispiel27` | C 8205 Schulungsbeispiel 27, Seite 36 (Blatt 1): Fakturierung 2 | 21 | 0 Fehler, 0 Warnungen |
| `schulungsbeispiel28` | C 8205 Schulungsbeispiel 28, Seiten 37 und 38 (Blatt 1 und 2): Fakturierung 3/1 | 43 | 0 Fehler, 0 Warnungen |
| `schulungsbeispiel29` | C 8205 Schulungsbeispiel 29, Seiten 39 und 40 (Blatt 1 und 2): Fakturierung 3/2 | 55 | 0 Fehler, 0 Warnungen |
| `schulungsbeispiel30` | C 8205 Schulungsbeispiel 30, Seiten 41 und 42 (Blatt 1 und 2): Fakturierung 4/1 | 51 | 0 Fehler, 0 Warnungen |
| `schulungsbeispiel31` | C 8205 Schulungsbeispiel 31, Seiten 43 und 44 (Blatt 1 und 2): Fakturierung 4/2 | 64 | 0 Fehler, 0 Warnungen |
| `schulungsbeispiel32` | C 8205 Schulungsbeispiel 32, Seite 45 (Blatt 1): Adresse des Preises p_j suchen (1/2) | 18 | 0 Fehler, 0 Warnungen |
| `schulungsbeispiel33` | C 8205 Schulungsbeispiel 33, Seiten 46 und 47 (Blatt 1 und 2): Tabellendruck 1 | 34 | 0 Fehler, 0 Warnungen |
| `schulungsbeispiel34` | C 8205 Schulungsbeispiel 34, Seite 48 (Blatt 1): Tabellendruck 2 | 33 | 0 Fehler, 0 Warnungen |
| `schulungsbeispiel35` | C 8205 Schulungsbeispiel 35, Seite 49 (Blatt 1): Ausgabe Satz 1 | 30 | 0 Fehler, 0 Warnungen |
| `schulungsbeispiel36` | C 8205 Schulungsbeispiel 36, Seite 50 (Blatt 1): Ausgabe Satz 2 | 15 | 0 Fehler, 0 Warnungen |
| `schulungsbeispiel37` | C 8205 Schulungsbeispiel 37, Seite 51 (Blatt 1): Vorblockeingabe und Vorblockpruefung | 26 | 0 Fehler, 0 Warnungen |
| `schulungsbeispiel38` | C 8205 Schulungsbeispiel 38, Seiten 52 und 53 (Blatt 1 und 2): Eingabe - Ausgabe von Sätzen | 37 | 0 Fehler, 0 Warnungen |
| `schulungsbeispiel39` | C 8205 Schulungsbeispiel 39, Seiten 54 bis 56 (Blatt 1 bis 3): SV-Beitragsberechnung | 96 | 0 Fehler, 0 Warnungen |
| `schulungsbeispiel40` | C 8205 Schulungsbeispiel 40, Seiten 57 und 58 (Blatt 1 und 2): Ausblenden einer Ziffernfolge aus einer positiven Festkommazahl (dezimale Konjunktion) | 47 | 0 Fehler, 0 Warnungen |
| `schulungsbeispiel41` | C 8205 Schulungsbeispiel 41, Seiten 59 bis 61 (Blatt 1 bis 3): Aktualisierung eines Stammbandes | 76 | 0 Fehler, 0 Warnungen |
| `schulungsbeispiel42` | C 8205 Schulungsbeispiel 42, Seiten 62 bis 68 (Blatt 1 bis 7): Sortierung von Sätzen konstanter Länge nach einem Ordnungsbegriff | 217 | 0 Fehler, 0 Warnungen |
| `schulungsbeispiel43` | C 8205 Schulungsbeispiel 43, Seite 69 (Blatt 1): Ausgabe eines Lochbandes zur wahlweisen Weiterverarbeitung auf Optima 528 bzw. C 8205 (0024 bis 0031 ohne Befehl als Nullzellen; Zeilennummern 0034, 0040, 0073, 0075 wie gedruckt) | 31 | 0 Fehler, 4 Warnungen (Zeilennummern, wie gedruckt) |
| `schulungsbeispiel44` | C 8205 Schulungsbeispiel 44 (Seite nicht bekannt, Blatt 1): Betrag eines Vektors (UP), Wurzel aus Summe k_i^2 (braucht B 5.1, B 5.2 und das UP Quadratwurzel) | 22 | 0 Fehler, 0 Warnungen |
| `schulungsbeispiel45` | C 8205 Schulungsbeispiel 45 (Seiten nicht bekannt, 3 Bilder: Aufgabe, Programm, Erläuterung): Matrizenmultiplikation C = A · B (UP; braucht B 2.1./8, B 5.1., B 5.2., B 4.1./5 oder B 4.1./8 und B 4.3.) | 49 | 0 Fehler, 0 Warnungen |
| `schulungsbeispiel46` | C 8205 Schulungsbeispiel 46 (Seiten nicht bekannt, 4 Bilder: Aufgabe, Programm, Erläuterung): Zeitfondsbilanzierung (Anwendung der Festkommaoperationen und der Externbefehle; `+15.` ohne q = 0, `+265.`, `+45DVN.`, `+46642.`; braucht B 2.5./8, B 2.2./8, B 4.5., B 5.4., B 5.5.) | 34 | 0 Fehler, 0 Warnungen |
| `schulungsbeispiel47` | Beispiel für das Druckbild des Protokollprogramms (Seiten nicht bekannt, 2 Bilder: Programm 3000 bis 3016 mit Eingabebild `D6 1 3000. 3002. 3015.`, Druckbild mit Erläuterung): Multiplikation 9 · 4 (Gleitkomma), Wurzel über das UP Quadratwurzel (Zelle 3040), Ausgabe auf Kanal 2, Stopp (braucht B 4.2., B 5.2., B 6.1.); absolute Zeilennummern 3000 bis 3016, vorangestellt `20 3000.`; keine Externbefehle | 17 | 0 Fehler, 0 Warnungen |

**Festlegung des Inhabers (19.11.2026):** In den Abschriften (`.ext`) stehen Kommentare **immer mit `;`**, auch wenn die Vorlage (Grafik) keines zeigt;
das `;` steht in der Spalte des `;` der Kopfzeile `; <AC>`. Das Skript liest weiterhin auch Kommentare ohne `;` (Abschnitt 4.2), die Abschriften verwenden das nicht.

Beispiel 32: Zeile 0021 druckt `00 2(3) 000.` (Variante 1 bzw. 2); die `.ext` enthält Variante 2 (`000003000.`), die `.soll` ist darauf abgeglichen.
Beispiele 26 bis 31 und 33 enthalten Externbefehle mit den Parameterziffern 8 und 9 (`+46982.` dreizehnmal, `+46780.` zweimal; Skript ab 0.01-006); Beispiel 29 druckt `+ 46982` in Zeile 0042 ohne Schlusspunkt, in der `.ext` mit Punkt geschrieben (Druckfehler angenommen).

Beispiel 47: Die Vorlage druckt die Zellen in Maschinenschreibweise ohne Punkte (`3001 4 9000000 01`, `3000 00 3002 000`); in der `.ext` stehen sie mit Wortmarke und Mantissenpunkt (`4 9000000. 01.`, `00 3002 000.`, Band `49000000.01.`, `003002000.`). Die Vorlage zeigt keinen Satz mit Kennzeichen `20`; damit das Band die Zellen ab 3000 ablegt, steht `20 3000.` (Band `203000.`) davor (Annahme).

Neue Beispiele kommen als weiteres Projekt in diese Tabelle; Abweichungen der Vorlage (Tippfehler, Zeilennummer) stehen dann in einer
zusätzlichen Spalte.

## 10 Das Skript

`Externprogramme/Scripte/externbefehlspruefung.py` (Version 0.01-012, Python 3.11 und höher, keine Pakete).

```
python3 Externprogramme/Scripte/externbefehlspruefung.py -p <Projektpfad> -s <Quellprogramm>
python3 Externprogramme/Scripte/externbefehlspruefung.py -p beispiel -s beispiel     # Beispiel aus Abschnitt 9
```

- `-p` zuerst relativ zum aktuellen Verzeichnis, sonst relativ zu `Externprogramme/Projekte/`; `-s` ohne Endung ergänzt `.ext`.
- Aufruf auch über `externbefehl.sh` (Abschnitt 3a, mit `-c` ohne Fenster); der Weg von der `.obj` zum Lauf steht in Abschnitt 6a.
- Ausgabe im Projektordner: `<name>.obj` (Lochstreifen) und `<name>.lst` (Listing mit Relativadresse, Bandtext, Quelle und Meldungen);
  Meldungen gehen auch nach stderr, je Zeile `Zeile n: Fehler|Warnung: Text`. Schalter `--keine-lst`, `--version`.
- Rückgabecode 0 fehlerfrei (Warnungen erlaubt), 16 Fehler im Quellprogramm (keine `.obj`, eine ältere wird gelöscht), 2 Aufruf oder
  Datei falsch.
- PDF der Beschreibung (wird nicht mitgeliefert, sondern beim Inhaber erzeugt): `python3 Externprogramme/Scripte/erzeuge_pdf.py` (reportlab und DejaVu-Schriften nötig; ohne Argumente entsteht die `.pdf` neben der `.md`; in der Cloud-Sitzung geprüft: 6 Seiten).
- Tests: `python3 Externprogramme/Scripte/test_externbefehlspruefung.py` (37 Tests, darunter alle Projekte gegen ihre `.soll`: Beispiele, jedes Kennzeichen gültig und ungültig,
  Externbefehle mit einer Ziffer je Parameterbuchstabe, verkürzte Darstellung, Kommentar ohne Semikolon, Zeilennummer-Warnung, Rückgabecodes, Vergleich der Kodierung mit einer vom
  Assembler `c82ass` erzeugten `.obj`).

### Schulungsbeispiel 3 (Beispielgrafik des Inhabers)

Quelle: `Projekte/schulungsbeispiel3/schulungsbeispiel3.ext` (Befehlsliste „Tabellierung von f(x) = sin x“, mit Kopfzeile `; <AC>` und
Bemerkungen mit `;`). Es läuft mit 0 Fehlern und 0 Warnungen; Band:

```
+72.001170031.+01.+73.010024240.+3612.+75.020000025.+01.+3617.010024211.+01.010023211.+02.+21.
010022330.010003140.007777021.31,57.30,01.0./
```

(ein Strom, ohne Zeilenumbruch auf dem Band).

**Aufräumen:** `Externprogramme/Scripte/projekte_aufraeumen.py` löscht in allen Projekten unter `Projekte/` alle Dateien `*.offen` und alle `*.png` (Vorlagenbilder); `--anzeigen` listet nur auf. Die Projektordner bleiben.

## 11 Das Erfassungsprogramm

`Externprogramme/Scripte/externbefehlserfassung.py` (Version 0.01-002, Python 3.11 und höher, Tkinter) ist ein Fenster-Editor zum
**Erfassen** neuer und **Ändern** vorhandener `.ext`-Dateien. Die Prüfung ist die des Skripts aus Abschnitt 10 (dieselben
Funktionen, keine zweite Prüfung). Gestaltungsvorlage ist das Lochstreifen-Eingabe-Hilfsprogramm
(`Hilfsprogramme/c8205_lochstreifen_eingabe.py`): Tkinter-Fenster, 130 Zeichen breit, Bildlaufleiste, Standardposition rechts
unten, bleibt offen, bis es geschlossen wird, Festbreitenschrift, Meldung in der Titelleiste.

```
python3 Externprogramme/Scripte/externbefehlserfassung.py -p <Projektpfad> -s <Quellprogramm>
python3 Externprogramme/Scripte/externbefehlserfassung.py -p schulungsbeispiel44 -s schulungsbeispiel44     # neu oder ändern
```

| Punkt | Festlegung |
|---|---|
| Aufruf | wie Abschnitt 3 (`-p`, `-s`, `--version`) |
| Quelle vorhanden | die `.ext` (oder `.ebf`) wird geladen und kann geändert werden |
| Quelle fehlt | Erfassen: neuer Text mit Kopfzeilen (`; C 8205   <name>`, `; Befehlsliste`, Kopfzeile `; <AC>   Bemerkungen`) und der Zeile `0000` |
| Projekt fehlt | ein Name ohne Pfadtrenner wird `Externprogramme/Projekte/<name>/`, sonst ein Pfad relativ zum aktuellen Verzeichnis; angelegt wird der Ordner erst beim Speichern |
| Anzeige | oben der Text, darunter ein Meldungsfeld (6 Zeilen) und eine Statuszeile (Zeile, Spalte, Zahl der Fehler und Warnungen) |
| Prüfung im Fenster | wenige Zehntelsekunden nach der letzten Eingabe und mit F5; Fehlerzeilen rot, Warnungen orange; Meldungen im Wortlaut des Skripts (`Zeile n: Fehler: Text`) |
| Reine Nummernzeile | eine Zeile, die nur eine Nummer hat (Arbeitsstand nach Enter), wird im Fenster nicht gemeldet; beim Beenden steht sie als Warnung („Zeile beginnt mit einer Ziffer“) in der Liste des Skripts |

**Tasten**

| Taste | Wirkung |
|---|---|
| Enter | neue Zeile; am Ende einer Befehlszeile mit der nächsten Zeilennummer (oktal, 4 Stellen) davor; Enter auf einer Zeile, die nur die Nummer hat, nimmt die Nummer zurück (Ende der Befehle) |
| Tab | am Ende einer Befehlszeile ohne Kommentar: bis zur Kommentarspalte auffüllen und `; ` setzen (Spalte des `;` der Kopfzeile `; <AC>`, sonst Spalte 38); sonst bis zum nächsten Vielfachen von 4 Leerzeichen |
| F2 | automatische Zeilennummer ein und aus |
| F5 / F8 | sofort prüfen / zur nächsten Meldung springen; Klick auf eine Meldung unten springt zu ihrer Zeile |
| Strg+S | nur die `.ext` speichern, ohne zu beenden |
| Strg+Z, Strg+Y | rückgängig, wiederholen |
| Strg+Q, X | beenden |

**Beenden** (jedes Mal, Festlegung des Inhabers, 19.11.2026)

1. Hat sich der Text gegenüber dem gespeicherten Stand geändert, fragt das Programm: *Speichern*, *Verwerfen* oder *Abbrechen*.
   *Speichern* schreibt den aktuellen Stand in die `.ext` (UTF-8, LF). *Verwerfen* beendet, `.ext` und `.obj` bleiben wie sie waren.
   *Abbrechen* lässt das Fenster offen.
2. Danach wird die gespeicherte Quelle **ohne Rückfrage** geprüft. War die Prüfung erfolgreich, entsteht die `.obj` neu (und die `.lst`).
3. War die Prüfung nicht erfolgreich, wird eine ältere `.obj` gelöscht (wie Abschnitt 3), und nach dem Beenden kommen die
   Fehlermeldungen mit Zeilennummer als Text auf die Konsole (Fehlerausgabe, `<name>.ext: Zeile n: Fehler: Text`); Rückgabecode 16.
4. Ohne Änderung entfällt nur die Rückfrage: die `.obj` wird trotzdem neu erzeugt. Eine neue Datei, in der nichts geändert wurde,
   wird nicht angelegt (Hinweis „Nichts gespeichert“, Rückgabecode 0).

Rückgabecodes: 0 fehlerfrei (Warnungen erlaubt) · 16 Fehler im Quellprogramm · 2 Aufruf falsch oder kein Fenster möglich (dann
Hinweis auf `externbefehlspruefung.py`, das ohne Fenster prüft).

**Annahmen** (bitte prüfen): *Verwerfen* erzeugt keine `.obj` aus dem verworfenen Text und rührt die vorhandene nicht an; Strg+S erzeugt die
`.obj` nicht (nur beim Beenden); das Beenden mit Fehlern speichert die `.ext` trotzdem (der Text bleibt erhalten, damit man ihn beim nächsten Aufruf
verbessern kann); Tabulatorzeichen werden nicht eingefügt (Tab setzt Leerzeichen).

**Tests:** `python3 Externprogramme/Scripte/test_externbefehlserfassung.py` (18 Tests: Enter, Tab, Vorlage, Pfade, Speichern; Ablauf des Fensters mit
einer Attrappe für Tkinter: Erfassen, Ändern, Rückfrage mit Speichern, Verwerfen und Abbrechen, `.obj` neu, Fehler auf der Konsole mit Zeilennummer, alte
`.obj` gelöscht). **Nicht geprüft:** das echte Fenster (Aussehen, Tastenbelegung am Bildschirm): in der Cloud-Sitzung gibt es kein Tkinter; das prüft der Inhaber.

## Quellen

- BIS-Dokumentation `C8205-Interpreter-BIS.md`: 1.5.2 (Kennzeichen K1 und K2, Tabellen 2 und 3, „K1 = 3 bis 9“, „K1 = +, B, D, ZR, /“), 5.1 und 5.2 (Externbefehle, Tabellen 29 bis 37).
- Assemblerdokumentation `C8205_Assembler_Dokumentation.md`: 3.1 (Aufrufparameter `-p`, `-s`, `-o`, Ausgabedateien), 6.2 (Objektcode K1K2).
- BIS-Handbuch, Abschnitt „Externbefehle“ (Abb. 7 und Übersichtstabellen): Abgleich mit BIS 5.2, Abweichungen dort am Ende von 5.2.
- `C8205-Interpreter-Befehlsliste.md`: Einzelbefehlsübersicht (alle 512 Codes 000 bis 777 belegt).
- `Hilfsprogramme/c8205_lochstreifen_umwandlung.py`: Kodetabelle 1 und Lochbilder.
