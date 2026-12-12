#!/usr/bin/env python3
# Aufruf durch asm_und_test.sh; die Arbeit steht in b55_gen.py
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import b55_gen
b55_gen.main('direkt')
