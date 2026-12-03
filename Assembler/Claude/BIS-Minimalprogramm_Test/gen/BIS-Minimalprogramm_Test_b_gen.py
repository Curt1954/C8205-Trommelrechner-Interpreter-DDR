#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""BIS-Minimalprogramm_Test_b_gen.py - Version: 0.01-001: erzeugt wie BIS-Minimalprogramm_Test_gen.py die eingebundene Kopie BIS-Minimalprogramm_ink.asm."""
import os
hier = os.path.dirname(os.path.abspath(__file__))
exec(compile(open(os.path.join(hier, 'BIS-Minimalprogramm_Test_gen.py'), encoding='utf-8').read(), 'BIS-Minimalprogramm_Test_gen.py', 'exec'))
