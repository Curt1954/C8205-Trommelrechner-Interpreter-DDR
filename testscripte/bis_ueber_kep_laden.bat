@echo off
rem bis_ueber_kep_laden.bat - Windows-Pendant zu bis_ueber_kep_laden.sh, Version 0.01-001
rem Bereitet die Trommel wie am Geraet vor: 1. das KEP kommt mit dem TEST-Interpreter auf die leere Trommel, 2. das KEP liest das BIS-Minimalprogramm (.kep) von Leser 2.
rem Aufruf (von ueberall):  testscripte\bis_ueber_kep_laden.bat [--trommel DATEI]
rem   ohne --trommel: Trommel\trommel.txt; mit --trommel DATEI: diese Trommeldatei (wird geleert, dann KEP + BIS)
rem Schritt 1: Lochstreifen\das_KEP_im_TEST-Format\bsp_5_18_kep.test mit --LOADONLY. Schritt 2: Tests\BIS-laden_ueber_KEP.test, Leser-Ordner Test-virtuelleGeraete\Leser2_BIS
rem mit frischer Kopie von Lochstreifen\im_KEP-Format\BIS-Minimalprogramm\BIS-Minimalprogramm.kep und dem Stopp-Band 2_stopp.txt; auf 120 s begrenzt (rc 124 hier rc 3).
rem Rueckgabecode: 0 in Ordnung, 3 Laden gescheitert.
setlocal
set "PYTHONUTF8=1"
rem Python: Umgebungsvariable PYTHON, sonst der Launcher py -3, sonst python
if defined PYTHON goto pyda
where py >nul 2>nul
if errorlevel 1 (set "PYTHON=python") else (set "PYTHON=py -3")
:pyda
set "TROMMEL="
if /I not "%~1"=="--trommel" goto ohnetr
if "%~2"=="" (echo bis_ueber_kep_laden: --trommel ohne Datei 1>&2 & exit /b 3)
set "TROMMEL=--trommel "%~f2""
:ohnetr
cd /d "%~dp0.." || exit /b 3
set "KEP=Lochstreifen\das_KEP_im_TEST-Format\bsp_5_18_kep.test"
set "BISLADEN=Tests\BIS-laden_ueber_KEP.test"
set "BISKEP=Lochstreifen\im_KEP-Format\BIS-Minimalprogramm\BIS-Minimalprogramm.kep"
set "LESER2=Test-virtuelleGeraete\Leser2_BIS"
for %%F in ("%KEP%" "%BISLADEN%" "%BISKEP%" "%LESER2%\2_stopp.txt") do if not exist %%F echo bis_ueber_kep_laden: Datei fehlt: %%~F 1>&2 & exit /b 3
echo --- KEP laden, %KEP% ---
%PYTHON% -I c8205_interp.py --MODUS=TEST --LOADONLY %TROMMEL% "%KEP%" < nul
if errorlevel 1 goto kepfehler
echo --- BIS-Minimalprogramm ueber das KEP laden, Leser 2: %BISKEP% ---
copy /Y "%BISKEP%" "%LESER2%\1_BIS-Minimalprogramm.kep" > nul
if errorlevel 1 goto kopierfehler
%PYTHON% testscripte\bat_hilfe.py zeitgrenze 120 %PYTHON% -I c8205_interp.py --MODUS=TEST %TROMMEL% "%BISLADEN%"
set "RC=%errorlevel%"
if not "%RC%"=="0" goto bisfehler
exit /b 0
:kepfehler
echo FEHLER: KEP laden gescheitert 1>&2
exit /b 3
:kopierfehler
echo FEHLER: %BISKEP% nicht kopiert 1>&2
exit /b 3
:bisfehler
echo FEHLER: BIS laden ueber das KEP gescheitert, rc %RC%, 124 = Zeitgrenze, Stopp-Band fehlt? 1>&2
exit /b 3
