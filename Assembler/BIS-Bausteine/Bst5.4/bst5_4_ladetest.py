#!/usr/bin/env python3
"""bst5_4_ladetest.py - Version 0.01-001 - Lade- und Betriebstest des BIS-Bausteins B 5.4 (bst5_4.asm), Python-Gegenstueck zu bst5_4_ladetest.sh
(Windows-Aufruf ueber bst5_4_ladetest.bat). Ablauf, Sollwerte und Meldungen wie in der .sh; die Hilfen stehen in testscripte/bst_testhilfe.py.
Aufruf (von ueberall):  python3 Assembler/BIS-Bausteine/Bst4.4/bst5_4_ladetest.py
  B54_HLA=<oktal>      Hauptleitadresse (Vorgabe 2000); B54_STA=<oktal> Lage des Starters (Vorgabe 1000, bei HLA unter 2000: 4000)
  B54_ABLAGE_EGAL=1    Abweichung der .obj von der Ablage ist kein Fehler (Zeitmessung und Entwicklung vor der Abnahme)
  B54_ARBEIT=<Ordner>  behaelt Trommeln, Baender und Testdateien in diesem Ordner (sonst temporaerer Ordner, am Ende geloescht)
Rueckgabecode: 0 alles in Ordnung, 1 eine Pruefung ist fehlgeschlagen, 3 Umgebungsfehler.
Ablauf: 0. assemblieren, .obj mit der Ablage vergleichen; 1. Test laden (Ansprungzelle 7557); 2. Zellen gegen die Assemblerliste (.dmp);
3. Test betrieb (alle HAND-Faelle von 7542 und 7543, AC, R1 und R3 gegen die Sollwerte); 4. Read-only-Pruefung ueber bst4_4_readonly.py."""
import os
import re
import sys

ORT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(ORT, '..', '..', '..', 'testscripte'))
from bst_testhilfe import Test, pfad, rest  # noqa: E402

HLA = os.environ.get('B54_HLA', '') or '2000'     # Hauptleitadresse, Vielfaches von 040 (oktal)
STA = os.environ.get('B54_STA', '') or ('4000' if int(HLA, 8) < 0o2000 else '1000')   # Lage des Starters und der Zahlen (ab STA+0500)
STA1 = '%04o' % (int(STA, 8) + 1)
STA2 = '%04o' % (int(STA, 8) + 2)
t = Test('bst5_4_ladetest', 'B54_ARBEIT')
zelle = t.zelle

if os.name == 'nt':
    benoetigt = [pfad('Assembler', '_Windows', 'c82ass.exe'), pfad('testscripte', 'bis_ueber_kep_laden.bat')]
else:
    benoetigt = [pfad('Assembler', '_Linux', 'c82ass'), pfad('testscripte', 'bis_ueber_kep_laden.sh')]
t.pruefe_dateien(['c8205_interp.py', pfad('Hilfsprogramme', 'c8205_lochstreifen_umwandlung.py'),
                  pfad('testscripte', 'erzeuge_leere_trommel.py'), pfad('Tests', 'BIS-laden_ueber_KEP.test'),
                  os.path.join(ORT, 'bst5_4.asm')] + benoetigt)

# 0. Assemblieren (Kopie) und Ablage vergleichen
ABLAGE = pfad('Lochstreifen', 'im_BIS-Format', 'BIS-Bausteine', 'bst5_4.obj')
obj = t.assembliere(ORT, 'bst5_4', ABLAGE, ablage_egal=(os.environ.get('B54_ABLAGE_EGAL', '0') == '1') and 'B54_ABLAGE_EGAL=1')
sym = t.symbole('bst5_4', ['einspr_o', 'einspr_m', 'rs', 'init_54'])

# 1. Trommel mit BIS-Minimalprogramm, Band 212000. + bst5_4.obj, Test "laden"
t.minimal_trommel()
t.text_bin('21%s.' % HLA, 'vorspann.txt', 'vorspann.bin')
t.cat(t.w('band_laden.bin'), t.w('vorspann.bin'), obj)
t.schreibe('bst5_4_laden.test', [
    'Trommeldatei:',
    '#DOK-0001 B 5.4 Laden: Trommel = BIS-Minimalprogramm; Band 21%s. plus bst5_4.obj (Hauptleitadresse %s); das Laden endet im Stopp sx '
    'des BIS-Minimalprogramms (Start des Hilfscodes mit 025)' % (HLA, HLA),
    '#PROT STUFE=2',
    '#TROMMEL=KEEP',
    '#STARTE %s' % STA,
    '--leser1 %s' % t.w('band_laden.bin'),
    zelle(STA, '4600', '030', '030 04600 ; Kanal 1 (Leser 1) anwählen (Starter, gehört nicht zum Baustein)'),
    zelle(STA1, '0263', '025', '025 0263 ; B 1.1: Band laden'),
    zelle(STA2, '0000', '020', '020 0 ; Stopp (wird nicht erreicht: das Laden hält vorher im Stopp sx)'),
    '',
    'Prüfungen:',
    'BZ=0041 US=1   # init_54 (Aufruf 11 init_54 025) kehrt mit 000 rs nach PX1 (000 sx) zurueck: Stopp sx (Zelle 0040), BZ = sx + 1; '
    'das / am Bandende wird nicht gelesen',
    '7542: %s   # Ansprungzelle 7542: 000 HLA+einspr_o (unbedingter Sprung)' % t.sprung(HLA, sym['einspr_o']),
    '7543: %s   # Ansprungzelle 7543: 000 HLA+einspr_m (unbedingter Sprung)' % t.sprung(HLA, sym['einspr_m']),
])
t.lauf('laden', 'bst5_4_laden.test')

# 2. Zusatzpruefung: geladene Zellen gegen die Assemblerliste, Rest der Trommel unveraendert
# erlaubt: Rueckkehrzelle rs (wie in der .sh mit dem Wert 0 aufgerufen), Ansprungzellen 7542 und 7543, Starterzellen, Ausfuehrungszelle ae_ex (0313)
hla, sta = int(HLA, 8), int(STA, 8)
if t.vergleich(t.w('asm', 'bst5_4.dmp'), t.w('trommel_minimal.txt'), t.w('trommel.txt'), HLA,
               {hla + 0, 0o7542, 0o7543, sta, sta + 1, sta + 2, 0o313}) != 0:
    t.fehler = 1

# 3. Test "betrieb": Starter ruft die Anschlusszellen 7542 und 7543 wie Externbefehle (Aufrufwort p1 * 2^30 + 754x * 01000 + 025, a in R1 = 7773, b in R3 = 7774);
# je Fall werden AC, R1 und R3 nach dem Aufruf in Zellen ab Starter + 03000 abgelegt und gegen von Hand hergeleitete Werte geprueft (HAND aus Bst5.4/direkt/gen/b54_gen.py)
sys.path.insert(0, os.path.join(ORT, 'direkt', 'gen'))
import b54_gen as g  # noqa: E402
M33 = (1 << 33) - 1
faelle = g.HAND                                  # (mod, a, b, p1, Soll Z)
cells, pruef = {}, []
a = sta
put = lambda adr, op, opnd: cells.__setitem__(adr, (opnd << 9) | op)
kon, erg = sta + 0o2000, sta + 0o3000            # Zahlen und Ergebnisse hinter dem Starter
for k, (m, x, y, p1, z) in enumerate(faelle):
    cells[kon] = (2 * x) & M33; cells[kon + 1] = (2 * y) & M33
    put(a, 0o211, kon); a += 1                   # AC := a
    put(a, 0o240, 0o7773); a += 1                # R1 := a
    put(a, 0o211, kon + 1); a += 1               # AC := b
    put(a, 0o240, 0o7774); a += 1                # R3 := b
    cells[a] = (p1 << 30) | ((0o7543 if m else 0o7542) << 9) | 0o25; a += 1    # Aufrufwort p1 754x 025
    put(a, 0o240, erg); a += 1                   # AC ablegen
    put(a, 0o211, 0o7773); a += 1
    put(a, 0o240, erg + 1); a += 1               # R1 ablegen
    put(a, 0o211, 0o7774); a += 1
    put(a, 0o240, erg + 2); a += 1               # R3 ablegen
    res = (2 * z) & M33
    pruef.append('%04o: %011o # Fall %d AC: %d * %d * 10^-%d = %d (%s)' % (erg, res, k, x, y, p1, z, '7543' if m else '7542'))
    pruef.append('%04o: %011o # Fall %d R1' % (erg + 1, res if m else (2 * x) & M33, k))
    pruef.append('%04o: %011o # Fall %d R3 unveraendert' % (erg + 2, (2 * y) & M33, k))
    kon += 2; erg += 3
put(a, 0o020, 0); a += 1                         # Stopp
assert a < sta + 0o1000 and erg < 0o7500
zeilen = ['Trommeldatei:',
          '#DOK-0001 B 5.4 Betrieb: Trommel mit geladenem Baustein (Leitadresse %04o); Starter ruft 7542 und 7543 mit %d Faellen, Ergebnisse ab %04o'
          % (hla, len(faelle), sta + 0o3000),
          '#PROT STUFE=2', '#TROMMEL=KEEP', '#STARTE %04o' % sta]
zeilen += ['%04o: %011o # Starter, Aufrufwort oder Zahl (gehoert nicht zum Baustein)' % (adr, cells[adr]) for adr in sorted(cells)]
zeilen += ['', 'Prüfungen:', 'BZ=%04o US=1' % a] + pruef
t.schreibe('bst5_4_betrieb.test', zeilen)
t.kopie(t.w('trommel.txt'), t.w('trommel_geladen.txt'))        # Stand nach dem Laden: Ausgangspunkt auch der Read-only-Pruefung
t.lauf('betrieb', 'bst5_4_betrieb.test')

# 4. Read-only-Pruefung (Bahnsperrenschalter gesetzt: der Baustein darf zur Laufzeit keine Zelle seiner Spuren beschreiben)
t.kopie(t.w('trommel_geladen.txt'), t.w('trommel_ro.txt'))
ro = t.w('readonly.ausgabe')
rc = t.py([os.path.join(ORT, '..', 'Bst4.4', 'bst4_4_readonly.py'), '--basp', '111111', '--eigene-spuren', '--dmp', t.w('asm', 'bst5_4.dmp'), '--hla', HLA,
           '--', '--MODUS=TEST', '--trommel', t.w('trommel_ro.txt'), t.w('bst5_4_betrieb.test')], ausgabe=ro)
gefiltert = [z for z in rest(open(ro, encoding='utf-8', errors='replace').read(), 12).splitlines()
             if re.search(r'bst4_4_readonly|VERSTOSS|ausserhalb|Test ', z)]
if gefiltert:
    print('\n'.join(gefiltert[:14]))
if rc != 0:
    t.fehler = 1

if t.fehler == 0:
    t.meld('alles in Ordnung (Laden, Vergleich mit der Assemblerliste, Betrieb)')
    t.ende(0)
t.meld('FEHLER (Arbeitsdateien: B54_ARBEIT=<Ordner> setzen und neu starten, um sie zu behalten)')
t.ende(1)
