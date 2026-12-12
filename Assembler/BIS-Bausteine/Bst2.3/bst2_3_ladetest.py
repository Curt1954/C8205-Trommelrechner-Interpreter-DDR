#!/usr/bin/env python3
"""bst2_3_ladetest.py - Version 0.01-001 - Lade- und Betriebstest des BIS-Bausteins B 2.3 (bst2_3.asm), Python-Gegenstueck zu bst2_3_ladetest.sh
(Windows-Aufruf ueber bst2_3_ladetest.bat). Ablauf, Sollwerte und Meldungen wie in der .sh; die Hilfen stehen in testscripte/bst_testhilfe.py.
Aufruf (von ueberall):  python3 Assembler/BIS-Bausteine/Bst2.3/bst2_3_ladetest.py
  B23_ARBEIT=<Ordner>  behaelt Trommeln, Baender und Testdateien in diesem Ordner (sonst temporaerer Ordner, am Ende geloescht)
Rueckgabecode: 0 alles in Ordnung, 1 eine Pruefung ist fehlgeschlagen, 3 Umgebungsfehler.
Ablauf: 0. assemblieren und .obj mit der Ablage vergleichen; 1. Test laden (Minimalprogramm, Band 212000. + bst2_3.obj, Stopp sx, Anschluss-
und Ansprungzellen); 2. Zellen gegen die Assemblerliste (.dmp); 3. Test betrieb (+62, +63 ueber die Ansprungzellen, K1 = 6 und 7 ueber B 1.1)."""
import os
import sys

ORT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(ORT, '..', '..', '..', 'testscripte'))
from bst_testhilfe import Test, pfad  # noqa: E402

HLA = '2000'                                   # Hauptleitadresse, Vielfaches von 0100 (oktal)
t = Test('bst2_3_ladetest', 'B23_ARBEIT')
zelle = t.zelle

if os.name == 'nt':
    benoetigt = [pfad('Assembler', '_Windows', 'c82ass.exe'), pfad('testscripte', 'bis_ueber_kep_laden.bat')]
else:
    benoetigt = [pfad('Assembler', '_Linux', 'c82ass'), pfad('testscripte', 'bis_ueber_kep_laden.sh')]
t.pruefe_dateien(['c8205_interp.py', pfad('Hilfsprogramme', 'c8205_lochstreifen_umwandlung.py'),
                  pfad('testscripte', 'erzeuge_leere_trommel.py'), pfad('Tests', 'BIS-laden_ueber_KEP.test'),
                  os.path.join(ORT, 'bst2_3.asm')] + benoetigt)

# 0. Assemblieren (Kopie) und Ablage vergleichen
ABLAGE = pfad('Lochstreifen', 'im_BIS-Format', 'BIS-Bausteine', 'bst2_3.obj')
obj = t.assembliere(ORT, 'bst2_3', ABLAGE)
sym = t.symbole('bst2_3', ['einspr62', 'einspr63', 'einspr_k6', 'einspr_k7', 'init_23'])
sprung = lambda n: t.sprung(HLA, sym[n])       # Wort "000 HLA+Einsprung" (Inhalt der Anschlusszellen K1)

# 1. Trommel mit BIS-Minimalprogramm, Band 212000. + bst2_3.obj, Test "laden"
t.minimal_trommel()
t.text_bin('21%s.' % HLA, 'vorspann.txt', 'vorspann.bin')
t.cat(t.w('band_laden.bin'), t.w('vorspann.bin'), obj)
t.schreibe('bst2_3_laden.test', [
    'Trommeldatei:',
    '#DOK-0001 B 2.3 Laden: Trommel = BIS-Minimalprogramm; Band 21%s. plus bst2_3.obj (Hauptleitadresse %s); das Laden endet im Stopp sx '
    'des BIS-Minimalprogramms (Start des Hilfscodes mit 025)' % (HLA, HLA),
    '#PROT STUFE=2',
    '#TROMMEL=KEEP',
    '#STARTE 1000',
    '--leser1 %s' % t.w('band_laden.bin'),
    zelle('1000', '4600', '030', '030 04600 ; Kanal 1 (Leser 1) anwählen (Starter, gehört nicht zum Baustein)'),
    zelle('1001', '0263', '025', '025 0263 ; B 1.1: Band laden'),
    zelle('1002', '0000', '020', '020 0 ; Stopp (wird nicht erreicht: das Laden hält vorher im Stopp sx)'),
    '',
    'Prüfungen:',
    'BZ=0041 US=1   # init_23 (Aufruf 11 init_23 025) kehrt mit 000 rs nach PX1 (000 sx) zurueck: Stopp sx (Zelle 0040), BZ = sx + 1; '
    'das / am Bandende wird nicht gelesen',
    '0206: %s   # Anschlusszelle K1 = 6: 000 HLA+einspr_k6 (unbedingter Sprung; B 1.1 ruft sie mit 025 0206 auf)' % sprung('einspr_k6'),
    '0207: %s   # Anschlusszelle K1 = 7: 000 HLA+einspr_k7 (unbedingter Sprung; B 1.1 ruft sie mit 025 0207 auf)' % sprung('einspr_k7'),
    '7570: %s   # Ansprungzelle +62: 000 HLA+einspr62 (unbedingter Sprung; aufgerufen mit 025 7570)' % sprung('einspr62'),
    '7571: %s   # Ansprungzelle +63: 000 HLA+einspr63 (unbedingter Sprung; aufgerufen mit 025 7571)' % sprung('einspr63'),
])
t.lauf('laden', 'bst2_3_laden.test')

# 2. Zusatzpruefung: geladene Zellen gegen die Assemblerliste, Rest der Trommel unveraendert
# erlaubt: Arbeitszellen rs, t, neg (nur reserviert), Anschlusszellen 0206, 0207, 7570, 7571, Starterzellen 1000 bis 1002, Ausfuehrungszelle ae_ex (0313)
hla = int(HLA, 8)
if t.vergleich(t.w('asm', 'bst2_3.dmp'), t.w('trommel_minimal.txt'), t.w('trommel.txt'), HLA,
               {hla + 0o41, hla + 0o42, hla + 0o43, 0o206, 0o207, 0o7570, 0o7571, 0o1000, 0o1001, 0o1002, 0o313}) != 0:
    t.fehler = 1

# 3. Test "betrieb": +62 und +63 ueber die Ansprungzellen, dann K1 = 6 und 7 ueber B 1.1
# Band: 65437100. (+62), -355. (+63), 213000. (HLA 3000), 200. (RA := 0), 6 12345678., 7 -12345678., 6 65437100., 7 99999999.,
#       7 . (Punkt allein), 6 . (Punkt allein), 7 -5., 6 1234567., Ende /
t.text_bin('65437100.-355.213000.200.612345678.7-12345678.665437100.799999999.7.6.7-5.61234567./', 'betrieb.txt', 'betrieb.bin')
t.schreibe('bst2_3_betrieb.test', [
    'Trommeldatei:',
    '#DOK-0001 B 2.3 Betrieb: Trommel mit geladenem Baustein (Leitadresse %s); Starter ruft +62 und +63 über die Ansprungzellen 7570 und 7571, '
    'dann B 1.1 mit K1 = 6 und 7 über die Anschlusszellen 0206 und 0207' % HLA,
    '#PROT STUFE=2',
    '#TROMMEL=KEEP',
    '#STARTE 1000',
    '--leser1 %s' % t.w('betrieb.bin'),
    zelle('1000', '4600', '030', '030 04600 ; Kanal 1 (Leser 1) anwählen'),
    zelle('1001', '1200', '211', '211 1200 ; AC := Aufruf 025 7570 (Konstante; die Ansprungzelle enthält den Sprung 000 HLA+einspr62 und wird mit 025 aufgerufen)'),
    zelle('1002', '1005', '240', '240 1005 ; als Aufruf nach 1005 (wie ein Externbefehl +62 im Programm)'),
    zelle('1003', '1201', '211', '211 1201 ; AC := Aufruf 025 7571 (Konstante; die Ansprungzelle enthält den Sprung 000 HLA+einspr63 und wird mit 025 aufgerufen)'),
    zelle('1004', '1007', '240', '240 1007 ; als Aufruf nach 1007 (wie ein Externbefehl +63 im Programm)'),
    zelle('1005', '0000', '000', '(von 1002 mit dem Aufruf +62 überschrieben) ; liest 65437100. als Tetraden, Rückkehr nach 1006'),
    zelle('1006', '1100', '240', '240 1100 ; Ergebnis +62 speichern'),
    zelle('1007', '0000', '000', '(von 1004 mit dem Aufruf +63 überschrieben) ; liest -355. als Fk8, Rückkehr nach 1010'),
    zelle('1010', '1101', '240', '240 1101 ; Ergebnis +63 speichern'),
    zelle('1011', '0263', '025', '025 0263 ; B 1.1: 213000. 200. und K1 = 6, 7 über die Anschlusszellen, Ende mit /'),
    zelle('1012', '0000', '020', '020 0 ; Stopp'),
    zelle('1200', '7570', '025', 'Konstante: Aufruf 025 7570 (Ansprungzelle +62)'),
    zelle('1201', '7571', '025', 'Konstante: Aufruf 025 7571 (Ansprungzelle +63)'),
    '',
    'Prüfungen:',
    'BZ=1013 US=1',
    '1100: 14520670400   # +62: 65437100. Tetraden = 0x65437100',
    '1101: 77777777235   # +63: -355. Fk8 = 2^33 - 355',
    '3000: 02215053170   # K1 = 6: 12345678. Tetraden = 0x12345678',
    '3001: 77720717262   # K1 = 7: -12345678. Fk8',
    '3002: 14520670400   # K1 = 6: 65437100. Tetraden',
    '3003: 00575360377   # K1 = 7: 99999999. Fk8',
    '3004: 00000000000   # K1 = 7: Punkt allein = 0',
    '3005: 00000000000   # K1 = 6: Punkt allein = 0',
    '3006: 77777777773   # K1 = 7: -5. Fk8',
    '3007: 00110642547   # K1 = 6: 1234567. (7 Ziffern) Tetraden = 0x1234567',
])
t.lauf('betrieb', 'bst2_3_betrieb.test')

# Hinweis Bahnsperre (Festlegung 06.12.2026: Betrieb unter 111111); kein Fehler
bp = t.basp_hinweis(obj, '0400', '-', 'BETRIEB=110341025.', 'BZ1=0041', 'BZ=0041')
if bp is not None:
    t.meld('Hinweis Bahnsperre (HLA 0400, Betrieb 111111; kein Fehler): %s ' % bp)

if t.fehler == 0:
    t.meld('alles in Ordnung (Laden, Vergleich mit der Assemblerliste, Betrieb)')
    t.ende(0)
t.meld('FEHLER (Arbeitsdateien: B23_ARBEIT=<Ordner> setzen und neu starten, um sie zu behalten)')
t.ende(1)
