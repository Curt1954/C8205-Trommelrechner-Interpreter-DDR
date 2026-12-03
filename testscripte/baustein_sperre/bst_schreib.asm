; Baustein schreibt die gesperrte Zelle RA (soll mit --BAUSTEIN Fehler sein)
                start
RA:             abs     07717            ; essentielle Zelle des Minimalprogramms
RK:             abs     07715            ; rueck_kz
frei:           abs     07731            ; freie Arbeitszelle
b1:             .LD     RK               ; Lesen ist zulaessig
                .STO    frei             ; freie Zelle beschreiben: zulaessig
                .STO    RA               ; gesperrte Zelle beschreiben: Fehler
                .STOP   0
                end
