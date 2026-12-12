#!/usr/bin/env python3
"""gk_zeit_mess_gen.py - erzeugt gk_zeit_mess.asm: Messprogramm fuer gk_div (GK_MATH) im GRAFIK-Interpreter.
Das Hauptprogramm teilt N Paare (a, b) mit festem Zufallskeim (alle Mantissen normiert, Exponenten nahe 0, Vorzeichen gemischt)
mit gk_div; Start bei Zelle 0 (000 haupt), der UP-Block beginnt bei 0001. Gemessen wird mit testscripte/grafik_messen_gk_div.sh.
Aufruf: python3 gen/gk_zeit_mess_gen.py   (schreibt ../gk_zeit_mess.asm neben das Verzeichnis gen)"""
import os, random
N = 96
rnd = random.Random(8205)
paare = []
for _ in range(N):
    w = []
    for _ in range(2):
        m = rnd.randrange(1 << 25, 1 << 26)
        e = 32 + rnd.randrange(-4, 5)
        s = rnd.randrange(2)
        w.append((s << 32) | (e << 26) | m)
    paare.append(w)
z = []
z.append("; gk_zeit_mess.asm  --  Projekt_Gleitkomma: Messprogramm fuer die Division gk_div (Makro GK_MATH)")
z.append("; ERZEUGT von Assembler/Projekt_Gleitkomma/gen/gk_zeit_mess_gen.py (Aenderungen nur dort; .py und .asm zusammen liefern).")
z.append(f"; Teilt {N} Paare (a, b) mit festem Zufallskeim; keine Pruefung der Ergebnisse (die steht in gk_math_op), nur Laufzeit: testscripte/grafik_messen_gk_div.sh.")
z.append("; Start bei Zelle 0 (000 haupt), Halt (020 0) nach dem letzten Paar.")
z.append(";#TROMMEL=LEER")
z.append(";#PROT STUFE=2")
z.append(";#BZ=0000")
z.append(";#TASTENFOLGE H R")
z.append("                start                ; Zaehlung beginnt bei 0000 (relativ)")
z.append("                000     haupt        ; Start: zum Messprogramm")
z.append("                GK_MATH div          ; gk_div: R1 / R2 (erzeugt Kern, gemeinsamen Teil und den Einsprung)")
z.append("                equ     02000        ; relative Adresse 02000")
z.append("haupt:          211     @tab         ; Zeiger auf die Paartabelle")
z.append("                240     fz           ; merken")
z.append("fa_l:           211     fz           ; Zeiger auf a")
z.append("                251     0            ; AC := a")
z.append("                240     r1           ; nach R1")
z.append("                211     fz           ; Zeiger")
z.append("                210     #01000       ; auf b")
z.append("                251     0            ; AC := b")
z.append("                240     r2           ; nach R2")
z.append("                025     gk_div       ; AC := a / b")
z.append("                ZEIGER_NAECHST fz    ; a weiter")
z.append("                ZEIGER_NAECHST fz    ; b weiter")
z.append("                211     fz           ; Zeiger")
z.append("                220     @tabend      ; Zeiger - Ende der Tabelle")
z.append("                040     fa_l         ; kleiner (negativ): naechstes Paar")
z.append("                020     0            ; Halt nach dem letzten Paar")
z.append("fz:             db      1            ; Zeiger Paartabelle")
z.append("")
z.append("                equ     02400        ; Paartabelle: a, b (dwg)")
z.append("tab:")
for i, (a, b) in enumerate(paare, 1):
    z.append(f"                dw      0{a:011o}     ; Paar {i} a")
    z.append(f"                dw      0{b:011o}     ; Paar {i} b")
z.append("tabend:         dw      0            ; Ende")
z.append("ende:           end                  ; Ende")
z.append("r1:             abs     07773        ; Register R1 (nur Bezug)")
z.append("r2:             abs     07776        ; Register R2 (nur Bezug)")
z.append("")
z.append(";#PRUEFE-START")
z.append("; BZ=2024 US=1   # Halt (020 0) nach dem letzten Paar: BZ = Adresse des Halts + 1")
z.append(";#PRUEFE-ENDE")
out = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'gk_zeit_mess.asm')
with open(out, 'w', encoding='utf-8', newline='\n') as f:
    f.write('\n'.join(z) + '\n')
print('geschrieben:', os.path.normpath(out))
