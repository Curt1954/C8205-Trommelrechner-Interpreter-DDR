@echo off
rem lochstreifen_basp_pruefen.bat - Windows-Pendant zu lochstreifen_basp_pruefen.sh, Version 0.01-001
rem Testzweck: Man weiss danach, ob ein Band im BIS-Format beim Laden und im Betrieb unter den Bahnsperrenschaltern nie in eine gesperrte Bahn schreibt.
rem Aufruf (von ueberall):  testscripte\lochstreifen_basp_pruefen.bat BAND.obj LEITADRESSE STARTADRESSE oder - [BETRIEB=TEXT] [TASTEN=FOLGE] [OPT=ARGUMENTE] [BZ1=OKTAL oder -] [BZ=OKTAL] [AAAA=WERT ...]
rem   Die Angaben mit Gleichheitszeichen in Anfuehrungszeichen setzen, z. B. "TASTEN=H SW=1 M+ E M- R"; cmd zerlegt sie sonst (beide Schreibweisen werden gelesen).
rem   Bedeutung aller Angaben und Festlegungen des Inhabers: Kopf von lochstreifen_basp_pruefen.sh. BAND_BEHALTEN=1 behaelt den Temp-Ordner.
rem Zwei Laeufe auf derselben Trommel: Laden unter BASP 100000 bei Leitadresse unter 2000, sonst 111111; Betrieb unter 111111. Beide verlangen gesperrte_schreibzugriffe: 0.
rem Rueckgabecode: 0 beide Laeufe in Ordnung, 10 gesperrter Schreibzugriff oder Protokollzeile fehlt, sonst der des Interpreters, 2 Aufruf falsch.
setlocal
set "PYTHONUTF8=1"
if defined PYTHON goto pyda
where py >nul 2>nul
if errorlevel 1 (set "PYTHON=python") else (set "PYTHON=py -3")
:pyda
for %%I in ("%~dp0..") do set "BASIS=%%~fI"
if "%~3"=="" goto hilfe
for %%I in ("%~1") do set "BAND=%%~fI"
for %%I in ("%~1") do set "BANDNAME=%%~nxI"
set "LA=%~2"
set "ST=%~3"
shift /1
shift /1
shift /1
if not exist "%BAND%" (echo Fehler: Band %BAND% fehlt. & exit /b 2)
echo %LA%| findstr /R /X "[0-7][0-7][0-7][0-7]" >nul
if errorlevel 1 (echo Fehler: Leitadresse vierstellig und nur oktal angeben, z. B. 2000. & exit /b 2)
if "%ST%"=="-" goto stok
echo %ST%| findstr /R /X "[0-7][0-7][0-7][0-7]" >nul
if errorlevel 1 (echo Fehler: Startadresse vierstellig und nur oktal oder - angeben. & exit /b 2)
:stok
set "BZ1=1003"
set "TASTEN2=H M+ E M- R"
set "OPT2="
set "BZSOLL="
set "BETRIEB="
set "ZELLEN="
:argschleife
if "%~1"=="" goto argende
set "A=%~1"
set "KEY="
set "VAL="
echo %A%| findstr /C:"=" >nul
if errorlevel 1 goto getrennt
for /f "tokens=1* delims==" %%K in ("%A%") do (set "KEY=%%K" & set "VAL=%%L")
shift /1
goto auswerten
:getrennt
set "KEY=%A%"
set "VAL=%~2"
shift /1
shift /1
:auswerten
if /I "%KEY%"=="BETRIEB" (set "BETRIEB=%VAL%" & goto argschleife)
if /I "%KEY%"=="TASTEN" (set "TASTEN2=%VAL%" & goto argschleife)
if /I "%KEY%"=="OPT" (set "OPT2=%VAL%" & goto argschleife)
if /I "%KEY%"=="BZ1" (set "BZ1=%VAL%" & goto argschleife)
if /I "%KEY%"=="BZ" (set "BZSOLL=%VAL%" & goto argschleife)
echo %KEY%| findstr /R /X "[0-7][0-7][0-7][0-7]" >nul
if not errorlevel 1 (set "ZELLEN=%ZELLEN% %KEY%=%VAL%" & goto argschleife)
echo Fehler: Argument "%A%" nicht verstanden, BETRIEB=TEXT, TASTEN=FOLGE, OPT=ARGUMENTE, BZ1=WERT, BZ=WERT oder AAAA=WERT.
exit /b 2
:argende
rem Schalterstellung beim Laden: unter 02000 nur das KEP sperren, ab 02000 wird nie gesperrt. Die fuehrende 0 macht set /a oktal: 02000 = 1024.
set /a "LAN=0%LA%"
set "BASP_LADEN=111111"
if %LAN% LSS 1024 set "BASP_LADEN=100000"
set "BASP_BETRIEB=111111"
if "%BZSOLL%"=="" set "BZSOLL=-"
set "T=%TEMP%\baspprf_%RANDOM%%RANDOM%"
mkdir "%T%\bis"
if errorlevel 1 exit /b 2
copy /Y "%BASIS%\Assembler\Claude\BIS-Minimalprogramm\BIS-Minimalprogramm.asm" "%T%\bis\" > nul
if errorlevel 1 exit /b 2
rem 1. BIS-Minimalprogramm in einem Temp-Ordner assemblieren
pushd "%BASIS%\Assembler"
call c82ass.bat -p "%T%\bis" -s BIS-Minimalprogramm.asm --no-color -t "%T%\bis.test" > "%T%\asm.log" 2>&1
set "RC=%errorlevel%"
popd
if not "%RC%"=="0" goto asmfehler
rem 2. Nulltrommel mit KEP, darauf das BIS nur laden
cd /d "%BASIS%"
%PYTHON% -I testscripte\erzeuge_leere_trommel.py --kep --aus "%T%\trommel.txt" > nul
if errorlevel 1 exit /b 2
%PYTHON% -I c8205_interp.py --MODUS=TEST --LOADONLY --trommel "%T%\trommel.txt" "%T%\bis.test" > "%T%\load.log" 2>&1
if errorlevel 1 goto ladefehler
rem 3. Baender: Lauf 1 = Vorspann + Band mit seinem /, Lauf 2 = Vorspann + Startbefehl oder BETRIEB-Text, mit /
set "UM=Hilfsprogramme\c8205_lochstreifen_umwandlung.py"
%PYTHON% testscripte\bat_hilfe.py schreibe "%T%\pre.text" "21%LA%."
%PYTHON% -I "%UM%" --ls-leser "%T%\pre.text" --ls-stanzer "%T%\pre.txt" --in-bin > nul
if errorlevel 1 exit /b 2
copy /b "%T%\pre.txt"+"%BAND%" "%T%\band1.txt" > nul
set "LAUF2=0"
if not "%ST%"=="-" set "LAUF2=1"
if defined BETRIEB set "LAUF2=1"
if "%LAUF2%"=="0" goto ohnelauf2
if defined BETRIEB goto betriebtext
%PYTHON% testscripte\bat_hilfe.py schreibe "%T%\post.text" "10%ST%000./"
goto postfertig
:betriebtext
%PYTHON% testscripte\bat_hilfe.py schreibe "%T%\post.text" "%BETRIEB%/"
:postfertig
%PYTHON% -I "%UM%" --ls-leser "%T%\post.text" --ls-stanzer "%T%\post.txt" --in-bin > nul
if errorlevel 1 exit /b 2
copy /b "%T%\pre.txt"+"%T%\post.txt" "%T%\band2.txt" > nul
:ohnelauf2
echo Band: %BANDNAME%, Leitadresse %LA%, Start %ST%; Laden unter --BASP=%BASP_LADEN%, Betrieb unter --BASP=%BASP_BETRIEB%
set "RC=0"
set "CELLS="
call :lauf lauf1_laden "%T%\band1.txt" %BASP_LADEN% "%BZ1%" "H M+ E M- R" ""
if not "%LAUF%"=="0" set "RC=%LAUF%"
if not exist "%T%\band2.txt" goto nurlauf1
set "CELLS=%ZELLEN%"
call :lauf lauf2_betrieb "%T%\band2.txt" %BASP_BETRIEB% "%BZSOLL%" "%TASTEN2%" "%OPT2%"
if "%RC%"=="0" set "RC=%LAUF%"
goto ergebnis
:nurlauf1
echo Kein Start und kein BETRIEB angegeben: nur Lauf 1 - Laden.
:ergebnis
if "%RC%"=="0" (echo lochstreifen_basp_pruefen: in Ordnung, kein gesperrter Schreibzugriff) else (echo lochstreifen_basp_pruefen: ABWEICHUNG, rc %RC%)
if defined BAND_BEHALTEN goto behalten
rd /s /q "%T%"
exit /b %RC%
:behalten
echo Temp-Ordner behalten: %T%
exit /b %RC%
:lauf
rem lauf NAME BAND BASP BZ TASTEN OPT; Zellen in CELLS; Ergebnis in LAUF (0, Interpreter-rc oder 10)
%PYTHON% testscripte\bat_hilfe.py lader_test "%T%\%~1.test" "%~2" "%~4" "%~5" %CELLS%
%PYTHON% -I c8205_interp.py --MODUS=TEST --trommel "%T%\trommel.txt" "%T%\%~1.test" --BASP=%~3 --stanzer1 "%T%\%~1.stanzer1" %~6 > "%T%\%~1.log" 2>&1
set "RCI=%errorlevel%"
%PYTHON% testscripte\bat_hilfe.py basp_auswertung %~1 %~3 %RCI% "%T%\%~1.log"
set "LAUF=%errorlevel%"
exit /b 0
:asmfehler
echo Fehler: BIS-Minimalprogramm nicht assemblierbar, siehe %T%\asm.log
exit /b 2
:ladefehler
echo Fehler: BIS nicht ladbar, siehe %T%\load.log
exit /b 2
:hilfe
echo Testzweck: Man weiss danach, ob ein Band im BIS-Format beim Laden und im Betrieb unter den Bahnsperrenschaltern nie in eine gesperrte Bahn schreibt.
echo Aufruf: testscripte\lochstreifen_basp_pruefen.bat BAND.obj LEITADRESSE STARTADRESSE [BETRIEB=TEXT] [TASTEN=FOLGE] [OPT=ARGUMENTE] [BZ1=OKTAL] [BZ=OKTAL] [AAAA=WERT ...]
echo   STARTADRESSE - heisst: kein Start, nur Lauf 1. Angaben mit Gleichheitszeichen in Anfuehrungszeichen setzen.
echo   Alle Angaben: Kopf von lochstreifen_basp_pruefen.sh
exit /b 2
