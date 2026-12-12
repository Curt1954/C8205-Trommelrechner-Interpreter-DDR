@echo off
rem pj2-bis_minimalprogramm_test.bat - Windows-Pendant zu pj2-bis_minimalprogramm_test.sh, Version 0.01-001
rem Testzweck: Man weiss danach, ob das BIS-Minimalprogramm und das Pruefprogramm mit den Druckunterprogrammen sich bauen und auf die Trommel laden lassen, bevor man sie im GRAFIK-Interpreter von Hand ausprobiert.
rem Aufruf (von ueberall):  testscripte\pj2-bis_minimalprogramm_test.bat [--NO_GRAFIK] [BASISNAME [AUSWAHL]]
rem   --NO_GRAFIK  GRAFIK-Interpreter nach dem Laden nicht starten; BASISNAME Minimalprogramm ohne .asm in Assembler\Claude\BIS-Minimalprogramm; AUSWAHL Nummer oder Kurzname des Pruefprogramms ohne Menue
rem Zusammenhang und Pruefprogramme: Kopf von pj2-bis_minimalprogramm_test.sh. Die Trommel wird nicht zurueckgesetzt.
rem Abweichung zur .sh: die Liste der Pruefprogramme hat hier genau einen Eintrag (PP1_...); ein weiterer braucht Menuezeile und Auswahlzweig.
rem Rueckgabecode: 0 in Ordnung, 1 Fehler.
setlocal
set "PYTHONUTF8=1"
if defined PYTHON goto pyda
where py >nul 2>nul
if errorlevel 1 (set "PYTHON=python") else (set "PYTHON=py -3")
:pyda
cd /d "%~dp0.."
if errorlevel 1 exit /b 1
set "PP1_KURZ=alle-druck-up"
set "PP1_BESCHR=Alle Druckunterprogramme nacheinander: Adressdruck, Befehlsdruck, Triadendruck"
set "PP1_BASIS=pj2-bis-minimalprogramm-alle-druck-up"
set "PAR1="
set "PARLV="
set "NOGRAFIK=0"
:argl
if "%~1"=="" goto argende
if /I "%~1"=="--NO_GRAFIK" goto nog
if /I "%~1"=="--NO-GRAFIK" goto nog
if defined PAR1 goto zweiter
set "PAR1=%~1"
shift /1
goto argl
:zweiter
if not defined PARLV set "PARLV=%~1"
shift /1
goto argl
:nog
set "NOGRAFIK=1"
shift /1
goto argl
:argende
set "BN=BIS-Minimalprogramm"
if defined PAR1 set "BN=%PAR1%"
set "DIR=Assembler\Projekt_2"
set "MPDIR=Assembler\Claude\BIS-Minimalprogramm"
rem Minimalprogramm und das vorhandene Pruefprogramm neu bauen, Abbruch bei Assemblerfehlern
pushd Assembler
call c82ass.bat -p Claude/BIS-Minimalprogramm -s "%BN%.asm"
if errorlevel 1 goto asmfehler
if not exist "..\%DIR%\%PP1_BASIS%.asm" goto ohnepp
call c82ass.bat -p Projekt_2 -s "%PP1_BASIS%.asm"
if errorlevel 1 goto asmfehler
:ohnepp
popd
rem Minimalprogramm auf die Trommel laden, Test nicht ausfuehren
echo.
echo python3 c8205_interp.py --MODUS=TEST "%MPDIR%\%BN%.test" --LOADONLY
%PYTHON% c8205_interp.py --MODUS=TEST "%MPDIR%\%BN%.test" --LOADONLY
echo head -n 30 .\Trommel\trommel.txt
%PYTHON% testscripte\bat_hilfe.py anfang Trommel\trommel.txt 30
%PYTHON% testscripte\bat_hilfe.py trommel_pruefen Minimalprogramm
if errorlevel 1 exit /b 1
set "FRAGE="
if defined PARLV (set "FRAGE=%PARLV%" & goto auswahl)
:menue
echo.
if exist "%DIR%\%PP1_BASIS%.asm" (echo 1 -- %PP1_BESCHR%) else (echo 1 -- %PP1_BESCHR%  - noch nicht vorhanden -)
echo.
echo Nummer oder Kurzname auswaehlen, 0 = Ende
set "FRAGE="
set /p "FRAGE="
:auswahl
if "%FRAGE%"=="" goto nachschleife
if "%FRAGE%"=="0" goto nachschleife
set "IDX="
if "%FRAGE%"=="1" set "IDX=1"
if /I "%FRAGE%"=="%PP1_KURZ%" set "IDX=1"
if defined IDX goto gewaehlt
echo Unbekannte Auswahl: %FRAGE%
if defined PARLV exit /b 1
goto menue
:gewaehlt
if exist "%DIR%\%PP1_BASIS%.asm" goto vorhanden
echo Pruefprogramm %PP1_KURZ% ist noch nicht vorhanden: %DIR%\%PP1_BASIS%.asm
if defined PARLV exit /b 1
goto menue
:vorhanden
rem Pruefprogramm zusaetzlich laden, das Minimalprogramm bleibt auf der Trommel
%PYTHON% c8205_interp.py --MODUS=TEST "%DIR%\%PP1_BASIS%.test" --LOADONLY
%PYTHON% testscripte\bat_hilfe.py trommel_pruefen %PP1_KURZ%
if errorlevel 1 goto mpweg
echo %PP1_BESCHR%: im Minimalprogramm den Sofortbefehl 000 2000 eingeben:  1 0 0 0 0 0 2 0 0 0 0 0 0 .
:nachschleife
if "%NOGRAFIK%"=="1" goto ohnegrafik
call c8205_grafik.bat --HWCHECK
exit /b %errorlevel%
:ohnegrafik
echo --NO_GRAFIK: GRAFIK-Interpreter wird nicht gestartet
exit /b 0
:mpweg
echo Das Minimalprogramm steht nicht mehr auf der Trommel, Marke #TROMMEL=LEER in %DIR%\%PP1_BASIS%.test?
exit /b 1
:asmfehler
popd
echo Assemblerlauf fehlgeschlagen
exit /b 1
