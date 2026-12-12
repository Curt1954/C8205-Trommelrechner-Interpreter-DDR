@echo off
rem bis-laden_nim21_bedienbar.bat - startet den Ablauf Commanderablaeufe\bis-laden_nim21_bedienbar.commander unter Windows (duenner Wrapper um ..\bedien_commander.bat; nicht in der Cloud-Sitzung getestet).
rem Aufruf (aus jedem Ordner):  Bedien-Commander\Benutzerscripte\bis-laden_nim21_bedienbar.bat [Schalter des Commanders]   (z. B. --nur-pruefen, --ohne-fenster)
rem Rueckgabewert = der des Commanders (EXIT:<rc> des Scripts, 0 ohne EXIT; 16 Fehler oder Abbruch; 2 falscher Aufruf).
rem Die Trommel wird nicht neu gebaut: GRAFIK arbeitet auf der gemeinsamen Trommel\trommel.txt (KEP und BIS-Minimalprogramm vorausgesetzt, der Ablauf prueft das).
rem Der Ablauf endet ohne Netz aus: GRAFIK laeuft weiter, gespielt wird im SW-Fenster, das Netz schaltet der Spieler am Pult aus.
rem Das Commander-Fenster bleibt nach dem Ende offen (--nachlauf -1), sein Schliessen stoert sonst die Eingabe im SW-Fenster; nach dem Spiel von Hand schliessen.
rem Es wird nicht in einen anderen Ordner gewechselt: relative Pfade im Script gelten ab dem Ordner des Aufrufers.
rem Bei -h oder --help steht zuerst der Testzweck in einem Satz, dann die Hilfe des Commanders.
for %%A in (%*) do if /i "%%A"=="-h" echo bis-laden_nim21_bedienbar - Testzweck: Macht das Spiel Nim mit 21 Hoelzern am Pult spielbereit, sodass man danach nur noch im SW-Fenster die Zuege 1, 2 oder 3 tippen muss.
for %%A in (%*) do if /i "%%A"=="--help" echo bis-laden_nim21_bedienbar - Testzweck: Macht das Spiel Nim mit 21 Hoelzern am Pult spielbereit, sodass man danach nur noch im SW-Fenster die Zuege 1, 2 oder 3 tippen muss.
call "%~dp0..\bedien_commander.bat" --nachlauf -1 %* "%~dp0..\Commanderablaeufe\bis-laden_nim21_bedienbar.commander"
exit /b %ERRORLEVEL%
