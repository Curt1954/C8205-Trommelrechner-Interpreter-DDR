; probe.asm - Probe zur Uebersicht der BIS-Bausteinmakros: Parameterworte von BST_FKK_EIN, BST_FK_AUS_II, BST_FK_MUL_O (nur Pruefung der Worte, Makros laufen nicht)
;#MACRODATEI1=../../BIS-Bausteine/macro_bis_bausteine.macro
                start                ; Zaehlung beginnt bei 0000
                000     haupt        ; Zelle 0000: Sprung zum Hauptprogramm
haupt:          020     0            ; Zelle 0001: Halt (die Makros dahinter laufen nicht)
                BST_FKK_EIN 3        ; Zelle 0002: Parameterwort M = 3
                BST_FK_AUS_II opa 5 3 2 ; Zellen 0003 bis 0005: 211, 240, Parameterwort D V N = 5 3 2
                BST_FK_MUL_O opa opb 2  ; Zellen 0006 bis 0012: 211, 240, 211, 240, Parameterwort q = 2
opa:            dw      0            ; Zelle 0013: Operand A
opb:            dw      0            ; Zelle 0014: Operand B
ende:           end

; Sollwerte von Hand hergeleitet (siehe Rechnung in der Uebersicht, Abschnitt 5): Halt auf 0001, also BZ=0002.
;#PRUEFE-START
; BZ=0002 AC=00000000000 US=1
; 0002: 00037572025   # BST_FKK_EIN 3
; 0005: 24627555025   # BST_FK_AUS_II opa 5 3 2
; 0012: 20007542025   # BST_FK_MUL_O opa opb 2
;#PRUEFE-ENDE
