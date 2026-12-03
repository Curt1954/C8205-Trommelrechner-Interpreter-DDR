; makro_vpl_nix: $P($V(nix)) mit nicht gesetzter Variable meldet einen Fehler (Doku 4.13)
        start
M1:     MACRO 3
        dw      $P($V(nix))
        MEND
        M1      5 66 777
        end
