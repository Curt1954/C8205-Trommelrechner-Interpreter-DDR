; makro_vpl_len_def: $LEN($DEFINED(nix)) ergibt 0 und meldet Parameter 0 wird nicht uebergeben (Doku 4.10)
        start
M1:     MACRO 3
        dw      $LEN($DEFINED(nix))
        MEND
        M1      ab cde fghij
        end
