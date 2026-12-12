#!/usr/bin/env python3
"""bst4_4_ladetest.py - Version 0.01-001 - Lade- und Betriebstest des BIS-Bausteins B 4.4 (bst4_4.asm), Python-Gegenstueck zu bst4_4_ladetest.sh
(Windows-Aufruf ueber bst4_4_ladetest.bat). Ablauf, Sollwerte und Meldungen wie in der .sh; die Hilfen stehen in testscripte/bst_testhilfe.py.
Aufruf (von ueberall):  python3 Assembler/BIS-Bausteine/Bst4.4/bst4_4_ladetest.py
  B44_HLA=<oktal>      Hauptleitadresse (Vorgabe 2000); B44_STA=<oktal> Lage des Starters (Vorgabe 1000, bei HLA unter 2000: 4000)
  B44_ABLAGE_EGAL=1    Abweichung der .obj von der Ablage ist kein Fehler (Zeitmessung und Entwicklung vor der Abnahme)
  B44_ARBEIT=<Ordner>  behaelt Trommeln, Baender und Testdateien in diesem Ordner (sonst temporaerer Ordner, am Ende geloescht)
Rueckgabecode: 0 alles in Ordnung, 1 eine Pruefung ist fehlgeschlagen, 3 Umgebungsfehler.
Ablauf: 0. assemblieren, .obj mit der Ablage vergleichen; 1. Test laden (Ansprungzelle 7557); 2. Zellen gegen die Assemblerliste (.dmp);
3. Test betrieb (23 Faelle auf K2, Vergleich der Schreibwerk-Ausgabe mit der Sollliste); 4. Read-only-Pruefung ueber bst4_4_readonly.py."""
import os
import re
import sys

ORT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(ORT, '..', '..', '..', 'testscripte'))
from bst_testhilfe import Test, pfad, rest  # noqa: E402

HLA = os.environ.get('B44_HLA', '') or '2000'     # Hauptleitadresse, Vielfaches von 040 (oktal)
STA = os.environ.get('B44_STA', '') or ('4000' if int(HLA, 8) < 0o2000 else '1000')   # Lage des Starters und der Zahlen (ab STA+0500)
STA1 = '%04o' % (int(STA, 8) + 1)
STA2 = '%04o' % (int(STA, 8) + 2)
t = Test('bst4_4_ladetest', 'B44_ARBEIT')
zelle = t.zelle

if os.name == 'nt':
    benoetigt = [pfad('Assembler', '_Windows', 'c82ass.exe'), pfad('testscripte', 'bis_ueber_kep_laden.bat')]
else:
    benoetigt = [pfad('Assembler', '_Linux', 'c82ass'), pfad('testscripte', 'bis_ueber_kep_laden.sh')]
t.pruefe_dateien(['c8205_interp.py', pfad('Hilfsprogramme', 'c8205_lochstreifen_umwandlung.py'),
                  pfad('testscripte', 'erzeuge_leere_trommel.py'), pfad('Tests', 'BIS-laden_ueber_KEP.test'),
                  os.path.join(ORT, 'bst4_4.asm')] + benoetigt)

# 0. Assemblieren (Kopie) und Ablage vergleichen
ABLAGE = pfad('Lochstreifen', 'im_BIS-Format', 'BIS-Bausteine', 'bst4_4.obj')
obj = t.assembliere(ORT, 'bst4_4', ABLAGE, ablage_egal=(os.environ.get('B44_ABLAGE_EGAL', '0') == '1') and 'B44_ABLAGE_EGAL=1')
sym = t.symbole('bst4_4', ['einspr44', 'rs', 'init_44'])

# 1. Trommel mit BIS-Minimalprogramm, Band 212000. + bst4_4.obj, Test "laden"
t.minimal_trommel()
t.text_bin('21%s.' % HLA, 'vorspann.txt', 'vorspann.bin')
t.cat(t.w('band_laden.bin'), t.w('vorspann.bin'), obj)
t.schreibe('bst4_4_laden.test', [
    'Trommeldatei:',
    '#DOK-0001 B 4.4 Laden: Trommel = BIS-Minimalprogramm; Band 21%s. plus bst4_4.obj (Hauptleitadresse %s); das Laden endet im Stopp sx '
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
    'BZ=0041 US=1   # init_44 (Aufruf 11 init_44 025) kehrt mit 000 rs nach PX1 (000 sx) zurueck: Stopp sx (Zelle 0040), BZ = sx + 1; '
    'das / am Bandende wird nicht gelesen',
    '7557: %s   # Ansprungzelle +44VN: 000 HLA+einspr44 (unbedingter Sprung; aufgerufen mit 025 7557)' % t.sprung(HLA, sym['einspr44']),
])
t.lauf('laden', 'bst4_4_laden.test')

# 2. Zusatzpruefung: geladene Zellen gegen die Assemblerliste, Rest der Trommel unveraendert
# erlaubt: Rueckkehrzelle rs (wie in der .sh mit dem Wert 0 aufgerufen), Ansprungzelle 7557, Starterzellen, Ausfuehrungszelle ae_ex (0313)
hla, sta = int(HLA, 8), int(STA, 8)
if t.vergleich(t.w('asm', 'bst4_4.dmp'), t.w('trommel_minimal.txt'), t.w('trommel.txt'), HLA,
               {hla + 0, 0o7557, sta, sta + 1, sta + 2, 0o313}) != 0:
    t.fehler = 1

# 3. Test "betrieb": Aufruf der Ansprungzelle 7557 wie ein Externbefehl +44VN, Ausgabe auf K2, Vergleich mit der Sollliste
# (Z, V, N, Soll); in Soll steht x fuer einen Leerschritt; Sollwerte von Hand aus den Ziffern d9 bis d0 hergeleitet
faelle = [
    (-34715000, 3, 2, 'xx3,47-'),            # Beispiel der Dokumentation (Ziffern 0034715000)
    (-34715000, 2, 1, 'x0,3-'),              # Beispiel der Dokumentation
    (241036000, 3, 4, 'x24,1036x'),          # Beispiel der Dokumentation (Ziffern 0241036000)
    (0, 1, 0, '0x'),                         # Null, nur eine Stelle
    (0, 3, 0, 'xx0x'),                       # fuehrende Nullen als Leerschritt, die letzte Stelle vor dem Komma immer
    (0, 3, 2, 'xx0,00x'),
    (0, 0, 0, 'x'),                          # V = N = 0: nur das Vorzeichen
    (7, 0, 0, 'x'),
    (1234567890, 0, 3, ',123x'),             # V = 0: Komma und N Ziffern ab d9
    (2147483647, 10, 0, '2147483647x'),      # groesste Zahl
    (-2147483647, 10, 0, '2147483647-'),     # kleinste Zahl
    (2147483647, 5, 5, '21474,83647x'),
    (-5, 10, 0, 'xxxxxxxxx5-'),              # negative Zahl, neun fuehrende Leerschritte
    (123, 6, 6, 'xxxxx0,012300x'),           # V + N > 10: die Stellen hinter d0 sind 0
    (100200300, 9, 0, 'x10020030x'),         # Nullen in der Mitte, d0 abgeschnitten
    (-100200300, 4, 5, 'x100,20030-'),
    (5, 0, 2, ',00x'),
    (1000000000, 10, 0, '1000000000x'),
    (-1, 1, 1, '0,0-'),
    (99, 10, 0, 'xxxxxxxx99x'),
    (1000001, 10, 0, 'xxx1000001x'),
    (2000000000, 1, 9, '2,000000000x'),      # Rest 0 nach der ersten Stelle
    (123789000, 2, 2, 'x1,23x'),             # abgeschnitten, nicht gerundet (naechste Ziffer 7)
]
cells = {}
a = sta
put = lambda adr, op, opnd: cells.__setitem__(adr, (opnd << 9) | op)
put(a, 0o030, 0o4500); a += 1                    # K2 (Schreibwerk) anwaehlen
kon = sta + 0o500
for z, v, n, soll in faelle:
    cells[kon] = (2 * z) & ((1 << 33) - 1)       # Wort = 2 * Z (Zweierkomplement ueber 33 Stellen)
    put(a, 0o211, kon); a += 1                   # AC := Zahl
    put(a, 0o240, 0o7773); a += 1                # R1 := Zahl
    cells[a] = (v << 25) | (n << 21) | (0o7557 << 9) | 0o25; a += 1   # Aufrufwort 0 V N 7557 025
    put(a, 0o030, 0o2720); a += 1                # Zeilenschaltung (dz $wrzl)
    kon += 1
put(a, 0o020, 0); a += 1                         # Stopp
zeilen = ['Trommeldatei:',
          '#DOK-0001 B 4.4 Betrieb: Trommel mit geladenem Baustein (Leitadresse %04o); Starter ruft 7557 (+44VN) mit %d Fällen, Ausgabe auf K2'
          % (hla, len(faelle)),
          '#PROT STUFE=2', '#TROMMEL=KEEP', '#STARTE %04o' % sta, '--sw-ausgabe %s' % t.w('sw')]
zeilen += ['%04o: %011o # Starter, Aufrufwort oder Zahl (gehört nicht zum Baustein)' % (adr, cells[adr]) for adr in sorted(cells)]
zeilen += ['', 'Prüfungen:', 'BZ=%04o US=1' % a, '--pruefe-sw-ausgabe %s' % t.w('betrieb_soll.txt')]
t.schreibe('bst4_4_betrieb.test', zeilen)
with open(t.w('betrieb_soll.txt'), 'w', encoding='utf-8', newline='\n') as f:
    f.write(''.join(s[3].replace('x', ' ') + '\n' for s in faelle))
os.makedirs(t.w('sw'), exist_ok=True)
t.kopie(t.w('trommel.txt'), t.w('trommel_geladen.txt'))        # Stand nach dem Laden: Ausgangspunkt auch der Read-only-Pruefung
t.lauf('betrieb', 'bst4_4_betrieb.test')

# 4. Read-only-Pruefung (Bahnsperrenschalter gesetzt: der Baustein darf zur Laufzeit keine Zelle seiner Spuren beschreiben)
t.kopie(t.w('trommel_geladen.txt'), t.w('trommel_ro.txt'))
ro = t.w('readonly.ausgabe')
rc = t.py([os.path.join(ORT, 'bst4_4_readonly.py'), '--basp', '111111', '--eigene-spuren', '--dmp', t.w('asm', 'bst4_4.dmp'), '--hla', HLA,
           '--', '--MODUS=TEST', '--trommel', t.w('trommel_ro.txt'), t.w('bst4_4_betrieb.test')], ausgabe=ro)
gefiltert = [z for z in rest(open(ro, encoding='utf-8', errors='replace').read(), 12).splitlines()
             if re.search(r'bst4_4_readonly|VERSTOSS|ausserhalb|Test ', z)]
if gefiltert:
    print('\n'.join(gefiltert[:14]))
if rc != 0:
    t.fehler = 1

if t.fehler == 0:
    t.meld('alles in Ordnung (Laden, Vergleich mit der Assemblerliste, Betrieb)')
    t.ende(0)
t.meld('FEHLER (Arbeitsdateien: B44_ARBEIT=<Ordner> setzen und neu starten, um sie zu behalten)')
t.ende(1)
