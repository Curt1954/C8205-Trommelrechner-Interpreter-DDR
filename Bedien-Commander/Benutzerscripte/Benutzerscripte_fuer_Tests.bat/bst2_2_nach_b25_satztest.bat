@echo off
rem bst2_2_nach_b25_satztest.bat - startet den Ablauf Commanderablaeufe\Commanderablaeufe_fuer_Tests\bst2_2_nach_b25_satztest.commander unter Windows (duenner Wrapper um ..\..\bedien_commander.bat; nicht in der Cloud-Sitzung getestet).
rem Aufruf (aus jedem Ordner):  Bedien-Commander\Benutzerscripte\Benutzerscripte_fuer_Tests.bat\bst2_2_nach_b25_satztest.bat [Schalter des Commanders]   (z. B. --nur-pruefen, --ohne-fenster)
rem Rueckgabewert = der des Commanders (EXIT:<rc> des Scripts, 0 ohne EXIT; 16 Fehler oder Abbruch; 2 falscher Aufruf).
rem Die Trommel setzt und prueft der Ablauf selbst mit TROMMEL:ZELLE (Commander-Beschreibung 3.8); kein Zusatzprogramm, kein Assemblieren.
rem Es wird nicht in einen anderen Ordner gewechselt: relative Pfade im Script gelten ab dem Ordner des Aufrufers.
rem Bei -h oder --help steht zuerst der Testzweck in einem Satz, dann die Hilfe des Commanders.
for %%A in (%*) do if /i "%%A"=="-h" echo bst2_2_nach_b25_satztest - Testzweck: Laedt B 2.5, dann B 2.2 und einen Satz aus 10 Zahlen in GRAFIK und prueft auf der Trommel, ob B 2.2 den Satz richtig auf 04000 bis 04011 ablegt und die Stellen von B 2.5 unveraendert bleiben.
for %%A in (%*) do if /i "%%A"=="--help" echo bst2_2_nach_b25_satztest - Testzweck: Laedt B 2.5, dann B 2.2 und einen Satz aus 10 Zahlen in GRAFIK und prueft auf der Trommel, ob B 2.2 den Satz richtig auf 04000 bis 04011 ablegt und die Stellen von B 2.5 unveraendert bleiben.
call "%~dp0..\..\bedien_commander.bat" %* "%~dp0..\..\Commanderablaeufe\Commanderablaeufe_fuer_Tests\bst2_2_nach_b25_satztest.commander"
exit /b %ERRORLEVEL%
