@echo off
rem gk_ausgabe_sw_klick.bat - startet den Ablauf Commanderablaeufe\Commanderablaeufe_fuer_Tests\gk_ausgabe_sw_klick.commander unter Windows (duenner Wrapper um ..\..\bedien_commander.bat; nicht in der Cloud-Sitzung getestet).
rem Aufruf (aus jedem Ordner):  Bedien-Commander\Benutzerscripte\Benutzerscripte_fuer_Tests.bat\gk_ausgabe_sw_klick.bat [Schalter des Commanders]   (z. B. --nur-pruefen, --ohne-fenster)
rem Rueckgabewert = der des Commanders (EXIT:<rc> des Scripts, 0 ohne EXIT; 16 Fehler oder Abbruch; 2 falscher Aufruf).
rem Es wird nicht in einen anderen Ordner gewechselt: relative Pfade im Script gelten ab dem Ordner des Aufrufers.
rem Bei -h oder --help steht zuerst der Testzweck in einem Satz, dann die Hilfe des Commanders.
for %%A in (%*) do if /i "%%A"=="-h" echo gk_ausgabe_sw_klick - Testzweck: Test der Gleitkommaausgabe gk_ausgabe.
for %%A in (%*) do if /i "%%A"=="--help" echo gk_ausgabe_sw_klick - Testzweck: Test der Gleitkommaausgabe gk_ausgabe.
call "%~dp0..\..\bedien_commander.bat" %* "%~dp0..\..\Commanderablaeufe\Commanderablaeufe_fuer_Tests\gk_ausgabe_sw_klick.commander"
exit /b %ERRORLEVEL%
