; makro_vpl_len_nr: $LEN($V(i)) mit i = 5 bei zwei Parametern meldet einen Fehler (Doku 4.10)
        start
M1:     MACRO 2
        $SET    i 5
        dw      $LEN($V(i))
        MEND
        M1      5 66
        end
