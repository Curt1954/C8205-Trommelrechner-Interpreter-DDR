#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""probe520_gen.py - erzeugt probe520_<d>.asm (d = 0 bis 9): Probe des GX-Befehls 520 als Ziffernauswahl fuer B 4.4 (Version 0.01-001, 05.12.2026)

Aufruf:  python3 probe520_gen.py            (schreibt probe520_0.asm bis probe520_9.asm in den Ordner darueber)
Pruefung: bash ../probe520_test.sh          (assembliert und testet alle zehn Faelle mit Assembler/asm_und_test.sh)
Aufbau (Zahlen oktal): Potenzspur P ab 0400 (alle 32 Zellen = p), Stufenspur T ab 0600: 520 in b, b+1 uebersprungen, b+2 = 210 2p, b+3 = Sprung; zehn Blaetter
(240 m<d>) auf den Sektoren sigma_d = (S0 + 13 * (d + 3)) mod 32 der Spur T (Befehlsentnahme nach X-Abbruch: Position p0 + d + 3, Befehlsliste Beispiel 520).
Rest R = d * p + r0 (p = 2000 dezimal, r0 = 123 dezimal): nach 520 steht im AC R - (d + 2) * p; das Blatt d speichert ihn in m<d>; b+2 stellt den Rest her (r0).
"""
import os
P, R0, S0 = 2000, 123, 0            # Potenz (dezimal), Restanteil (dezimal), Startsektor des 520 in der Potenzspur
PTRACK, TTRACK, B_OFF = 0o400, 0o600, 3   # Potenzspur, Stufenspur, Sektor von b in T
def o11(x): return '%011o' % (x % (1 << 33))
def sigma(d): return (S0 + 13 * (d + 3)) % 32
HIER = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HIER, '..')
for d in range(10):
    r = d * P + R0
    L = []
    a = L.append
    a('; probe520_%d.asm - Probe GX-Befehl 520 mit Ziffer d = %d: Rest R = %d * %d + %d, Potenz p = %d (erzeugt von gen/probe520_gen.py, nicht von Hand aendern)' % (d, d, d, P, R0, P))
    a('                start                    ; Zaehlung beginnt bei 0000')
    a('                000     anf              ; Zelle 0000: Sprung zum Anfang')
    a('                equ     0100             ; Markenzellen m0 bis m9 (Blatt d speichert den AC nach dem 520)')
    for k in range(10): a('m%d:             dw      0                ; Marke Blatt %d' % (k, k))
    a('rest:           dw      0%o             ; Rest R = %d dezimal' % (r, r))
    a('erg:            dw      0                ; Ergebnis: wiederhergestellter Rest (r0)')
    a('zwp:            dw      0%o             ; 2 * p = %d dezimal' % (2 * P, 2 * P))
    a('                equ     0020             ; Anfang des Programms (Sektor 020)')
    a('anf:            211     rest             ; AC := R')
    a('                000     stufe            ; Sprung zur Stufe in Spur T')
    a('fin:            240     erg              ; Rest nach der Wiederherstellung sichern')
    a('                020     0                ; Halt')
    a('                equ     %04o             ; Potenzspur P: alle 32 Zellen = p' % PTRACK)
    for k in range(32): a('                dw      0%o             ; Potenz p = %d dezimal' % (P, P))
    a('                equ     %04o             ; Stufe: 520 in b (Sektor %d von T)' % (TTRACK + B_OFF, B_OFF))
    a('stufe:          520     %04o             ; GX-Subtraktion ab Zelle a (Sektor S0 = %d der Potenzspur): d + 2 Zellen' % (PTRACK + S0, S0))
    a('                dw      0                ; b + 1 wird uebersprungen')
    a('                210     zwp              ; b + 2: AC := AC + 2p (Rest wiederherstellen)')
    a('                000     fin              ; b + 3: Sprung')
    for k in range(10):
        a('                equ     %04o             ; Blatt %d auf Sektor %d (S0 + 13 * (d + 3) mod 32)' % (TTRACK + sigma(k), k, sigma(k)))
        a('                240     m%d              ; Blatt %d: AC speichern (Marke)' % (k, k))
    a('ende:           end')
    a('')
    a('; Sollwerte von Hand hergeleitet: Marke m%d = R - (d + 2) * p = %d - %d = %d (33 Bit Zweierkomplement); erg = r0 = %d; alle anderen Marken 0; Halt auf 0023, also BZ = 0024.' % (d, r, (d + 2) * P, r - (d + 2) * P, R0))
    a(';#PRUEFE-START')
    a('; BZ=0024 AC=%s US=1' % o11(R0))
    a('; 0%03o: %s   # m%d' % (0o100 + d, o11(r - (d + 2) * P), d))
    a('; 0%03o: %s   # erg' % (0o100 + 0o13, o11(R0)))
    for k in range(10):
        if k != d: a('; 0%03o: %s   # m%d bleibt 0' % (0o100 + k, o11(0), k))
    a(';#PRUEFE-ENDE')
    open(os.path.join(OUT, 'probe520_%d.asm' % d), 'w', encoding='utf-8', newline='\n').write('\n'.join(L) + '\n')
print('probe520_0.asm bis probe520_9.asm geschrieben, Sektoren der Blaetter:', [sigma(k) for k in range(10)])
