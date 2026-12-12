@echo off
rem bst4_4_ladetest.bat - Windows-Pendant zu bst4_4_ladetest.sh, ruft bst4_4_ladetest.py auf (wie qliste_pruefen.bat die qliste_pruefen.py), Version 0.01-001
rem Testzweck: Man weiss danach, ob der Baustein B 4.4 sich im BIS laden laesst, als Externbefehl 44VN 23 Zahlen richtig auf dem Schreibwerk ausgibt und dabei keine gesperrte Bahn beschreibt.
rem Aufruf (von ueberall):  Assembler\BIS-Bausteine\Bst4.4\bst4_4_ladetest.bat
rem   B44_ARBEIT=ORDNER  behaelt Trommeln, Baender und Testdateien in diesem Ordner (sonst temporaer, am Ende geloescht)
rem   B44_HLA=OKTAL Hauptleitadresse (Vorgabe 2000), B44_STA=OKTAL Lage des Starters (Vorgabe 1000, bei HLA unter 2000: 4000),
rem   B44_ABLAGE_EGAL=1 Abweichung der .obj von der Ablage ist kein Fehler.
rem Rueckgabecode: 0 alles in Ordnung, 1 eine Pruefung ist fehlgeschlagen, 3 Umgebungsfehler.
rem Python: Umgebungsvariable PYTHON, sonst der Launcher py -3, sonst python
setlocal
set "PYTHONUTF8=1"
if defined PYTHON goto eigenes
where py >nul 2>nul
if not errorlevel 1 goto mitpy
python "%~dp0bst4_4_ladetest.py" %*
exit /b %errorlevel%
:mitpy
py -3 "%~dp0bst4_4_ladetest.py" %*
exit /b %errorlevel%
:eigenes
%PYTHON% "%~dp0bst4_4_ladetest.py" %*
exit /b %errorlevel%
