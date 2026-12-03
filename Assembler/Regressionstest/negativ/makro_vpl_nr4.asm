; makro_vpl_nr4: $P($V(i)) mit i = 4 bei drei Parametern meldet einen Fehler (Doku 4.13)
        start
M1:     MACRO 3
        $SET    i 4
        dw      $P($V(i))
        MEND
        M1      5 66 777
        end
