@echo off
rem run_all.bat - startet alle Mini-Tests (Ordner mt-NNNN_<Kurzname>) nacheinander unter Windows (duenner Wrapper um mt_lauf.py --alle; nicht in der Cloud-Sitzung getestet).
rem Aufruf (aus jedem Ordner):  Bedien-Commander\Mini-Tests\run_all.bat [--ab NNNN] [--bis NNNN] [--warte-max SEK] [Schalter des Commanders]
rem Nie parallel: vor jedem Test wird gewartet, bis GRAFIK beendet ist (Standard hoechstens 600 s, dann Rueckgabewert 3).
rem Rueckgabewert: 0 = alle bestanden, 1 = mindestens eine Abweichung, 2 = falscher Aufruf, 3 = GRAFIK laeuft noch, 16 = Abbruch.
set "PYTHONDONTWRITEBYTECODE=1"
where python >nul 2>&1
if errorlevel 1 (
    echo FEHLER: python nicht gefunden. 1>&2
    exit /b 16
)
python "%~dp0mt_lauf.py" --alle %*
exit /b %ERRORLEVEL%
