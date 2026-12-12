@echo off
rem fk_wurzel_bis.bat - startet den Ablauf Commanderablaeufe\Commanderablaeufe_fuer_Tests\fk_wurzel_bis.commander unter Windows (duenner Wrapper um ..\..\bedien_commander.bat; nicht in der Cloud-Sitzung getestet).
rem Aufruf (aus jedem Ordner):  Bedien-Commander\Benutzerscripte\Benutzerscripte_fuer_Tests.bat\fk_wurzel_bis.bat [Schalter des Commanders]   (z. B. --nur-pruefen, --ohne-fenster)
rem Rueckgabewert = der des Commanders (EXIT:<rc> des Scripts, 0 ohne EXIT; 16 Fehler oder Abbruch; 2 falscher Aufruf).
rem Der Ablauf prueft vorab KEP und BIS-Minimalprogramm auf der Trommel mit TROMMEL:ZELLE (Commander-Beschreibung 3.8); kein Zusatzprogramm, kein Assemblieren.
rem Es wird nicht in einen anderen Ordner gewechselt: relative Pfade im Script gelten ab dem Ordner des Aufrufers.
rem Bei -h oder --help steht zuerst der Testzweck in einem Satz, dann die Warnung zur Dauer, dann die Hilfe des Commanders.
for %%A in (%*) do if /i "%%A"=="-h" echo fk_wurzel_bis - Testzweck: Laedt B 4.4, B 5.4 und B 5.5 sowie das Hauptprogramm fk_wurzel_bis_haupt in GRAFIK und prueft auf dem Papier von SW1, ob Multiplikation und Division der Bausteine zusammen die Quadratwurzeln von 1 bis 5 mit sieben Nachkommastellen richtig rechnen.
for %%A in (%*) do if /i "%%A"=="-h" echo Achtung: Der Ablauf laeuft in echter Trommelzeit und dauert mehrere Minuten.
for %%A in (%*) do if /i "%%A"=="--help" echo fk_wurzel_bis - Testzweck: Laedt B 4.4, B 5.4 und B 5.5 sowie das Hauptprogramm fk_wurzel_bis_haupt in GRAFIK und prueft auf dem Papier von SW1, ob Multiplikation und Division der Bausteine zusammen die Quadratwurzeln von 1 bis 5 mit sieben Nachkommastellen richtig rechnen.
for %%A in (%*) do if /i "%%A"=="--help" echo Achtung: Der Ablauf laeuft in echter Trommelzeit und dauert mehrere Minuten.
call "%~dp0..\..\bedien_commander.bat" %* "%~dp0..\..\Commanderablaeufe\Commanderablaeufe_fuer_Tests\fk_wurzel_bis.commander"
exit /b %ERRORLEVEL%
