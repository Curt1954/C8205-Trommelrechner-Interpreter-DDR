@echo off
rem qliste_pruefen.bat - Windows-Pendant zu qliste_pruefen.sh, ruft qliste_pruefen.py auf (wie externbefehl.bat die externbefehl.py), Version 0.01-001
rem Testzweck: Man weiss danach, ob die Quellliste einer Assemblierung ein Programm mit genau demselben Speicherbild ergibt wie das Original.
rem Aufruf (von ueberall):  testscripte\qliste_pruefen.bat [--binary PFAD] [-v] ORDNER NAME   oder   testscripte\qliste_pruefen.bat [--binary PFAD] [-v] --alle
rem   ORDNER relativ zu Assembler\ oder absolut, NAME ohne .asm; --alle prueft alle .asm unter Assembler\ ausser Regressionstest\ und meldet nur Abweichungen; -v nennt auch Abbrueche schon im Original.
rem   Ohne --binary wird Assembler\_Windows\c82ass.exe benutzt.
rem Rueckgabecode: 0 alle gleich, 1 Abweichung oder Abbruch der .qlst, 3 Aufruf oder Umgebung falsch.
rem Python: Umgebungsvariable PYTHON, sonst der Launcher py -3, sonst python
setlocal
set "PYTHONUTF8=1"
if defined PYTHON goto eigenes
where py >nul 2>nul
if not errorlevel 1 goto mitpy
python "%~dp0qliste_pruefen.py" %*
exit /b %errorlevel%
:mitpy
py -3 "%~dp0qliste_pruefen.py" %*
exit /b %errorlevel%
:eigenes
%PYTHON% "%~dp0qliste_pruefen.py" %*
exit /b %errorlevel%
