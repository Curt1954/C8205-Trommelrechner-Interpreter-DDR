@echo off
rem externbefehl.bat - Externbefehlserfassung BIS unter Windows starten, ruft externbefehl.py auf
rem Aufruf wie externbefehl.sh: externbefehl.bat [-e|-c] [Projekt [Quelle]]  oder  -p Projekt -s Quelle
rem Hilfe: externbefehl.bat -h
rem Python: Umgebungsvariable PYTHON, sonst der Launcher py -3, sonst python
rem Rueckgabecode: der des aufgerufenen Programms, 0 ok, 16 Fehler im Quellprogramm, 2 Aufruf falsch
setlocal
if defined PYTHON goto eigenes
where py >nul 2>nul
if not errorlevel 1 goto mitpy
python "%~dp0externbefehl.py" %*
exit /b %errorlevel%
:mitpy
py -3 "%~dp0externbefehl.py" %*
exit /b %errorlevel%
:eigenes
"%PYTHON%" "%~dp0externbefehl.py" %*
exit /b %errorlevel%
