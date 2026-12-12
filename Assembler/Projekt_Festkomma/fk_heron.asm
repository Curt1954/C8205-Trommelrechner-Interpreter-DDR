; fk_heron.asm - Projekt_Festkomma, Unterprogramm-Band: Quadratwurzel nach Heron (Newton) im Festkomma dwf (fk_heron) mit den Grundrechenarten FK_MATH (fk_add, fk_sub, fk_mul, fk_div)
; Zweck: Danach kann jedes Hauptprogramm die Wurzel ueber die 2. Leitadresse rufen, ohne das Verfahren selbst zu enthalten (Aufruf wie fk_add: R1 und R2 laden, 025).
; Aufruf:  R1 (7773) := N (Radikand als dwf-Wort), R2 (7776) := x0 (Startwert, dwf-Wort), dann  025 fk_heron ;  Ergebnis x im AC (dwf-Wort).
;   Verfahren: x := x0;  wiederholt  q = N / x (fk_div);  s = x + q (fk_add);  x = s / 2 (fk_div);  die Zahl der Wiederholungen steht in der Parameterzelle fk_hn.
;   Massstab: das UP rechnet nur mit Worten. Liegt der Wert A im Massstab S (Wort 2 * A), so ist N = A * S der Radikand (Wort) und das Ergebnis x die Wurzel im Massstab S.
;   Ein guter Startwert ist A selbst (bei A >= 1 liegt Wurzel(A * S) zwischen 1 und A * S).
; Parameter: fk_hn = Zahl der Iterationen (ganze Zahl, mindestens 1, Vorgabe 8). Der Aufrufer darf sie vor dem Aufruf aendern (240 fk_hn ueber den Vorsatz 2§); das UP aendert sie nie.
; Annahmen: H1 N > 0 und x0 > 0 (x0 = 0 ist eine Division durch 0: kuenstlicher Ueberlauf von fk_div, Halt beim naechsten Befehl). H2 Keine Pruefung der Eingabe (Festlegung 005).
;   H3 Ergebnis wie die Grundrechenarten: Wort = 2 * Z + z32, abgeschnitten, nicht gerundet. H4 Ueberlauf meldet die Maschine selbst (FUE), wie bei fk_add und fk_div.
; Zerstoert: AC, R1, R2 und die eigenen Zellen (fkh_n, fkh_x, fkh_q, fkh_it, fkh_rueck, dazu die Zellen fkm_* von FK_MATH). Die Arbeitsspur 7640 bis 7677 und R3 bleiben unberuehrt.
; Rueckkehr: ueber die eigene Rueckkehrzelle fkh_rueck am Ende des UP (Festlegung 009: das UP ruft fk_div und fk_add, deren Rueckkehrzelle fkm_rueck dabei neu belegt wird; Festlegung 010: sie wird am Ende durchlaufen).
;
; Band: Unterprogramme (Art), ohne Hauptprogramm nicht startbar, ohne POSTCOMMAND. Laden: 21 aaaa . (aaaa durch 0100 teilbar, mindestens 0400), dann dieses Band (Leser 1).
;   Das Hauptprogramm bekommt die Lage als 2. Leitadresse (22 aaaa .), nennt ;#SYMFILE2=fk_heron.sym (die .sym entsteht beim Assemblieren dieser Datei; erst diese Datei assemblieren)
;   und setzt vor jede Zeile mit einem UP-Symbol den Vorsatz 2§. Symbole in der .sym: fk_add, fk_sub, fk_mul, fk_div, fk_heron, fk_hn. Vorbild: fk_wurzeltabelle_haupt.asm.
; Test: Hauptprogramm fk_wurzeltabelle_haupt.asm (liegt im Assemblerprojekt, nicht im Band); Pruefung: bash testscripte/fk_wurzeltabelle_getrennt_test.sh.
;
fkh_r1:         abs     07773           ; Register R1 (Operand 1 der FK-UP, hier der Radikand N)
fkh_r2:         abs     07776           ; Register R2 (Operand 2 der FK-UP, hier der Startwert x0)
                start                   ; Zaehlung beginnt bei 0000 (relativ): die UP ab 0000
                FK_MATH alle            ; fk_add, fk_sub, fk_mul, fk_div (Makro aus c82ass.makros), nur hier im UP-Band, das Hauptprogramm ruft sie ueber die 2. Leitadresse

fkh_n:          db      1               ; Radikand N (Wort)
fkh_x:          db      1               ; Naeherung x
fkh_q:          db      1               ; Quotient q = N / x
fkh_it:         db      1               ; Iterationszaehler
fk_hn:          dw      8               ; PARAMETER: Zahl der Iterationen (Vorgabe 8); steht vor dem Einsprung, kein Sprung ueber den Parameter noetig

fk_heron:       .STO    fkh_rueck       ; Eintritt: Rueckkehrwort sichern (fkh_rueck steht am Ende und wird durchlaufen)
                .LD     fkh_r1          ; AC := R1 = N
                .STO    fkh_n           ; N merken
                .LD     fkh_r2          ; AC := R2 = Startwert
                .STO    fkh_x           ; x := Startwert
                .LD     fk_hn           ; Zahl der Iterationen
                .SUB    #1              ; minus 1: Zaehler laeuft von n - 1 bis 0
                .STO    fkh_it          ; Zaehler
fkh_l:          .LD     fkh_n           ; N
                .STO    fkh_r1          ; R1 := N
                .LD     fkh_x           ; x
                .STO    fkh_r2          ; R2 := x
                025     fk_div          ; AC := N / x
                .STO    fkh_q           ; q
                .LD     fkh_x           ; x
                .STO    fkh_r1          ; R1 := x
                .LD     fkh_q           ; q
                .STO    fkh_r2          ; R2 := q
                025     fk_add          ; AC := x + q
                .STO    fkh_r1          ; R1 := s
                .LD     #04             ; Wort 4 = dwf 2
                .STO    fkh_r2          ; R2 := 2
                025     fk_div          ; AC := s / 2
                .STO    fkh_x           ; neues x
                .LD     fkh_it          ; Zaehler
                .SUB    #1              ; minus 1
                .STO    fkh_it          ; merken
                .JPOS   fkh_l           ; >= 0: naechste Iteration
                .LD     fkh_x           ; AC := x (Ergebnis)
fkh_rueck:      db      1               ; Rueckkehrzelle: haelt das Rueckkehrwort und wird am Ende durchlaufen (kein 000 noetig, Festlegung 010)
ende:           end                     ; Ende

; Sollwerte werden vom Hauptprogramm geprueft (fk_wurzeltabelle_haupt.asm, Soll Test-Ergebnisvergleiche/fk_wurzeltabelle-sw-ausgabe.txt); allein hat dieses Band keinen Test.
