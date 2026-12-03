@echo off
setlocal EnableExtensions
chcp 65001 >nul

rem pfade.include.bat liegt neben diesem Skript (Benutzer-Scripte\), ersatzweise eine Ebene darüber.
rem Sie setzt BASIS, TROMMEL, LESER1, LOCHSTREIFEN.
set "SKRIPTDIR=%~dp0"
if "%SKRIPTDIR:~-1%"=="\" set "SKRIPTDIR=%SKRIPTDIR:~0,-1%"
if exist "%SKRIPTDIR%\pfade.include.bat" (
    call "%SKRIPTDIR%\pfade.include.bat"
) else if exist "%SKRIPTDIR%\..\pfade.include.bat" (
    call "%SKRIPTDIR%\..\pfade.include.bat"
) else (
    echo Fehler: pfade.include.bat nicht gefunden ^(gesucht in %SKRIPTDIR% und darüber^).
    exit /b 1
)

echo.
echo namen_raten  mittels BIS laden
echo.

cd /d "%BASIS%" || exit /b 1

set "QUELLE=%LOCHSTREIFEN%\im_BIS-Format\Spiele\namen_raten.obj"
set "ZIEL=%LESER1%\namen_raten.obj"

rem Alte Bänder aus Leser 1 entfernen, damit nur dieses Band gelesen wird
del /q "%LESER1%\*.obj" "%LESER1%\*.kep" >nul 2>&1

if not exist "%QUELLE%" (
    echo Fehler: %QUELLE% fehlt.
    exit /b 1
)
copy /y "%QUELLE%" "%ZIEL%" >nul || exit /b 1
if not exist "%ZIEL%" (
    echo Fehler: %ZIEL% fehlt.
    exit /b 1
)
echo %ZIEL%  vorhanden

cls
echo.
echo Das ist der manuelle Startvorgang:
echo.
echo Starte Grafikinterpreter
echo c8205_grafik.bat  --trommelzeit echt --LS-LESER-TYP=FS751 --BASP 111100
echo.
echo Der Lochstreifen wird mit H G K0 R 212000. K1 auf 02000. geladen,
echo.
echo Danach Start mit H G K0 SW R 102000000.
echo.
echo ENTER für Weiter
pause >nul

cls
echo.
echo.
echo     ********************************************************
echo     ***                                                  ***
echo     ***  Warte ein 20 Sekunden, dann wird der Loch-      ***
echo     ***  streifen gelesen. Das Programm wird             ***
echo     ***  automatisch durchgestartet.                     ***
echo     ***                                                  ***
echo     ***  Beende mit Klick auf den Netzschalter           ***
echo     ***                                                  ***
echo     ********************************************************
echo.

rem Grafikprogramm starten
call c8205_grafik.bat ^
    --trommelzeit echt ^
    --LS-LESER-TYP=FS751 ^
    --BASP 111100 ^
    --WIEDERGABE "%SKRIPTDIR%\bis-laden_namen_raten.txt" --DEBUGLOG NUL
rem     --AUFZEICHNUNG %TEMP%\spur.txt
rem     --WIEDERGABE %TEMP%\spur.txt --DEBUGLOG NUL
exit /b %ERRORLEVEL%
