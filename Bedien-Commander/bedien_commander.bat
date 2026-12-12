@echo off
rem bedien_commander.bat - Startscript des Bedien-Commanders unter Windows (Bedien-Commander 0.97-001; nicht in der Cloud-Sitzung getestet).
rem Aufruf (aus jedem Ordner):  Bedien-Commander\bedien_commander.bat [Schalter] SCRIPT.commander
rem Alle Schalter gehen unveraendert an bedien_commander.py; Hilfe: bedien_commander.bat -h
rem Rueckgabewert = der des Commanders (EXIT:<rc> des Scripts, 0 ohne EXIT; 16 Fehler oder Abbruch; 2 falscher Aufruf).
rem Es wird nicht in einen anderen Ordner gewechselt: relative Pfade im Script gelten ab dem Ordner des Aufrufers.
set "PYTHONDONTWRITEBYTECODE=1"
where python >nul 2>&1
if errorlevel 1 (
    echo FEHLER: python nicht gefunden. 1>&2
    exit /b 16
)
python "%~dp0bedien_commander.py" %*
exit /b %ERRORLEVEL%
