; obj_anfang_db.asm - Anfangs-Relativadresse im .obj (ab c82ass 1.04-020): die erste befehlszaehlerwirksame Anweisung ist db.
; db ist kein equ: der .obj-Anfang ist 20 0000 0000 (vorangestelltes "equ *"), danach db's eigene Marke 20 0000 0002.
; Nur Assemblerlauf (Regressionstest), kein Ablauftest.
                start                ; Zaehlung beginnt bei 0000
platz:          db      2            ; Zellen 0000 und 0001 ohne Inhalt
wert:           dw      017          ; Zelle 0002: Konstante
ende:           end
