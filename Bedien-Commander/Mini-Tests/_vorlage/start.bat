@echo off
rem start.bat - startet diesen Mini-Test unter Windows (duenner Wrapper; die Logik steht in ..\mt_lauf.py und im Commander-Script; nicht in der Cloud-Sitzung getestet).
rem Zweck: Jeder Mini-Test hat sein eigenes start.sh und start.bat. Bei -h oder --help steht zuerst die Zeile "<Testname> - Testzweck: <Satz>" (aus der ersten PRINT-Zeile von ablauf.commander), danach die Hilfe des Commanders.
rem Aufruf (aus jedem Ordner):  <Testordner>\start.bat [Schalter des Commanders]   (z. B. -h, --ohne-fenster, --nur-pruefen)
rem Rueckgabewert: 0 = Test bestanden (Rueckkehrcode des Commanders wie in ablauf.commander erwartet), 1 = Abweichung, 2 = falscher Aufruf.
set "PYTHONDONTWRITEBYTECODE=1"
where python >nul 2>&1
if errorlevel 1 (
    echo FEHLER: python nicht gefunden. 1>&2
    exit /b 16
)
python "%~dp0..\mt_lauf.py" "%~dp0." %*
exit /b %ERRORLEVEL%
