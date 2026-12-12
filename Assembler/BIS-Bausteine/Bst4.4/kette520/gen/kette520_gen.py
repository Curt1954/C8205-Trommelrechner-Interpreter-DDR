#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""kette520_gen.py - erzeugt kette520.asm und die Sollliste: Ladetest der reinen Stufenkette von B 4.4 ohne Parameterlogik (V = 10, N = 0), Version 0.01-001, 05.12.2026

Aufruf: python3 kette520_gen.py (schreibt ../kette520.asm und ../kette520_sw_soll.txt); Pruefung: Assembler/asm_und_test.sh BIS-Bausteine/Bst4.4/kette520 kette520
Je Fall i: J9 wird mit 000 r<i> gepatcht, AC := Betrag, Sprung in die Stufe 0; hinter der Kette druckt r<i> eine Zeilenschaltung. Betrag = Wort = 2 * Z.
Soll: die 10 Ziffern d9 bis d0 von Z (mit fuehrenden Nullen) je Zeile, von Hand aus Z hergeleitet.
"""
import os, sys
HIER = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HIER, '..')
sys.path.insert(0, os.path.join(HIER, '..', '..', 'gen'))
from bst4_4_kette import Kette

S0A = int(os.environ.get('KETTE_S0A', '3'))
FAELLE = [0, 1, 9, 10, 123456789, 2147483647, 1000000000, 2000000000, 100200300, 999999999, 20, 4000000000 // 2 - 1, 1234567890 // 2]   # Z (Wort = 2 * Z)
kette = Kette(0o400, S0A)
L, a = [], None
a = L.append
a('; kette520.asm - Ladetest der Stufenkette mit Befehl 520 (B 4.4, ohne Parameterlogik: immer 10 Ziffern d9 bis d0) - erzeugt von gen/kette520_gen.py, nicht von Hand aendern')
a('; Spurplan: S0A = %d, S0B = %d, Stufen b0..b9 auf den Sektoren %s' % (kette.s0a, kette.s0b, [kette.b[k] & 31 for k in range(10)]))
a(';#PROT STUFE=2')
a('; --sw-ausgabe Test-virtuelleGeraete/SW-Ausgabe/kette520')
a('                start                    ; Zaehlung beginnt bei 0000')
a('                000     anf              ; Zelle 0000: Sprung zum Anfang')
a('                equ     0100             ; Daten: Betraege und Rueckkehrworte')
for i, z in enumerate(FAELLE):
    a('z%d:%s dwf     %d%s; Zahl Z = %d (Wort = 2 * Z)' % (i, ' ' * (13 - len('z%d:' % i)), z, ' ' * (24 - len(str(z))), z))
for i in range(len(FAELLE)):
    a('w%d:%s000     r%d%s; Rueckkehrwort: Sprung nach r%d (Ende der Kette)' % (i, ' ' * (13 - len('w%d:' % i)), i, ' ' * 17, i))
a('                equ     0200             ; Programm')
a('anf:            030     04500            ; K2 (Schreibwerk) anwaehlen')
for i in range(len(FAELLE)):
    a('                211     w%d              ; AC := Rueckkehrwort' % i)
    a('                240     j9               ; J9 patchen: Ende der Kette fuehrt nach r%d' % i)
    a('                211     z%d              ; AC := Betrag' % i)
    a('                000     b0               ; Sprung in die Stufe 0')
    a('r%d:%s030     02720            ; Zeilenschaltung (dz $wrzl)' % (i, ' ' * (13 - len('r%d:' % i))))
a('fin:            020     0                ; Halt')
L.extend(kette.zeilen())
a('                equ     03000            ; Ende')
a('ende:           end')
a('')
a('; Sollwerte: Halt auf fin, BZ = fin + 1 (siehe Symbol), Schreibwerk: je Fall eine Zeile mit den 10 Ziffern von Z (von Hand hergeleitet)')
a(';#PRUEFE-START')
a('; US=1')
a('; --pruefe-sw-ausgabe Assembler/BIS-Bausteine/Bst4.4/kette520/kette520_sw_soll.txt')
a(';#PRUEFE-ENDE')
open(os.path.join(OUT, 'kette520.asm'), 'w', encoding='utf-8', newline='\n').write('\n'.join(L) + '\n')
open(os.path.join(OUT, 'kette520_sw_soll.txt'), 'w', encoding='utf-8', newline='\n').write(''.join('%010d\n' % z for z in FAELLE))
print('kette520.asm geschrieben, Stufen auf den Sektoren', [kette.b[k] & 31 for k in range(10)])
