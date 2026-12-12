@echo off
rem sinusfunktion_zeichnen_ausgabe.bat - startet den Ablauf Commanderablaeufe\sinusfunktion_zeichnen_ausgabe.commander unter Windows (duenner Wrapper um ..\bedien_commander.bat; nicht in der Cloud-Sitzung getestet).
rem Aufruf (aus jedem Ordner):  Bedien-Commander\Benutzerscripte\sinusfunktion_zeichnen_ausgabe.bat [Schalter des Commanders]   (z. B. --nur-pruefen, --ohne-fenster)
rem Rueckgabewert = der des Commanders (EXIT:<rc> des Scripts, 0 ohne EXIT; 16 Fehler oder Abbruch; 2 falscher Aufruf).
rem Die Trommel wird nicht neu gebaut: GRAFIK arbeitet auf der gemeinsamen Trommel\trommel.txt (KEP und BIS-Minimalprogramm vorausgesetzt).
rem Voraussetzung: das Band Assembler\Projekt_Gleitkomma\sinusfunktion_zeichnen_ausgabe.obj ist assembliert (Assembler\c82ass -p Projekt_Gleitkomma -s sinusfunktion_zeichnen_ausgabe.asm, vorher gk_ausgabe.asm).
rem Der Ablauf endet mit Netz aus und dem Papier des Schreibwerks SW1 im PAPIERKORB.
rem Es wird nicht in einen anderen Ordner gewechselt: relative Pfade im Script gelten ab dem Ordner des Aufrufers.
rem Bei -h oder --help steht zuerst der Testzweck in einem Satz, dann die Warnung zur Dauer, dann die Hilfe des Commanders.
for %%A in (%*) do if /i "%%A"=="-h" echo sinusfunktion_zeichnen_ausgabe - Testzweck: Gibt die Sinusfunktion als Kurve mit 26 Funktionswerten auf dem Schreibwerk SW1 aus und legt das Papier danach in den Papierkorb.
for %%A in (%*) do if /i "%%A"=="-h" echo Achtung: Bis die Ausgabe beginnt dauert die Berechnung rund 5 Minuten. Der ganze Ablauf dauert rund 9 Minuten.
for %%A in (%*) do if /i "%%A"=="--help" echo sinusfunktion_zeichnen_ausgabe - Testzweck: Gibt die Sinusfunktion als Kurve mit 26 Funktionswerten auf dem Schreibwerk SW1 aus und legt das Papier danach in den Papierkorb.
for %%A in (%*) do if /i "%%A"=="--help" echo Achtung: Bis die Ausgabe beginnt dauert die Berechnung rund 5 Minuten. Der ganze Ablauf dauert rund 9 Minuten.
call "%~dp0..\bedien_commander.bat" %* "%~dp0..\Commanderablaeufe\sinusfunktion_zeichnen_ausgabe.commander"
exit /b %ERRORLEVEL%
