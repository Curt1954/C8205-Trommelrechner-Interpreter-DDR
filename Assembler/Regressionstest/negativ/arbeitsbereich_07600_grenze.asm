; Warnung: eine Zeile, die vor 07600 beginnt und darueber hinausreicht, meldet nur die Zellen ab 07600
        start
        equ     07575           ; Zaehler auf 07575
a1:     dbn     6               ; 07575 bis 07602: Warnung fuer 07600 bis 07602
        020     0               ; 07603: Warnung (Befehl)
        end
