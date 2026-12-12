#!/usr/bin/env python3
# bst4_4_readonly.py - Version 0.01-001
# Laufzeitpruefung "Baustein arbeitet auf Read-only-Spuren" (Bahnsperrenschalter gesetzt), fuer BIS-Baustein B 4.4.
#
# Der TEST-Interpreter setzt --BASP nicht um (nur der Parameter, keine Schreibsperre). Dieses Skript laeuft den Interpreter
# in-process und ersetzt Machine.wr (die einzige Stelle, an der ein Befehl der Maschine die Trommel beschreibt, a021)
# durch eine Fassung mit der Sperrregel aus C8205-Interpreter-Magnettrommel.md, Abschnitt "Bahnsperrenschalter":
#   Hauptschalter (a) EIN und Bahn B = Adresse // 040 ist Teilmenge der eingeschalteten Zusatzschalter (Bits: 0040 -> 1,
#   0100 -> 2, 0200 -> 4, 0400 -> 8, 1000 -> 16)  =>  Bahn gesperrt; ab Adresse 02000 nie gesperrt.
# Ein Schreibzugriff auf eine gesperrte Bahn wird wie am Geraet VERWORFEN und mit Zielzelle, Befehlsadresse (BZ) und
# Befehlswort gemeldet. Das Zuruecksetzen einer gepatchten Zelle am Ende eines Aufrufs verdeckt solche Zugriffe bei einem
# Vergleich der Trommel nach dem Lauf (so war die alte Pruefung in bst4_4_ladetest.sh wirkungslos); hier faellt jeder einzelne auf.
#
# Aufruf (aus dem Projektstamm, mit -I moeglich; der Stamm wird selbst in sys.path eingetragen):
#   python3 -I Assembler/BIS-Bausteine/Bst4.4/bst4_4_readonly.py --basp 111111 --dmp <bst4_4.dmp> --hla 0400 -- <Interpreter-Argumente>
#   (Interpreter-Argumente wie sonst: --MODUS=TEST --trommel <Trommel> <test>)
# Rueckgabecode: der des Interpreters, wenn ungleich 0; sonst 1, wenn ein Schreibzugriff auf eine gesperrte Bahn stattfand
# (davon zaehlt jeder Zugriff, auch einer des BIS oder des Starters ausserhalb des Bausteins: er wird getrennt gemeldet), sonst 0.
import argparse
import os
import re
import sys

HIER = os.path.dirname(os.path.abspath(__file__))
WURZEL = os.path.abspath(os.path.join(HIER, '..', '..', '..'))
sys.path.insert(0, WURZEL)

ap = argparse.ArgumentParser(add_help=True)
ap.add_argument('--basp', default='111111', help='sechs Ziffern 0/1: Hauptschalter, dann 0040, 0100, 0200, 0400, 1000')
ap.add_argument('--dmp', required=True, help='Assemblerliste (.dmp) des Bausteins: legt den Adressbereich des Bausteins fest')
ap.add_argument('--hla', required=True, help='Hauptleitadresse (oktal), um die der Baustein verschoben liegt')
ap.add_argument('--eigene-spuren', dest='eigene_spuren', action='store_true',
                help='zusaetzlich die ganzen Spuren des Bausteins sperren (noetig bei Leitadresse ab 2000: dort wirkt kein Schalter)')
ap.add_argument('rest', nargs=argparse.REMAINDER, help='-- gefolgt von den Interpreter-Argumenten')
args = ap.parse_args()
if not re.fullmatch(r'[01]{6}', args.basp):
    ap.error('--basp: sechs Ziffern 0/1 erwartet')
interp_args = args.rest[1:] if args.rest[:1] == ['--'] else args.rest
HLA = int(args.hla, 8)
HAUPT = args.basp[0] == '1'
MASKE = sum((1 << i) for i, z in enumerate(args.basp[1:]) if z == '1')

rel_max = -1
for zeile in open(args.dmp, encoding='utf-8'):
    m = re.match(r'^([0-7]{4}): (\d\d) ', zeile)
    if m and m.group(2) in ('00', '01'):
        rel_max = max(rel_max, int(m.group(1), 8))
if rel_max < 0:
    print('bst4_4_readonly: keine Zellen in %s gefunden' % args.dmp, file=sys.stderr)
    sys.exit(3)
VON, BIS = HLA, HLA + rel_max          # Zellen des Bausteins (einschliesslich)


SPUR_VON, SPUR_BIS = VON & ~0o37, BIS | 0o37     # die ganzen Spuren (je 040 Zellen), auf denen der Baustein liegt


def gesperrt(adr):
    if args.eigene_spuren and SPUR_VON <= adr <= SPUR_BIS:
        return True                      # eigene Spuren des Bausteins: immer read-only (auch bei Leitadresse ab 2000, wo kein Schalter wirkt)
    if not HAUPT or adr >= 0o2000:
        return False
    bahn = adr >> 5
    return (bahn & ~MASKE) == 0          # Teilmenge der eingeschalteten Zusatzschalter (leere Menge: immer gesperrt)


import c8205_interp as I                 # noqa: E402  (nach sys.path)

versuche = []                            # (Zielzelle, BZ, Befehlswort, im_baustein)
zugriffe = {'gesamt': 0, 'gesperrt': 0, 'ausserhalb_spuren': 0}
orig_wr = I.Machine.wr


def wr(self, a, v):
    a &= 0o7777
    zugriffe['gesamt'] += 1
    if gesperrt(a):
        zugriffe['gesperrt'] += 1
        bz = self.BZ & 0o7777
        im_bst = any(VON <= x <= BIS for x in (bz, (bz - 1) & 0o7777))
        versuche.append((a, bz, self.OR, im_bst))
        return                           # wie am Geraet: Schreibzugriff verworfen
    orig_wr(self, a, v)


I.Machine.wr = wr
sys.argv = [os.path.join(WURZEL, 'c8205_interp.py')] + interp_args
rc = 0
try:
    I.main()
except SystemExit as e:
    rc = e.code if isinstance(e.code, int) else (0 if e.code is None else 1)

print('bst4_4_readonly: BASP %s, Baustein %04o bis %04o, %d Schreibzugriffe der Maschine, davon %d auf gesperrte Bahnen'
      % (args.basp, VON, BIS, zugriffe['gesamt'], zugriffe['gesperrt']))
im_bst = [v for v in versuche if v[3]]
sonst = [v for v in versuche if not v[3]]
for a, bz, orw, _ in im_bst[:20]:
    print('  VERSTOSS des Bausteins: Zelle %04o beschrieben, BZ %04o, Befehlswort OR %03o' % (a, bz, orw))
for a, bz, orw, _ in sonst[:20]:
    print('  Zugriff ausserhalb des Bausteins (BIS/Starter): Zelle %04o, BZ %04o, OR %03o' % (a, bz, orw))
if len(versuche) > 40:
    print('  ... insgesamt %d verworfene Zugriffe' % len(versuche))
if rc != 0:
    print('bst4_4_readonly: Interpreter rc %d (bei verworfenem Schreibzugriff: der Baustein braucht eine beschreibbare Zelle seiner Spuren)' % rc)
    sys.exit(rc)
if versuche:
    print('bst4_4_readonly: FEHLER: %d Schreibzugriff(e) auf gesperrte Bahnen' % len(versuche))
    sys.exit(1)
print('bst4_4_readonly: Read-only-Spuren in Ordnung (kein Schreibzugriff auf eine gesperrte Bahn)')
sys.exit(0)
