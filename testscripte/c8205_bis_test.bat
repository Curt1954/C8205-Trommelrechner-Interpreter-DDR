@echo off
rem c8205_bis_test.bat - Windows-Pendant zu c8205_bis_test.sh: bereitet die Trommel wie am Geraet vor (KEP laden, BIS-Minimalprogramm ueber das KEP von Leser 2 lesen) und fuehrt danach die angegebene Testdatei aus.
rem Aufruf: testscripte\c8205_bis_test.bat TESTDATEI [Schalter ...]
rem Tests der BIS-Bausteine setzen das Minimalprogramm auf der Trommel voraus (Einzelheiten testscripte\bis_ueber_kep_laden.bat). Gearbeitet wird immer im Projektverzeichnis (eine Ebene ueber testscripte).
rem Rueckgabecode: 1 Aufruf falsch, 3 Vorbereiten gescheitert, sonst der des Interpreters (rc 6 bei bewusst falschem Test).
setlocal
set "PYTHONUTF8=1"
rem Python: Umgebungsvariable PYTHON, sonst der Launcher py -3, sonst python
if defined PYTHON goto pyda
where py >nul 2>nul
if errorlevel 1 (set "PYTHON=python") else (set "PYTHON=py -3")
:pyda
cd /d "%~dp0.." || exit /b 1
if "%~1"=="" (echo Aufruf: c8205_bis_test.bat TESTDATEI [Schalter ...] & exit /b 1)
echo === Schritt 1: Trommel vorbereiten, KEP laden, BIS-Minimalprogramm ueber das KEP lesen ===
call testscripte\bis_ueber_kep_laden.bat
if errorlevel 1 exit /b 3
echo.
echo === Schritt 2: %1 ===
rem Soll der Test bewusst Test falsch ergeben, Zeile Pruefungen: False in der Testdatei, laeuft er mit --NO-TERMOUT (Rueckkehrcode bleibt 6).
rem Ohne Pfad wird die Datei auch in Tests gesucht, wie es der Interpreter tut.
set "ZUSATZ="
set "TESTDATEI=%~1"
if not exist "%TESTDATEI%" set "TESTDATEI=Tests\%~1"
if not exist "%TESTDATEI%" goto lauf
%PYTHON% testscripte\bat_hilfe.py enthaelt "%TESTDATEI%" "^Pr.{1,2}fungen:\s*false\s*$"
if not errorlevel 1 set "ZUSATZ=--NO-TERMOUT"
:lauf
call c8205_interpreter.bat %* %ZUSATZ%
exit /b %errorlevel%
