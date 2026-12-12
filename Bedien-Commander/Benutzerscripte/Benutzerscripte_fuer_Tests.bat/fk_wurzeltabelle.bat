@echo off
rem fk_wurzeltabelle.bat - startet den Ablauf Commanderablaeufe\Commanderablaeufe_fuer_Tests\fk_wurzeltabelle.commander unter Windows (duenner Wrapper um ..\..\bedien_commander.bat; nicht in der Cloud-Sitzung getestet).
rem Aufruf (aus jedem Ordner):  Bedien-Commander\Benutzerscripte\Benutzerscripte_fuer_Tests.bat\fk_wurzeltabelle.bat [Schalter des Commanders]   (z. B. --nur-pruefen, --ohne-fenster)
rem Rueckgabewert = der des Commanders (EXIT:<rc> des Scripts, 0 ohne EXIT; 16 Fehler oder Abbruch; 2 falscher Aufruf).
rem Der Ablauf prueft vorab KEP und BIS-Minimalprogramm auf der Trommel mit TROMMEL:ZELLE (Commander-Beschreibung 3.8); kein Zusatzprogramm, kein Assemblieren.
rem Es wird nicht in einen anderen Ordner gewechselt: relative Pfade im Script gelten ab dem Ordner des Aufrufers.
rem Bei -h oder --help steht zuerst der Testzweck in einem Satz, dann die Warnung zur Dauer, dann die Hilfe des Commanders.
for %%A in (%*) do if /i "%%A"=="-h" echo fk_wurzeltabelle - Testzweck: Laedt B 4.4, das UP-Band fk_heron und das Hauptprogramm fk_wurzeltabelle_haupt mit der 2. Leitadresse in GRAFIK und prueft auf dem Papier von SW1, ob fk_heron mit fk_add, fk_sub, fk_mul und fk_div zusammen die Quadratwurzeln von 1 bis 5 richtig rechnet und B 4.4 sie mit drei Nachkommastellen druckt.
for %%A in (%*) do if /i "%%A"=="-h" echo Achtung: Die Berechnung und der Druck der fuenf Zeilen dauern rund 2 Minuten. Der ganze Ablauf dauert rund 4,5 Minuten.
for %%A in (%*) do if /i "%%A"=="--help" echo fk_wurzeltabelle - Testzweck: Laedt B 4.4, das UP-Band fk_heron und das Hauptprogramm fk_wurzeltabelle_haupt mit der 2. Leitadresse in GRAFIK und prueft auf dem Papier von SW1, ob fk_heron mit fk_add, fk_sub, fk_mul und fk_div zusammen die Quadratwurzeln von 1 bis 5 richtig rechnet und B 4.4 sie mit drei Nachkommastellen druckt.
for %%A in (%*) do if /i "%%A"=="--help" echo Achtung: Die Berechnung und der Druck der fuenf Zeilen dauern rund 2 Minuten. Der ganze Ablauf dauert rund 4,5 Minuten.
call "%~dp0..\..\bedien_commander.bat" %* "%~dp0..\..\Commanderablaeufe\Commanderablaeufe_fuer_Tests\fk_wurzeltabelle.commander"
exit /b %ERRORLEVEL%
