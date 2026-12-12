@echo off
rem op09_eingabeklang.bat - Windows-Pendant zu op09_eingabeklang.sh: Handpruefung H-7 / OP-09, Eingabeklang beim ersten Zeichen im SW-Fenster.
rem Laedt einen Test, Abschnitt Trommeldatei: aus Tests\NAME.test, auf eine FRISCHE, leere Trommel in einer Arbeitskopie (Trommel\trommel.txt bleibt unberuehrt)
rem und startet GRAFIK mit Fenster, mit Ton und mit --DEBUGLOG.
rem Aufruf aus jedem Ordner:   testscripte\op09_eingabeklang.bat [NAME] [--nur-vorbereiten]
rem   NAME  Test in Tests ohne Endung; Vorgabe sw_zwei_ziffern (das Programm waehlt K0/SW selbst an, Zelle 0000 beginnt mit 030 04500, danach 030 04700)
rem   --nur-vorbereiten   nur Trommelkopie anlegen und pruefen, kein Fenster (auch ohne Bildschirm moeglich)
rem Ablauf am Pult:  Netz ein, G, R.  Dann sofort im SW-Fenster als ERSTES Zeichen die Ziffer 2 tippen (Taste kurz und deutlich druecken, loslassen), danach 3.
rem Danach Fenster schliessen (X) und die Zeilen im Log lesen:   findstr /R "Taste Loslassen Eingabeklang" op09_debug.log
rem   SW Taste ... folgt                  Umschaltzeichen angenommen, Zeichen wartet
rem   SW zweite Eingabe beim Loslassen    geliefert
rem   SW Eingabeklang 2 ...               Klang wurde angefordert. Fehlt diese Zeile: Paar, Puffer, zweiter 011. Steht sie da und es blieb still: Tonstrom, Abspielprogramm.
rem Rueckgabecode: 2 Aufruf oder Vorbereitung falsch, sonst der von GRAFIK.
setlocal
set "PYTHONUTF8=1"
rem Python: Umgebungsvariable PYTHON, sonst der Launcher py -3, sonst python
if defined PYTHON goto pyda
where py >nul 2>nul
if errorlevel 1 (set "PYTHON=python") else (set "PYTHON=py -3")
:pyda
cd /d "%~dp0.." || exit /b 2
set "NAME=sw_zwei_ziffern"
set "NUR=0"
:args
if "%~1"=="" goto argsfertig
if /I "%~1"=="--nur-vorbereiten" (set "NUR=1") else (set "NAME=%~1")
shift
goto args
:argsfertig
set "TEST=Tests\%NAME%.test"
if not exist "%TEST%" (echo FEHLER: %TEST% nicht gefunden 1>&2 & exit /b 2)
set "KOPIE=op09_trommel.txt"
%PYTHON% testscripte\bat_hilfe.py trommel_aus_test "%TEST%" "%KOPIE%"
if errorlevel 1 exit /b 2
if not "%NUR%"=="1" goto fenster
%PYTHON% c8205_grafik.py --STUMM --ohne-fenster --BASP 000000 --trommel "%KOPIE%" --entwickler-tasten "H" > nul 2>&1
echo Vorbereitung ok, Rueckgabewert %errorlevel%, kein Fenster gestartet.
exit /b 0
:fenster
echo Start: Netz ein, G, R; dann im SW-Fenster als erstes Zeichen 2 tippen, danach 3.  Log: op09_debug.log
call c8205_grafik.bat --BASP 000000 --trommel "%KOPIE%" --DEBUGLOG op09_debug.log
echo Rueckgabewert %errorlevel%  -  Log: op09_debug.log
exit /b 0
