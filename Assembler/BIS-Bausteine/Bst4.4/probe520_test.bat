@echo off
rem probe520_test.bat - Windows-Pendant zu probe520_test.sh, Version 0.01-001
rem Testzweck: Man weiss danach, ob der GX-Befehl 520 fuer jede Ziffer 0 bis 9 die richtige Ziffer auswaehlt, auf die sich B 4.4 verlaesst.
rem Aufruf (von ueberall):  Assembler\BIS-Bausteine\Bst4.4\probe520_test.bat
rem Ablauf: gen\probe520_gen.py erzeugt probe520_0.asm bis probe520_9.asm, Assembler\asm_und_test.bat assembliert und testet jede Ziffer.
rem Rueckgabecode: 0 alle zehn wahr, 1 mindestens eine falsch, 3 Umgebungsfehler.
rem Voraussetzung: Assembler\asm_und_test.bat (Pendant zu asm_und_test.sh; fehlt noch, Stand Lieferung 016).
setlocal
set "PYTHONUTF8=1"
if defined PYTHON goto pyda
where py >nul 2>nul
if errorlevel 1 (set "PYTHON=python") else (set "PYTHON=py -3")
:pyda
set "ORT=%~dp0"
for %%I in ("%~dp0..\..\..") do set "ROOT=%%~fI"
if not exist "%ROOT%\Assembler\asm_und_test.bat" (echo probe520_test: Assembler\asm_und_test.bat fehlt 1>&2 & exit /b 3)
%PYTHON% -I "%ORT%probe520\gen\probe520_gen.py" > nul
if errorlevel 1 exit /b 3
set "FEHLER=0"
for %%D in (0 1 2 3 4 5 6 7 8 9) do call :eine %%D
exit /b %FEHLER%
:eine
call "%ROOT%\Assembler\asm_und_test.bat" BIS-Bausteine\Bst4.4\probe520 probe520_%1 > "%TEMP%\probe520_%1.log" 2>&1
set "RC=%errorlevel%"
if "%RC%"=="0" goto wahr
echo probe520_test: d=%1 rc=%RC%
%PYTHON% "%ROOT%\testscripte\bat_hilfe.py" ende "%TEMP%\probe520_%1.log" 8
set "FEHLER=1"
exit /b 0
:wahr
echo probe520_test: d=%1 Test wahr
exit /b 0
