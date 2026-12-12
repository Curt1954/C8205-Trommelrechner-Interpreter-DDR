@echo off
rem bis_messen.bat - Windows-Pendant zu bis_messen.sh: misst das BIS-Minimalprogramm (Stand im Arbeitsbereich) auf der Nulltrommel mit KEP und dem Band geschwindigkeitstest.obj
rem Aufruf (aus dem Projektstamm oder von ueberall): testscripte\bis_messen.bat [--behalten]
rem Ausgabe: Zeichen, Wortzeiten, Zeichen je Sekunde; mit --behalten steht der Ordner mit takt.tsv am Ende. Dauer rund 18 s.
rem Rueckgabecode: 0 in Ordnung, 2 Aufruf falsch, 16 Assemblerlauf gescheitert.
setlocal
set "PYTHONUTF8=1"
rem Python: Umgebungsvariable PYTHON, sonst der Launcher py -3, sonst python
if defined PYTHON goto pyda
where py >nul 2>nul
if errorlevel 1 (set "PYTHON=python") else (set "PYTHON=py -3")
:pyda
cd /d "%~dp0.." || exit /b 2
set "HILFE=%PYTHON% testscripte\bat_hilfe.py"
pushd Assembler || exit /b 2
call c82ass.bat -p Claude/BIS-Minimalprogramm -s BIS-Minimalprogramm.asm --WARN=ALLE --no-color > "%TEMP%\bis_messen_asm.log" 2>&1
set "RC=%errorlevel%"
popd
if not "%RC%"=="0" goto asmfehler
%PYTHON% -I testscripte\erzeuge_leere_trommel.py --kep --aus "%TEMP%\bis_messen_T.txt" > nul
%PYTHON% -I c8205_interp.py --MODUS=TEST --LOADONLY --trommel "%TEMP%\bis_messen_T.txt" Assembler\Claude\BIS-Minimalprogramm\BIS-Minimalprogramm.test > "%TEMP%\bis_messen_i.log" 2>&1
%HILFE% ende "%TEMP%\bis_messen_i.log" 1
%PYTHON% testscripte\bis_lesegeschwindigkeit.py Lochstreifen\im_BIS-Format\Selbststartprogramme\geschwindigkeitstest.obj --trommel "%TEMP%\bis_messen_T.txt" --trommelzeit schnell --info --timeout 250 %* > "%TEMP%\bis_messen_g.log" 2>&1
%HILFE% ende "%TEMP%\bis_messen_g.log" 4
exit /b 0
:asmfehler
%HILFE% ende "%TEMP%\bis_messen_asm.log" 20
exit /b 16
