#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""BIS-Minimalprogramm_Test_gen.py - Version: 0.01-001
Erzeugt BIS-Minimalprogramm_ink.asm: eine Kopie des echten Minimalprogramms ohne die Zeile ;#; LEITADRESSE (das Pragma steht nur in der Hauptdatei, nicht in einer
mit $INCLUDE eingebundenen Datei). Das Test-MP bindet die Kopie ein; das echte MP bleibt unverändert. Aufruf (aus Assembler/): von asm_und_test.sh selbst."""
import os, re
hier = os.path.dirname(os.path.abspath(__file__))
quelle = os.path.join(hier, '..', '..', 'BIS-Minimalprogramm', 'BIS-Minimalprogramm.asm')
ziel = os.path.join(hier, '..', 'BIS-Minimalprogramm_ink.asm')
with open(quelle, encoding='utf-8') as f:
    zeilen = f.read().split('\n')
aus = [z for z in zeilen if not re.match(r'^;#;\s*LEITADRESSE', z)]
with open(ziel, 'w', encoding='utf-8', newline='\n') as f:
    f.write('; ERZEUGT von gen/BIS-Minimalprogramm_Test_gen.py aus BIS-Minimalprogramm.asm (ohne LEITADRESSE-Zeile); nicht von Hand ändern\n')
    f.write('\n'.join(aus))
