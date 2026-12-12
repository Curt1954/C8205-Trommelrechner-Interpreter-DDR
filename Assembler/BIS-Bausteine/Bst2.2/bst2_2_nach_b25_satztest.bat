@echo off
rem bst2_2_nach_b25_satztest.bat - Windows-Pendant zu bst2_2_nach_b25_satztest.sh, ruft bst2_2_nach_b25_satztest.py auf (wie qliste_pruefen.bat die qliste_pruefen.py), Version 0.01-001
rem Testzweck: Man weiss danach, ob B 2.2 nach B 2.5 geladen werden kann, ohne B 2.5 zu beschaedigen, und ob ein Satz mit zehn Zahlen dann richtig im freien Speicher abgelegt wird.
rem Aufruf (von ueberall):  Assembler\BIS-Bausteine\Bst2.2\bst2_2_nach_b25_satztest.bat
rem   B22B25_ARBEIT=ORDNER  behaelt Trommeln, Baender und Testdateien in diesem Ordner (sonst temporaer, am Ende geloescht)
rem Rueckgabecode: 0 alles in Ordnung, 1 eine Pruefung ist fehlgeschlagen, 3 Umgebungsfehler.
rem Python: Umgebungsvariable PYTHON, sonst der Launcher py -3, sonst python
setlocal
set "PYTHONUTF8=1"
if defined PYTHON goto eigenes
where py >nul 2>nul
if not errorlevel 1 goto mitpy
python "%~dp0bst2_2_nach_b25_satztest.py" %*
exit /b %errorlevel%
:mitpy
py -3 "%~dp0bst2_2_nach_b25_satztest.py" %*
exit /b %errorlevel%
:eigenes
%PYTHON% "%~dp0bst2_2_nach_b25_satztest.py" %*
exit /b %errorlevel%
