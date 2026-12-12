; gk_zeit_mess.asm  --  Projekt_Gleitkomma: Messprogramm fuer die Division gk_div (Makro GK_MATH)
; ERZEUGT von Assembler/Projekt_Gleitkomma/gen/gk_zeit_mess_gen.py (Aenderungen nur dort; .py und .asm zusammen liefern).
; Teilt 96 Paare (a, b) mit festem Zufallskeim; keine Pruefung der Ergebnisse (die steht in gk_math_op), nur Laufzeit: testscripte/grafik_messen_gk_div.sh.
; Start bei Zelle 0 (000 haupt), Halt (020 0) nach dem letzten Paar.
;#TROMMEL=LEER
;#PROT STUFE=2
;#BZ=0000
;#TASTENFOLGE H R
                start                ; Zaehlung beginnt bei 0000 (relativ)
                000     haupt        ; Start: zum Messprogramm
                GK_MATH div          ; gk_div: R1 / R2 (erzeugt Kern, gemeinsamen Teil und den Einsprung)
                equ     02000        ; relative Adresse 02000
haupt:          211     @tab         ; Zeiger auf die Paartabelle
                240     fz           ; merken
fa_l:           211     fz           ; Zeiger auf a
                251     0            ; AC := a
                240     r1           ; nach R1
                211     fz           ; Zeiger
                210     #01000       ; auf b
                251     0            ; AC := b
                240     r2           ; nach R2
                025     gk_div       ; AC := a / b
                ZEIGER_NAECHST fz    ; a weiter
                ZEIGER_NAECHST fz    ; b weiter
                211     fz           ; Zeiger
                220     @tabend      ; Zeiger - Ende der Tabelle
                040     fa_l         ; kleiner (negativ): naechstes Paar
                020     0            ; Halt nach dem letzten Paar
fz:             db      1            ; Zeiger Paartabelle

                equ     02400        ; Paartabelle: a, b (dwg)
tab:
                dw      020616301601     ; Paar 1 a
                dw      057650353543     ; Paar 1 b
                dw      020203246521     ; Paar 2 a
                dw      061735656475     ; Paar 2 b
                dw      061300752712     ; Paar 3 a
                dw      060651736103     ; Paar 3 b
                dw      016602277745     ; Paar 4 a
                dw      061371736271     ; Paar 4 b
                dw      060660466662     ; Paar 5 a
                dw      062232472630     ; Paar 5 b
                dw      017667746122     ; Paar 6 a
                dw      016633210634     ; Paar 6 b
                dw      056232446351     ; Paar 7 a
                dw      061605761634     ; Paar 7 b
                dw      017205102514     ; Paar 8 a
                dw      060740624375     ; Paar 8 b
                dw      016733331672     ; Paar 9 a
                dw      017301750553     ; Paar 9 b
                dw      060661272741     ; Paar 10 a
                dw      022322047057     ; Paar 10 b
                dw      056775161035     ; Paar 11 a
                dw      021364736710     ; Paar 11 b
                dw      060656262176     ; Paar 12 a
                dw      056332722270     ; Paar 12 b
                dw      020713335152     ; Paar 13 a
                dw      017752647066     ; Paar 13 b
                dw      021205530264     ; Paar 14 a
                dw      056377601057     ; Paar 14 b
                dw      017741433145     ; Paar 15 a
                dw      021240521026     ; Paar 15 b
                dw      060717602236     ; Paar 16 a
                dw      016720067270     ; Paar 16 b
                dw      020355230435     ; Paar 17 a
                dw      057335542474     ; Paar 17 b
                dw      017353103230     ; Paar 18 a
                dw      060304234546     ; Paar 18 b
                dw      057735722750     ; Paar 19 a
                dw      057672175273     ; Paar 19 b
                dw      056643172365     ; Paar 20 a
                dw      057367627307     ; Paar 20 b
                dw      056616664427     ; Paar 21 a
                dw      061727510144     ; Paar 21 b
                dw      022204202154     ; Paar 22 a
                dw      016213654635     ; Paar 22 b
                dw      017367301702     ; Paar 23 a
                dw      020665222537     ; Paar 23 b
                dw      017640545113     ; Paar 24 a
                dw      020356242153     ; Paar 24 b
                dw      056707636021     ; Paar 25 a
                dw      021630057534     ; Paar 25 b
                dw      057210376376     ; Paar 26 a
                dw      056741460777     ; Paar 26 b
                dw      021275603340     ; Paar 27 a
                dw      021723025242     ; Paar 27 b
                dw      061713512513     ; Paar 28 a
                dw      020363213522     ; Paar 28 b
                dw      021654235177     ; Paar 29 a
                dw      017637220230     ; Paar 29 b
                dw      061761225141     ; Paar 30 a
                dw      060257336264     ; Paar 30 b
                dw      060670137105     ; Paar 31 a
                dw      060640321027     ; Paar 31 b
                dw      021726643547     ; Paar 32 a
                dw      021720666661     ; Paar 32 b
                dw      061226534306     ; Paar 33 a
                dw      020746470456     ; Paar 33 b
                dw      021363536144     ; Paar 34 a
                dw      020763667777     ; Paar 34 b
                dw      062353443156     ; Paar 35 a
                dw      060765246042     ; Paar 35 b
                dw      056366713326     ; Paar 36 a
                dw      017756452056     ; Paar 36 b
                dw      020736230705     ; Paar 37 a
                dw      020207724024     ; Paar 37 b
                dw      057771522427     ; Paar 38 a
                dw      057267034201     ; Paar 38 b
                dw      021326504142     ; Paar 39 a
                dw      060231131164     ; Paar 39 b
                dw      057307770265     ; Paar 40 a
                dw      060374745202     ; Paar 40 b
                dw      021644031172     ; Paar 41 a
                dw      016337167760     ; Paar 41 b
                dw      016234210367     ; Paar 42 a
                dw      020222755637     ; Paar 42 b
                dw      056373432476     ; Paar 43 a
                dw      061220503230     ; Paar 43 b
                dw      061721224153     ; Paar 44 a
                dw      061254523476     ; Paar 44 b
                dw      056372754040     ; Paar 45 a
                dw      057624077560     ; Paar 45 b
                dw      056246256135     ; Paar 46 a
                dw      060224410472     ; Paar 46 b
                dw      017243257412     ; Paar 47 a
                dw      020601036622     ; Paar 47 b
                dw      017662763665     ; Paar 48 a
                dw      020335564341     ; Paar 48 b
                dw      056261727424     ; Paar 49 a
                dw      016712017102     ; Paar 49 b
                dw      017644461722     ; Paar 50 a
                dw      057320570430     ; Paar 50 b
                dw      060626346122     ; Paar 51 a
                dw      016202546463     ; Paar 51 b
                dw      060767576711     ; Paar 52 a
                dw      017304474541     ; Paar 52 b
                dw      061273164541     ; Paar 53 a
                dw      056342050042     ; Paar 53 b
                dw      022250624007     ; Paar 54 a
                dw      056224616215     ; Paar 54 b
                dw      022323122045     ; Paar 55 a
                dw      022371620212     ; Paar 55 b
                dw      021322245446     ; Paar 56 a
                dw      061353444141     ; Paar 56 b
                dw      021656134252     ; Paar 57 a
                dw      057214034764     ; Paar 57 b
                dw      020264006050     ; Paar 58 a
                dw      061657235464     ; Paar 58 b
                dw      021657167713     ; Paar 59 a
                dw      057762655071     ; Paar 59 b
                dw      061275076413     ; Paar 60 a
                dw      021774317102     ; Paar 60 b
                dw      061325526137     ; Paar 61 a
                dw      060655704616     ; Paar 61 b
                dw      021273157631     ; Paar 62 a
                dw      060704040561     ; Paar 62 b
                dw      061640756562     ; Paar 63 a
                dw      057374621500     ; Paar 63 b
                dw      056672356020     ; Paar 64 a
                dw      061214627533     ; Paar 64 b
                dw      057331522014     ; Paar 65 a
                dw      017207146770     ; Paar 65 b
                dw      057321152410     ; Paar 66 a
                dw      056745356545     ; Paar 66 b
                dw      017274105514     ; Paar 67 a
                dw      016223134101     ; Paar 67 b
                dw      057314655240     ; Paar 68 a
                dw      016247415473     ; Paar 68 b
                dw      022224516662     ; Paar 69 a
                dw      056635222555     ; Paar 69 b
                dw      021664222230     ; Paar 70 a
                dw      057741623766     ; Paar 70 b
                dw      020744345621     ; Paar 71 a
                dw      056342732431     ; Paar 71 b
                dw      057734744625     ; Paar 72 a
                dw      061651256317     ; Paar 72 b
                dw      061353225211     ; Paar 73 a
                dw      056736510565     ; Paar 73 b
                dw      056716262374     ; Paar 74 a
                dw      062230034105     ; Paar 74 b
                dw      017753104500     ; Paar 75 a
                dw      062242503152     ; Paar 75 b
                dw      016324040133     ; Paar 76 a
                dw      057224143165     ; Paar 76 b
                dw      017614563015     ; Paar 77 a
                dw      017653530432     ; Paar 77 b
                dw      022226260145     ; Paar 78 a
                dw      056276036334     ; Paar 78 b
                dw      061325422342     ; Paar 79 a
                dw      060211674567     ; Paar 79 b
                dw      020761545601     ; Paar 80 a
                dw      021307271475     ; Paar 80 b
                dw      061625725070     ; Paar 81 a
                dw      061625636044     ; Paar 81 b
                dw      057737716500     ; Paar 82 a
                dw      017246551274     ; Paar 82 b
                dw      017367564747     ; Paar 83 a
                dw      057661213672     ; Paar 83 b
                dw      060754075407     ; Paar 84 a
                dw      017600214020     ; Paar 84 b
                dw      057377677413     ; Paar 85 a
                dw      016322562532     ; Paar 85 b
                dw      016763300120     ; Paar 86 a
                dw      021714602634     ; Paar 86 b
                dw      057643121016     ; Paar 87 a
                dw      057270546770     ; Paar 87 b
                dw      057705556330     ; Paar 88 a
                dw      057231042206     ; Paar 88 b
                dw      017660207764     ; Paar 89 a
                dw      061304265277     ; Paar 89 b
                dw      060313404121     ; Paar 90 a
                dw      060641124672     ; Paar 90 b
                dw      022343610734     ; Paar 91 a
                dw      057653470153     ; Paar 91 b
                dw      056606265466     ; Paar 92 a
                dw      022377173577     ; Paar 92 b
                dw      062246240637     ; Paar 93 a
                dw      061331633526     ; Paar 93 b
                dw      022264332162     ; Paar 94 a
                dw      022205405661     ; Paar 94 b
                dw      060221406600     ; Paar 95 a
                dw      056352024265     ; Paar 95 b
                dw      056761527503     ; Paar 96 a
                dw      057244772624     ; Paar 96 b
tabend:         dw      0            ; Ende
ende:           end                  ; Ende
r1:             abs     07773        ; Register R1 (nur Bezug)
r2:             abs     07776        ; Register R2 (nur Bezug)

;#PRUEFE-START
; BZ=2024 US=1   # Halt (020 0) nach dem letzten Paar: BZ = Adresse des Halts + 1
;#PRUEFE-ENDE
