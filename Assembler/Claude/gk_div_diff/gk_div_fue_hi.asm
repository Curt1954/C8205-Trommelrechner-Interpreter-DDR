; gk_div_fue_hi.asm -- ERZEUGT von Assembler/Claude/gk_div_diff/gen/gk_div_diff_gen.py (Aenderungen nur dort; .py und .asm zusammen liefern).
; Zweck: Exponentenueberlauf der Division im Zweig Y >= 2^27 muss in gkm_fue anhalten.
;   Sollwerte aus exakter Bruchrechnung (gk_modell.enc_exact), nicht aus dem Verfahren.
;#TROMMEL=LEER
;#BZ=1777
;#TASTENFOLGE H M+ E M- R
; Test: Tastenfolge H M+ E M- R (E zaehlt 1 dazu: Start bei 02000).
                start                ; Zaehlung beginnt bei 0000 (relativ): gk_div ab 0000, Testhauptprogramm ab 02000
                GK_MATH div          ; gk_div: R1 / R2 (eigener Pfad, mit gemeinsamem Teil)

                equ     02000        ; relative Adresse 02000 (Testhauptprogramm)
haupt:          211     @res         ; Zeiger auf die Ergebniszellen
                240     rz           ; merken
                211     @fall        ; Zeiger auf die Falltabelle
                240     fz           ; merken
fa_l:           211     fz           ; Zeiger auf a
                251     0            ; AC := a
                240     r1           ; nach R1
                211     fz           ; Zeiger
                210     #01000       ; auf b
                251     0            ; AC := b
                240     r2           ; nach R2
                025     gk_div       ; AC := a / b
                240     tm           ; Ergebnis merken
                211     rz           ; Zeiger auf die Ergebniszelle
                210     #0240        ; + Speicherbefehl
                240     sp           ; auf die naechste Zelle legen
                211     tm           ; Ergebnis
sp:             db      1            ; Laufzeit: 240 res_i
                ZEIGER_NAECHST rz    ; naechste Ergebniszelle
                ZEIGER_NAECHST fz    ; a weiter
                ZEIGER_NAECHST fz    ; b weiter
                211     fz           ; Zeiger
                220     @fallend     ; Zeiger - Ende der Falltabelle
                040     fa_l         ; kleiner (negativ): naechster Fall
                020     0            ; Halt: alle Faelle gerechnet
rz:             db      1            ; Zeiger Ergebniszelle
fz:             db      1            ; Zeiger Falltabelle
tm:             db      1            ; Ergebnis (Zwischenspeicher)

                equ     02400        ; Falltabelle: Paare a, b (dwg)
fall:
                dw      037377777777     ; Fall 1 a
                dw      017600000000     ; Fall 1 b
fallend:       dw      0            ; Ende

                equ     02420        ; Ergebniszellen, je Fall eine
res:            db      1

ende:           end                  ; Ende
r1:             abs     07773        ; Register R1 (nur Bezug)
r2:             abs     07776        ; Register R2 (nur Bezug)

;#PRUEFE-START
; AC=40000000000 FUE=1 US=0   # Halt im kuenstlichen Ueberlauf von gkm_fue (Exponentenueberlauf)
;#PRUEFE-ENDE
