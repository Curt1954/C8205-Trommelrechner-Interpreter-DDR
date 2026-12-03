; dt_langer_text.asm - Probe zu --QLISTE (Pruefung bc): dt, dto und dtm mit 150 Zeichen Text, dazu kat4 und kat5 (die erlauben nur wenige Zeichen je Zeile)
; Der Text steht in der .qlst zusaetzlich im Kommentar; die Zeile wird auf 250 Bytes gekappt, die .qlst muss gueltig und mit --no-opt wieder assemblierbar bleiben.
                start                    ; Zaehlung beginnt bei 0000
                000     haupt            ; Zelle 0000: Sprung zum Hauptprogramm
t1:             dt      ABCDEFGHIJ KLMNOPQRSTUVWXYZ 0123456789 ABCDEFGHIJ KLMNOPQRSTUVWXYZ 0123456789 ABCDEFGHIJ KLMNOPQRSTUVWXYZ 0123456789 ABCDEFGHIJ KLMNOPQRSTUVWXYZ 01234
t2:             dto     ABCDEFGHIJ KLMNOPQRSTUVWXYZ 0123456789 ABCDEFGHIJ KLMNOPQRSTUVWXYZ 0123456789 ABCDEFGHIJ KLMNOPQRSTUVWXYZ 0123456789 ABCDEFGHIJ KLMNOPQRSTUVWXYZ 01234
t3:             dtm     ABCDEFGHIJ KLMNOPQRSTUVWXYZ 0123456789 ABCDEFGHIJ KLMNOPQRSTUVWXYZ 0123456789 ABCDEFGHIJ KLMNOPQRSTUVWXYZ 0123456789 ABCDEFGHIJ KLMNOPQRSTUVWXYZ 01234
k4:             kat4    \ABCD\
k5:             kat5    abcde
haupt:          020     0                ; Halt
ende:           end
