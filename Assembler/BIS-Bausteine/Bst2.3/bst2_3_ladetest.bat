@echo off
rem bst2_3_ladetest.bat - Windows-Pendant zu bst2_3_ladetest.sh, ruft bst2_3_ladetest.py auf (wie qliste_pruefen.bat die qliste_pruefen.py), Version 0.01-001
rem Testzweck: Man weiss danach, ob der Baustein B 2.3 sich im BIS laden laesst und mit den Ansprungzellen 7570 und 7571 und den Anschlusszellen 0206 und 0207 so arbeitet wie die Assemblerliste und die Sollwerte es verlangen.
rem Aufruf (von ueberall):  Assembler\BIS-Bausteine\Bst2.3\bst2_3_ladetest.bat
rem   B23_ARBEIT=ORDNER  behaelt Trommeln, Baender und Testdateien in diesem Ordner (sonst temporaer, am Ende geloescht)
rem Rueckgabecode: 0 alles in Ordnung, 1 eine Pruefung ist fehlgeschlagen, 3 Umgebungsfehler.
rem Python: Umgebungsvariable PYTHON, sonst der Launcher py -3, sonst python
setlocal
set "PYTHONUTF8=1"
if defined PYTHON goto eigenes
where py >nul 2>nul
if not errorlevel 1 goto mitpy
python "%~dp0bst2_3_ladetest.py" %*
exit /b %errorlevel%
:mitpy
py -3 "%~dp0bst2_3_ladetest.py" %*
exit /b %errorlevel%
:eigenes
%PYTHON% "%~dp0bst2_3_ladetest.py" %*
exit /b %errorlevel%
