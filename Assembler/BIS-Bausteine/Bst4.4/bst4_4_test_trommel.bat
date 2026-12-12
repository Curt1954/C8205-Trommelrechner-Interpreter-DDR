@echo off
rem bst4_4_test_trommel.bat - Windows-Pendant zu bst4_4_test_trommel.sh, Version 0.01-001
rem Testzweck: Man hat danach eine Test-Trommel mit KEP, BIS-Minimalprogramm und geladenem Baustein B 4.4 und weiss, dass dieser Ladevorgang in Ordnung ist.
rem Aufruf (von ueberall):  Assembler\BIS-Bausteine\Bst4.4\bst4_4_test_trommel.bat [ZIELDATEI]
rem   Vorgabe der Zieldatei: Assembler\Claude\bst4_4_test\trommel_mp_b44.txt (die Trommeldatei, die ;#TROMMELDATEI im Testprogramm nennt)
rem   B44_TEST_HLA=OKTAL  Ladeadresse des Bausteins, Vorgabe 0400
rem Verfahren: bst4_4_ladetest.bat behaelt mit B44_ARBEIT den Stand nach dem Laden (trommel_geladen.txt); die drei Starterzellen des Ladetests werden auf den Stand der MP-Trommel zurueckgesetzt.
rem Die Trommel ist ein Erzeugnis des Bausteins: nach jeder Aenderung an bst4_4.asm neu bauen.
rem Rueckgabecode: 0 Trommel gebaut, sonst der von bst4_4_ladetest.bat (1 Pruefung fehlgeschlagen, 3 Umgebungsfehler).
setlocal
set "PYTHONUTF8=1"
if defined PYTHON goto pyda
where py >nul 2>nul
if errorlevel 1 (set "PYTHON=python") else (set "PYTHON=py -3")
:pyda
set "ORT=%~dp0"
for %%I in ("%~dp0..\..\..") do set "ROOT=%%~fI"
set "HLA=0400"
if defined B44_TEST_HLA set "HLA=%B44_TEST_HLA%"
set "ZIEL=%ROOT%\Assembler\Claude\bst4_4_test\trommel_mp_b44.txt"
if not "%~1"=="" for %%I in ("%~1") do set "ZIEL=%%~fI"
set "W=%TEMP%\b44trommel_%RANDOM%%RANDOM%"
mkdir "%W%"
if errorlevel 1 exit /b 3
set "STA=4000"
set "B44_HLA=%HLA%"
set "B44_STA=%STA%"
set "B44_ARBEIT=%W%"
call "%ORT%bst4_4_ladetest.bat" > "%W%\ladetest.ausgabe" 2>&1
set "RC=%errorlevel%"
%PYTHON% "%ROOT%\testscripte\bat_hilfe.py" ende "%W%\ladetest.ausgabe" 3
if not "%RC%"=="0" goto ladefehler
%PYTHON% -I "%ROOT%\testscripte\bat_hilfe.py" starter_zurueck "%W%\trommel_minimal.txt" "%W%\trommel_geladen.txt" "%ZIEL%" %STA%
set "RC=%errorlevel%"
rd /s /q "%W%"
if not "%RC%"=="0" exit /b 3
exit /b 0
:ladefehler
echo bst4_4_test_trommel: Ladetest rc %RC%, keine Trommel gebaut
rd /s /q "%W%"
exit /b %RC%
