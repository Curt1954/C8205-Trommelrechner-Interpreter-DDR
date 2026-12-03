; BIS-Druck_Entwurf.asm - Entwurf der drei Druck-UP des BIS-Minimalprogramms (Muster-Schleife, schreibt nie 7773..7777, nie ins Programm)
;
; Anschlusszellen fest: 0053 Befehlsdruck (Ziffern 5..11), 0100 Adreßdruck (Ziffern 5..8), 0276 Triadendruck (alle 11); Wort in R1 (7773), nur gelesen; Kanal vorher angewählt.
; Ablauf: je Aktion ein Bit des Musters pm (Bit 32 zuerst): 0 = Ziffer, 1 = Blank; Ende, wenn pm = nur Bit 32 (k_end = KEP-Zelle 0021).
; Ziffer: pw um 3 Bit zyklisch links, unterste Triade d; Ausgabebefehl 030 + Code * 010000 (d = 0: Code 020) nach ex, dort ausgeführt; ex1 enthält den Rücksprung zur Schleife.
;#TROMMEL=LEER
;#BZ=1777
;#TASTENFOLGE H M+ E M- R
; --sw-ausgabe Test-virtuelleGeraete/SW-Ausgabe/BIS-Druck_Entwurf
;
nullspur:       abs     07640
nz_12:          abs     07644            ; 616: 12 Bit zyklisch links
R1:             abs     07773            ; Übergabezelle (nur lesen)
pr:             abs     07741            ; Rückkehrwort des Drucks
pw:             abs     07742            ; Arbeitskopie des Wortes (wird gedreht)
pm:             abs     07743            ; Ablaufmuster
ex:             abs     07744            ; Ausführungszelle der Ausgabe
ex1:            abs     07745            ; Folgezelle: Sprung zur Schleife
k_end:          abs     0021             ; KEP-Zelle 0021 = 040000000000
k_null:         abs     0020             ; KEP-Zelle 0020 = 0
;
                start
                equ     0053
az_befdruck:    240     pr               ; 0053: Rückkehrwort sichern
                211     pat_b            ; 0054: Muster 4, Blank, 3
                000     ab               ; 0055
                equ     0100
az_adr_druck:   240     pr               ; 0100: Rückkehrwort sichern
                211     pat_a            ; 0101: Muster 4
ab:             240     pm               ; 0102: Muster merken
                441     nullspur         ; 0103: Nullspur := 0, AC := 0
                211     R1               ; 0104: Wort
                616     nz_12            ; 0105: Ziffern 5.. nach vorn
pws:            240     pw               ; 0106
                211     c_jst            ; 0107: ex1 := Sprung zur Schleife
                240     ex1              ; 0110
step:           211     pm               ; 0111: Muster
                330     k_end            ; 0112: Ende?
                170     done             ; 0113
                040     blank            ; 0114: Bit 32 gesetzt: Blank
                004     s1               ; 0115: Muster links schieben
s1:             240     pm               ; 0116
                217     pw               ; 0117: Wort 1 Bit zyklisch links
                006     g2               ; 0120: 2. Bit
g2:             006     g3               ; 0121: 3. Bit
g3:             240     pw               ; 0122: Wort gedreht zurück
                200     c7               ; 0123: Ziffer d
                330     k_null           ; 0124: d = 0?
                170     zf               ; 0125
                616     nz_12            ; 0126: d * 010000
                210     c030             ; 0127: plus 030
put:            240     ex               ; 0130: Ausgabebefehl
                000     ex               ; 0131: ausführen, ex1 springt nach step
blank:          004     b1               ; 0132: Muster links schieben
b1:             240     pm               ; 0133
                211     c_blank          ; 0134: Blank-Ausgabebefehl
                000     put              ; 0135
zf:             211     c_z              ; 0136: Ausgabebefehl für die Ziffer 0
                000     put              ; 0137
done:           000     pr               ; 0140: Rückkehr
                equ     0276
az_triadendr:   000     et               ; 0276: Anschlusszelle Triadendruck
et:             240     pr               ; Rückkehrwort sichern
                211     pat_t            ; Muster 4, Blank, 4, Blank, 3
                240     pm
                441     nullspur
                211     R1               ; Wort ohne Drehung
                000     pws
c7:             dw      07
c030:           dw      030
c_z:            dw      0200030          ; 030 mit Code 020 (Ziffer 0)
c_blank:        dz      $zr              ; Blank-Ausgabebefehl
c_jst:          000     step             ; Sprung zur Schleife (kopiert nach ex1)
pat_a:          dw      02000000000      ; D D D D Ende
pat_b:          dw      02100000000      ; D D D D B D D D Ende
pat_t:          dw      02042000000      ; D D D D B D D D D B D D D Ende
;
; ---- Testvorgabe: KEP-Zelle 0021 (im echten Lauf vom KEP geliefert, im Test auf der leeren Trommel nicht vorhanden) ----
                equ     0021
                dw      040000000000     ; KEP 0021
;
; ---- Testhauptprogramm ----
                equ     02000
haupt:          030     04500            ; 2000: Kanal K2 (Schreibwerk)
                dz      $inkb            ; 2001: Kleinbuchstaben
                211     k_adr            ; AC := Wort für den Adreßdruck
                240     R1
                025     az_adr_druck
                dz      $wrzl
                211     k_bef
                240     R1
                025     az_befdruck
                dz      $wrzl
                211     k_tri
                240     R1
                025     az_triadendr
                dz      $wrzl
                .STOP   0
k_adr:          dw      01234567012      ; Ziffern 5..8 = 4567
k_bef:          dw      03210765432      ; Ziffern 5..11 = 0765 432
k_tri:          dw      07654321065      ; 0765 4321 065
;
;#PRUEFE-START
; BZ=2017 US=1
; --pruefe-sw-ausgabe BIS-Druck_Entwurf-sw-ausgabe.txt
;#PRUEFE-ENDE
