@echo off
rem compute_all_tests.bat - Windows-Pendant zu compute_all_tests.sh: fuehrt alle Testauftraege in Tests aus und meldet nur Abweichungen (Rueckkehrcode weder 0 noch 4).
rem Gearbeitet wird immer im Projektverzeichnis (eine Ebene ueber testscripte). Je Lauf wird die Ausgabe des Interpreters aufgefangen; bei Abweichung erscheinen hoechstens 3 Zeilen (die letzten), sonst nichts.
rem Nach 3 Laeufen mit rc 1 oder 2 (Umgebungs- oder Aufruffehler) bricht das Skript ab (rc 3). Letzte Zeile immer: compute_all_tests: N Laeufe, M Abweichungen.
rem Rueckgabecode: 0 = keine Abweichung, 1 = Abweichungen, 3 = Abbruch.
rem Nicht uebernommen aus der .sh: die Vorpruefung auf Dateinamen mit Umlaut (Falle 3 der CLAUDE.md betrifft das Entpacken mit unzip unter Linux).
rem Rueckkehrcode 6 bei einer Testdatei mit der Kopfzeile Pruefungen: False (mit Umlaut) wird nicht gemeldet, der Test soll bewusst Test falsch ergeben.
rem Die Geraete der Tests stehen als Zeilen --leser1 / --leser2 / --sw-ausgabe / --k0 in den Testdateien selbst; hier wird nur der Stanzer 1 global vorgegeben.
setlocal
set "PYTHONUTF8=1"
rem Python: Umgebungsvariable PYTHON, sonst der Launcher py -3, sonst python
if defined PYTHON goto pyda
where py >nul 2>nul
if errorlevel 1 (set "PYTHON=python") else (set "PYTHON=py -3")
:pyda
cd /d "%~dp0.." || exit /b 1
set "HILFE=%PYTHON% testscripte\bat_hilfe.py"
set /a ANZAHL=0
set /a ABWEICHUNGEN=0
set /a UMGEBUNGSFEHLER=0
set "ABBRUCH="
set "L1=Test-virtuelleGeraete/Leser1"
rem Alle Tests ausfuehren; Soll-Dateien der Dateipruefungen, Klickspur und Sollfolge sind keine Tests; st-005 laeuft unten mit seinen Vorbedingungen
for %%D in (Tests\*.txt) do if not defined ABBRUCH call :filter "%%D"
if defined ABBRUCH exit /b 3
rem Tests mit Voraussetzung auf der Trommel: die Trommel behaelt ihren Inhalt von Test zu Test.
rem   st-005: Druckroutine aus Tests/asm_druck_tastenfolge.txt (Zelle 0001 = Sprung zum Druck von BZ und AC)
%PYTHON% testscripte\erzeuge_leere_trommel.py
call :lauf Tests/asm_druck_tastenfolge.txt
call :lauf Tests/st-005_STARTE_1000_druck_mit_druckroutine.txt
%PYTHON% testscripte\erzeuge_leere_trommel.py
rem Zusatzlauf: derselbe Test mit einem zweiten Streifen (der Schalter ueberstimmt die Zeile --leser1 der Testdatei; das Protokoll des Tests wird dabei ueberschrieben)
call :lauf Tests/lb-003_Paritaetsfehler.txt --leser1 %L1%/lb-003_irrung_zeichen_dann_paritaetsfehler.txt
rem Vergleicher und AC nach dem Eingabebefehl 2. Art (116, 111): liegt unter Assembler/Claude/, setzt #TROMMEL=LEER und steht deshalb als letzter Lauf
call :lauf Assembler/Claude/probe116/probe116.test
if defined ABBRUCH exit /b 3
echo compute_all_tests: %ANZAHL% Laeufe, %ABWEICHUNGEN% Abweichungen
if %ABWEICHUNGEN% EQU 0 exit /b 0
exit /b 1

:filter
set "S=%~n1"
if "%S:~-8%"=="-ausgabe" exit /b 0
if "%S:~-9%"=="_erwartet" exit /b 0
if "%S:~-10%"=="_klickspur" exit /b 0
if "%S:~-5%"=="_soll" exit /b 0
if "%S:~0,7%"=="st-005_" exit /b 0
call :lauf "%~1"
exit /b 0

:lauf
if defined ABBRUCH exit /b 0
set "DAT=%~1"
shift
set "AUS=%TEMP%\compute_all_%RANDOM%.txt"
call c8205_interpreter.bat "%DAT%" --NO-TERMOUT --stanzer1 Test-virtuelleGeraete/Stanzer1/ %1 %2 %3 %4 %5 %6 %7 %8 %9 > "%AUS%" 2>&1
set "RC=%errorlevel%"
set /a ANZAHL+=1
set "MELDUNG="
set "ZEILEN=3"
if "%RC%"=="0" goto meldung
if "%RC%"=="4" goto meldung
if "%RC%"=="1" (set "MELDUNG=rc=1  Wrapper: Testdatei fehlt" & set /a UMGEBUNGSFEHLER+=1 & goto meldung)
if "%RC%"=="2" (set "MELDUNG=rc=2  ungueltiger Aufruf, Schalter, Regelwerk-Dateien, --out" & set /a UMGEBUNGSFEHLER+=1 & set "ZEILEN=1" & goto meldung)
if "%RC%"=="6" goto sechs
if "%RC%"=="8" (set "MELDUNG=rc=8  Laufzeitfehler, Stub, Geraet nicht nutzbar, Abbruch" & goto meldung)
if "%RC%"=="16" (set "MELDUNG=rc=16 Vorab-Pruefung fehlgeschlagen, Test nicht gestartet" & goto meldung)
set "MELDUNG=rc=%RC%  unbekannter Rueckkehrcode"
goto meldung
:sechs
rem erwartet_falsch: Testdatei mit der Kopfzeile Pruefungen: False (Ohne Pfad wird die Datei auch in Tests gesucht)
set "TD=%DAT%"
if not exist "%TD%" set "TD=Tests\%DAT%"
if not exist "%TD%" goto sechsfalsch
%HILFE% enthaelt "%TD%" "^Pr.{1,2}fungen:\s*false\s*$"
if not errorlevel 1 goto meldung
:sechsfalsch
set "MELDUNG=rc=6  Test falsch"
:meldung
if not defined MELDUNG goto aufraeumen
set /a ABWEICHUNGEN+=1
echo %DAT%: %MELDUNG%
for /f "usebackq delims=" %%L in (`%HILFE% ende "%AUS%" %ZEILEN%`) do echo     ^| %%L
:aufraeumen
del /Q "%AUS%" 2>nul
if %UMGEBUNGSFEHLER% LSS 3 exit /b 0
echo compute_all_tests: ABBRUCH nach %ANZAHL% Laeufen - 3 Umgebungs- oder Aufruffehler, rc 1 oder 2; Ursache beheben, Zip vollstaendig?
set "ABBRUCH=1"
exit /b 0
