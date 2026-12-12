@echo off
rem bst5_5_ladetest.bat - Windows-Pendant zu bst5_5_ladetest.sh, ruft bst5_5_ladetest.py auf (wie qliste_pruefen.bat die qliste_pruefen.py), Version 0.01-001
rem Testzweck: Man weiss danach, ob der Baustein B 5.5 sich im BIS laden laesst, als Externbefehl 7540 und 7541 richtig dividiert und dabei keine gesperrte Bahn beschreibt.
rem Aufruf (von ueberall):  Assembler\BIS-Bausteine\Bst5.5\bst5_5_ladetest.bat
rem   B55_ARBEIT=ORDNER  behaelt Trommeln, Baender und Testdateien in diesem Ordner (sonst temporaer, am Ende geloescht)
rem   B55_HLA=OKTAL Hauptleitadresse (Vorgabe 2000; Starter 1000, bei HLA unter 2000: 4000),
rem   B55_ABLAGE_EGAL=1 Abweichung der .obj von der Ablage ist kein Fehler.
rem Rueckgabecode: 0 alles in Ordnung, 1 eine Pruefung ist fehlgeschlagen, 3 Umgebungsfehler.
rem Python: Umgebungsvariable PYTHON, sonst der Launcher py -3, sonst python
setlocal
set "PYTHONUTF8=1"
if defined PYTHON goto eigenes
where py >nul 2>nul
if not errorlevel 1 goto mitpy
python "%~dp0bst5_5_ladetest.py" %*
exit /b %errorlevel%
:mitpy
py -3 "%~dp0bst5_5_ladetest.py" %*
exit /b %errorlevel%
:eigenes
%PYTHON% "%~dp0bst5_5_ladetest.py" %*
exit /b %errorlevel%
