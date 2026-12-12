@echo off
rem anschlusszellentest-BIS_sw_klick.bat - startet den Ablauf Commanderablaeufe\Commanderablaeufe_fuer_Tests\anschlusszellentest-BIS_sw_klick.commander unter Windows (duenner Wrapper um ..\..\bedien_commander.bat; nicht in der Cloud-Sitzung getestet).
rem Aufruf (aus jedem Ordner):  Bedien-Commander\Benutzerscripte\Benutzerscripte_fuer_Tests.bat\anschlusszellentest-BIS_sw_klick.bat [Schalter des Commanders]   (z. B. --nur-pruefen, --ohne-fenster)
rem Rueckgabewert = der des Commanders (EXIT:<rc> des Scripts, 0 ohne EXIT; 16 Fehler oder Abbruch; 2 falscher Aufruf).
rem Es wird nicht in einen anderen Ordner gewechselt: relative Pfade im Script gelten ab dem Ordner des Aufrufers.
rem Bei -h oder --help steht zuerst der Testzweck in einem Satz, dann die Hilfe des Commanders.
for %%A in (%*) do if /i "%%A"=="-h" echo anschlusszellentest-BIS_sw_klick - Testzweck: Zeigt, ob ein Baustein ueber die Anschlusszellen richtig mit dem BIS-Minimalprogramm verbunden ist und ob SW1KLICK am Schreibwerk so tippt, dass der Rechner jedes Zeichen annimmt.
for %%A in (%*) do if /i "%%A"=="--help" echo anschlusszellentest-BIS_sw_klick - Testzweck: Zeigt, ob ein Baustein ueber die Anschlusszellen richtig mit dem BIS-Minimalprogramm verbunden ist und ob SW1KLICK am Schreibwerk so tippt, dass der Rechner jedes Zeichen annimmt.
call "%~dp0..\..\bedien_commander.bat" %* "%~dp0..\..\Commanderablaeufe\Commanderablaeufe_fuer_Tests\anschlusszellentest-BIS_sw_klick.commander"
exit /b %ERRORLEVEL%
