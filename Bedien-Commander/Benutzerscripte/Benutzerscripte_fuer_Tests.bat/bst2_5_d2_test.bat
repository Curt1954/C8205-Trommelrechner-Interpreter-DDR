@echo off
rem bst2_5_d2_test.bat - Start des Tests von B 4.4 unter Windows (Handbuch Abschnitt 3, T6; Version 0.01-002; nicht in der Cloud-Sitzung getestet).
rem Aufruf (aus jedem Ordner):  Bedien-Commander\Benutzerscripte\Benutzerscripte_fuer_Tests.bat\bst2_5_d2_test.bat [Schalter des Bedien-Commanders]
rem Der Ablauf steht in Bedien-Commander\Commanderablaeufe\Commanderablaeufe_fuer_Tests\bst2_5_d2_test.commander; er laeuft ueber Bedien-Commander\bedien_commander.bat und GRAFIK.
rem Schalter gehen unveraendert an den Bedien-Commander, z. B. --nur-pruefen oder --ohne-fenster. Rueckgabecode = der des Commanders (0 = Test wahr).
rem Bei -h oder --help steht zuerst der Testzweck in einem Satz, dann die Hilfe des Commanders.
for %%A in (%*) do if /i "%%A"=="-h" echo bst2_5_d2_test - Testzweck: Prueft, ob B 2.5 zusammen mit B 4.4 Externbefehle richtig ausfuehrt und mit dem Kennzeichen D2 den Inhalt von 7777 als ganze Dezimalzahl druckt, sodass die Stanzer-Ausgabe der Soll-Datei entspricht.
for %%A in (%*) do if /i "%%A"=="--help" echo bst2_5_d2_test - Testzweck: Prueft, ob B 2.5 zusammen mit B 4.4 Externbefehle richtig ausfuehrt und mit dem Kennzeichen D2 den Inhalt von 7777 als ganze Dezimalzahl druckt, sodass die Stanzer-Ausgabe der Soll-Datei entspricht.
set "HIER=%~dp0"
set "WURZEL=%HIER%..\..\.."
if not exist "%WURZEL%\Bedien-Commander\bedien_commander.bat" (
    echo FEHLER: bedien_commander.bat nicht gefunden unter %WURZEL% 1>&2
    exit /b 16
)
call "%WURZEL%\Bedien-Commander\bedien_commander.bat" %* "%WURZEL%\Bedien-Commander\Commanderablaeufe\Commanderablaeufe_fuer_Tests\bst2_5_d2_test.commander"
exit /b %ERRORLEVEL%
