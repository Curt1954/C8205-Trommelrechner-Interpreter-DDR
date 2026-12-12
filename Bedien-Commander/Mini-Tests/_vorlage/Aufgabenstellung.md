# mt-NNNN_<Kurzname> – <Titel des Mini-Tests>

(Vorlage: kopieren, Ordner `mt-NNNN_<Kurzname>` nennen, Platzhalter in spitzen Klammern ersetzen. Keine Versionsnummer; Mini-Tests sind nicht versioniert.)

## Zweck

Der Testzweck in **einem Satz** (Pflicht, derselbe wie `PRINT:Testzweck:` in `ablauf.commander`, den `mt_lauf.py` vor jedem Lauf ausgibt; er sagt, **warum man den Test startet** und was man danach weiß, nicht was der Test tut, das steht unter „Ablauf“):

<Satz>

Danach, wenn nötig:

<Ein bis drei Sätze: was der Test am Commander, an der Tastenbedienung, der Kanalanwahl oder den Leitadressen zeigt. Ohne fachliche Bedeutung.>

## Voraussetzungen

- GRAFIK nötig: <ja / nein>. Bei „ja“: Trommel: immer die gemeinsame `Trommel/trommel.txt` (mit KEP und BIS-Minimalprogramm; Festlegung des Inhabers, 08.12.2026), Leserordner <`virtuelle_Geraete/Leser1`>, BASP <111100>.
- Läuft in der Cloud-Sitzung: <ja / nein>.
- Unter Windows übersetzbar (`start.sh --nur-pruefen --system windows`): <ja / nein, welche Zeilen nicht>.

## Ablauf

1. <Schritt des Commander-Scripts, z. B. „Trommel kopieren, GRAFIK starten, Netz ein, warten bis B=EIN“>
2. <Bedienung: Tasten, Kanal, Leitadresse>
3. <Ende: Netz aus, `EXIT:<rc>`>

## Erwartetes Ergebnis

- Rückkehrcode des Commanders: <0 / Wert>; im Script als `# ERWARTET-RC: <n>` (bei `--nur-pruefen`: `# ERWARTET-VORPRUEFUNG: <n>`).
- Vergleichsdateien in `soll/`: <Dateien und was sie enthalten, oder „keine“>.

## Dateien des Tests

| Datei | Zweck |
|---|---|
| `ablauf.commander` | Commander-Script |
| `start.sh`, `start.bat` | Start unter Linux und Windows |
| <`asm/…`, `Lochstreifen/…`, `soll/…`, `benutzerscripte/…`> | <Zweck> |

## Aufruf

```
Bedien-Commander/Mini-Tests/mt-NNNN_<Kurzname>/start.sh [--ohne-fenster] [--nur-pruefen]
Bedien-Commander\Mini-Tests\mt-NNNN_<Kurzname>\start.bat [--ohne-fenster] [--nur-pruefen]
```

## Stand der Prüfung

<Wo und wann der Test lief (Cloud / Inhaber, Linux / Windows) und was nicht geprüft ist.>
