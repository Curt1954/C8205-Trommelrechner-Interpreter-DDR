@echo off
rem bst2_5_ladetest.bat - Windows-Pendant zu bst2_5_ladetest.sh, ruft bst2_5_ladetest.py auf (wie qliste_pruefen.bat die qliste_pruefen.py), Version 0.01-001
rem Testzweck: Man weiss danach, ob der Baustein B 2.5 sich im BIS laden laesst und seine Externbefehle und der B/D-Teil mit den Anschlusszellen so arbeiten wie die Assemblerliste und die Sollwerte es verlangen.
rem Aufruf (von ueberall):  Assembler\BIS-Bausteine\Bst2.5\bst2_5_ladetest.bat
rem   B25_ARBEIT=ORDNER  behaelt Trommeln, Baender und Testdateien in diesem Ordner (sonst temporaer, am Ende geloescht)
rem   B25_BASP=SECHSZIFFERN Bahnsperre der Betriebstests (Vorgabe 111111, 000000 schaltet ab), B25_ZEITLIMIT=SEKUNDEN je Test (Vorgabe 120, rc 124),
rem   SX_BZ=OKTAL erwarteter BZ nach dem Laden (Vorgabe 0041).
rem Rueckgabecode: 0 alles in Ordnung, 1 eine Pruefung ist fehlgeschlagen, 3 Umgebungsfehler.
rem Python: Umgebungsvariable PYTHON, sonst der Launcher py -3, sonst python
setlocal
set "PYTHONUTF8=1"
if defined PYTHON goto eigenes
where py >nul 2>nul
if not errorlevel 1 goto mitpy
python "%~dp0bst2_5_ladetest.py" %*
exit /b %errorlevel%
:mitpy
py -3 "%~dp0bst2_5_ladetest.py" %*
exit /b %errorlevel%
:eigenes
%PYTHON% "%~dp0bst2_5_ladetest.py" %*
exit /b %errorlevel%
