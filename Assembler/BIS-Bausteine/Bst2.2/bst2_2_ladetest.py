#!/usr/bin/env python3
"""bst2_2_ladetest.py - Version 0.01-001 - Lade- und Betriebstest des BIS-Bausteins B 2.2 (bst2_2.asm), Python-Gegenstueck zu bst2_2_ladetest.sh
(Windows-Aufruf ueber bst2_2_ladetest.bat). Ablauf, Sollwerte und Meldungen wie in der .sh; die Hilfen stehen in testscripte/bst_testhilfe.py.
Aufruf (von ueberall):  python3 Assembler/BIS-Bausteine/Bst2.2/bst2_2_ladetest.py
  B22_ARBEIT=<Ordner>  behaelt Trommeln, Baender und Testdateien in diesem Ordner (sonst temporaerer Ordner, am Ende geloescht)
Rueckgabecode: 0 alles in Ordnung, 1 eine Pruefung ist fehlgeschlagen, 3 Umgebungsfehler.
Ablauf: 0. assemblieren, Ablage und Lage von RA, PS, LAC pruefen; 1. Test laden; 2. Zellen gegen die Assemblerliste; 3. einzel (+61, K1 = 5);
4. satz9 (K1 = 9); 5. satz65 (+65); 6. satz9b (Satzende als 1. Zeichen einer Zahl); 7. satz65b (+65 zweimal)."""
import os
import re
import sys

ORT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(ORT, '..', '..', '..', 'testscripte'))
from bst_testhilfe import Test, pfad  # noqa: E402

HLA = '2000'                                   # Hauptleitadresse, Vielfaches von 0100 (oktal)
t = Test('bst2_2_ladetest', 'B22_ARBEIT')
zelle = t.zelle
MPASM = pfad('Assembler', 'Claude', 'BIS-Minimalprogramm', 'BIS-Minimalprogramm.asm')
if os.name == 'nt':
    benoetigt = [pfad('Assembler', '_Windows', 'c82ass.exe'), pfad('testscripte', 'bis_ueber_kep_laden.bat')]
else:
    benoetigt = [pfad('Assembler', '_Linux', 'c82ass'), pfad('testscripte', 'bis_ueber_kep_laden.sh')]
t.pruefe_dateien(['c8205_interp.py', pfad('Hilfsprogramme', 'c8205_lochstreifen_umwandlung.py'), pfad('testscripte', 'erzeuge_leere_trommel.py'),
                  pfad('testscripte', 'bis_band_erzeugen.py'), pfad('Tests', 'BIS-laden_ueber_KEP.test'), MPASM,
                  os.path.join(ORT, 'bst2_2.asm')] + benoetigt)


def bm(ausgabe):
    """ein BM (Blockmarke 072, Lochbild 11101010) als Band"""
    log = t.w('umwandlung.log')
    if t.py([pfad('testscripte', 'bis_band_erzeugen.py'), '~', '-o', ausgabe], ausgabe=log) != 0:
        sys.stderr.write(open(log, encoding='utf-8', errors='replace').read())
        t.meld('BM nicht erzeugt')
        t.ende(3)


def lauf(name):
    """Test auf einer Kopie der Trommel mit geladenem Baustein ausfuehren"""
    t.kopie(t.w('trommel_baustein.txt'), t.w('trommel.txt'))
    return t.lauf(name, 'bst2_2_%s.test' % name)


def kopf(name, text, band):
    return ['Trommeldatei:', '#DOK-0001 B 2.2 %s: %s' % (name, text), '#PROT STUFE=2', '#TROMMEL=KEEP', '#STARTE 1000', '--leser1 %s' % band]


VORBELEGUNG = 'Vorbelegung (Marke): damit eine gespeicherte 0 erkennbar ist'
STOPP1002 = zelle('1002', '0000', '020', '020 0 ; Stopp')

# 0. Assemblieren (Kopie) und Ablage vergleichen
obj = t.assembliere(ORT, 'bst2_2', pfad('Lochstreifen', 'im_BIS-Format', 'BIS-Bausteine', 'bst2_2.obj'))


def abs_zelle(datei, name, ohne_null):
    with open(datei, encoding='utf-8', errors='replace') as f:
        for z in f:
            m = re.match(r'^%s: *abs *(0[0-7]*)' % name if not ohne_null else r'^%s: *abs *0*([0-7]*)' % name, z)
            if m:
                return m.group(1)
    return ''


# Lage-Pruefung: abs-Zellen des Bausteins gegen das Minimalprogramm
for n in ('RA', 'PS', 'LAC'):
    a, b = abs_zelle(os.path.join(ORT, 'bst2_2.asm'), n, False), abs_zelle(MPASM, n, False)
    if a and a == b:
        t.meld('Lage %s = %s (Baustein und Minimalprogramm gleich)' % (n, a))
    else:
        t.meld("FEHLER: Zelle %s im Baustein '%s', im Minimalprogramm '%s': in bst2_2.asm nachziehen" % (n, a, b))
        t.fehler = 1
RAZ, PSZ, LACZ = (abs_zelle(MPASM, n, True) for n in ('RA', 'PS', 'LAC'))
sym = t.symbole('bst2_2', 'einspr61 einspr65 einspr_k5 einspr_k9 init_22 rs t sgn rs_s wz ic smod ex ex2 ex3'.split())
sprung = lambda n: t.sprung(HLA, sym[n])

# 1. Trommel mit BIS-Minimalprogramm, Band 212000. + bst2_2.obj, Test "laden"
t.minimal_trommel()
t.text_bin('21%s.' % HLA, 'vorspann.txt', 'vorspann.bin')
t.cat(t.w('band_laden.bin'), t.w('vorspann.bin'), obj)
t.schreibe('bst2_2_laden.test', kopf('Laden', 'Trommel = BIS-Minimalprogramm; Band 21%s. plus bst2_2.obj (Hauptleitadresse %s); das Laden endet im Stopp sx '
                                     'des BIS-Minimalprogramms' % (HLA, HLA), t.w('band_laden.bin')) + [
    zelle('1000', '4600', '030', '030 04600 ; Kanal 1 (Leser 1) anwählen (Starter, gehört nicht zum Baustein)'),
    zelle('1001', '0263', '025', '025 0263 ; B 1.1: Band laden'),
    zelle('1002', '0000', '020', '020 0 ; Stopp (wird nicht erreicht: das Laden hält vorher im Stopp sx)'),
    '', 'Prüfungen:',
    'BZ=0041 US=1   # init_22 (Aufruf 11 init_22 025) kehrt mit 000 rs nach PX1 (000 sx) zurueck: Stopp sx (Zelle 0040), BZ = sx + 1',
    '0205: %s   # Anschlusszelle K1 = 5: 000 HLA+einspr_k5 (unbedingter Sprung; B 1.1 ruft sie mit 025 0205 auf)' % sprung('einspr_k5'),
    '0211: %s   # Anschlusszelle K1 = 9: 000 HLA+einspr_k9 (unbedingter Sprung; B 1.1 ruft sie mit 025 0211 auf)' % sprung('einspr_k9'),
    '7573: %s   # Ansprungzelle +61: 000 HLA+einspr61 (unbedingter Sprung; aufgerufen mit 025 7573)' % sprung('einspr61'),
    '7565: %s   # Ansprungzelle +65: 000 HLA+einspr65 (unbedingter Sprung; aufgerufen mit 025 7565)' % sprung('einspr65')])
t.kopie(t.w('trommel_minimal.txt'), t.w('trommel_baustein.txt'))
t.kopie(t.w('trommel_minimal.txt'), t.w('trommel.txt'))
t.lauf('laden', 'bst2_2_laden.test')
t.kopie(t.w('trommel.txt'), t.w('trommel_baustein.txt'))                 # ab hier: Trommel mit geladenem Baustein

# 2. Zusatzpruefung: geladene Zellen gegen die Assemblerliste, Rest der Trommel unveraendert
if t.vergleich(t.w('asm', 'bst2_2.dmp'), t.w('trommel_minimal.txt'), t.w('trommel.txt'), HLA,
               {0o205, 0o211, 0o7573, 0o7565, 0o1000, 0o1001, 0o1002, 0o313}, bereich=0o1000) != 0:
    t.fehler = 1

# 3. Test "einzel": +61 und K1 = 5
t.text_bin('12675.213000.200.53,025.5,7.5-14.52147483647.5.512 9.5-1 6.5-.5-2147483647.5:57./', 'einzel.txt', 'einzel.bin')
t.schreibe('bst2_2_einzel.test', kopf('Einzelzahlen', '+61 ueber die Ansprungzelle 7573 (Ergebnis im AC), dann K1 = 5 ueber die Anschlusszelle 0205 '
                                       '(Ergebnis auf HLA 3000 + RA)', t.w('einzel.bin')) + [
    zelle('1000', '4600', '030', '030 04600 ; Kanal 1 (Leser 1) anwählen'),
    zelle('1001', '1200', '211', '211 1200 ; AC := Aufruf 025 7573 (Konstante; die Ansprungzelle enthält den Sprung 000 HLA+einspr61 und wird mit 025 aufgerufen)'),
    zelle('1002', '1003', '240', '240 1003 ; als Aufruf nach 1003 (wie ein Externbefehl +61 im Programm)'),
    zelle('1003', '0000', '000', '(von 1002 mit dem Aufruf +61 überschrieben) ; liest 12675., Rückkehr nach 1004'),
    zelle('1004', '1100', '240', '240 1100 ; Ergebnis +61 speichern'),
    zelle('1005', '0263', '025', '025 0263 ; B 1.1: 213000. 200. und K1 = 5 ueber die Anschlusszelle, Ende mit /'),
    zelle('1006', '0000', '020', '020 0 ; Stopp'),
    zelle('1200', '7573', '025', 'Konstante: Aufruf 025 7573 (Ansprungzelle +61)'),
    zelle('3011', '7777', '777', VORBELEGUNG),
    '', 'Prüfungen:', 'BZ=1007 US=1',
    '1100: 00000061406   # +61: 12675. = 2 * 12675 = 25350',
    '3000: 00000013642   # K1 = 5: 3,025. (Komma nach der 1. Ziffer ueberlesen) = 6050',
    '3001: 00000000016   # K1 = 5: ,7. (Komma vor der 1. Ziffer ueberlesen) = 14',
    '3002: 77777777744   # K1 = 5: -14. = 2^33 - 28',
    '3003: 37777777776   # K1 = 5: 2147483647. = 2^32 - 2',
    '3004: 00000000000   # K1 = 5: Punkt allein = 0',
    '3005: 00000000022   # K1 = 5: 12 ZR 9. (ZR loescht die Zahl) = 18',
    '3006: 00000000014   # K1 = 5: -1 ZR 6. (ZR loescht auch das Minus) = 12',
    '3007: 00000000000   # K1 = 5: -. (Minus und Punkt) = 0',
    '3010: 40000000002   # K1 = 5: -2147483647. = 2^33 - (2^32 - 2) = 2^32 + 2',
    "3011: 00000000000   # K1 = 5: ':' als 1. Zeichen (Satzende ohne Wort-Daten, kein Satz) wirkt wie der Punkt = 0 (Marke ueberschrieben)",
    '3012: 00000000016   # K1 = 5: 7. = 14 (lueckenlos nach der 0)'])
lauf('einzel')

# 4. Test "satz9": K1 = 9, vier Saetze, dazwischen K1 = 0 (Wort speichern)
t.text_bin('213000.200.95.-3.12,5.:00123.', 's9_a.txt', 's9_a.bin')
t.text_bin('97. 8.,9.\n00124.', 's9_b.txt', 's9_b.bin')
t.text_bin('9-1.2.', 's9_c.txt', 's9_c.bin')
t.text_bin('00125.977.:00126./', 's9_d.txt', 's9_d.bin')
bm(t.w('s9_bm.bin'))
t.cat(t.w('satz9.bin'), t.w('s9_a.bin'), t.w('s9_b.bin'), t.w('s9_c.bin'), t.w('s9_bm.bin'), t.w('s9_d.bin'))
t.schreibe('bst2_2_satz9.test', kopf('Satz K1 = 9', 'vier Saetze mit Satzende :, SM, BM und einer einzelnen Zahl, dazwischen K1 = 0; Ablage auf HLA 3000 + RA, '
                                      'RA und PS danach richtig', t.w('satz9.bin')) + [
    zelle('1000', '4600', '030', '030 04600 ; Kanal 1 (Leser 1) anwählen'),
    zelle('1001', '0263', '025', '025 0263 ; B 1.1: alles Weitere liest B 1.1, Ende mit /'),
    STOPP1002,
    '', 'Prüfungen:', 'BZ=1003 US=1',
    '3000: 00000000012   # Satz A: 5. = 10',
    '3001: 77777777772   # Satz A: -3. = 2^33 - 6',
    '3002: 00000000372   # Satz A: 12,5. = 250 (letztes Wort, von B 1.1 gespeichert)',
    '3003: 00000000123   # K1 = 0 nach Satz A: lueckenlos auf 3003',
    '3004: 00000000016   # Satz B: 7. = 14',
    '3005: 00000000020   # Satz B: ZR zwischen den Zahlen, 8. = 16',
    '3006: 00000000022   # Satz B: Komma zwischen den Zahlen, 9. = 18 (Satzende SM)',
    '3007: 00000000124   # K1 = 0 nach Satz B',
    '3010: 77777777776   # Satz C: -1. = 2^33 - 2',
    '3011: 00000000004   # Satz C: 2. = 4 (Satzende BM)',
    '3012: 00000000125   # K1 = 0 nach Satz C',
    '3013: 00000000232   # Satz D: 77. = 154 (Satz aus einer Zahl)',
    '3014: 00000000126   # K1 = 0 nach Satz D',
    '%s: 00000015000   # RA = 13 Worte * 01000' % RAZ,
    '%s: 00003015240   # PS = 240 auf 3015 (naechstes Wort)' % PSZ,
    '%s: 00003000240   # LAC = LA1 + 0240 unveraendert' % LACZ])
lauf('satz9')

# 5. Test "satz65": +65, R4 = 7745 = 240 3100; Satz 5. [ZR] -3. , 12,5. [ZR] , :
t.text_bin('5. -3.,12,5. ,:', 's65.txt', 's65.bin')
t.schreibe('bst2_2_satz65.test', kopf('Satz +65', 'Leitadresse in R4 (7745) = 240 3100; Ansprungzelle 7565; jede Zahl wird gespeichert, auch die letzte, '
                                      'R4 danach = 240 3103', t.w('s65.bin')) + [
    zelle('1000', '4600', '030', '030 04600 ; Kanal 1 (Leser 1) anwählen'),
    zelle('1001', '1200', '211', '211 1200 ; AC := Transportbefehl 240 3100'),
    zelle('1002', '7745', '240', '240 7745 ; R4 := Transportbefehl'),
    zelle('1003', '1201', '211', '211 1201 ; AC := Aufruf 025 7565 (Konstante; die Ansprungzelle enthält den Sprung 000 HLA+einspr65 und wird mit 025 aufgerufen)'),
    zelle('1004', '1005', '240', '240 1005 ; als Aufruf nach 1005 (wie ein Externbefehl +65 im Programm)'),
    zelle('1005', '0000', '000', '(von 1004 mit dem Aufruf +65 überschrieben) ; liest den Satz, Rückkehr nach 1006'),
    zelle('1006', '1100', '240', '240 1100 ; AC (letzte Zahl) speichern'),
    zelle('1007', '7745', '211', '211 7745 ; AC := R4'),
    zelle('1010', '1101', '240', '240 1101 ; R4 nach dem Satz speichern'),
    zelle('1011', '0000', '020', '020 0 ; Stopp'),
    zelle('1200', '3100', '240', 'Konstante: Befehl 240 3100'),
    zelle('1201', '7565', '025', 'Konstante: Aufruf 025 7565 (Ansprungzelle +65)'),
    '', 'Prüfungen:', 'BZ=1012 US=1',
    '3100: 00000000012   # 5. = 10',
    '3101: 77777777772   # -3. = 2^33 - 6 (ZR und Komma zwischen den Zahlen)',
    '3102: 00000000372   # 12,5. = 250 (auch die letzte Zahl wird gespeichert)',
    '1100: 00000000372   # im AC: letzte Zahl',
    '1101: 00003103240   # R4 = 240 3103 (naechste Zielzelle)'])
lauf('satz65')

# 6. Test "satz9b": Satzende als 1. Zeichen einer Zahl (ohne Wort-Daten), HLA 3000, acht Saetze, dazwischen K1 = 0
t.text_bin('213000.200.95. 6. 7 :00127.9-1. 7 ', 's9b_a.txt', 's9b_a.bin')
t.text_bin('\n', 's9b_sm.txt', 's9b_sm.bin')
t.text_bin('00130.93. 4. 8 ', 's9b_b.txt', 's9b_b.bin')
t.text_bin('00131.95. . 6.:00132.95. :00133.9:00134.97 :00135.5:00136./', 's9b_c.txt', 's9b_c.bin')
bm(t.w('s9b_bm.bin'))
t.cat(t.w('satz9b.bin'), t.w('s9b_a.bin'), t.w('s9b_sm.bin'), t.w('s9b_b.bin'), t.w('s9b_bm.bin'), t.w('s9b_c.bin'))
z = kopf('Satz K1 = 9', "Satzende als 1. Zeichen einer Zahl ohne Wort-Daten (nach ZR, Punkt, leerer Satz) und K1 = 5 mit ':' als 1. Zeichen danach",
         t.w('satz9b.bin'))
z[1] = z[1].replace('Satz K1 = 9: Satzende', 'Satz K1 = 9, Satzende')    # Wortlaut der .sh (Komma statt Doppelpunkt)
z += [zelle('1000', '4600', '030', '030 04600 ; Kanal 1 (Leser 1) anwählen'),
      zelle('1001', '0263', '025', '025 0263 ; B 1.1: alles Weitere liest B 1.1, Ende mit /'),
      STOPP1002]
z += [zelle(a, '7777', '777', VORBELEGUNG) for a in ('3011', '3016', '3020', '3022')]
z += ['', 'Prüfungen:', 'BZ=1003 US=1',
      '3000: 00000000012   # Satz E: 5. = 10',
      "3001: 00000000014   # Satz E: 6. = 12 (letzte Zahl, von B 1.1 gespeichert); die 7 vor ZR und ':' entfaellt",
      '3002: 00000000127   # K1 = 0 nach Satz E',
      '3003: 77777777776   # Satz F: -1. = 2^33 - 2 (letzte Zahl); die 7 vor ZR und SM entfaellt',
      '3004: 00000000130   # K1 = 0 nach Satz F',
      '3005: 00000000006   # Satz G: 3. = 6',
      '3006: 00000000010   # Satz G: 4. = 8 (letzte Zahl); die 8 vor ZR und BM entfaellt',
      '3007: 00000000131   # K1 = 0 nach Satz G',
      '3010: 00000000012   # Satz H: 5. = 10',
      '3011: 00000000000   # Satz H: Punkt als 1. Zeichen einer weiteren Zahl = 0 (Marke ueberschrieben)',
      '3012: 00000000014   # Satz H: 6. = 12 (letzte Zahl)',
      '3013: 00000000132   # K1 = 0 nach Satz H',
      '3014: 00000000012   # Satz I: 5. = 10; ZR vor dem Satzende ist ueberlesen',
      '3015: 00000000133   # K1 = 0 nach Satz I',
      '3016: 00000000000   # Satz J: Satz ganz ohne Zahl liefert 0, B 1.1 speichert sie (Marke ueberschrieben)',
      '3017: 00000000134   # K1 = 0 nach Satz J',
      "3020: 00000000000   # Satz J2: 7 ZR ':' in der ersten Zahl, die 7 entfaellt, Satz ohne Zahl = 0 (Marke ueberschrieben)",
      '3021: 00000000135   # K1 = 0 nach Satz J2',
      "3022: 00000000000   # K1 = 5 nach den Saetzen: ':' als 1. Zeichen = 0 (Marke ueberschrieben; smod steht wieder auf 000 fk_vz)",
      '3023: 00000000136   # K1 = 0 nach K1 = 5',
      '%s: 00000024000   # RA = 20 Worte * 01000' % RAZ,
      '%s: 00003024240   # PS = 240 auf 3024 (naechstes Wort)' % PSZ,
      '%s: 00003000240   # LAC = LA1 + 0240 unveraendert' % LACZ]
t.schreibe('bst2_2_satz9b.test', z)
lauf('satz9b')

# 7. Test "satz65b": +65 zweimal hintereinander, R4 = 240 3200; erster Satz 5. 6. 7 ZR :, zweiter Satz nur ':'
t.text_bin('5. 6. 7 ::', 's65b.txt', 's65b.bin')
t.schreibe('bst2_2_satz65b.test', kopf('Satz +65 zweimal', 'Satzende nach ZR in der neu begonnenen Zahl, dann ein Satz ohne Zahl (speichert 0); '
                                       'R4 danach = 240 3203', t.w('s65b.bin')) + [
    zelle('1000', '4600', '030', '030 04600 ; Kanal 1 (Leser 1) anwählen'),
    zelle('1001', '1200', '211', '211 1200 ; AC := Transportbefehl 240 3200'),
    zelle('1002', '7745', '240', '240 7745 ; R4 := Transportbefehl'),
    zelle('1003', '1201', '211', '211 1201 ; AC := Aufruf 025 7565 (Konstante; die Ansprungzelle enthält den Sprung 000 HLA+einspr65 und wird mit 025 aufgerufen)'),
    zelle('1004', '1005', '240', '240 1005 ; als Aufruf nach 1005'),
    zelle('1005', '0000', '000', "(von 1004 mit dem Aufruf +65 überschrieben) ; liest 5. 6. 7 ZR :, Rückkehr nach 1006"),
    zelle('1006', '1100', '240', '240 1100 ; AC (letzte Zahl des 1. Satzes) speichern'),
    zelle('1007', '1201', '211', '211 1201 ; AC := Aufruf 025 7565 (Konstante)'),
    zelle('1010', '1011', '240', '240 1011 ; als Aufruf nach 1011'),
    zelle('1011', '0000', '000', "(von 1010 mit dem Aufruf +65 überschrieben) ; liest ':' (Satz ohne Zahl), Rückkehr nach 1012"),
    zelle('1012', '1101', '240', '240 1101 ; AC (0) speichern'),
    zelle('1013', '7745', '211', '211 7745 ; AC := R4'),
    zelle('1014', '1102', '240', '240 1102 ; R4 nach beiden Saetzen speichern'),
    zelle('1015', '0000', '020', '020 0 ; Stopp'),
    zelle('1200', '3200', '240', 'Konstante: Befehl 240 3200'),
    zelle('1201', '7565', '025', 'Konstante: Aufruf 025 7565 (Ansprungzelle +65)'),
    zelle('1101', '7777', '777', VORBELEGUNG),
    zelle('3202', '7777', '777', VORBELEGUNG),
    '', 'Prüfungen:', 'BZ=1016 US=1',
    '3200: 00000000012   # 1. Satz: 5. = 10',
    "3201: 00000000014   # 1. Satz: 6. = 12 (auch die letzte Zahl wird gespeichert); die 7 vor ZR und ':' entfaellt",
    '3202: 00000000000   # 2. Satz ohne Zahl speichert 0 (Marke ueberschrieben)',
    '1100: 00000000014   # AC nach dem 1. Satz: letzte Zahl',
    '1101: 00000000000   # AC nach dem 2. Satz: 0 (Marke ueberschrieben)',
    '1102: 00003203240   # R4 = 240 3203 (naechste Zielzelle)'])
lauf('satz65b')

# Hinweis Bahnsperre (Festlegung 06.12.2026: Betrieb unter 111111); kein Fehler
bp = t.basp_hinweis(obj, '0400', '-', 'BETRIEB=110272025.', 'BZ1=0041', 'BZ=0041')
if bp is not None:
    t.meld('Hinweis Bahnsperre (HLA 0400, Betrieb 111111; kein Fehler): %s ' % bp)

if t.fehler == 0:
    t.meld('alles in Ordnung (Laden, Vergleich mit der Assemblerliste, Einzelzahlen, Satz K1 = 9, Satz +65, Satzende als 1. Zeichen)')
    t.ende(0)
t.meld('FEHLER (Arbeitsdateien: B22_ARBEIT=<Ordner> setzen und neu starten, um sie zu behalten)')
t.ende(1)
