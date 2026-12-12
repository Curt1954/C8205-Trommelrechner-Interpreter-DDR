#!/usr/bin/env python3
# Aufruf durch asm_und_test.sh; die Arbeit steht in b54_gen.py
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import b54_gen
b54_gen.main('ueber2')
