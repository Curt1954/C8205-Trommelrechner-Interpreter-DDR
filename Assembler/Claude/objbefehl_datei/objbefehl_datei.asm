; objbefehl_datei.asm - Test der Dateiform ;#PRECOMMAND <Datei> und ;#POSTCOMMAND <Datei> (c82ass ab 1.03-021, Doku 3.1e)
; Statt eines Wertes (mit '=') steht ein Dateiname (ohne '='): alle Zeilen der Datei sind Werte, in der Reihenfolge der Anweisungen im Quelltext.
; Der Lochstreifen .obj beginnt mit 212000. (Wert), danach 77. und 5. (Datei objbefehl_datei_pre.inc), dann das Programm,
; hinter dem Programm 102000000. und 1. (Datei objbefehl_datei_post.inc), 7. (Wert), dann das Endekennzeichen /.
; Der Regressionstest vergleicht die .obj-Datei mit der Referenz; hier prueft nur die .test, dass das Programm selbst unveraendert laeuft.
;#DOK-0001 PRECOMMAND und POSTCOMMAND aus Dateien: alle Zeilen der Datei, Kommentarzeilen und Leerzeilen entfallen
;#PRECOMMAND=212000.
;#PRECOMMAND objbefehl_datei_pre.inc
;#POSTCOMMAND objbefehl_datei_post.inc
;#POSTCOMMAND=7.
                start                ; Zaehlung beginnt bei 0000
                000     haupt        ; Zelle 0000: Sprung zum Hauptprogramm
haupt:          211     wert         ; Zelle 0001: AC := wert
                240     erg          ; Zelle 0002: erg := AC
                020     0            ; Zelle 0003: Halt
wert:           dw      0123         ; Zelle 0004: Konstante
erg:            dw      0            ; Zelle 0005: Ergebnis
ende:           end

;#PRUEFE-START
; BZ=0004
; 0005: 00000000123   # erg = wert
;#PRUEFE-ENDE
