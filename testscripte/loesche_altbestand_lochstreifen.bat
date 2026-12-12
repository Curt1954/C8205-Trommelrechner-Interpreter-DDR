@echo off
rem loesche_altbestand_lochstreifen.bat - Windows-Pendant zu loesche_altbestand_lochstreifen.sh: entfernt Dateien, die eine Lieferung nicht loeschen kann (Stand 09.12.2026).
rem Aufruf (von ueberall; das Skript liegt in testscripte):
rem   testscripte\loesche_altbestand_lochstreifen.bat             nur anzeigen, was geloescht wuerde
rem   testscripte\loesche_altbestand_lochstreifen.bat --loeschen  loeschen
rem Geloescht werden: Tests\gk_ausgabe.test (nur, wenn Tests\gk_ausgabe_test.test da ist) und die veraltete Liste Assembler\Projekt_Gleitkomma\gk_ausgabe.qlst.
rem Die Baender unter Sonstige\ stehen seit 09.12.2026 nicht mehr in der Liste (der Inhaber hat sie nach BIS-Bausteine\ und Selbststartprogramme\ verschoben).
rem Rueckgabecode: 0 in Ordnung, 2 Aufruf falsch.
setlocal
for %%I in ("%~dp0..") do set "BASIS=%%~fI"
set "LOESCHEN=0"
if "%~1"=="" goto los
if /I "%~1"=="--loeschen" goto setzen
echo Aufruf: loesche_altbestand_lochstreifen.bat [--loeschen]
echo   ohne Schalter nur Anzeige, mit --loeschen werden die Dateien geloescht.
exit /b 2
:setzen
set "LOESCHEN=1"
:los
call :eins "Tests\gk_ausgabe.test"
call :eins "Assembler\Projekt_Gleitkomma\gk_ausgabe.qlst"
if not "%LOESCHEN%"=="1" echo nur Anzeige, mit --loeschen wird geloescht
exit /b 0

:eins
set "F=%~1"
if exist "%BASIS%\%F%" goto da
echo nicht vorhanden: %F%
exit /b 0
:da
if not "%F%"=="Tests\gk_ausgabe.test" goto pruefen
if exist "%BASIS%\Tests\gk_ausgabe_test.test" goto pruefen
echo uebersprungen, Tests\gk_ausgabe_test.test fehlt: %F%
exit /b 0
:pruefen
if "%LOESCHEN%"=="1" goto weg
echo wuerde loeschen: %F%
exit /b 0
:weg
del /F /Q "%BASIS%\%F%" && echo geloescht: %F%
exit /b 0
