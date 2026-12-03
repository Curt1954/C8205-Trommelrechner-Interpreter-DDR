; b5_da_ohne_marke.asm - Probe zu --QLISTE, Befund B5: da auf eine Adresse, vor der als naechste Marke die da-Zeile selbst steht
; zeig1 ist die letzte Zelle und zeigt auf die end-Marke (Zaehlerstand 0007): die .qlst darf dort nicht 'da zeig1+01' schreiben,
; das lehnt c82ass ab; sie nimmt eine fremde Marke oder die Hilfsmarke QL_ZIEL_<adr>. zeig2 zeigt mit Marke+Offset auf Zelle 0004.
                start                    ; Zaehlung beginnt bei 0000
                000     haupt            ; Zelle 0000: Sprung zum Hauptprogramm
basis:          dw      1                ; Zelle 0001: Datenwort
zeig2:          da      basis+03         ; Zelle 0002: Adresse 0004
                dw      7                ; Zelle 0003: Datenwort
                dw      8                ; Zelle 0004: Datenwort ohne eigene Marke (Ziel von zeig2)
haupt:          211     zeig2            ; Zelle 0005: AC := (zeig2)
                020     0                ; Zelle 0006: Halt
zeig1:          da      ende             ; Zelle 0007: Adresse der end-Marke (0010)
ende:           end
