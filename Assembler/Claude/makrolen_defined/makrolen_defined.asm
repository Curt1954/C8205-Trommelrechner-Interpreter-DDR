; makrolen_defined.asm - Test: $LEN(ausdruck) mit $DEFINED im Ausdruck (Assemblerdokumentation 4.10 und 4.25)
                $SET    vor 1                   ; Variable vor ist VOR dem Makroaufruf gesetzt (fuer die Anzahl hinter REPT sichtbar)
LENDEF:         MACRO   3                       ; drei Parameter: abc (3 Zeichen), de (2 Zeichen), f (1 Zeichen)
                $SET    a 1                     ; Variable a wird erst im Rumpf gesetzt (REPT sieht sie nicht: Stand zu Beginn des Aufrufs)
                $DIM    fe 2                    ; Feld fe mit den Elementen 0 und 1
                dw      $LEN($DEFINED(a)+1)     ; 2   LEN(1+1): Zeichenzahl von Parameter 2 (de)
                dw      $LEN($DEFINED(b)+1)     ; 3   LEN(0+1): b fehlt, Zeichenzahl von Parameter 1 (abc)
                dw      $LEN($DEFINED(fe(1))+2) ; 1   LEN(1+2): Element 1 da, Zeichenzahl von Parameter 3 (f)
                dw      $LEN($DEFINED(fe(2))+2) ; 2   LEN(0+2): Element 2 fehlt, Zeichenzahl von Parameter 2 (de)
                dw      $CALC($LEN($DEFINED(a)+1)+10)   ; 12  2 + 10 in CALC
                $IF     $LEN($DEFINED(b)+1) = 3 ; Bedingung: 3 = 3 ist wahr
                dw      077                     ; 077 erzeugt (Zweig wahr)
                $ELSE                           ; sonst
                dw      066                     ; nicht erzeugt
                $ENDIF                          ; Ende der Bedingung
                $REPT   $LEN($DEFINED(vor)+1)   ; vor ist beim Aufruf gesetzt: LEN(1+1) = 2, also zweimal
                dw      05                      ; 05 erzeugt (zweimal)
                $ENDREPT                        ; Ende der ersten Wiederholung
                $REPT   $LEN($DEFINED(a)+1)     ; a ist beim Aufruf noch nicht gesetzt: LEN(0+1) = 3, also dreimal
                dw      07                      ; 07 erzeugt (dreimal)
                $ENDREPT                        ; Ende der zweiten Wiederholung
                MEND                            ; Ende von LENDEF
                start                           ; Zaehlung beginnt bei 0000
                000     haupt                   ; Zelle 0000: Sprung zum Hauptprogramm
                LENDEF  abc de f                ; Zellen 0001 bis 0013
haupt:          164     0001                    ; Zelle 0014: Diagnoseausgabe (nur im Test)
                020     0                       ; Zelle 0015: Halt
ende:           end

; Sollwerte von Hand hergeleitet: Zeichenzahlen abc = 3, de = 2, f = 1; 12 dezimal = 014 oktal.
; REPT mit vor: 2 Zellen (05), REPT mit a (beim Aufruf noch nicht gesetzt): 3 Zellen (07). Halt auf 0015, BZ danach 0016.
;#PRUEFE-START
; BZ=0016 US=1
; 0001: 00000000002   # LEN(1+1) = Zeichenzahl von de
; 0002: 00000000003   # LEN(0+1) = Zeichenzahl von abc
; 0003: 00000000001   # LEN(1+2) = Zeichenzahl von f
; 0004: 00000000002   # LEN(0+2) = Zeichenzahl von de
; 0005: 00000000014   # CALC(LEN(2)+10) = 12 dezimal
; 0006: 00000000077   # IF-Zweig wahr
; 0007: 00000000005   # REPT mit vor, erstes Mal
; 0010: 00000000005   # REPT mit vor, zweites Mal
; 0011: 00000000007   # REPT mit a, erstes Mal
; 0012: 00000000007   # REPT mit a, zweites Mal
; 0013: 00000000007   # REPT mit a, drittes Mal
;#PRUEFE-ENDE
