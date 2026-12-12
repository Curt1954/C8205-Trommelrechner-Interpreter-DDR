#!/usr/bin/env python3
"""bst2_5_ladetest.py - Version 0.01-001 - Lade- und Betriebstest des BIS-Bausteins B 2.5 (bst2_5.asm), Python-Gegenstueck zu bst2_5_ladetest.sh
(Windows-Aufruf ueber bst2_5_ladetest.bat). Ablauf, Sollwerte und Meldungen wie in der .sh; die Hilfen stehen in testscripte/bst_testhilfe.py.
Aufruf (von ueberall):  python3 Assembler/BIS-Bausteine/Bst2.5/bst2_5_ladetest.py
  B25_ARBEIT=<Ordner>  behaelt Trommeln, Baender und Testdateien in diesem Ordner (sonst temporaerer Ordner, am Ende geloescht)
  B25_BASP=<6 Ziffern> Bahnsperre der Betriebstests (Vorgabe 111111, 000000 schaltet ab); B25_ZEITLIMIT=<s> Zeitlimit je Test (Vorgabe 120, rc 124)
  SX_BZ=<oktal>        erwarteter BZ nach dem Laden (Vorgabe 0041)
Rueckgabecode: 0 alles in Ordnung, 1 eine Pruefung ist fehlgeschlagen, 3 Umgebungsfehler.
Ablauf: 0. assemblieren, .obj mit der Ablage vergleichen; 1. Test laden; 2. Zellen gegen die Assemblerliste; 3. Test betrieb (13 Externbefehle);
4. Tests bd, d2, d3, b7 (B/D-Teil); 5. Test d0 (Schreibwerk)."""
import os
import re
import subprocess
import shutil
import sys

ORT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(ORT, '..', '..', '..', 'testscripte'))
from bst_testhilfe import Test, pfad, rest  # noqa: E402

t = Test('bst2_5_ladetest', 'B25_ARBEIT')
zelle = t.zelle

if os.name == 'nt':
    benoetigt = [pfad('Assembler', '_Windows', 'c82ass.exe'), pfad('testscripte', 'bis_ueber_kep_laden.bat')]
else:
    benoetigt = [pfad('Assembler', '_Linux', 'c82ass'), pfad('testscripte', 'bis_ueber_kep_laden.sh')]
t.pruefe_dateien(['c8205_interp.py', pfad('Hilfsprogramme', 'c8205_lochstreifen_umwandlung.py'),
                  pfad('testscripte', 'erzeuge_leere_trommel.py'), pfad('Tests', 'BIS-laden_ueber_KEP.test'),
                  os.path.join(ORT, 'bst2_5.asm')] + benoetigt)


def lauf(name):
    """Test <W>/bst2_5_<name>.test auf einer Kopie der Trommel nach dem Laden ausfuehren (Laden ohne Sperre, Betrieb unter BASP 111111)"""
    t.kopie(t.w('trommel_geladen.txt'), t.w('trommel.txt'))
    basp = [] if name == 'laden' else ['--BASP', os.environ.get('B25_BASP', '') or '111111']
    aus = t.w(name + '.ausgabe')
    zl = int(os.environ.get('B25_ZEITLIMIT', '') or '120')
    try:
        with open(aus, 'wb') as o:
            rc = subprocess.run([sys.executable, '-I', 'c8205_interp.py', '--MODUS=TEST'] + basp + ['--trommel', t.w('trommel.txt'),
                                 t.w('bst2_5_%s.test' % name)], stdin=subprocess.DEVNULL, stdout=o, stderr=subprocess.STDOUT,
                                timeout=zl).returncode
    except subprocess.TimeoutExpired:
        rc = 124                                                   # Zeitlimit (Haenger)
    if rc != 0:
        t.meld('Test %s: rc %d (Ausgabe %s, Auszug):' % (name, rc, aus))
        print(rest(open(aus, encoding='utf-8', errors='replace').read(), 12))
        t.fehler = 1
    else:
        t.meld('Test %s: Test wahr (rc 0)' % name)
    return rc


def kopf(name, text, band):
    return ['Trommeldatei:', '#DOK-0001 B 2.5 %s: %s' % (name, text), '#PROT STUFE=2', '#TROMMEL=KEEP', '#STARTE 1000', '--leser1 %s' % band]


# 0. Assemblieren (Kopie) und Ablage vergleichen
obj = t.assembliere(ORT, 'bst2_5', pfad('Lochstreifen', 'im_BIS-Format', 'BIS-Bausteine', 'bst2_5.obj'))
sym = t.symbole('bst2_5', ['einspr_plus', 'einspr_B', 'einspr_D', 'einspr_D0', 'ausf', 'rs_bd', 'init_25'])
sprung = lambda n: t.sprung('0', sym[n])                          # Sprung "000 Einsprung" (HLA = 0), Inhalt der Anschlusszellen K1
stopp = lambda a: '0000%04o020' % a                                # Stoppwort einer Zelle: 020 <eigene Adresse>

# 1. Trommel mit BIS-Minimalprogramm, Band = bst2_5.obj, Test "laden"
t.minimal_trommel()
t.kopie(obj, t.w('band_laden.bin'))
z = kopf('laden', 'Trommel = BIS-Minimalprogramm; Band bst2_5.obj (210000., Baustein, Start des Hilfscodes init_25); das Laden endet im Stopp sx',
         t.w('band_laden.bin'))
z += [zelle('1000', '4600', '030', '030 04600 ; Kanal 1 (Leser 1) anwählen (Starter, gehört nicht zum Baustein)'),
      zelle('1001', '0263', '025', '025 0263 ; B 1.1: Band laden'),
      zelle('1002', '0000', '020', '020 0 ; Stopp (wird nicht erreicht: das Laden hält vorher im Stopp sx)'),
      '', 'Prüfungen:',
      'BZ=%s US=1   # init_25 kehrt nach PX1 (000 sx) zurück: Stopp sx, BZ = sx + 1' % (os.environ.get('SX_BZ', '') or '0041'),
      '0220: %s   # Anschlusszelle K1 = +: 000 einspr_plus (unbedingter Sprung; B 1.1 ruft sie mit 025 0220 auf)' % sprung('einspr_plus'),
      '0222: %s   # Anschlusszelle K1 = B: 000 einspr_B (unbedingter Sprung)' % sprung('einspr_B'),
      '0224: %s   # Anschlusszelle K1 = D: 000 einspr_D (unbedingter Sprung)' % sprung('einspr_D')]
for a in range(0o7540, 0o7577 + 1):
    o = '%04o' % a
    z.append('%s: %s   # Ansprungzelle %s: Stopp 020 %s' % (o, stopp(a), o, o))
for a in range(0o403, 0o410 + 1):
    o = '%04o' % a
    z.append('%s: %s   # Anschlusszelle D%d (%s): Stopp 020 %s' % (o, stopp(a), a - 0o400, o, o))
for a in range(0o430, 0o437 + 1):
    o = '%04o' % a
    z.append('%s: %s   # Anschlusszelle B%d (%s): Stopp 020 %s' % (o, stopp(a), a - 0o430, o, o))
t.schreibe('bst2_5_laden.test', z)
t.kopie(t.w('trommel_minimal.txt'), t.w('trommel_geladen.txt'))
lauf('laden')
t.kopie(t.w('trommel.txt'), t.w('trommel_geladen.txt'))            # ab hier: Trommel mit geladenem Baustein


# 2. Zusatzpruefung: geladene Zellen gegen die Assemblerliste, Rest der Trommel unveraendert
def trommel(p):
    d = {}
    for zl in open(p, encoding='utf-8'):
        a, w = zl.split(':')
        d[int(a, 8)] = int(w.strip(), 8)
    return d


dmp = t.w('asm', 'bst2_5.dmp')
t0, t1 = trommel(t.w('trommel_minimal.txt')), trommel(t.w('trommel_geladen.txt'))
erw = {}
for zl in open(dmp, encoding='utf-8'):
    m = re.match(r'^([0-7]{4}):\s+(\S+)\s+(\S+)(?:\s+(\S+))?', zl)
    if not m:
        continue
    a = int(m.group(1), 8)
    if len(m.group(2)) == 2 and re.fullmatch(r'[0-7]+', m.group(3)):
        k2 = int(m.group(2))
        if re.fullmatch(r'[0-7]{4}', m.group(3)) and m.group(4) and re.fullmatch(r'[0-7]{3}', m.group(4)):
            w = (int(m.group(3), 8) << 9) | int(m.group(4), 8)       # Befehl aaaa BAZ
        else:
            w = int(m.group(3), 8)                                    # dw, da, dbn-Folgezeile
    elif re.fullmatch(r'[0-7]', m.group(2)):
        k2, w = 0, int(m.group(2), 8)                                 # erste Zeile eines dw/db mit Marke (K2-Spalte leer)
    else:
        continue
    if k2 not in (0, 1):
        continue
    erw[a] = w                                                        # HLA = 0: keine Verschiebung
symadr = {}
for zl in open(dmp.replace('.dmp', '.sym'), encoding='utf-8'):
    n, _, v = zl.strip().partition(',')
    if v and re.fullmatch(r'[0-7]+', v):
        symadr[n] = int(v, 8)
arbeit = set()                                                        # beim Laden veraendert, aber erlaubt (Hilfscode-Arbeitszellen)
for n in ('rs_init', 'rs_f', 'cnt', 'lim', 'ex'):
    erw.pop(symadr[n], None)
    arbeit.add(symadr[n])
for a in list(range(0o403, 0o411)) + list(range(0o430, 0o440)):
    erw.pop(a, None)
bad = [(a, w, t1[a]) for a, w in sorted(erw.items()) if t1[a] != w]
for a, w, ist in bad:
    print('  Zelle %04o: soll %011o ist %011o' % (a, w, ist))
erlaubt = (set(erw) | arbeit | {0o220, 0o222, 0o224, 0o1000, 0o1001, 0o1002, 0o313} | set(range(0o7540, 0o7600))
           | set(range(0o403, 0o411)) | set(range(0o430, 0o440)))
fremd = [a for a in range(0o10000) if t0[a] != t1[a] and a not in erlaubt and a < 0o7600]
for a in fremd:
    print('  Zelle %04o ausserhalb des Bausteins geaendert: %011o -> %011o' % (a, t0[a], t1[a]))
print('bst2_5_ladetest: Vergleich mit der Assemblerliste: %d Zellen geprueft, %d abweichend, %d fremde Aenderungen' % (len(erw), len(bad), len(fremd)))
if bad or fremd or not erw:
    t.fehler = 1

# 3. Test "betrieb": Externbefehle K1 = + (Anschlusszelle 0220); Band: 213000. 200. (LA1 := 3000, RA := 0), danach 13 Externbefehle, Ende /
t.text_bin('213000.200.+01123.+73.+21.+153.+3512.+17.+17123.+78.+08.+256.+04999.+70./', 'betrieb.txt', 'betrieb.bin')
z = kopf('betrieb', 'Externbefehle über K1 = + (Anschlusszelle 0220) bei geladenem Baustein, Ergebnis über B 1.1 nach 3000 ff.', t.w('betrieb.bin'))
z += [zelle('1000', '4600', '030', '030 04600 ; Kanal 1 (Leser 1) anwählen'),
      zelle('1001', '0263', '025', '025 0263 ; B 1.1: 213000. 200. und 12 Externbefehle, Ende mit /'),
      zelle('1002', '0000', '020', '020 0 ; Stopp'),
      '', 'Prüfungen:', 'BZ=1003 US=1',
      '3000: 04437773240   # +01123.: 240 7773 (R1 := AC) + Tetraden 1 2 3 = 0x123 in Oktalziffern 1 bis 4 (0443)',
      '3001: 00002720030   # +73.: 030 2720 (WRZL), kein Parameter',
      '3002: 00007553025   # +21.: Aufruf 025 7553 (Ansprungzelle, nicht deren Inhalt)',
      '3003: 30007542025   # +153.: +15 (q): Aufruf 025 7542, q = 3 als Triade in die erste Oktalziffer',
      '3004: 00227560025   # +3512.: +35 = Aufruf 025 7560, p2 p1 = 1 2 = 0x012 = 0022',
      '3005: 00000000164   # +17.: ungültiger Code, Leerbefehl 164 0000',
      '3006: 00000000164   # +17123.: ungültig, Rest bis zum Punkt überlesen',
      '3007: 00000000164   # +78.: Ziffer 8 als O2, Index über 077, Leerbefehl',
      '3010: 00000000164   # +08.: Ziffer 8 als O2 bei O1 = 0 (Index 010 = ungültig), Leerbefehl',
      '3011: 60007543025   # +256.: +25 (q): Aufruf 025 7543, q = 6',
      '3012: 46317745240   # +04999.: 240 7745, p3 p2 p1 = 9 9 9 = 0x999 = Oktalziffern 4631',
      '3013: 00004700030   # +70.: 030 4700 (Anwahl Kanal 0)']
t.schreibe('bst2_5_betrieb.test', z)
lauf('betrieb')

# 4. B/D-Teil: Hilfsroutine 2100 zaehlt Aufrufe in 2301, Eintrag D4 (0404) und B1 (0431) = 000 2100 (Sprung; B 2.5 ruft die Dienstzelle mit 025 auf)
bd_zellen = [zelle('2100', '2105', '240', '240 2105 ; Hilfsroutine (Ersatz für ein Serviceprogramm): Rückkehrwort sichern'),
             zelle('2101', '2301', '211', '211 2301 ; Zähler laden'),
             zelle('2102', '2302', '210', '210 2302 ; + 1'),
             zelle('2103', '2301', '240', '240 2301 ; Zähler speichern'),
             zelle('2104', '2105', '000', '000 2105 ; Rückkehr'),
             '2105: 00000000000 # Rückkehrwort',
             '2302: 00000000001 # Konstante 1']
einsp = '0000%04o000' % 0o2100          # Inhalt der Dienstzellen D4 und B1: Sprung 000 2100 (Festlegung des Inhabers 05.12.2026)


def band_test(n, bandtext, txt, *pruef):
    """eigenes Band, Eintraege D4 und B1 als Anfangswerte der Testdatei"""
    t.text_bin(bandtext, n + '.txt', n + '.bin')
    z = kopf(n, txt, t.w(n + '.bin'))
    z += [zelle('1000', '4600', '030', '030 04600 ; Kanal 1 (Leser 1) anwählen'),
          zelle('1001', '0263', '025', '025 0263 ; B 1.1: Band lesen'),
          zelle('1002', '0000', '020', '020 0 ; Stopp (nur erreicht, wenn das Band mit / endet)'),
          '0404: %s # D4 := 000 2100 (Anfangswert der Testdatei wie ein Serviceprogramm beim Laden; im Betrieb unter BASP 111111 darf kein Programm dort schreiben)' % einsp,
          '0431: %s # B1 := 000 2100 (Anfangswert, wie D4)' % einsp]
    z += bd_zellen
    z += ['', 'Prüfungen:'] + list(pruef)
    t.schreibe('bst2_5_%s.test' % n, z)
    lauf(n)


band_test('bd', 'd4b1d1', 'D4 und B1 rufen die Hilfsroutine (Zähler 2), D1 springt auf 7562 (Stopp)',
          'BZ=7563 US=1   # D1: 025 7562, Zelle 7562 = Stopp 020 7562: Halt, BZ = 7563',
          '2301: 00000000002   # D4 und B1 haben je einmal die Routine 2100 gerufen',
          '7773: 00000000000   # D1 hat 7777 (0) nach R1 kopiert')
band_test('d2', 'd2', 'D2 springt auf 7557 (Stopp 020 7557)', 'BZ=7560 US=1   # D2: 025 7557, Zelle 7557 = Stopp: BZ = 7560')
band_test('d3', 'd3', 'D3: Anschlusszelle 0403 mit Stopp gefüllt, der Aufruf 025 0403 führt den Stopp in der Zelle selbst aus',
          'BZ=0404 US=1   # Aufruf 025 0403 (ausf), Zelle 0403 = Stopp 020 0403: BZ = 0404')
band_test('b7', 'b7', 'B7: Anschlusszelle 0437 mit Stopp gefüllt (der Aufruf 025 0437 führt den Stopp in der Zelle selbst aus)',
          'BZ=0440 US=1   # Aufruf 025 0437 (ausf), Zelle 0437 = Stopp 020 0437: BZ = 0440')

# 5. D0 mit Schreibwerk: 7777 = 01234567012, direkter Aufruf der Anschlusszelle 0400 mit gesetztem Rueckkehrwort rs_bd
os.makedirs(t.w('sw'), exist_ok=True)
with open(t.w('d0_soll.txt'), 'w', encoding='utf-8', newline='\n') as f:
    f.write('0123 4567 012\n')
RSBD = sym['rs_bd']
t.schreibe('bst2_5_d0.test', [
    'Trommeldatei:',
    '#DOK-0001 B 2.5 d0: D0 druckt 7777 als Triaden (direkter Aufruf der Anschlusszelle 0400, Rückkehrwort in rs_bd), Schreibwerk-Ausgabe geprüft',
    '#PROT STUFE=2', '#TROMMEL=KEEP', '#STARTE 1000', '--sw-ausgabe %s' % t.w('sw'),
    zelle('1000', '4500', '030', '030 04500 ; Kanal 2 (Schreibwerk) anwählen'),
    zelle('1001', '1201', '211', '211 1201 ; AC := 01234567012'),
    zelle('1002', '7777', '240', '240 7777 ; 7777 setzen'),
    zelle('1003', '1202', '211', '211 1202 ; AC := 000 1007 (Rückkehrwort)'),
    zelle('1004', RSBD, '240', '240 %s ; rs_bd setzen (wie B 1.1 es bei K1 = D tut)' % RSBD),
    zelle('1005', '0400', '025', '025 0400 ; D0'),
    zelle('1006', '0000', '020', '020 0 ; (nicht erreicht)'),
    zelle('1007', '2720', '030', '030 02720 ; Zeilenwechsel (D0 kehrt über rs_bd hierher zurück)'),
    zelle('1010', '0000', '020', '020 0 ; Stopp'),
    '1201: 01234567012 # Wort für 7777',
    zelle('1202', '1007', '000', '000 1007 ; Rückkehrwort'),
    '', 'Prüfungen:', 'BZ=1011 US=1',
    '7777: 01234567012   # 7777 unverändert',
    '7773: 01234567012   # R1 = Kopie von 7777',
    '--pruefe-sw-ausgabe %s' % t.w('d0_soll.txt')])
lauf('d0')

# Hinweis Bahnsperre (Festlegung 06.12.2026: Betrieb unter 111111); kein Fehler
bp = t.basp_hinweis(obj, '0000', '-', 'BETRIEB=11%04o025.' % int(sym['init_25'], 8), 'BZ1=-')
if bp is not None:
    t.meld('Hinweis Bahnsperre (HLA 0, Betrieb 111111; kein Fehler): %s ' % bp)

if t.fehler == 0:
    t.meld('alles in Ordnung (Laden, Vergleich mit der Assemblerliste, Betrieb, B/D-Teil)')
    t.ende(0)
t.meld('FEHLER (Arbeitsdateien: B25_ARBEIT=<Ordner> setzen und neu starten, um sie zu behalten)')
t.ende(1)
