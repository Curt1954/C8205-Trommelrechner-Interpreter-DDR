@echo off
rem bst2_5_d2_test.bat - Windows-Pendant zu bst2_5_d2_test.sh, Version 0.01-001
rem Testzweck: Man weiss danach, ob D2 in B 2.5 den Baustein B 4.4 mit V gleich 10 und N gleich 0 richtig aufruft und die Zahl auf dem Schreibwerk und dem Stanzer richtig druckt.
rem Aufruf (von ueberall):  Assembler\BIS-Bausteine\Bst2.5\bst2_5_d2_test.bat
rem   D2_ARBEIT=ORDNER  behaelt Trommeln, Baender und Testdateien dort, sonst temporaer und am Ende geloescht
rem   D2_HLA44=OKTAL    Hauptleitadresse von B 4.4, Vorgabe 0700;  D2_KANAL=1 oder 2  Kanal fuer Testband und Band d2, Vorgabe 2
rem   D2_BASP4=ABCDEF   Bahnsperrenschalter fuer Schritt 4, Vorgabe 111111;  D2_ZEIT=SEKUNDEN  Zeitgrenze je Interpreterlauf, Vorgabe 100, rc 124 bedeutet haengt
rem   D2_STA=OKTAL      Lage des Starters, 3 Zellen, Vorgabe 4000;  D2_LA=OKTAL  Leitadresse des Testbandes, Vorgabe 5000
rem   Begruendung der Vorgaben und Ablauf der fuenf Schritte: Kopf von bst2_5_d2_test.sh.
rem Rueckgabecode: 0 alles in Ordnung, 1 Abweichung, 3 Umgebungsfehler.
setlocal
set "PYTHONUTF8=1"
if defined PYTHON goto pyda
where py >nul 2>nul
if errorlevel 1 (set "PYTHON=python") else (set "PYTHON=py -3")
:pyda
set "HLA44=0700"
if defined D2_HLA44 set "HLA44=%D2_HLA44%"
set "LA=5000"
if defined D2_LA set "LA=%D2_LA%"
set "STA=4000"
if defined D2_STA set "STA=%D2_STA%"
set "ZEIT=100"
if defined D2_ZEIT set "ZEIT=%D2_ZEIT%"
set "KANAL=2"
if defined D2_KANAL set "KANAL=%D2_KANAL%"
set "BASP4=111111"
if defined D2_BASP4 set "BASP4=%D2_BASP4%"
for %%I in ("%~dp0..\..\..") do set "ROOT=%%~fI"
cd /d "%ROOT%" || exit /b 3
set "H=testscripte\bat_hilfe.py"
for /f %%A in ('%PYTHON% %H% oktal_plus %STA% 3') do set "STA3=%%A"
set "EXT=Externprogramme\Projekte\bst2_5_d2_test"
set "OBJ25=Lochstreifen\im_BIS-Format\BIS-Bausteine\bst2_5.obj"
set "OBJ44=Lochstreifen\im_BIS-Format\BIS-Bausteine\bst4_4.obj"
for %%F in (c8205_interp.py Hilfsprogramme\c8205_lochstreifen_umwandlung.py testscripte\erzeuge_leere_trommel.py testscripte\bis_ueber_kep_laden.bat "%EXT%\bst2_5_d2_test.soll" "%OBJ25%" "%OBJ44%" "%EXT%\bst2_5_d2_test.obj") do if not exist %%F echo bst2_5_d2_test: Datei fehlt: %%~F 1>&2 & exit /b 3
if defined D2_ARBEIT goto arbeitsordner
set "W=%TEMP%\d2test_%RANDOM%%RANDOM%"
set "LOESCHEN=1"
goto wfertig
:arbeitsordner
set "LOESCHEN="
for %%I in ("%D2_ARBEIT%") do set "W=%%~fI"
:wfertig
if not exist "%W%" mkdir "%W%"
if errorlevel 1 exit /b 3
set "FEHLER=0"
%PYTHON% -I testscripte\erzeuge_leere_trommel.py --aus "%W%\trommel.txt" > nul
if errorlevel 1 exit /b 3
call testscripte\bis_ueber_kep_laden.bat --trommel "%W%\trommel.txt" > "%W%\mp.ausgabe" 2>&1
if errorlevel 1 goto mpfehler
copy /Y "%OBJ25%" "%W%\band25.bin" > nul
call :lauf 1_b25 "%W%\band25.bin" 100000 1 "BZ=0041 US=1   # B 2.5 geladen, init_25 kehrt in den Stopp sx des BIS zurueck" ""
if errorlevel 1 goto ende1
%PYTHON% testscripte\bat_hilfe.py schreibe "%W%\v44.txt" "21%HLA44%."
call :bin "%W%\v44.txt" "%W%\v44.bin"
copy /b "%W%\v44.bin"+"%OBJ44%" "%W%\band44.bin" > nul
call :lauf 2_b44 "%W%\band44.bin" 100000 1 "BZ=0041 US=1   # B 4.4 geladen, init_44" ""
if errorlevel 1 goto ende1
rem Testband: Vorspann 21 LA . + .obj ohne das letzte / + Startbefehl 11 0000 000 . und /
%PYTHON% testscripte\bat_hilfe.py schreibe "%W%\vt.txt" "21%LA%."
call :bin "%W%\vt.txt" "%W%\vt.bin"
%PYTHON% testscripte\bat_hilfe.py d2_band_ohne_ende "%EXT%\bst2_5_d2_test.soll" "%W%\obj_ohne_ende.txt"
if errorlevel 1 exit /b 3
call :bin "%W%\obj_ohne_ende.txt" "%W%\obj_ohne_ende.bin"
copy /b "%W%\vt.bin"+"%W%\obj_ohne_ende.bin" "%W%\bandtest.bin" > nul
rem Soll Schreibwerk, von Hand hergeleitet: Z1 = 123456 mit V = 8, N = 2, Komma nach 8 Stellen; Z2 = -1234 mit V = 9, N = 0; d2: V = 10
%PYTHON% testscripte\bat_hilfe.py schreibe "%W%\soll_3.txt" "    1234,56 \n      123-\n"
%PYTHON% testscripte\bat_hilfe.py schreibe "%W%\soll_4.txt" "      1234-\n"
for /f %%A in ('%PYTHON% %H% oktal_plus %LA% 10') do set "STOPP=%%A"
call :lauf 3_test "%W%\bandtest.bin" 111111 %KANAL% "BZ=%STOPP% US=1   # Testband haelt im Stopp 1234, Zelle LA + 11, BZ = Zelle + 1" "--pruefe-sw-ausgabe %W%\soll_3.txt"
if errorlevel 1 set "FEHLER=1"
rem d2: Band d2/ mit Kennzeichen d2, b und d immer klein; das / am Ende bringt das BIS nach dem Rueckkehren von D2 zum Starter zurueck
%PYTHON% testscripte\bat_hilfe.py schreibe "%W%\d2.txt" "d2/"
call :bin "%W%\d2.txt" "%W%\d2.bin"
call :lauf 4_d2 "%W%\d2.bin" %BASP4% %KANAL% "BZ=%STA3% US=1   # d2 kehrt zum BIS zurueck, Stopp ab Starter plus 2" "--pruefe-sw-ausgabe %W%\soll_4.txt"
if errorlevel 1 set "FEHLER=1"
if not "%BASP4%"=="111111" echo bst2_5_d2_test: HINWEIS: Schritt 4 lief mit --BASP %BASP4%, nicht 111111 - Betrieb nach Regel des Inhabers
echo --- Stanzer 1 nach Schritt 3 und 4, Rohdatei:
if exist "%W%\stanzer1_3_test.txt" %PYTHON% %H% anfang "%W%\stanzer1_3_test.txt" 60
echo --- Stanzer 1 nach Schritt 4:
if exist "%W%\stanzer1_4_d2.txt" %PYTHON% %H% anfang "%W%\stanzer1_4_d2.txt" 60
if "%FEHLER%"=="0" (echo bst2_5_d2_test: Ablaeufe in Ordnung, Stanzer-Vergleich siehe oben) else (echo bst2_5_d2_test: FEHLER)
set "RC=%FEHLER%"
goto aufraeumen
:ende1
set "RC=1"
:aufraeumen
if defined LOESCHEN rd /s /q "%W%"
exit /b %RC%
:mpfehler
%PYTHON% %H% ende "%W%\mp.ausgabe" 5
exit /b 3
:bin
%PYTHON% -I Hilfsprogramme\c8205_lochstreifen_umwandlung.py --LS-LESER %1 --LS-STANZER %2 --IN-BIN > "%W%\umwandlung.log" 2>&1
if errorlevel 1 (type "%W%\umwandlung.log" 1>&2 & exit /b 3)
exit /b 0
:lauf
rem lauf NAME BANDBIN BASP KANAL PRUEFZEILE1 PRUEFZEILE2: Starter bei STA, Trommel bleibt KEEP, BASP wie angegeben
%PYTHON% %H% d2_test_schreiben "%W%\schritt_%~1.test" %~1 "%W%" %STA% %~4 "%~2" "%~5" "%~6"
%PYTHON% %H% zeitgrenze %ZEIT% %PYTHON% -I -u c8205_interp.py --MODUS=TEST --BASP %~3 --trommel "%W%\trommel.txt" "%W%\schritt_%~1.test" > "%W%\%~1.ausgabe" 2>&1
set "RCI=%errorlevel%"
if "%RCI%"=="0" goto lwahr
if "%RCI%"=="124" echo bst2_5_d2_test: Schritt %~1: Zeitgrenze %ZEIT% s erreicht, Lauf haengt
echo bst2_5_d2_test: Schritt %~1: rc %RCI%, Auszug:
%PYTHON% %H% ende "%W%\%~1.ausgabe" 14
set "FEHLER=1"
exit /b %RCI%
:lwahr
echo bst2_5_d2_test: Schritt %~1: Test wahr, rc 0
exit /b 0
