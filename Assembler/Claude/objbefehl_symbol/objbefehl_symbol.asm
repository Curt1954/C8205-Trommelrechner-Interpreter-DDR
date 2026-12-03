; objbefehl_symbol.asm - ;#PRECOMMAND/;#POSTCOMMAND mit symbolischer Adresse (Doku 3.1e, ab c82ass 1.04-004): <KZ1><KZ2>"Symbol"<Operationsteil>.
; Der Assembler ersetzt "Symbol" (mit den Anfuehrungszeichen) durch die 4 Oktalziffern der Adresse; die Werte folgen der Umordnung des Optimierers:
; Mit Optimierer (Makro-Umordnung, Rumpf hinter end) haben ende = 0007 und t1 = 0003, mit --no-opt ende = 0112 und t1 = 0106.
; Mit Optimierer steht vor dem ersten Wort: 212000. 77. 010007000. (die beiden aus der Datei) 010003007.; hinter dem letzten Wort: 100003007. und 1. (aus der Datei).
; Mit --ABSPR ist die Anweisung ein Fehler (Doku 3.1e); die Referenz dieses Programms hat daher keine .kep.
;#MAKROUMORDNEN=YES
;#PRECOMMAND=212000.
;#PRECOMMAND objbefehl_symbol_pre.inc
;#PRECOMMAND=01"t1"007.               ; Symbolform mit Kommentar
;#POSTCOMMAND=10"t1"007.
;#POSTCOMMAND objbefehl_symbol_post.inc
                start                ; Zaehlung beginnt bei 0000
                000     haupt        ; Zelle 0000: Sprung zum Hauptprogramm
haupt:          020     0            ; Zelle 0001: Halt (das UP wird nicht aufgerufen, nur erzeugt)
am:             da      g1           ; Zelle 0002: Adresse der Marke am Aufruf (Wert der Marke mal 01000)

G1UP:           MACRO
                $SPEC   TYP=M CLASS=UMORD ACTION=None
                $GLOBAL g1up_da                  ; Rumpf schon erzeugt? (0 = nein)
                $IF     $V(g1up_da) = 0
                $SET    g1up_da 1                ; ab jetzt gilt: Rumpf ist da
                equ100  *                        ; erste Anweisung: auf die naechste 0100-Grenze (Gruppe 1)
                dw      0701                     ; Rumpfzelle 1
                dw      0702                     ; Rumpfzelle 2
                dw      0703                     ; Rumpfzelle 3
                dw      0704                     ; Rumpfzelle 4
                dw      0705                     ; Rumpfzelle 5
                dw      0706                     ; Rumpfzelle 6
                $ENDIF                           ; Ende von: Rumpf nur beim ersten Aufruf
                MEND

g1:             G1UP                 ; Aufruf mit Marke: erzeugt den Rumpf (Gruppe 1, 6 Zellen)
t1:             dw      0111         ; Programmrest, Zelle 1
t2:             dw      0222         ; Programmrest, Zelle 2
t3:             dw      0333         ; Programmrest, Zelle 3
t4:             dw      0444         ; Programmrest, Zelle 4
ende:           end

