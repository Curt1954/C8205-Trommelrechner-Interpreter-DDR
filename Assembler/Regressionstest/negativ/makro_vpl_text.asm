; makro_vpl_text: $P($V(t)) mit einem Text, der keine Zahl ist, wird wie ein Ausdruck gelesen (Doku 4.13)
        start
M1:     MACRO 3
        $SET    t "abc"
        dw      $P($V(t))
        MEND
        M1      5 66 777
        end
