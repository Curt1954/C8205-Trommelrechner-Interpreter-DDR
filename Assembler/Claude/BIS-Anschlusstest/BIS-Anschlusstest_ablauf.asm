; BIS-Anschlusstest_ablauf.asm - Ablauftest für das BIS-Anschlusstest-Band mit dem heutigen BIS-Minimalprogramm (MP)
;
; Das MP kommt über $INCLUDE aus ../BIS-Minimalprogramm_Test (erzeugt aus ../BIS-Minimalprogramm/BIS-Minimalprogramm.asm); die KEP-Zellen 0002 bis 0037 liefert
; die Testmarke #TROMMEL=KEP (das MP liest nur 0020, 0025 und 0037). Das Testprogramm (Leser 1) ist das Band des BIS-Anschlusstests (Lochstreifen/im_BIS-Format/Testbaender/BIS-Anschlusstest.obj,
; als Bitzeilen Test-virtuelleGeraete/Leser1/BIS-Anschlusstest.txt); Quelltext des Bandes: BIS-Anschlusstest.asm (geladen mit 2 1 2000 . auf 02000).
;
; Zwei Läufe in einer Testdatei (#INTERRUPT, Durchführung eines Tests 2d; gesetzt von asm_und_test.sh aus der Zeile ;#INTERRUPT-NACH):
;   Teil 1  (Start bei 1000): K1 anwählen, mit dem MP das Band laden; das Band endet mit dem Sofortbefehl 025 fill_anschl: fill_anschl belegt die zehn Anschlusszellen
;           (0203 bis 0211, 0220, 0222, 0224), druckt den Hinweis auf SW1 und wählt zuletzt den Lochbandkanal (030 lb_kanal, Adresse 2332) an.
;   Unterbrechung nach 2332: H SW=1 G E M+ E*8 M- R (G wählt K0, mit gedrücktem SW das Schreibwerk; das E nach G führt den aufgestellten Sprung nach 0000 aus und setzt BZ := 0000;
;           M+ E*8 M- zählt BZ auf 0010; R startet dort).
;   Teil 2  (Start bei 0010): K0 anwählen, mit dem MP die Kennzeichen aus der K0-Datei lesen (3 bis 9, +, B, D, /); jede Anschlusszelle ruft ihre Einsprungstelle auf, die ihr
;           Kennzeichen druckt und über das gesicherte Rückkehrwort zum MP zurückkehrt; das / kehrt hinter den Aufruf 025 0263 zurück (Halt).
;
;#TROMMEL=KEP                 # Leertrommel mit dem KEP in Spur 0 (das MP liest nur 0020, 0025 und 0037)
;#PROT STUFE=2
;#BZ=0777                      # Start bei 1000: die Tastenfolge M+ E zählt BZ um 1 weiter
;#TASTENFOLGE H M+ E M- R
; --leser1 Test-virtuelleGeraete/Leser1/BIS-Anschlusstest.txt
; --k0 datei=Test-virtuelleGeraete/T-SW-Eingabe/BIS-Anschlusstest_ablauf.txt
; --sw-ausgabe Test-virtuelleGeraete/SW-Ausgabe/BIS-Anschlusstest_ablauf
;#INTERRUPT-NACH 2332 H SW=1 G E M+ E*8 M- R
;
$INCLUDE ../BIS-Minimalprogramm_Test/BIS-Minimalprogramm_ink.asm
;
; Teil 1: Teststarter (gehört nicht zum Testprogramm)
                equ     01000
start1:         030     04600            ; 1000: Kanal K1 (Leser 1) anwählen
                025     0263             ; 1001: MP kz_eingabe: Band laden, Ende durch den Sofortbefehl 025 fill_anschl
                .STOP   0                ; 1002: Halt (nur erreicht, wenn die Unterbrechung nicht greift)
;
; Teil 2: Teststarter auf 0010 (KEP-Zelle, vom KEP nicht benutzt; die Zellen der Testdatei gehen dem KEP der Trommelmarke vor)
                equ     0010
start2:         030     04700            ; 0010: Kanal K0 anwählen (Schalter SW gedrückt: Schreibwerkeingabe)
                025     0263             ; 0011: MP kz_eingabe: Kennzeichen aus der K0-Datei, das / kehrt hierher zurück
                .STOP   0                ; 0012: Halt nach dem /
;
; Platzhalter für die Unterbrechung: #INTERRUPT muss zwischen zwei Zellen der Trommeldatei stehen. Das Band überschreibt beide Zellen mit denselben Werten
; (2332: 030 lb_kanal, 2333: 000 rs mit rs = 2225).
                equ     02332
                030     04600            ; 2332: 030 lb_kanal (Platzhalter, vom Band überschrieben)
                000     02225            ; 2333: 000 rs (Platzhalter, vom Band überschrieben)
;
;#PRUEFE-START
; BZ=0013 AC=00007705000 US=1   # Halt 0012 nach dem /; AC = Rückkehrwort 000 PB1 (PB1 = 07705): das MP ruft die Anschlusszelle 0221 über PB mit 025 0221 auf (AC = Rückkehrwort), 0221 = 000 ende_c springt weiter und kehrt hinter 025 0263 zurück
; --pruefe-sw-ausgabe BIS-Anschlusstest_ablauf-sw-ausgabe.txt
;#PRUEFE-ENDE
