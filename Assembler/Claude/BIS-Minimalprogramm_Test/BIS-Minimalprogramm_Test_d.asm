; BIS-Minimalprogramm_Test_d.asm - Test-MP, Band d: die drei Druck-UP (Adreßdruck 0100, Befehlsdruck 0053, Triadendruck 0276)
;
; Das echte MP (../BIS-Minimalprogramm/BIS-Minimalprogramm.asm) enthält keine Testanweisungen; alle stehen hier.
;#TROMMEL=LEER
;#BZ=1777                      # Start bei 2000: die Tastenfolge M+ E zählt BZ um 1 weiter
;#TASTENFOLGE H M+ E M- R
; --sw-ausgabe Test-virtuelleGeraete/SW-Ausgabe/BIS-Minimalprogramm_Test_d
;
$INCLUDE BIS-Minimalprogramm_ink.asm
;
; KEP-Zellen 0025 und 0037 (im echten Lauf vom KEP geliefert, auf der leeren Trommel des Tests nicht vorhanden)
                equ     0025
kep_0025:       dw      01000            ; 0025: eine Adresseinheit (KEP)
                equ     0037
kep_0037:       dw      014000           ; 0037: Schwelle K2 <= 9 (KEP)
;
; Hauptprogramm: Schreibwerk anwählen, Kleinbuchstaben, dann fünfmal ein Wort nach R1 (7773) und ein Druck-UP über die festen Anschlusszellen, je Zeile ein Zeilenwechsel
                equ     02000
haupt:          030     04500            ; 2000: Kanal K2 (Schreibwerk)
                dz      $inkb            ; 2001: Kleinbuchstaben
                211     w_adr            ; 2002: Wort 01234567012
                240     R1               ; 2003: nach R1
                025     0100             ; 2004: Adreßdruck (Ziffern 5 bis 8)
                dz      $wrzl            ; 2005: Zeilenwechsel
                211     w_bef            ; 2006: Wort 03210765432
                240     R1
                025     0053             ; Befehlsdruck (Ziffern 5 bis 11)
                dz      $wrzl
                211     w_tri            ; Wort 07654321065
                240     R1
                025     0276             ; Triadendruck (alle 11 Ziffern)
                dz      $wrzl
                211     w_null           ; Wort 0
                240     R1
                025     0276             ; Triadendruck, lauter Nullen
                dz      $wrzl
                211     w_voll           ; Wort 077777777777
                240     R1
                025     0276             ; Triadendruck, lauter Siebenen
                dz      $wrzl
                .STOP   0                ; Stopp
w_adr:          dw      01234567012      ; Ziffern 5 bis 8 = 4567
w_bef:          dw      03210765432      ; Ziffern 5 bis 11 = 0765 432
w_tri:          dw      07654321065      ; 0765 4321 065
w_null:         dw      0                ; 0000 0000 000
w_voll:         dw      077777777777     ; 7777 7777 777
;
; Soll: Ausgabe 4567 / 0765 432 / 0765 4321 065 / 0000 0000 000 / 7777 7777 777, je Zeile ein Zeilenwechsel;
; R1 bleibt das letzte Wort (wird nur gelesen), die Nullzellen der Spur (7644, 7653, 7660, 7667, 7671 u. a.) bleiben 0, Zellen 7773 bis 7777 werden nicht beschrieben.
;
;#PRUEFE-START
; BZ=2027 US=1
; 7773: 77777777777   # R1: nur gelesen, unverändert das letzte Wort
; 7644: 00000000000   # Nullzelle nz_12 (Lage 20)
; 7653: 00000000000   # Nullzelle nz_9 (Lage 23)
; 7660: 00000000000   # Nullzelle nz_16 (Lage 16)
; 7652: 00000000000   # Nullzelle nz_14 (Lage 18; ersetzt nz_13 seit Checkpoint 060)
; 7671: 00000000000   # Nullzelle nz_3 (Lage 29)
; --pruefe-sw-ausgabe BIS-Minimalprogramm_Test_d-sw-ausgabe.txt
;#PRUEFE-ENDE
