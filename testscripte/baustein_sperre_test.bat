@echo off
rem baustein_sperre_test.bat - Windows-Pendant zu baustein_sperre_test.sh, Version 0.01-001
rem Prueft den Assembler-Schalter --BAUSTEIN (c82ass ab 1.04-022, Assemblerdokumentation 3.1g): Sperrlistenpruefung fuer BIS-Bausteine.
rem Die Proben liegen in testscripte\baustein_sperre. Aufruf (von ueberall): testscripte\baustein_sperre_test.bat
rem Rueckgabecode: 0 = alle Proben wie erwartet, 1 = Abweichung, 2 = Assembler-Binary fehlt.
setlocal
for %%I in ("%~dp0.") do set "HIER=%%~fI"
for %%I in ("%~dp0..") do set "ROOT=%%~fI"
set "BIN=%ROOT%\Assembler\_Windows\c82ass.exe"
if not exist "%BIN%" (echo Assembler-Binary fehlt: %BIN% 1>&2 & exit /b 2)
set "PATH=C:\msys64-mkl\ucrt64\bin;%PATH%"
set "PTMP=%TEMP%\baustein_sperre_%RANDOM%"
mkdir "%PTMP%" || exit /b 2
copy /Y "%HIER%\baustein_sperre\*" "%PTMP%\" > nul
copy /Y "%ROOT%\Assembler\Sourcecode\c82ass.opsym" "%PTMP%\" > nul 2>&1
set "FEHL=0"
rem probe ASM ERWARTETER_RC MUSTER_IN_DER_AUSGABE_ODER_MINUS [SCHALTER in einem Argument]
call :probe bst_schreib.asm   0  "-"
call :probe bst_schreib.asm  16 "beschreibt die gesperrte Zelle 7717 (RA)"  "--BAUSTEIN"
call :probe bst_lesen.asm     0  "-"                                           "--BAUSTEIN"
call :probe bst_lesen.asm    16 "gesperrte Zelle 7731"                        "--BAUSTEIN=%PTMP%\sperre_7731.txt"
call :probe bst_schreib.asm   0  "-"                                           "--BAUSTEIN=%PTMP%\sperre_0017.txt"
call :probe bst_belegung.asm  0  "-"                                           "--BAUSTEIN"
call :probe bst_belegung.asm 16 "belegt die gesperrte Zelle 0017"             "--BAUSTEIN=%PTMP%\sperre_0017.txt"
call :probe bst_lesen.asm    16 "nicht lesbar"                                "--BAUSTEIN=/gibt/es/nicht.txt"
rd /s /q "%PTMP%" 2>nul
if "%FEHL%"=="0" goto gut
echo baustein_sperre_test: ABWEICHUNG
exit /b 1
:gut
echo baustein_sperre_test: alle Proben wie erwartet
exit /b 0

:probe
set "ASM=%~1"
set "RCERW=%~2"
set "MUSTER=%~3"
set "SCHALTER=%~4"
pushd "%ROOT%\Assembler"
if defined SCHALTER ("%BIN%" -p "%PTMP%" -s %ASM% --no-color "%SCHALTER%" > "%PTMP%\aus.txt" 2>&1) else ("%BIN%" -p "%PTMP%" -s %ASM% --no-color > "%PTMP%\aus.txt" 2>&1)
set "R=%errorlevel%"
popd
set "OK=1"
if not "%R%"=="%RCERW%" set "OK=0"
if "%MUSTER%"=="-" goto musterok
findstr /C:"%MUSTER%" "%PTMP%\aus.txt" > nul
if errorlevel 1 set "OK=0"
:musterok
if "%OK%"=="1" goto probegut
echo FEHLER %ASM% %SCHALTER% : rc %R% statt %RCERW%, Muster %MUSTER%
set "FEHL=1"
exit /b 0
:probegut
echo OK    %ASM% %SCHALTER% - rc %R%
exit /b 0
