#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""direkt_gen.py - erzeugt direkt.asm und direkt_sw_soll.txt: direkter Testrahmen fuer B 4.4 (Baustein bei Hauptleitadresse 0, ohne BIS), Version 0.01-003, 06.12.2026

Aufruf: Assembler/asm_und_test.sh BIS-Bausteine/Bst4.4/direkt direkt   (fuehrt diesen Generator zuerst aus)
Der Rumpf des Bausteins kommt aus ../../gen/bst4_4_gen.py (baustein()); die Aufrufe (025 einspr44 mit V und N im Aufrufwort) ersetzen den Externbefehl 7557.
Soll: Python-Referenz soll(); sie wird vorher an den 23 von Hand hergeleiteten Faellen des Ladetests (bst4_4_ladetest.sh) geprueft (Abbruch bei Abweichung).
"""
import os, sys, random
HIER = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HIER, '..')
sys.path.insert(0, os.path.join(HIER, '..', '..', 'gen'))
import bst4_4_gen as g

HAND = [      # (Z, V, N, Soll), x = Leerschritt: die 23 von Hand hergeleiteten Faelle des Ladetests
    (-34715000, 3, 2, 'xx3,47-'), (-34715000, 2, 1, 'x0,3-'), (241036000, 3, 4, 'x24,1036x'), (0, 1, 0, '0x'), (0, 3, 0, 'xx0x'), (0, 3, 2, 'xx0,00x'),
    (0, 0, 0, 'x'), (7, 0, 0, 'x'), (1234567890, 0, 3, ',123x'), (2147483647, 10, 0, '2147483647x'), (-2147483647, 10, 0, '2147483647-'),
    (2147483647, 5, 5, '21474,83647x'), (-5, 10, 0, 'xxxxxxxxx5-'), (123, 6, 6, 'xxxxx0,012300x'), (100200300, 9, 0, 'x10020030x'),
    (-100200300, 4, 5, 'x100,20030-'), (5, 0, 2, ',00x'), (1000000000, 10, 0, '1000000000x'), (-1, 1, 1, '0,0-'), (99, 10, 0, 'xxxxxxxx99x'),
    (1000001, 10, 0, 'xxx1000001x'), (2000000000, 1, 9, '2,000000000x'), (123789000, 2, 2, 'x1,23x'),
]
EXTRA = [(0, 12, 0), (5, 12, 0), (5, 11, 2), (0, 11, 2), (0, 12, 3), (123456789, 10, 5), (-9, 15, 15), (1, 0, 12), (7, 1, 0), (0, 10, 0),
         (2147483647, 3, 0), (2147483647, 1, 1), (-1, 10, 0), (999999999, 10, 0), (10, 10, 0), (100, 10, 0), (3, 3, 7), (-3, 2, 8), (8, 0, 15),
         (0, 15, 0), (0, 1, 15), (0, 0, 1), (12, 2, 0), (12, 0, 1), (-2147483647, 0, 10), (65, 11, 0), (65, 13, 1), (0, 14, 1),
         # seit 0.01-003 (Klarstellung des Inhabers 06.12.2026, Abschneiden statt Runden, Betrag wird abgeschnitten, auch bei negativer Zahl, keine Uebertragung):
         (-2147483647, 3, 0), (-123789000, 2, 2), (1999999999, 1, 1), (-1999999999, 1, 1), (999999999, 9, 0)]


def soll(z, v, n):
    """Referenz: Ziffern d9 bis d0 (dahinter Nullen), V Stellen vor und N nach dem Komma, fuehrende Nullen als x (die letzte Stelle vor dem Komma nie), Vorzeichen."""
    strom = ('%010d' % abs(z) + '0' * 40)[:v + n]
    vor, nach = strom[:v], strom[v:]
    if vor:
        i = 0
        while i < len(vor) - 1 and vor[i] == '0': i += 1
        vor = 'x' * i + vor[i:]
    return vor + (',' + nach if n else '') + ('-' if z < 0 else 'x')


for z, v, n, s in HAND:
    assert soll(z, v, n) == s, ('Referenz weicht von Handwert ab', z, v, n, soll(z, v, n), s)
faelle = [(z, v, n) for z, v, n, _ in HAND] + EXTRA
random.seed(8205)
faelle += random.sample(faelle, 20)                       # Wiederholung in anderer Reihenfolge: prueft das Zuruecksetzen der Sprungzellen

L, a = [], None
a = L.append
a('; direkt.asm - direkter Testrahmen fuer B 4.4 (Baustein bei Hauptleitadresse 0, Aufruf 025 einspr44 mit V und N im Aufrufwort) - erzeugt von gen/direkt_gen.py, nicht von Hand aendern')
a('; %d Faelle (23 von Hand, Rest Grenzfaelle und Wiederholung), Schreibwerk-Ausgabe gegen direkt_sw_soll.txt' % len(faelle))
a(';#PROT STUFE=1')
a('; --sw-ausgabe Test-virtuelleGeraete/SW-Ausgabe/direkt')
a('                start                    ; Zaehlung beginnt bei 0000')
a('                000     anf_d            ; Zelle 0000: Sprung zum Testrahmen')
lines, kette = g.baustein()
L.extend(lines)
a('                equ     0%o            ; Testrahmen hinter dem Baustein (mit der Platzierung reicht B 4.4 bis 01177)' % g.ENDE_BAUSTEIN)
a('r1:             abs     07773            ; R1, Uebergabezelle der Zahl')
a('anf_d:          030     04500            ; K2 (Schreibwerk) anwaehlen')
a('                211     cx1_d            ; 000 ptr: Rueckkehr der Arbeitszelle X (wie init_44 beim Laden)')
a('                240     X1               ; dauerhaft in X1')
for k in range(10):
    a('                211     jt%d             ; Anfangswert 000 b(%d) der Sprungzelle jw%d' % (k + 1, k + 1, k))
    a('                240     jw%d             ; dauerhaft in die Arbeitszelle jw%d' % (k, k))
daten = []
for i, (z, v, n) in enumerate(faelle):
    a('                211     zz%d             ; AC := Zahl (Wort = 2 * Z)' % i)
    a('                240     r1               ; R1 := Zahl')
    a('                dw      0%o   ; Aufrufwort 0 V=%d N=%d einspr44 025' % ((v << 25) | (n << 21) | (g.EINSPRUNG << 9) | 0o25, v, n))
    a('                030     02720            ; Zeilenschaltung')
    daten.append('zz%d:            dw      0%o   ; Z = %d' % (i, (2 * z) & ((1 << 33) - 1), z))
a('                020     0                ; Stopp')
a('cx1_d:          000     ptr              ; Inhalt von X1')
L.extend(daten)
a('ende:           end')
a('')
a(';#PRUEFE-START')
a('; US=1')
a('; --pruefe-sw-ausgabe Assembler/BIS-Bausteine/Bst4.4/direkt/direkt_sw_soll.txt')
a(';#PRUEFE-ENDE')
open(os.path.join(OUT, 'direkt.asm'), 'w', encoding='utf-8', newline='\n').write('\n'.join(L) + '\n')
open(os.path.join(OUT, 'direkt_sw_soll.txt'), 'w', encoding='utf-8', newline='\n').write(''.join(soll(z, v, n).replace('x', ' ') + '\n' for z, v, n in faelle))
print('direkt.asm: %d Faelle' % len(faelle))
