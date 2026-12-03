; makro_spec_eingerueckt.asm - Makros im Quelltext: $SPEC bei benannten Parametern (Doku 4.32) und eingerueckte Makromarke (Doku 3.3.10)
; Beide Faelle meldeten bis c82ass 1.04-006 einen Fehler ("Unbekannter Parametername $SPEC", "MEND ohne zugehoeriges MACRO").
; Die Marke steht in beiden Makros bewusst NICHT in Spalte 1, genau wie die Beispiele der Dokumentation gedruckt sind.
                KOPIE:   MACRO   quelle ziel          ; benannte Parameter, eingerueckte Marke
                        $SPEC   TYP=Aufruf CLASS=TRANSPORT ACTION=None   ; Spezifikationszeile (Doku 4.32)
                        211     $quelle              ; AC := (quelle)
                        240     $ziel                ; (ziel) := AC
                MEND
                WRZL:    MACRO
                                     dz      $wrzl  ; Zeilenschaltung (Beispiel aus Doku 3.3.10)
                        MEND
                start                ; Zaehlung beginnt bei 0000
                000     haupt        ; Zelle 0000: Sprung zum Hauptprogramm
wert:           dw      017          ; Zelle 0001: Konstante
erg:            dw      0            ; Zelle 0002: Ergebnis 1
erg2:           dw      0            ; Zelle 0003: Ergebnis 2
haupt:          KOPIE   wert erg     ; Zellen 0004 und 0005: wert nach erg
                KOPIE   erg erg2     ; Zellen 0006 und 0007: erg nach erg2
                020     0            ; Zelle 0010: Halt
                WRZL                 ; Zelle 0011: Zeilenschaltung als Zeichencode (nur Datenzelle)
ende:           end

; Sollwerte von Hand hergeleitet: Zelle 0001 (017) wird nach 0002 und von dort nach 0003 kopiert; AC bleibt 017.
; Zellen 0..7 belegt; 0010 ist der Halt, BZ steht danach auf 0011 (Zelle 0011 ist die dz-Datenzelle, wird nicht ausgefuehrt).
;#PRUEFE-START
; BZ=0011 AC=00000000017 US=1
; 0002: 00000000017   # erg
; 0003: 00000000017   # erg2
;#PRUEFE-ENDE
