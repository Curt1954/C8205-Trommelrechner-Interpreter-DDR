@echo off
rem bis_band_laden_und_starten.bat - Windows-Pendant zu bis_band_laden_und_starten.sh, Version 0.01-001
rem Testzweck: Man weiss danach, ob ein Objektband nach dem Laden ueber das BIS-Minimalprogramm an der Startadresse mit dem erwarteten Befehlszaehler und den erwarteten Zellen endet.
rem Aufruf (von ueberall):  testscripte\bis_band_laden_und_starten.bat BAND.obj LEITADRESSE STARTADRESSE [BZ=WERT] [AAAA=WERT ...]
rem   Die Werte mit Gleichheitszeichen in Anfuehrungszeichen setzen, z. B. "BZ=0041" "1234=00000000017"; cmd zerlegt sie sonst (beide Schreibweisen werden gelesen).
rem   LEITADRESSE und STARTADRESSE vierstellig oktal, Startadresse = Leitadresse + relativer Start. BAND_BEHALTEN=1 behaelt den Temp-Ordner.
rem Ablauf: Nulltrommel mit KEP, BIS-Minimalprogramm mit --LOADONLY laden, Lader aus drei Zellen bei 1000, Band = Vorspann + .obj ohne letztes / + Startbefehl, TEST-Lauf.
rem Rueckgabecode: wie der Interpreter, 0 Test wahr, 6 falsch, 8 Laufzeitfehler, 2 Aufruf falsch.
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
if errorlevel 1 goto adrfehler
echo %ST%| findstr /R /X "[0-7][0-7][0-7][0-7]" >nul
if errorlevel 1 goto adrfehler
set "BZSOLL="
set "ZELLEN="
:argschleife
if "%~1"=="" goto argende
set "A=%~1"
echo %A%| findstr /B /I /C:"BZ=" >nul
if not errorlevel 1 goto bzgleich
echo %A%| findstr /R /B /C:"[0-7][0-7][0-7][0-7]=" >nul
if not errorlevel 1 goto zellegleich
if /I "%A%"=="BZ" goto bzgetrennt
echo %A%| findstr /R /X "[0-7][0-7][0-7][0-7]" >nul
if not errorlevel 1 goto zellegetrennt
echo Fehler: Argument "%A%" nicht verstanden, BZ=WERT oder AAAA=WERT.
exit /b 2
:bzgleich
set "BZSOLL=%A:~3%"
shift /1
goto argschleife
:bzgetrennt
set "BZSOLL=%~2"
shift /1
shift /1
goto argschleife
:zellegleich
set "ZELLEN=%ZELLEN% %A%"
shift /1
goto argschleife
:zellegetrennt
set "ZELLEN=%ZELLEN% %A%=%~2"
shift /1
shift /1
goto argschleife
:argende
if "%BZSOLL%"=="" set "BZSOLL=-"
set "T=%TEMP%\bandstart_%RANDOM%%RANDOM%"
mkdir "%T%\bis"
if errorlevel 1 exit /b 2
copy /Y "%BASIS%\Assembler\Claude\BIS-Minimalprogramm\BIS-Minimalprogramm.asm" "%T%\bis\" > nul
if errorlevel 1 exit /b 2
rem 1. BIS-Minimalprogramm in einem Temp-Ordner assemblieren, die Quelle im Projekt bleibt unberuehrt
pushd "%BASIS%\Assembler"
call c82ass.bat -p "%T%\bis" -s BIS-Minimalprogramm.asm --no-color -t "%T%\bis.test" > "%T%\asm.log" 2>&1
set "RC=%errorlevel%"
popd
if not "%RC%"=="0" goto asmfehler
rem 2. Nulltrommel, darauf das BIS nur laden
cd /d "%BASIS%"
%PYTHON% -I testscripte\erzeuge_leere_trommel.py --kep --aus "%T%\trommel.txt" > nul
if errorlevel 1 exit /b 2
%PYTHON% -I c8205_interp.py --MODUS=TEST --LOADONLY --trommel "%T%\trommel.txt" "%T%\bis.test" > "%T%\load.log" 2>&1
if errorlevel 1 goto ladefehler
rem 3. Band: Vorspann + .obj ohne das abschliessende / + Startbefehl mit /
set "UM=Hilfsprogramme\c8205_lochstreifen_umwandlung.py"
%PYTHON% testscripte\bat_hilfe.py schreibe "%T%\pre.text" "21%LA%."
%PYTHON% testscripte\bat_hilfe.py schreibe "%T%\post.text" "10%ST%000./"
%PYTHON% -I "%UM%" --ls-leser "%T%\pre.text" --ls-stanzer "%T%\pre.txt" --in-bin > nul
if errorlevel 1 exit /b 2
%PYTHON% -I "%UM%" --ls-leser "%T%\post.text" --ls-stanzer "%T%\post.txt" --in-bin > nul
if errorlevel 1 exit /b 2
rem 01100001 ist das Zeichen /
%PYTHON% testscripte\bat_hilfe.py ohne_ende "%BAND%" 01100001 "%T%\obj.txt"
if errorlevel 1 exit /b 2
copy /b "%T%\pre.txt"+"%T%\obj.txt"+"%T%\post.txt" "%T%\band.txt" > nul
rem 4. Testdatei mit dem Lader bei 1000
%PYTHON% testscripte\bat_hilfe.py bandstart_test "%T%\lader.test" "%T%" "%BZSOLL%" %ZELLEN%
if errorlevel 1 exit /b 2
echo Band: Vorspann 21%LA%. + %BANDNAME% + Start 10%ST%000./
%PYTHON% -I c8205_interp.py --MODUS=TEST --trommel "%T%\trommel.txt" "%T%\lader.test" > "%T%\lauf.log" 2>&1
set "RC=%errorlevel%"
%PYTHON% testscripte\bat_hilfe.py ende "%T%\lauf.log" 12
if defined BAND_BEHALTEN goto behalten
rd /s /q "%T%"
exit /b %RC%
:behalten
echo Temp-Ordner behalten: %T%
exit /b %RC%
:adrfehler
echo Fehler: Adressen vierstellig und nur oktal angeben, z. B. 2000 und 4000.
exit /b 2
:asmfehler
echo Fehler: BIS-Minimalprogramm nicht assemblierbar, siehe %T%\asm.log
exit /b 2
:ladefehler
echo Fehler: BIS nicht ladbar, siehe %T%\load.log
exit /b 2
:hilfe
echo Testzweck: Man weiss danach, ob ein Objektband nach dem Laden ueber das BIS-Minimalprogramm an der Startadresse mit dem erwarteten Befehlszaehler und den erwarteten Zellen endet.
echo Aufruf: testscripte\bis_band_laden_und_starten.bat BAND.obj LEITADRESSE STARTADRESSE [BZ=WERT] [AAAA=WERT ...]
echo   BAND.obj      Objektband des Assemblers, das letzte / wird hier entfernt
echo   LEITADRESSE   Lage des Programms, vierstellig oktal, z. B. 2000, Vorspann 21 2000 .
echo   STARTADRESSE  Leitadresse plus relative Startadresse, oktal, z. B. 4000
echo   BZ=WERT       erwarteter Befehlszaehler am Ende, oktal, Halt-Befehl plus 1; ohne: nur US=1 pruefen
echo   AAAA=WERT     erwartete Zelle, Adresse 4 und Wert 11 Oktalziffern; Werte mit = in Anfuehrungszeichen
exit /b 2
