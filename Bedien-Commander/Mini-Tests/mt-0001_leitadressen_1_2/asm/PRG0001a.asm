; PRG0001a.asm - Mini-Test mt-0001, Teil A: das Feld fk_feld aus zehn Fk-Zahlen (dwf), die letzte (-99999) ist die Endekennung
; BIS-Objektcode ohne PRECOMMAND und ohne POSTCOMMAND, nur Daten (kein Befehl); die Leitadresse kommt beim Laden vom Pult: 21 3000 . (das Feld liegt dann auf 3000 bis 3011)
; Die .sym dieses Programms (fk_feld,0000) liest PRG0001b ueber ;#SYMFILE2= als Namespace der 2. Leitadresse.
                start                   ; Zaehlung beginnt bei 0000, keine Leitadresse im Band
fk_feld:        dwf     110             ; Element 0:  Z =  110, Wort = 2 * Z
                dwf     120             ; Element 1:  Z =  120
                dwf     130             ; Element 2:  Z =  130
                dwf     140             ; Element 3:  Z =  140
                dwf     150             ; Element 4:  Z =  150
                dwf     161             ; Element 5:  Z =  161
                dwf     171             ; Element 6:  Z =  171
                dwf     -181            ; Element 7:  Z = -181
                dwf     -192            ; Element 8:  Z = -192
                dwf     -99999          ; Element 9:  Endekennung
                end                     ; Programmende
