#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""bst4_4_kette.py - Bibliothek: Spurplan und Stufenkette (Befehl 520) fuer B 4.4 (Version 0.01-002, 06.12.2026)

Wird von gen/bst4_4_gen.py (Baustein) und kette520/gen/kette520_gen.py (Ladetest der reinen Kette) benutzt. Zahlen oktal, wenn nicht anders gesagt.
Geometrie (am Interpreter bestaetigt, probe520): Position einer Zelle in der Spur = 5 * Sektor mod 32, Sektor = 13 * Position mod 32.
520 a mit AC = Rest und Potenzspur (Zellen mit p ab Sektor S0 von a): AC danach = Rest - (d+2)*p; naechster Befehl aus der Spur von b+1 auf Sektor
sigma_d = (S0 + 13*(d+3)) mod 32, b+1 wird uebersprungen, b+2 stellt mit 210 <2p> den Rest her (AC = Rest - d*p).
Aufbau: je Ziffer k (0 = d9 bis 9 = d0) eine Stufe b_k = [520 a_k | uebersprungene Zelle | 210 <2p_k> | J_k = Sprung zur Stufe k+1], Blaetter 030 <Ziffer> je Stufenspur.
Potenzspuren PT_i (i = 0 bis 4): Fenster A (Stufe 2i) ab Sektor S0A, Fenster B (Stufe 2i+1) ab S0B = (S0A + 13*11) mod 32, je 11 Zellen; dahinter 10 freie Zellen (Konstanten 2p).
Stufenspuren T1 (gerade Stufen, Fenster A) und T2 (ungerade Stufen, Fenster B): je 10 Blaetter auf den Positionen pos0+3 bis pos0+12, 5 Stufen zu je 4 Zellen
(Positionen q, q+5, q+10, q+15 im freien Bereich pos0+13 bis pos0+34).
"""
import itertools

ZIFFERNADR = [0o200, 0o10, 0o20, 0o230, 0o40, 0o250, 0o260, 0o70, 0o100, 0o310]   # Ausgabeadressen der Ziffern 0 bis 9 (030 <Adresse>) nach Kodetabelle 1 mit Paritaetsloch p = 0200: Ziffer n = n * 010, bei den Ziffern 0, 3, 5, 6 und 9 plus 0200


def pos(s): return (5 * s) % 32
def sek(p): return (13 * p) % 32


def plan(s0a, perm=None, opt=None):
    """Stufenlagen fuer S0A: liefert (S0B, [w0 je Stufe j = 0 bis 4 in T1], [w0 in T2]); jede Stufe b..b+3 muss in der Spur liegen (Sektor b <= 28)."""
    s0b = (s0a + 13 * 11) % 32
    def waehle(s0x):
        pos0 = pos(s0x)
        klassen = [(0, 5), (1, 6), (2,), (3,), (4,)]
        for p in itertools.permutations(range(5)) if perm is None else [perm]:
            for wahl in itertools.product(*klassen):
                w0 = [wahl[p[j]] for j in range(5)]            # Stufe j nimmt Klasse p[j]
                if len({(w % 5) for w in w0}) != 5: continue
                s = [sek((pos0 + 13 + w) % 32) for w in w0]
                if all(x <= 28 for x in s): return w0
        raise SystemExit('kein Spurplan fuer S0 = %d' % s0x)
    return s0b, waehle(s0a), waehle(s0b)


class Kette:
    """Zellen der Kette: self.zellen[adresse] = (Marke, Operationsteil-Text, Kommentar); self.b[k], self.j[k] Adressen."""

    def __init__(self, basis, s0a=0, perm=None, endziel='fin', jw=False):
        self.basis, self.s0a, self.endziel = basis, s0a, endziel
        self.s0b, w1, w2 = plan(s0a, perm)
        self.zellen = {}
        pt = [basis + 0o40 * i for i in range(5)]
        t1, t2 = basis + 0o40 * 5, basis + 0o40 * 6
        self.t1, self.t2 = t1, t2
        self.b, self.j, self.a = {}, {}, {}
        for i in range(5):                                      # Potenzspuren
            for fenster, s0x, k in (('A', s0a, 2 * i), ('B', self.s0b, 2 * i + 1)):
                p2 = 10 ** (9 - k)                              # dwf-Wert: Wort = 2 * p2 = 2 * 10^(9-k)
                for jj in range(11):
                    s = (s0x + 13 * jj) % 32
                    marke = 'a%d' % k if jj == 0 else ''
                    self.zellen[pt[i] + s] = (marke, 'dwf     %d' % p2, 'Potenz 2 * 10^%d (Stufe %d, Fenster %s, Zelle %d von 11)' % (9 - k, k, fenster, jj))
                    if jj == 0: self.a[k] = pt[i] + s
            for fenster, s0x, k, nr in (('A', s0a, 2 * i, 22), ('B', self.s0b, 2 * i + 1, 23)):    # Konstante 2p in den freien Zellen der Spur
                s = (s0a + 13 * nr) % 32
                self.zellen[pt[i] + s] = ('t%d' % k, 'dwf     %d' % (2 * 10 ** (9 - k)), 'Konstante 2p der Stufe %d (Wort = 4 * 10^%d)' % (k, 9 - k))
        for spur, s0x, w0, ks in ((t1, s0a, w1, range(0, 10, 2)), (t2, self.s0b, w2, range(1, 10, 2))):
            for d in range(10):                                 # Blaetter
                s = (s0x + 13 * (d + 3)) % 32
                self.zellen[spur + s] = ('', 'dw      0%o' % ((ZIFFERNADR[d] << 9) | 0o30), 'Blatt Ziffer %d: 030 <Ziffer> (Sektor %d, Position %d)' % (d, s, pos(s)))
            for jx, k in enumerate(ks):                         # Stufen
                q = (pos(s0x) + 13 + w0[jx]) % 32
                s = sek(q)
                self.b[k], self.j[k] = spur + s, spur + s + 3
        for k in range(10):
            bs = self.b[k]
            nxt = 'b%d' % (k + 1) if k < 9 else endziel
            self.zellen[bs] = ('b%d' % k, '520     a%d' % k, 'Stufe %d: AC := Rest - (d+2) * p, Blatt nach d+3 Zellen' % k)
            self.zellen[bs + 1] = ('', 'dw      0', 'wird uebersprungen (frei)')
            self.zellen[bs + 2] = ('', '210     t%d' % k, 'Rest herstellen: AC := AC + 2p')
            self.zellen[bs + 3] = ('j%d' % k, '000     %s' % ('jw%d' % k if jw else nxt), 'J%d: Sprung zur Stufe %d (Anfangswert; wird fuer Komma und Ende gepatcht)' % (k, k + 1) if k < 9 else 'J9: Sprung zum Ende (Anfangswert)')

    def zeilen(self):
        """Quelltextzeilen der Kette in aufsteigender Adressfolge mit equ."""
        out, naechste = [], None
        for adr in sorted(self.zellen):
            if adr != naechste: out.append('                equ     %04o             ; Adresse %04o' % (adr, adr))
            marke, op, kom = self.zellen[adr]
            out.append('%-16s%-39s; %s' % (marke + (':' if marke else ''), op, kom))
            naechste = adr + 1
        return out

    def sektoren(self):
        return {k: (self.b[k] & 31) for k in range(10)}
