@echo off
rem starte_Beispiele.bat - Menue zum Starten der Beispiele (ersetzt starte_Beispiel_Namenraten.bat); Windows (nicht in der Cloud-Sitzung getestet).
rem Die Eintraege stehen in starte_Beispiels.menue neben diesem Script; gewaehlt wird mit einer zweistelligen Nummer.
rem Aufruf (aus jedem Ordner):  starte_Beispiele.bat [NN [Schalter]] oder --liste oder -h   (Einzelheiten: starte_Beispiele.bat -h)
rem Rueckgabewert = der des Menueprogramms starte_Beispiele.py (0 in Ordnung, 2 falscher Aufruf, 16 Fehler, sonst der des Startscripts).
rem Bei -h oder --help steht zuerst der Zweck in einem Satz, dann die Hilfe.
set "PYTHONDONTWRITEBYTECODE=1"
where python >nul 2>&1
if errorlevel 1 (
    echo FEHLER: python nicht gefunden. 1>&2
    exit /b 16
)
python "%~dp0starte_Beispiele.py" %*
exit /b %ERRORLEVEL%
