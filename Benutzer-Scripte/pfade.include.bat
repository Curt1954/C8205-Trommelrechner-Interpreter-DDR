@echo off
rem pfade.include.bat - Windows-Gegenstück zu pfade.include
rem Liegt in Benutzer-Scripte\. Wird mit CALL eingebunden und setzt:
rem BASIS, TROMMEL, LESER1, LESER2, STANZER, LOCHSTREIFEN
rem
rem ACHTUNG: Die Unterordnernamen unten sind Standardannahmen. Bitte mit den
rem Werten aus pfade.include abgleichen und bei Bedarf anpassen.
rem Bereits gesetzte Umgebungsvariablen haben Vorrang (zum Überschreiben von außen).

rem BASIS = Ordner über Benutzer-Scripte\ (dort liegt c8205_grafik.bat)
if not defined BASIS (
    for %%I in ("%~dp0..") do set "BASIS=%%~fI"
)

rem Trommelspeicher-Verzeichnis
if not defined TROMMEL set "TROMMEL=%BASIS%\Trommel"

rem Virtuelle Geraete: Lochstreifenleser 1 (hier landet das zu lesende Band), Leser 2, Stanzer.
rem Der Interpreter liest die Leser aus virtuelle_Geraete\Leser1 bzw. \Leser2 (c8205_grafik.py),
rem wie in pfade.include (Linux). Ein Ordner %BASIS%\Leser1 wird nie gelesen.
if not defined LESER1 set "LESER1=%BASIS%\virtuelle_Geraete\Leser1"
if not defined LESER2 set "LESER2=%BASIS%\virtuelle_Geraete\Leser2"
if not defined STANZER set "STANZER=%BASIS%\virtuelle_Geraete\Stanzer"

rem Ablage der Lochstreifen (enthält u.a. im_BIS-Format\Spiele\namen_raten.obj)
if not defined LOCHSTREIFEN set "LOCHSTREIFEN=%BASIS%\Lochstreifen"

rem Leser-Ordner sicherstellen, damit del/copy nicht ins Leere laufen
if not exist "%LESER1%" mkdir "%LESER1%"
