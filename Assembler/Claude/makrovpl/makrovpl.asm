; makrovpl.asm - Test von $V, $DEFINED und $MDEFINED in $P(...) und $LEN(...) (c82ass ab 1.04-008, Assemblerdokumentation 4.10, 4.13, 4.17, 4.25)
;#DOK-0001 Test $P/$LEN mit $V(name), $V(feld(index)), $V(#name), $DEFINED, $MDEFINED: Operand, Kommentar, $CALC, $IF, $ELIF, $WHILE, $REPT, $SET, $INC, Makro mit Namen, ab dem zehnten Parameter, Zeitpunkt
;#PROT STUFE=2
; OP: Ausdruck im Operanden; Parameter 5, 66 und 777, i = 1, t = Text 2, tt = Text ab, a(1) = 2
OP:             MACRO 3
                dw      $P($V(i)+1)               ; 66
                dw      $P($V(i)*2+1)             ; 777
                dw      $P($V(#tt))               ; Laenge des Textes ab = 2, also Parameter 2: 66
                dw      $P($V(t))                 ; Text 2 gilt als Zahl 2: 66
                dw      $P($V(a(1)))              ; Feldelement a(1) = 2: 66
                dw      $P($V(a($V(i))))          ; Feldindex aus der Variablen i: a(1) = 2: 66
                dw      $P($DEFINED(i))           ; DEFINED(i) = 1: 5
                dw      $P($DEFINED(i)+1)         ; 66
                dw      $P($MDEFINED(OP)+2)       ; MDEFINED(OP) = 1 (OP ist das aufgerufene Makro): Parameter 3: 777
                dw      $LEN($V(i)+1)             ; Parameter 2 = 66: 2 Zeichen
                dw      $LEN($V(i)+2)             ; Parameter 3 = 777: 3 Zeichen
                dw      $LEN($V(t))               ; Text 2: Parameter 2: 2 Zeichen
                dw      $LEN($V(#tt))             ; Laenge 2: Parameter 2: 2 Zeichen
                dw      $LEN($V(a(1)))            ; a(1) = 2: Parameter 2: 2 Zeichen
                MEND
; CTX: derselbe Ausdruck in Kommentar, $CALC, $IF, $ELIF, $WHILE, $REPT, $SET und $INC; Parameter 5, 66 und 777, i = 1
CTX:            MACRO 3
                dw      $P($V(i))                 ; Kommentar mit $P($V(i)+1) und $LEN($V(i)+2); Wert 5
                dw      $CALC($P($V(i)+1)+1)      ; 66 + 1 = 67
                dw      $CALC($LEN($V(i)+2)+1)    ; 3 + 1 = 4
                $IF     $P($V(i)) = 7
                dw      9                         ; nicht erzeugt: Parameter 1 ist 5
                $ELIF   $P($V(i)+1) = 66
                dw      2                         ; ELIF mit P: wahr
                $ENDIF
                $IF     $LEN($V(i)+2) = 3
                dw      3                         ; IF mit LEN: wahr
                $ENDIF
                $IF     $LEN($V(i)) = 9
                dw      9                         ; nicht erzeugt
                $ELIF   $LEN($V(i)+2) = 3
                dw      4                         ; ELIF mit LEN: wahr
                $ENDIF
                $SET j 1                          ; WHILE mit P: Schleife fuer j = 1 (Parameter 5) und 2 (66), bei j = 3 (777) Ende
                $WHILE $P($V(j)) < 100
                dw      $V(j)                     ; 1 und 2
                $INC j
                $ENDWHILE
                $SET k 1                          ; WHILE mit LEN: k = 1 (1 Zeichen) und 2 (2 Zeichen), bei k = 3 Ende
                $WHILE $LEN($V(k)) < 3
                dw      $V(k)                     ; 1 und 2
                $INC k
                $ENDWHILE
                $REPT   $P($V(i))                 ; Parameter 1 = 5: fuenf Zeilen
                dw      7
                $ENDREPT
                $REPT   $LEN($V(i)+2)             ; Parameter 3 hat 3 Zeichen: drei Zeilen
                dw      8
                $ENDREPT
                $SET    s $P($V(i)+1)             ; SET mit P
                dw      $V(s)                     ; 66
                $SET    m 0
                $INC    m $P($V(i))               ; INC mit P: Schrittweite 5
                dw      $V(m)                     ; 5
                MEND
; NAMEN: Makro mit Parameternamen: $P($V(i)) und $P(zwei) (Aufruf 5 66 777, i = 1)
NAMEN:          MACRO eins zwei drei
                dw      $P($V(i))                 ; Parameter 1: 5
                dw      $P(zwei)                  ; Parametername zwei: 66
                MEND
; ZEHN: elf Parameter, ab dem zehnten gibt es kein $10 (i = 10)
ZEHN:           MACRO 1+
                dw      $P($V(i))                 ; zehnter Parameter: 10
                dw      $LEN($V(i))               ; Zeichenzahl des zehnten Parameters: 2
                dw      $P($V(i)+1)               ; elfter Parameter: 11
                MEND
; ZEIT: Zeitpunkt; beim Aufruf i = 1, im Makro $SET i 2; Parameter 5, 6 und 7
ZEIT:           MACRO 3
                $SET i 2                          ; Variable im Makro neu gesetzt
                dw      $P($V(i))                 ; Operand: Stand an der Stelle, i = 2: Parameter 2 = 6
                $REPT   $P($V(i))                 ; hinter REPT: Stand zu Beginn des Makroaufrufs, i = 1: Parameter 1 = 5, fuenf Zeilen
                dw      4
                $ENDREPT
                MEND
; DEFIN: $DEFINED und $MDEFINED im Ausdruck von $LEN; Parameter ab, cde und fghij (2, 3 und 5 Zeichen), i = 1
DEFIN:          MACRO 3
                dw      $LEN($DEFINED(i))         ; LEN(1): 2
                dw      $LEN($DEFINED(i)+1)       ; LEN(2): 3
                dw      $LEN($DEFINED(nix)+1)     ; ein Name, den es nicht gibt, ergibt 0: LEN(1): 2
                dw      $LEN($MDEFINED(DEFIN))    ; MDEFINED(DEFIN) = 1: LEN(1): 2
                dw      $CALC($LEN($DEFINED(i)+2)+10) ; LEN(3) = 5, plus 10: 15
                $IF     $LEN($DEFINED(i)+1) = 4
                dw      9                         ; nicht erzeugt: LEN(2) ist 3
                $ELIF   $LEN($DEFINED(i)+2) = 5
                dw      6                         ; ELIF mit LEN(DEFINED): wahr
                $ENDIF
                $IF     $LEN($DEFINED(i)+1) = 3
                dw      5                         ; IF mit LEN(DEFINED): wahr
                $ENDIF
                $REPT   $LEN($DEFINED(i))         ; LEN(1) = 2: zwei Zeilen
                dw      7
                $ENDREPT
                MEND
                start                             ; Zaehlung beginnt bei 0000
                000     haupt                     ; Zelle 0000: Sprung zum Hauptprogramm
                $SET    i 1                       ; Nummer des Parameters
                $SET    t "2"                     ; Text 2
                $SET    tt "ab"                   ; Text ab, Laenge 2
                $DIM    a 3                       ; Feld a mit den Elementen 0 bis 2
                $SET    a(1) 2                    ; a(1) = 2
                OP      5 66 777                  ; Zellen 0001 bis 0016 (14 Zellen)
                CTX     5 66 777                  ; Zellen 0017 bis 0042 (20 Zellen)
                NAMEN   5 66 777                  ; Zellen 0043 und 0044
                $SET    i 10                      ; Nummer 10
                ZEHN    1 2 3 4 5 6 7 8 9 10 11   ; Zellen 0045 bis 0047
                $SET    i 1                       ; Nummer 1 beim Aufruf
                ZEIT    5 6 7                     ; Zellen 0050 bis 0055 (sechs Zellen)
                DEFIN   ab cde fghij              ; Zellen 0056 bis 0066 (neun Zellen)
haupt:          164     0001                      ; Zelle 0067: Diagnoseausgabe (nur im Test)
                020     0                         ; Zelle 0070: Halt
ende:           end

; Sollwerte von Hand hergeleitet (Zellen dezimal gezaehlt, Adressen und Werte oktal; dw-Operanden sind dezimal).
; OP: 66, 777, 66, 66, 66, 66, 5, 66, 777; Laengen 2, 3, 2, 2, 2. CTX: 5, 67, 4, ELIF 2, IF 3, ELIF 4, WHILE 1 2 und 1 2, fuenfmal 7, dreimal 8, 66, 5.
; NAMEN: 5, 66. ZEHN: 10, 2, 11. ZEIT: 6, fuenfmal 4 (Stand zu Beginn). DEFIN: 2, 3, 2, 2, 15, 6, 5, zweimal 7.
; haupt = Zelle 55 (oktal 0067), Halt auf Zelle 0070, BZ danach 0071.
;#PRUEFE-START
; BZ=0071 US=1
; 0001: 00000000102   # OP P(i+1)
; 0002: 00000001411   # OP P(i*2+1)
; 0003: 00000000102   # OP P(V(#tt))
; 0004: 00000000102   # OP P(V(t)) Text 2
; 0005: 00000000102   # OP P(V(a(1)))
; 0006: 00000000102   # OP P(V(a(V(i))))
; 0007: 00000000005   # OP P(DEFINED(i))
; 0010: 00000000102   # OP P(DEFINED(i)+1)
; 0011: 00000001411   # OP P(MDEFINED(OP)+2)
; 0012: 00000000002   # OP LEN(i+1)
; 0013: 00000000003   # OP LEN(i+2)
; 0014: 00000000002   # OP LEN(V(t))
; 0015: 00000000002   # OP LEN(V(#tt))
; 0016: 00000000002   # OP LEN(V(a(1)))
; 0017: 00000000005   # CTX Kommentar ersetzt, Wert P(1)
; 0020: 00000000103   # CTX CALC(P(i+1)+1)
; 0021: 00000000004   # CTX CALC(LEN(i+2)+1)
; 0022: 00000000002   # CTX ELIF mit P
; 0023: 00000000003   # CTX IF mit LEN
; 0024: 00000000004   # CTX ELIF mit LEN
; 0025: 00000000001   # CTX WHILE mit P: j=1
; 0026: 00000000002   # CTX WHILE mit P: j=2
; 0027: 00000000001   # CTX WHILE mit LEN: k=1
; 0030: 00000000002   # CTX WHILE mit LEN: k=2
; 0031: 00000000007   # CTX REPT P: Zeile 1 von 5
; 0032: 00000000007   # CTX REPT P: Zeile 2 von 5
; 0033: 00000000007   # CTX REPT P: Zeile 3 von 5
; 0034: 00000000007   # CTX REPT P: Zeile 4 von 5
; 0035: 00000000007   # CTX REPT P: Zeile 5 von 5
; 0036: 00000000010   # CTX REPT LEN: Zeile 1 von 3
; 0037: 00000000010   # CTX REPT LEN: Zeile 2 von 3
; 0040: 00000000010   # CTX REPT LEN: Zeile 3 von 3
; 0041: 00000000102   # CTX SET mit P
; 0042: 00000000005   # CTX INC mit P
; 0043: 00000000005   # NAMEN P(V(i))
; 0044: 00000000102   # NAMEN P(zwei)
; 0045: 00000000012   # ZEHN P(V(i)) mit i=10
; 0046: 00000000002   # ZEHN LEN(V(i))
; 0047: 00000000013   # ZEHN P(V(i)+1)
; 0050: 00000000006   # ZEIT Operand: Stand i=2
; 0051: 00000000004   # ZEIT REPT: Stand zu Beginn, Zeile 1 von 5
; 0052: 00000000004   # ZEIT REPT: Stand zu Beginn, Zeile 2 von 5
; 0053: 00000000004   # ZEIT REPT: Stand zu Beginn, Zeile 3 von 5
; 0054: 00000000004   # ZEIT REPT: Stand zu Beginn, Zeile 4 von 5
; 0055: 00000000004   # ZEIT REPT: Stand zu Beginn, Zeile 5 von 5
; 0056: 00000000002   # DEFIN LEN(DEFINED(i))
; 0057: 00000000003   # DEFIN LEN(DEFINED(i)+1)
; 0060: 00000000002   # DEFIN LEN(DEFINED(nix)+1)
; 0061: 00000000002   # DEFIN LEN(MDEFINED(DEFIN))
; 0062: 00000000017   # DEFIN CALC(LEN(DEFINED(i)+2)+10)
; 0063: 00000000006   # DEFIN ELIF mit LEN(DEFINED)
; 0064: 00000000005   # DEFIN IF mit LEN(DEFINED)
; 0065: 00000000007   # DEFIN REPT LEN(DEFINED(i)): Zeile 1
; 0066: 00000000007   # DEFIN REPT LEN(DEFINED(i)): Zeile 2
;#PRUEFE-ENDE
