; papier_zl_mit.asm - Falle 6 (CLAUDE.md): druckt nach K2 die Ziffern 1 und 2 MIT gesetzter Zeichenlage (dz $inkb) (Aufgabe 025, Teil C4)
; Zweck: In GRAFIK beginnt das Schreibwerk zufaellig in KB oder GB; in GB erscheinen statt der Ziffern Sonderzeichen. Das Papier (SW1-ENDLOSPAPIER) macht das auch ohne Fenster sichtbar.
; Gegenstueck ohne gesetzte Zeichenlage: papier_zl_ohne.asm. Der Lauf in GRAFIK steht in testscripte/grafik_papier_tests.py (Klasse Zeichenlage).
                start                    ; Zaehlung beginnt bei 0000
                000     haupt            ; Zelle 0000: Pultstart springt zum Hauptprogramm
haupt:          ANWAHL  K2               ; Kanal 2 = Schreibwerk anwaehlen (Kanalanwahl)
                dz      $inkb            ; Zeichenlage KB setzen (Falle 6): nach jeder Anwahl von K2 zuerst die Zeichenlage
                dto     1                ; Ziffer 1 ausgeben, ohne Umschaltzeichen (Zeichen haengt von der Zeichenlage ab)
                dto     2                ; Ziffer 2 ausgeben, ohne Umschaltzeichen
                WRZL                     ; Zeilenschaltung, waehlt danach wieder K0 an
                020     0                ; Halt
ende:           end

;#PRUEFE-START
; BZ=0010 US=1
;#PRUEFE-ENDE
