# C 8205 – Mini-Tests des Bedien-Commanders

Kleine, formale Beispiele ohne fachliche Bedeutung. Sie testen und dokumentieren, wie der Bedien-Commander (`../bedien_commander.py`) das Pult des GRAFIK-Interpreters bedient: Commander-Anweisungen, Tastenbedienung, Kanalanwahl, Leitadressen, Rückkehrcodes. Die Mini-Tests sind **nicht versioniert** (keine Versionsnummer in Ordnernamen, Kopfzeilen oder `Aufgabenstellung.md`); es gilt immer der aktuelle Stand.

Begriff (Festlegung des Inhabers, 08.12.2026): Ein **Mini-Test** hat Ablauf, `start.sh` und `start.bat` auf einem Haufen im Testordner; beim **Standard-Test** liegen sie in getrennten Pfaden, beim **Standard-Ablauf** in zwei Ordnern (Abläufe getrennt von den Startscripten); Einzelheiten in der Commander-Beschreibung, Abschnitt 1. Leser und Stanzer räumt der Commander selbst beim Scriptstart, den Stanzer auch am Ende (Beschreibung 3.6): ein Ablauf löscht keine Bänder und keine Stanzer-Datei.

Inhaltlich bedeutendere Tests von Bausteinen, Programmen usw., die auch nachgenutzt werden können, gehören **nicht** hierher, sondern nach `../Commanderablaeufe/Commanderablaeufe_fuer_Tests/` und `../Benutzerscripte/Benutzerscripte_fuer_Tests/`.

Die Sprache der Commander-Scripte steht in `../Dokumentation/C8205_Bedien-Commander_Beschreibung.md`.

## Aufbau

```
Mini-Tests/
  Mini-Tests_README.md   diese Datei (eindeutiger Name: c8205_zip_packen.sh bricht bei gleichnamigen .md-Dateien mit verschiedenem Inhalt ab, ein README.md gibt es schon im Projektstamm)
  mt_lauf.py             Starthelfer (die Logik steht nur hier)
  run_all.sh, run_all.bat  alle Tests nacheinander (dünne Wrapper um mt_lauf.py --alle)
  _vorlage/              Vorlage für einen neuen Test (kopieren)
  mt-0001_<Kurzname>/    je Test ein Ordner: mt-NNNN (vierstellig, aufsteigend) und ein Kurzname ohne Leerzeichen
```

Ein Testordner enthält (nur, was der Test braucht):

| Datei oder Ordner | Inhalt |
|---|---|
| `mt-NNNN_<Kurzname>_Aufgabenstellung.md` | was der Test zeigt, Voraussetzungen, Ablauf, erwartetes Ergebnis (Vorlage: `_vorlage/Aufgabenstellung.md`; beim Kopieren umbenennen, weil gleichnamige `.md`-Dateien mit verschiedenem Inhalt `c8205_zip_packen.sh` stoppen) |
| `ablauf.commander` | das Commander-Script mit der Zeile `PRINT:Testzweck:` (oder mehrere `ablauf_*.commander`, sie laufen nacheinander in Namensreihenfolge) |
| `start.sh`, `start.bat` | **Pflicht, für jeden Mini-Test eigene Dateien** (Kopie aus `_vorlage/`; Festlegung des Inhabers, 07.12.2026): Start unter Linux und Windows (dünne Wrapper um `../mt_lauf.py`). Bei `-h` oder `--help` steht zuerst der Testzweck, danach die Hilfe des Commanders. Fehlt eine der beiden Dateien, endet `mt_lauf.py` mit Fehlermeldung und Rückgabewert 2 |
| `asm/` | Assembler-Quelltexte (`.asm`) und -Objektfiles (`.obj`) des Tests |
| `Lochstreifen/` | Bänder, die der Test lädt |
| `benutzerscripte/` | Benutzerscripte (Start von GRAFIK u. ä.) |
| `soll/` | Vergleichsdateien (Sollwerte); der Vergleich steht als `AUSFUEHREN:cmp -s …` im Script |

## Aufruf

```
Bedien-Commander/Mini-Tests/mt-0001_<Kurzname>/start.sh [Schalter]       (Linux)
Bedien-Commander\Mini-Tests\mt-0001_<Kurzname>\start.bat [Schalter]      (Windows)
Bedien-Commander/Mini-Tests/run_all.sh [--ab NNNN] [--bis NNNN] [--warte-max SEK] [Schalter]
python3 Bedien-Commander/Mini-Tests/mt_lauf.py <Testordner> | --alle ...       (beide Systeme)
```

Die Schalter hinter dem Testordner gehen unverändert an den Commander (`--ohne-fenster`, `--nur-pruefen`, `--nachlauf SEK`, `--port NNNN`, `--system linux|windows`).

**Rückgabewert:** 0 bestanden (bei `--alle`: alle bestanden) · 1 Abweichung · 2 falscher Aufruf · 3 GRAFIK läuft noch (nur `--alle`) · 16 Abbruch.

## Was `mt_lauf.py` tut

Vor allem anderen prüft es, dass der Testordner `start.sh` und `start.bat` hat (Pflicht; sonst Fehlermeldung und Rückgabewert 2), und gibt je Script die Zeile `<Testname> - Testzweck: <Satz>` aus (Pflicht, siehe unten; auch bei `-h`); dann:

1. Er arbeitet im Testordner und liest `ablauf.commander` (sonst nacheinander alle `ablauf_*.commander`).
2. Er ersetzt in einer Kopie (im Temporärordner, die Zeilennummern bleiben gleich) die Platzhalter `@BASIS@` (Projektstamm), `@TESTORDNER@` (Ordner des Tests) und `@TESTNAME@` (Name dieses Ordners) durch **absolute Pfade mit Schrägstrich**. Der Grund: `c8205_grafik.sh` wechselt selbst in den Projektstamm, GRAFIK braucht deshalb absolute Pfade, und `<NAME>=wert` im Commander kann keine Umgebungsvariable lesen.
3. Er startet den Commander mit dieser Kopie und den Schaltern.
4. Er vergleicht den Rückkehrcode des Commanders mit dem erwarteten. Erwartet wird 0, wenn im Script keine Kommentarzeile `# ERWARTET-RC: <0..255>` steht; für einen Lauf mit `--nur-pruefen` gilt `# ERWARTET-VORPRUEFUNG: <0..255>` (Standard 0). Ein **Fehlerfall-Test** trägt z. B. `# ERWARTET-RC: 16` und gilt bei Rückkehrcode 16 als bestanden.

`--alle` startet die Ordner `mt-NNNN_*` **nie parallel**: Vor jedem Test wartet der Helfer, bis kein GRAFIK mehr läuft (höchstens `--warte-max` Sekunden, Standard 600, danach Rückgabewert 3). Mit `--nur-pruefen` wird nicht gewartet.

## Regeln für das Commander-Script eines Mini-Tests

- **Testzweck, Pflicht (Festlegung des Inhabers, 07.12.2026: ein Test darf nicht stumm laufen):** Jeder `ablauf*.commander` hat genau eine Zeile `PRINT:Testzweck:` mit **einem Satz** (ASCII, Punkt am Ende, keine spitzen Klammern, keines der Zeichen `( ) & | ^ % !`), vor der ersten `AUSFUEHREN`-Zeile; derselbe Satz steht in der `Aufgabenstellung.md` unter „Zweck“. Der Satz nennt den **Zweck**, nicht die Funktion: warum man den Test startet und was man danach weiß, nicht, was er tut (das steht im Ablauf und in der `Aufgabenstellung.md` unter „Ablauf“); Beispiel `mt-0001_ausfuehren_vergleich`. `mt_lauf.py` schreibt ihn als `<Testname> - Testzweck: <Satz>` **vor jedem Lauf** auf die Konsole, auch bei `-h`, `--nur-pruefen` und `--alle`; fehlt er, bricht es mit Fehlermeldung und Rückgabewert 2 ab.
- **Band erst vor `K1` in den Leserordner legen (Befund mt-0001, 07.12.2026):** Wartet das BIS nach einem Bandende auf `K1` (`E` an), liest der Leser ein abgelegtes Band sofort, noch vor dem Neustart und vor den Leitadressen. Im Ablauf also zuerst Neustart und Leitadressen tippen, dann `cp`/`test -f` des Bandes, dann `KLICK:K1`; ein `rm` des alten Bandes entfällt, der Leser rollt es am Bandende selbst in den Korb (Commander-Beschreibung, Abschnitt 7).
- **Bausteine und Speicherbelegung (Festlegung des Inhabers, 07.12.2026):** Ruft ein Programm des Tests Anschlusszellen auf, lädt der Test den Baustein vorher selbst (ggf. auch B 2.5). Lage auf der Trommel von unten nach oben: KEP, Minimalprogramm, B 2.5, übrige Bausteine dicht gepackt, Programme (ohne Überlappung), Datenbereich, Anschlusszellen ab 07540 und Arbeitszellen (Commander-Beschreibung, Abschnitt 7).
- **Trommel (Festlegung des Inhabers, 08.12.2026):** Ein Test mit GRAFIK benutzt immer die gemeinsame `Trommel/trommel.txt` (`--trommel <TROMMEL>/trommel.txt`, `c8205_basp_setzen.py --TROMMEL=<TROMMEL>/trommel.txt`), keine eigene Trommel im Arbeitsordner und keine Kopie von `MP.txt` darüber; die Altlasten bleiben, der Test lädt nur seine Adressen; Zellen, die er nicht selbst lädt, haben undefinierten Inhalt (Magnettrommel), was er prüfen will, stellt er vorher selbst her; Ausnahme: ein Benutzerscript kann `trommel.txt` vor dem Start durch `KEP.txt` oder `MP.txt` ersetzen (Commander-Beschreibung, Abschnitt 7 und 10, Regel 12). Der Arbeitsordner nimmt nur Zwischendateien auf.
- **Zeichenlage des Schreibwerks (Befund mt-0001, 07.12.2026):** Ein Programm des Tests, das nach der Anwahl von K2 Zeichen ausgibt (auch Ziffern über einen Baustein wie B 4.4), setzt vorher `dz $inkb` (oder `$ingb`, `KB`, `GB`, bei `dt` `dtm`); sonst erscheinen am Pult Sonderzeichen, und der Ablauf merkt es nicht. Vor dem Lauf: `python3 testscripte/k2_zeichenlage_pruefen.py <Testordner>` (Commander-Beschreibung Abschnitt 10, Regel 7; `CLAUDE.md` Falle 6).
- **Text am Schreibwerk tippen (Wunsch des Inhabers, 08.12.2026; Muster `mt-0002_sw_klick`):** `SW1KLICK:\z\` (ein Zeichen) und `MSW1KLICK:\text\` (Text), je ein Backslash vor und hinter dem Operanden. Der Rechner liest die Tastatur des Schreibwerks nur bei K0 und Wippe SW: das Programm des Tests liest alle Zeichen bei K0 und schaltet **erst danach** auf K2 um (sonst weist GRAFIK mit `nicht_k0_sw` ab). Was das Schreibwerk druckt, prüft `DATEI:ENTHAELT` an der Papierdatei (vorher `PAPIER:KORB`). Einzelheiten: Commander-Beschreibung 3.10 und Regel 17 in Abschnitt 10.
- Alle Regeln zum Schreiben eines Ablaufs auf einen Blick: Commander-Beschreibung, Abschnitt 10.
- Kopf: `<BASIS>=@BASIS@`, `<TESTORDNER>=@TESTORDNER@`, `<ARBEIT>=<BASIS>/Bedien-Commander/Arbeit/@TESTNAME@` (Arbeitsordner des Tests, Erzeugtes gehört dorthin, nicht in den Testordner).
- **`AUSFUEHREN` steht in Linux-Syntax**, auch für Windows: der Commander übersetzt die Zeilen unter Windows selbst (Beschreibung 3.1; `cp`, `mv`, `cd`, `./c8205_grafik.sh`, `./_Linux/c82ass`, `python3`; `rm`, `mkdir`, `test`, `cmp`, `printf`, `sleep` über Hilfsbefehle). Nicht übersetzbar sind Shell-Variablen, `$(…)`, `{ … }`, `sh -c`/`bash -c` (außer der Warteschleife auf GRAFIK) und `&` am Zeilenende: dafür eigene Scriptzeilen oder ein kleines Python-Programm. Ob ein Test unter Windows übersetzbar ist, zeigt auch in der Cloud: `start.sh --nur-pruefen --system windows`.
- Ein Test mit GRAFIK schaltet das Netz **einmal** ein und am Ende einmal aus (die echte Maschine nicht unnötig einschalten); er endet **nicht** nach dem letzten Klick, sondern erst nach dem Warten auf das Programmende und dem Vergleich der Ausgabe (Beschreibung Abschnitt 7: ein Ablauf, der nach dem Tippen des Startbefehls endet, hat Rückkehrcode 0 und prüft nichts); der Standardkopf mit Trommel, Start von GRAFIK, `NETZ:EIN`, `WARTENBIS:FLAGTEST:B=EIN` und dem Abschluss steht auskommentiert in `_vorlage/ablauf.commander`.
- Der Test endet mit `EXIT:<rc>`; weicht der erwartete Code von 0 ab, steht er als `# ERWARTET-RC:` im Kopf.
- Ein Test ohne GRAFIK (nur Anweisungen wie `EXIT`, `PRINT`, `LOG`, Vorabprüfung, `AUSFUEHREN`) läuft auch in der Cloud-Sitzung.

## Neuen Test anlegen

1. `_vorlage/` nach `mt-NNNN_<Kurzname>/` kopieren (nächste freie Nummer).
2. In `ablauf.commander` die Zeile `PRINT:Testzweck:` mit dem Satz füllen (Pflicht). `Aufgabenstellung.md` in `mt-NNNN_<Kurzname>_Aufgabenstellung.md` umbenennen (der Name muss im ganzen Projekt eindeutig sein) und anpassen, ebenso `ablauf.commander`; Assembler-Quelltexte nach `asm/`, Bänder nach `Lochstreifen/`, Sollwerte nach `soll/`.
3. Mit `start.sh --nur-pruefen` (und `--system windows`) die Vorabprüfung ablaufen lassen, dann den Test selbst.

Commanderabläufe entstehen Schritt für Schritt gemeinsam mit dem Inhaber (CLAUDE.md).
