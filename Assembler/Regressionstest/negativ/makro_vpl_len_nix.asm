; makro_vpl_len_nix: $LEN($V(nix)) mit nicht gesetzter Variable meldet einen Fehler (Doku 4.10)
        start
M1:     MACRO 2
        dw      $LEN($V(nix))
        MEND
        M1      5 66
        end
