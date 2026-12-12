@echo off
rem anschlusszellentest-BIS.bat - startet den Ablauf Commanderablaeufe\Commanderablaeufe_fuer_Tests\anschlusszellentest-BIS.commander unter Windows (duenner Wrapper um ..\..\bedien_commander.bat; nicht in der Cloud-Sitzung getestet).
rem Aufruf (aus jedem Ordner):  Bedien-Commander\Benutzerscripte\Benutzerscripte_fuer_Tests.bat\anschlusszellentest-BIS.bat [Schalter des Commanders]   (z. B. --nur-pruefen, --ohne-fenster)
rem Rueckgabewert = der des Commanders (EXIT:<rc> des Scripts, 0 ohne EXIT; 16 Fehler oder Abbruch; 2 falscher Aufruf).
rem Es wird nicht in einen anderen Ordner gewechselt: relative Pfade im Script gelten ab dem Ordner des Aufrufers.
rem Bei -h oder --help steht zuerst der Testzweck in einem Satz, dann die Hilfe des Commanders.
for %%A in (%*) do if /i "%%A"=="-h" echo anschlusszellentest-BIS - Testzweck: Zeigt, ob man sich beim Programmieren eigener Bausteine darauf verlassen kann, dass das BIS-Minimalprogramm auf der Trommel alle zehn Anschlusszellen richtig anspringt und danach wieder Kennzeichen annimmt.
for %%A in (%*) do if /i "%%A"=="--help" echo anschlusszellentest-BIS - Testzweck: Zeigt, ob man sich beim Programmieren eigener Bausteine darauf verlassen kann, dass das BIS-Minimalprogramm auf der Trommel alle zehn Anschlusszellen richtig anspringt und danach wieder Kennzeichen annimmt.
call "%~dp0..\..\bedien_commander.bat" %* "%~dp0..\..\Commanderablaeufe\Commanderablaeufe_fuer_Tests\anschlusszellentest-BIS.commander"
exit /b %ERRORLEVEL%
