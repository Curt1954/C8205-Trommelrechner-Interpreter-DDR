; BIS-Minimalprogramm_Test_n.asm - Test-MP, Band n: K1 = D ohne Baustein: das MP hält in der Anschlusszelle 0224 (Weg PB)
;
; Das echte MP (../BIS-Minimalprogramm/BIS-Minimalprogramm.asm) enthält keine Testanweisungen; alle stehen hier.
; Festlegung des Inhabers 05.12.2026: die zehn Anschlusszellen K1 (0203 bis 0211, 0220, 0222, 0224) enthalten im MP den Stopp 020 <eigene Adresse>.
; Fehlt der Baustein (hier: kein Baustein geladen), hält das MP beim Aufruf 025 <Anschlusszelle> mit BZ = Adresse + 1.
;#TROMMEL=LEER
;#BZ=1777                      # Start bei 2000: die Tastenfolge M+ E zählt BZ um 1 weiter
;#TASTENFOLGE H M+ E M- R
; --leser1 Test-virtuelleGeraete/Leser1/BIS-Minimalprogramm_Test_n.txt
;
$INCLUDE BIS-Minimalprogramm_ink.asm
;
; Hauptprogramm: Kanal K1 anwählen, LA1 = 01000, RA := 0, dann UP-LPR (0263)
                equ     0025
kep_0025:       dw      01000            ; 0025: eine Adresseinheit (KEP)
                equ     0037
kep_0037:       dw      014000           ; 0037: Schwelle K2 <= 9 (KEP)
;
                equ     02000
haupt:          ANWAHL  K1               ; 2000: Kanal K1 (Leser 1) anwählen
                241     RA               ; 2001: RA := 0, AC := 0
                211     c_ha1            ; 2002: AC := 01000 * 01000
                240     LA1              ; 2003: LA1
                025     lpr              ; 2004: UP-LPR aufrufen (Rückkehrwort 000 2005)
                .STOP   0                ; 2005: nur nach / (nicht erreicht: das MP hält in der Anschlusszelle)
c_ha1:          dw      01000000         ; 2006: Hauptleitadresse 01000 (Adresse mal 01000)
;
; Sollwerte von Hand aus der Festlegung und den Zellen PA1 = 07750, PB1 = 07705 des MP hergeleitet (nicht aus dem Lauf):
; Band n: D .  (K1 = D; der Punkt wird nie gelesen)
;   K1 = D: das MP bildet den Befehl 025 0224 und führt ihn über PB (Ausführungszelle 07704, K1 = B, D und /) aus; die Anschlusszelle 0224 enthält 020 0224 (Stopp), BZ = 0225.
;   Im AC steht das Rückkehrwort 000 PB1 (PB1 = 07705) = 00007705000; nichts wurde gespeichert (RA bleibt 0, 1000 bleibt 0).
;#PRUEFE-START
; BZ=0225 AC=00007705000 US=1
; 0224: 00000224020   # Anschlusszelle K1 = D: 020 0224 (Stopp, vom Laden des MP belegt)
; 7717: 00000000000   # RA bleibt 0: kein Wort gespeichert
; 1000: 00000000000   # nichts gespeichert
;#PRUEFE-ENDE
