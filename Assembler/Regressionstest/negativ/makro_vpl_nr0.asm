; makro_vpl_nr0: $P($V(i)) mit i = 0 meldet einen Fehler (Doku 4.13)
        start
M1:     MACRO 3
        $SET    i 0
        dw      $P($V(i))
        MEND
        M1      5 66 777
        end
