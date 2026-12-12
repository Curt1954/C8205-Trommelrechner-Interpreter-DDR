@echo off
rem grafik_messen_pfad.bat - Windows-Pendant zu grafik_messen_pfad.sh: laedt ein assembliertes Programm auf eine Nulltrommel und misst einen Lauf im GRAFIK-Interpreter
rem Aufruf (aus dem Projektverzeichnis, nach dem Assemblieren und Testen des Programms):
rem   testscripte\grafik_messen_pfad.bat Claude/eingabeprogramm_wort2z eingabeprogramm_wort2z BANDDATEI [START_ADRESSE [SPRUNG]]
rem BANDDATEI: Lochstreifen als Textdatei (eine Zeile je Lochzeile, 8 Bit). Ausgabe: Takte je Befehl ab START_ADRESSE (Vorgabe 3006).
rem SPRUNG (oktal, optional): fuer Programme, die nicht auf Zelle 0000 anlaufen: in der MESSKOPIE der Trommel wird Zelle 0000 := 000 SPRUNG gesetzt, dann startet H G R dort.
rem Die Dateien liegen in %TEMP%\pfadmessung; Protokoll: %TEMP%\pfadmessung\takt.tsv. Fuer Zweige und Schleifen danach:
rem   python testscripte\grafik_takt_schleife.py %TEMP%\pfadmessung\takt.tsv --befehl ANKERADRESSE --takte --voll
rem Rueckgabecode: der des letzten Programms, 2 Aufruf falsch.
setlocal
set "PYTHONUTF8=1"
rem Python: Umgebungsvariable PYTHON, sonst der Launcher py -3, sonst python
if defined PYTHON goto pyda
where py >nul 2>nul
if errorlevel 1 (set "PYTHON=python") else (set "PYTHON=py -3")
:pyda
cd /d "%~dp0.." || exit /b 2
if "%~3"=="" (echo Aufruf: grafik_messen_pfad.bat ORDNER NAME BANDDATEI [START_ADRESSE [SPRUNG]] & exit /b 2)
set "HILFE=%PYTHON% testscripte\bat_hilfe.py"
set "O=%~1"
set "N=%~2"
set "BAND=%~3"
set "START=%~4"
if "%START%"=="" set "START=3006"
set "W=%TEMP%\pfadmessung"
if exist "%W%" rd /s /q "%W%"
mkdir "%W%\l1" "%W%\l2" || exit /b 2
%HILFE% nulltrommel "%W%\tr.txt" || exit /b 2
%PYTHON% -I c8205_interp.py --MODUS=TEST --LOADONLY --trommel "%W%\tr.txt" "Assembler\%O%\%N%.test" > nul 2>&1
if not "%~5"=="" %HILFE% zelle0 "%W%\tr.txt" "%~5"
copy /Y "%BAND%" "%W%\l1\band.txt" > nul || exit /b 2
%HILFE% zeitgrenze 120 %PYTHON% c8205_grafik.py --ohne-fenster --STUMM --trommelzeit schnell --trommel "%W%\tr.txt" --leser1 "%W%\l1" --leser2 "%W%\l2" --entwickler-tasten "H G K1 R" --taktprotokoll "%W%\takt.tsv" > "%W%\grafik.txt" 2>&1
findstr /B /C:"Ende" "%W%\grafik.txt"
%PYTHON% testscripte\grafik_pfad_takte.py "%W%\takt.tsv" %START%
exit /b %errorlevel%
