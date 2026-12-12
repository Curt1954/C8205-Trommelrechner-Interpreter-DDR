#!/usr/bin/env python3
"""zeitmodell_op_gen.py - erzeugt zeitmodell_op.asm: 32 gleiche Befehle <op> in aufsteigender Adressfolge (0100..0137, Sektor 0..31),
der Befehl auf Sektor j hat seinen Operanden auf Sektor (j + j) mod 32, also Abstand d = j (0..31). Gemessen wird die Dauer je Befehl in Abhaengigkeit von d.
Aufruf: python3 zeitmodell_op_gen.py <op=311> [<ausdatei>]   (Standard: ../zeitmodell_op.asm neben dem Generator; ohne Argument gilt die Umgebungsvariable ZEITMODELL_OP, sonst 311, damit asm_und_test.sh den Generator ohne Argument aufrufen kann). Messung: testscripte/grafik_messen_zeitmodell_op.sh <op>"""
import sys, os
op = sys.argv[1] if len(sys.argv) > 1 else os.environ.get('ZEITMODELL_OP', '311')
aus = sys.argv[2] if len(sys.argv) > 2 else os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'zeitmodell_op.asm')
L = [f'; zeitmodell_op.asm - ERZEUGT von gen/zeitmodell_op_gen.py (Aenderungen nur dort), Befehl {op}: Dauer je Befehl in Abhaengigkeit vom Operandabstand d = 0..31 Sektoren.',
     '; Messung: testscripte/grafik_messen_zeitmodell_op.sh; der Befehl auf Sektor j hat den Operanden auf Sektor 2j mod 32; Halt auf 0140.',
     ';#TROMMEL=LEER', ';#PROT STUFE=2', ';#BZ=0000', ';#TASTENFOLGE H R',
     '                start                ; Zaehlung beginnt bei 0000',
     '                000     ga           ; Zelle 0000: zur Befehlsfolge',
     '                equ     0100         ; Sektor 0']
ops = set()
for j in range(32):
    o = (2 * j) % 32
    ops.add(o)
    lab = 'ga:' if j == 0 else ''
    L.append(f'{lab:<16s}{op}     o{o:02d}          ; Sektor {j:02d}, Operand auf Sektor {o:02d}, Abstand {j}')
L.append('                020     0            ; Halt')
L.append('                equ     0200         ; Operandzellen, Sektor = Adresse mod 32')
for o in sorted(ops):
    L.append(f'                equ     {0o200 + o:04o}         ; Sektor {o:02d}')
    L.append(f'o{o:02d}:            dw      0')
L.append('ende:           end')
L.append('')
L.append('; Sollwerte: 32 Befehle auf Nullzellen, Halt auf 0140, BZ=0141, AC=0.')
L.append(';#PRUEFE-START')
L.append('; BZ=0141 AC=00000000000 US=1')
L.append(';#PRUEFE-ENDE')
open(aus, 'w').write('\n'.join(L) + '\n')
