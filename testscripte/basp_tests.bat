@echo off
rem basp_tests.bat - Windows-Pendant zu basp_tests.sh, Version 0.01-001
rem Prueft die Bahnsperrenschalter --BASP im TEST-Interpreter: ein Schreibbefehl auf eine gesperrte Bahn (Bahn = Adresse / 0040) wird verworfen und im Protokoll gezaehlt;
rem Vorbelegung durch die Testzeilen und --LOADONLY bleiben ungesperrt. Proben: Tests\mini.test (schreibt Zelle 0002 = Bahn 0) und eine erzeugte Probe, die Zelle 0050 (Bahn 1) schreibt.
rem Aufruf (von ueberall): testscripte\basp_tests.bat      Rueckgabecode: 0 = alle Proben wie erwartet, 1 = Abweichung, 2 = Umgebungsfehler.
setlocal
set "PYTHONUTF8=1"
rem Python: Umgebungsvariable PYTHON, sonst der Launcher py -3, sonst python
if defined PYTHON goto pyda
where py >nul 2>nul
if errorlevel 1 (set "PYTHON=python") else (set "PYTHON=py -3")
:pyda
cd /d "%~dp0.." || exit /b 2
set "HILFE=%PYTHON% testscripte\bat_hilfe.py"
if not exist Tests\mini.test goto fehlt
if not exist Trommel\Trommelvorlagen\Leertrommel.txt goto fehlt
set "PTMP=%TEMP%\basp_tests_%RANDOM%"
mkdir "%PTMP%" || exit /b 2
%HILFE% basp_bahn1 "%PTMP%\bahn1.test" || exit /b 2
set "FEHL=0"
rem probe NAME TESTDATEI BASP ERWARTETER_RC MUSTER_ODER_MINUS
call :probe mini  Tests\mini.test       000000 0 "-"
call :probe mini  Tests\mini.test       100000 6 "gesperrte_schreibzugriffe: 1 (Zellen: 0002)"
call :probe mini  Tests\mini.test       011111 0 "-"
call :probe mini  Tests\mini.test       111111 6 "gesperrte_schreibzugriffe: 1 (Zellen: 0002)"
call :probe mini  Tests\mini.test       100001 6 "gesperrte_schreibzugriffe: 1 (Zellen: 0002)"
call :probe bahn1 "%PTMP%\bahn1.test"  000000 0 "-"
call :probe bahn1 "%PTMP%\bahn1.test"  100000 0 "gesperrte_schreibzugriffe: 0"
call :probe bahn1 "%PTMP%\bahn1.test"  110000 6 "gesperrte_schreibzugriffe: 1 (Zellen: 0050)"
call :probe bahn1 "%PTMP%\bahn1.test"  101000 0 "gesperrte_schreibzugriffe: 0"
call :probe bahn1 "%PTMP%\bahn1.test"  111000 6 "gesperrte_schreibzugriffe: 1 (Zellen: 0050)"
rem Vorbelegung und --LOADONLY werden nicht gesperrt: mit --BASP=111111 steht der Wert trotzdem auf der Trommel
copy /Y Trommel\Trommelvorlagen\Leertrommel.txt "%PTMP%\trommel.txt" > nul
%PYTHON% -I c8205_interp.py --MODUS=TEST --trommel "%PTMP%\trommel.txt" --out "%PTMP%\prot" --BASP=111111 --LOADONLY "%PTMP%\bahn1.test" > "%PTMP%\aus.txt" 2>&1
set "R=%errorlevel%"
if not "%R%"=="0" goto loadfehler
%HILFE% enthaelt "%PTMP%\trommel.txt" "^0001: 00000000017$"
if errorlevel 1 goto loadfehler
%HILFE% enthaelt "%PTMP%\trommel.txt" "^0004: 00000050240$"
if errorlevel 1 goto loadfehler
echo OK     --LOADONLY bei --BASP=111111 schreibt trotzdem, rc %R%
goto ende
:loadfehler
echo FEHLER --LOADONLY bei --BASP=111111: rc %R%, Zellen nicht auf der Trommel
set "FEHL=1"
:ende
rd /s /q "%PTMP%" 2>nul
if "%FEHL%"=="0" (echo basp_tests: alle Proben wie erwartet & exit /b 0)
echo basp_tests: ABWEICHUNG
exit /b 1
:fehlt
echo basp_tests: Tests\mini.test oder Leertrommel.txt fehlt 1>&2
exit /b 2

:probe
set "NAME=%~1"
set "TEST=%~2"
set "BASP=%~3"
set "RCERW=%~4"
set "MUSTER=%~5"
copy /Y Trommel\Trommelvorlagen\Leertrommel.txt "%PTMP%\trommel.txt" > nul
%PYTHON% -I c8205_interp.py --MODUS=TEST --trommel "%PTMP%\trommel.txt" --out "%PTMP%\prot" --BASP=%BASP% "%TEST%" > "%PTMP%\aus.txt" 2>&1
set "R=%errorlevel%"
set "OK=1"
if not "%R%"=="%RCERW%" set "OK=0"
if not "%MUSTER%"=="-" goto mitmuster
rem ohne Sperre darf die Zeile gesperrte_schreibzugriffe nicht erscheinen
%HILFE% enthaeltfest "%PTMP%\aus.txt" "gesperrte_schreibzugriffe"
if not errorlevel 1 set "OK=0"
goto auswerten
:mitmuster
%HILFE% enthaeltfest "%PTMP%\aus.txt" "%MUSTER%"
if errorlevel 1 set "OK=0"
:auswerten
if "%OK%"=="1" goto probegut
echo FEHLER %NAME% --BASP=%BASP%: rc %R% statt %RCERW%, Muster %MUSTER%
set "FEHL=1"
exit /b 0
:probegut
echo OK     %NAME% --BASP=%BASP%, rc %R%
exit /b 0
