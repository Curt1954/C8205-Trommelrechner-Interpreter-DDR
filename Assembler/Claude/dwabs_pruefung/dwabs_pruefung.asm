; dwabs_pruefung.asm - Pruefung: abs-Arbeitszellen im Operandenfeld und dw mit abs-Symbol (absolute Adresskonstante)
arb:            abs     07700                ; Arbeitszelle im Arbeitsbereich (absolut)
arb2:           abs     07701                ; zweite Arbeitszelle (absolut)
                start                        ; Zaehlung beginnt bei 0000
                000     haupt                ; Zelle 0000: Sprung zum Hauptprogramm
k_adr:          dw      arb                  ; Zelle 0001: absolute Adresskonstante 07700 (keine Leitadresse addiert)
k_adr2:         dw      arb+1                ; Zelle 0002: absolute Adresskonstante 07701
k_dif:          dw      k_adr2-k_adr         ; Zelle 0003: Differenz zweier Adressen = 1
haupt:          211     k_adr                ; AC := 07700
                240     arb                  ; Arbeitszelle 7700 := AC (K1K2=00, absolut)
                211     k_adr2               ; AC := 07701
                240     arb2                 ; Arbeitszelle 7701 := AC (absolut)
                211     arb                  ; AC := Zelle 7700 (zurueckgelesen)
                020     0                    ; Halt
ende:           end

; Sollwerte von Hand hergeleitet: Zelle 7700 erhaelt 07700, Zelle 7701 erhaelt 07701, AC am Ende 07700; Halt auf 0011, BZ=0012.
;#PRUEFE-START
; BZ=0012 AC=00000007700 US=1
; 0001: 00000007700   # k_adr
; 0002: 00000007701   # k_adr2
; 0003: 00000000001   # k_dif
; 7700: 00000007700   # Arbeitszelle arb
; 7701: 00000007701   # Arbeitszelle arb2
;#PRUEFE-ENDE
