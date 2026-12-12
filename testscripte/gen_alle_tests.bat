@echo off
rem gen_alle_tests.bat - Windows-Pendant zu gen_alle_tests.sh, Version 0.01-001
rem Testzweck: Man weiss danach, ob jedes Assemblerprogramm mit Python-Generator nach dem Erzeugen seinen Test noch besteht.
rem Aufruf (von ueberall):  testscripte\gen_alle_tests.bat
rem Sucht alle Assembler\...\gen\NAME_gen.py; hat ein Programm neben dem Generator ein NAME_test.bat, laeuft dieses, sonst Assembler\asm_und_test.bat ORDNER NAME.
rem Rueckgabecode: 0 alle Tests wahr, 1 mindestens einer nicht wahr, 2 kein Generator gefunden.
rem Voraussetzung: Assembler\asm_und_test.bat (Pendant zu asm_und_test.sh; fehlt noch, Stand Lieferung 016).
setlocal
set "PYTHONUTF8=1"
if defined PYTHON goto pyda
where py >nul 2>nul
if errorlevel 1 (set "PYTHON=python") else (set "PYTHON=py -3")
:pyda
for %%I in ("%~dp0..") do set "STAMM=%%~fI"
if not exist "%STAMM%\Assembler\asm_und_test.bat" (echo gen_alle_tests: Assembler\asm_und_test.bat fehlt 1>&2 & exit /b 2)
set "FEHLER=0"
set "ANZAHL=0"
for /f "delims=" %%G in ('dir /s /b /a-d "%STAMM%\Assembler\*_gen.py" ^| findstr /I /L /C:"\gen\" ^| sort') do call :einer "%%G"
if "%ANZAHL%"=="0" goto keiner
if "%FEHLER%"=="0" goto allewahr
echo %ANZAHL% Generator(en), Ergebnis: FEHLER
exit /b 1
:allewahr
echo %ANZAHL% Generator(en), Ergebnis: alle wahr
exit /b 0
:keiner
echo Kein Generator gefunden.
exit /b 2
:einer
if /I not "%~x1"==".py" exit /b 0
set "N=%~n1"
set "N=%N:~0,-4%"
set "GD=%~dp1"
for %%P in ("%~dp1..") do set "ORDNER=%%~fP"
set /a ANZAHL+=1
call set "REL=%%ORDNER:%STAMM%\Assembler\=%%"
if exist "%GD%%N%_test.bat" goto eigener
call "%STAMM%\Assembler\asm_und_test.bat" "%ORDNER%" %N% > "%TEMP%\gen_alle_tests.log" 2>&1
goto ergebnis
:eigener
call "%GD%%N%_test.bat" > "%TEMP%\gen_alle_tests.log" 2>&1
:ergebnis
set "RC=%errorlevel%"
if "%RC%"=="0" goto wahr
echo FALSCH %REL%\%N% rc %RC%
%PYTHON% "%STAMM%\testscripte\bat_hilfe.py" ende "%TEMP%\gen_alle_tests.log" 25
set "FEHLER=1"
exit /b 0
:wahr
echo wahr   %REL%\%N%
exit /b 0
