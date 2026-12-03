; Baustein liest nur Sperrzellen (soll mit --BAUSTEIN fehlerfrei sein)
                start
RA:             abs     07717
RK:             abs     07715
frei:           abs     07731
b1:             .LD     RK               ; Lesen
                .ADD    RA               ; Lesen
                .ANDS   frei             ; Schreiben auf freie Zelle
                .STO    frei
                .STOP   0
                end
