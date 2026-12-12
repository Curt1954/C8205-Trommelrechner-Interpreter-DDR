# mt-0002_sw_klick – SW1KLICK und MSW1KLICK tippen am Schreibwerk 1

(Keine Versionsnummer; Mini-Tests sind nicht versioniert.)

## Zweck

Zeigt, ob der Commander mit SW1KLICK und MSW1KLICK Zeichen am Schreibwerk 1 so tippt, dass ein Programm sie annimmt und auf K2 wiedergibt.

Der Test tippt das erste Zeichen mit `SW1KLICK:\a\` und die übrigen sieben mit `MSW1KLICK:\bcdefgh\` (ein Backslash vor und hinter dem Operanden) in ein kleines Eingabeprogramm, das acht Zeichen über K0 liest und danach auf K2 ausgibt. Das Echo `abcdefgh` steht danach in der Papierdatei des Schreibwerks.

## Voraussetzungen

- GRAFIK nötig: ja, Trommel immer die gemeinsame `Trommel/trommel.txt`; das Programm wird mit `TROMMEL:ZELLE` vor dem Start hineingeschrieben (48 Zellen ab 0000, 10 Zellen ab 0121). Bahnsperre `--BASP 000000`, weil das Programm in Spur 0 liegt und schreibt (mit der Standard-BASP sperrt die Bahnsperre die Schreibzugriffe, und das Programm bleibt im Eingabe-Halt stehen; Befund Lieferung 069).
- Läuft in der Cloud-Sitzung: ja (`--VIRTUELLPULT --STUMM --netz-schnell`). Am Pult mit Fenster ist die Startzeile von GRAFIK auf `--PULTPORT` umzustellen.
- Unter Windows übersetzbar (`start.sh --nur-pruefen --system windows`): ja; der Lauf unter Windows ist nicht geprüft.

## Ablauf

1. `PAPIER:KORB` räumt die Papierdatei, `TROMMEL:ZELLE` schreibt das Programm auf die Trommel, GRAFIK startet, Netz EIN, warten auf B.
2. `H`, `K0`, `SW`, `R`; das Programm hält im Eingabe-Halt (E an).
3. `SW1KLICK:\a\`, dann `MSW1KLICK:\bcdefgh\`; der Commander wartet jeweils auf die Quittung von GRAFIK.
4. Warten auf den Stopp (US), dann 1,5 s, damit die Ausgabe vollständig im Papier steht (Beobachtung Lieferung 069: bei `NETZ:AUS` gleich nach dem Halt war die Ausgabe abgeschnitten, Ursache nicht untersucht).
5. `DATEI:ENTHAELT` sucht `abcdefgh` in der Papierdatei; bei `FEHLT` oder `NEIN` bricht der Ablauf ab. Danach `NETZ:AUS` und `EXIT:0`.

Das Programm liest alle acht Zeichen bei angewähltem K0 und gibt erst danach aus. Der Rechner liest die Tastatur des Schreibwerks nur bei K0 und Wippe SW; schaltete das Programm nach dem ersten Zeichen auf K2 um, würde GRAFIK die folgenden Zeichen abweisen (`nicht_k0_sw`, Befund beim Bau dieses Tests).

## Erwartetes Ergebnis

- Rückkehrcode des Commanders: 0 (bei `--nur-pruefen` ebenfalls 0).
- Vergleichsdateien in `soll/`: keine; die Prüfung steht im Ablauf (`DATEI:ENTHAELT`).

## Dateien des Tests

| Datei | Zweck |
|---|---|
| `ablauf.commander` | Commander-Script |
| `start.sh`, `start.bat` | Start unter Linux und Windows |
| `asm/sw_klick_echo.asm`, `asm/sw_klick_echo.test` | Eingabeprogramm mit Sollwerten (`;#PRUEFE`-Block) und Testdatei; die Zellen im Ablauf stammen aus der `.test` |

## Aufruf

```
Bedien-Commander/Mini-Tests/mt-0002_sw_klick/start.sh [--ohne-fenster] [--nur-pruefen]
Bedien-Commander\Mini-Tests\mt-0002_sw_klick\start.bat [--ohne-fenster] [--nur-pruefen]
```

## Stand der Prüfung

Cloud-Sitzung, Linux, 08.12.2026: Vorabprüfung (auch mit `--system windows`) und der Lauf gegen GRAFIK G4-038 mit Commander 0.97-019 bestanden (`SW1KLICK` nach 0 ms, `MSW1KLICK` mit 7 Zeichen nach 281 ms, Echo in der Papierdatei). Nicht geprüft: Windows, Lauf mit Pult-Fenster.
