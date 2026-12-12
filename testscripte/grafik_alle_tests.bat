@echo off
rem grafik_alle_tests.bat - Windows-Pendant zu grafik_alle_tests.sh: alle Pruefungen von Stufe 1 nacheinander (ein Kern: NICHT parallel starten).
rem Aufruf (aus dem Projektordner oder von ueberall):  testscripte\grafik_alle_tests.bat [--schnell]
rem   --schnell   ohne die beiden Gleichwertigkeitslaeufe TEST/GRAFIK (die dauern am laengsten)
rem Ergebnis: je Block eine Zeile OK/FEHLER, am Ende eine Summe; Rueckgabecode 0 nur, wenn alle Bloecke bestanden haben.
rem Unterschiede zur .sh: keine Zeitangabe je Block; der Block C-Module (make test-alle) laeuft nur, wenn make im Pfad ist, sonst wird er uebersprungen und gemeldet.
rem Fuer die Stresstest-Schleife (3 x 6 s) stehen drei einzelne Bloecke.
setlocal
set "PYTHONUTF8=1"
rem Python: Umgebungsvariable PYTHON, sonst der Launcher py -3, sonst python
if defined PYTHON goto pyda
where py >nul 2>nul
if errorlevel 1 (set "PYTHON=python") else (set "PYTHON=py -3")
:pyda
cd /d "%~dp0.." || exit /b 2
set "PYTHONWARNINGS=ignore::ResourceWarning"
set "PYTHONDONTWRITEBYTECODE=1"
set "C8205_FENSTERLAGE=aus"
set "LOG=%TEMP%\grafik_alle_%RANDOM%"
mkdir "%LOG%" || exit /b 2
set /a OK=0
set /a FEHLER=0
set "HILFE=%PYTHON% testscripte\bat_hilfe.py"
rem OP-19: Trommel\trommel.txt und trommel.basp duerfen sich waehrend des Sammellaufs nicht aendern. Stand vor dem ersten Block merken, der letzte Block vergleicht.
%PYTHON% -I testscripte\grafik_trommel_waechter.py merken "%LOG%\trommel_stand.json"
if errorlevel 1 (echo FEHLER  Trommelwaechter: Stand vor dem Lauf nicht zu merken & set /a FEHLER+=1)
call :block "Kern (grafik_kern_tests)"                  %PYTHON% testscripte\grafik_kern_tests.py
call :block "Geraete (grafik_geraete_tests)"            %PYTHON% testscripte\grafik_geraete_tests.py
call :block "Checkpoint 4 (Geraetefehler, H, Stanzer)"  %PYTHON% testscripte\grafik_checkpoint4_tests.py
call :block "Checkpoint 5 (Korb, Leser, Stanzer)"       %PYTHON% testscripte\grafik_checkpoint5_tests.py
call :block "Stufe 2 (Pult-Steuerung, Fenster mit Ersatzmodul)" %PYTHON% testscripte\grafik_pult_tests.py
call :block "Stufe 3 (SW-Fenster: Logik, Eingabe, Ersatzmodul)" %PYTHON% -I testscripte\grafik_sw_tests.py
call :block "Stufe 3 (Ende-zu-Ende: ziffern, sw_zwei_ziffern, Schalter SW)" %PYTHON% -I testscripte\grafik_sw_ende_zu_ende.py
call :block "Stufe 3 (SW-Eingabe ueber Pult-Tasten, Lage des SW)" %PYTHON% -I testscripte\grafik_sw_pult_test.py
call :block "Stufe 4 (Toene: Mischer, Rechnerton, Leser, Stanzer, Schreibwerkzeit, Klangwahl, Selektor SW, Ausfall)" %PYTHON% -I testscripte\grafik_stufe4_tests.py
call :block "Stufe 5 (--MODUS: Standard GRAFIK, TEST wie bisher, Wrapper)" %PYTHON% -I testscripte\grafik_stufe5_tests.py
call :block "Tastaturbelegung (--TASTATUR de oder en)"       %PYTHON% -I testscripte\grafik_tastatur_tests.py
call :block "Abstand Umschalttaste und Zeichentaste (G4-011)" %PYTHON% -I testscripte\grafik_sw_abstand_tests.py
call :block "Signalschnittstelle Pult-Port (--PULTPORT, grafik_pultport.py)" %PYTHON% -I testscripte\grafik_pultport_tests.py
call :block "Bedien-Commander gegen den echten Port (bedien_commander.py)" %PYTHON% -I testscripte\bedien_commander_tests.py
call :block "Stufe 3 (Trockenlauf des Tk-Tests, ohne Tkinter; echter Lauf: testscripte\grafik_sw_tk_test.py)" %PYTHON% -I testscripte\grafik_sw_tk_test.py --ohne-tk --bericht "%LOG%\sw_tk_trocken.txt"
call :block "Stufe 2 (Stresstest Pult/Rechner-Thread, 6 s, Startwert 3)" %PYTHON% -I testscripte\grafik_pult_stress.py 6 3
call :block "Stufe 2 (Stresstest Pult/Rechner-Thread, 6 s, Startwert 5)" %PYTHON% -I testscripte\grafik_pult_stress.py 6 5
call :block "Stufe 2 (Stresstest Pult/Rechner-Thread, 6 s, Startwert 6)" %PYTHON% -I testscripte\grafik_pult_stress.py 6 6
call :block "Taktmitschrift (--taktprotokoll, G4-025)"  %PYTHON% -I testscripte\grafik_takt_tests.py
call :block "Taktprotokoll Auswertung (Schleife und Takte, TS-002)" %PYTHON% -I testscripte\grafik_takt_schleife_tests.py
call :block "Befehlsprotokoll (--befehlsprotokoll, BL-002)" %PYTHON% -I testscripte\grafik_befehlslog_tests.py
pushd c-module\python
call :block "Trommel-Erweiterungsmodul (Python)" %PYTHON% -m unittest test_c8205_trommel
popd
where make >nul 2>nul
if errorlevel 1 goto ohnemake
pushd c-module
call :block "C-Module: make test-alle (3 Testrahmen)" make test-alle
make clean >nul 2>&1
popd
goto nachmake
:ohnemake
echo UEBERSPRUNGEN  C-Module: make test-alle, make nicht im Pfad
:nachmake
if /I "%~1"=="--schnell" goto nachgleich
call :block "Gleichwertigkeit TEST/GRAFIK (--alle)"     %PYTHON% testscripte\grafik_gleichwertigkeit.py --alle
call :block "Gleichwertigkeit mit neuen Geraeten"       %PYTHON% testscripte\grafik_gleichwertigkeit.py --neue-geraete
:nachgleich
call :block "Trommelwaechter (Selbsttest mit Gegenproben)" %PYTHON% -I testscripte\grafik_trommel_waechter_tests.py
call :block "Trommelwaechter (trommel.txt und trommel.basp unveraendert)" %PYTHON% -I testscripte\grafik_trommel_waechter.py pruefen "%LOG%\trommel_stand.json"
echo ----
echo Bloecke bestanden: %OK%, fehlgeschlagen: %FEHLER%
rd /s /q "%LOG%" 2>nul
if %FEHLER% EQU 0 exit /b 0
exit /b 1

:block
rem block "Name" Befehl ...   (Befehl bis zu 9 Teile)
set "NAME=%~1"
shift
set "LOGD=%LOG%\%OK%_%FEHLER%.log"
%1 %2 %3 %4 %5 %6 %7 %8 %9 > "%LOGD%" 2>&1
if errorlevel 1 goto blockfehler
echo OK       %NAME%
set /a OK+=1
exit /b 0
:blockfehler
echo FEHLER   %NAME%   (Ausgabe unten)
set /a FEHLER+=1
for /f "usebackq delims=" %%L in (`%HILFE% ende "%LOGD%" 40`) do echo         ^| %%L
exit /b 0
