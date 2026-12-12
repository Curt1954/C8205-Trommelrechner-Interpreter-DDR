#!/usr/bin/env python3
"""bst2_2_nach_b25_satztest.py - Version 0.01-001 - Ladereihenfolge- und Satztest B 2.5 -> B 2.2, Python-Gegenstueck zu bst2_2_nach_b25_satztest.sh
(Windows-Aufruf ueber bst2_2_nach_b25_satztest.bat). Ablauf, Sollwerte und Meldungen wie in der .sh; die Hilfen stehen in testscripte/bst_testhilfe.py.
Aufruf (von ueberall):  python3 Assembler/BIS-Bausteine/Bst2.2/bst2_2_nach_b25_satztest.py
  B22B25_ARBEIT=<Ordner>  behaelt Trommeln, Baender und Testdateien in diesem Ordner (sonst temporaerer Ordner, am Ende geloescht)
Rueckgabecode: 0 alles in Ordnung, 1 eine Pruefung ist fehlgeschlagen, 3 Umgebungsfehler.
Zweck: B 2.2 wird NACH B 2.5 geladen (Regel des Inhabers), und der Satz (K1 = 9) liest 10 Zahlen auf einen freien Speicherbereich (04000).
Ablauf: 0. B 2.2 assemblieren (nur fuer die Symbole), Ablage vergleichen; 1. MP-Trommel; 2. Test laden25; 3. Test laden22 und Zellenvergleich;
4. Test satz (Sollwerte unabhaengig vom Baustein aus den Zahlen gerechnet: dwf = 2 * Z, 2^33 - 2 * |Z|)."""
import os
import re
import sys
import time

ORT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(ORT, '..', '..', '..', 'testscripte'))
from bst_testhilfe import Test, pfad  # noqa: E402

HLA = '2000'                                   # Hauptleitadresse von B 2.2, Vielfaches von 0100 (oktal)
ZIEL = '4000'                                  # Ablage der Satzzahlen (oktal), freier Bereich
START = time.time()
t = Test('bst2_2_nach_b25_satztest', 'B22B25_ARBEIT')
zelle = t.zelle
MPTROMMEL = pfad('Trommel', 'Trommelvorlagen', 'MP.txt')
MPASM = pfad('Assembler', 'Claude', 'BIS-Minimalprogramm', 'BIS-Minimalprogramm.asm')
ABL = pfad('Lochstreifen', 'im_BIS-Format', 'BIS-Bausteine')
c82 = pfad('Assembler', '_Windows', 'c82ass.exe') if os.name == 'nt' else pfad('Assembler', '_Linux', 'c82ass')
t.pruefe_dateien(['c8205_interp.py', c82, pfad('Hilfsprogramme', 'c8205_lochstreifen_umwandlung.py'), MPTROMMEL, MPASM,
                  pfad(ABL, 'bst2_5.obj'), pfad(ABL, 'bst2_2.obj'), os.path.join(ORT, 'bst2_2.asm')])

stopp = lambda a: '0000%04o020' % int(a, 8)                      # Stoppwort einer Zelle: 020 <eigene Adresse>
dwf = lambda z: '%011o' % ((2 * z + (1 << 33)) % (1 << 33))      # dwf: Wort = 2 * Z, negativ im Zweierkomplement ueber 33 Bit


def kopf(name, text, band):
    return ['Trommeldatei:', '#DOK-0001 B 2.2 nach B 2.5, %s: %s' % (name, text), '#PROT STUFE=2', '#TROMMEL=KEEP', '#STARTE 1000', '--leser1 %s' % band]


def starter():
    return [zelle('1000', '4600', '030', '030 04600 ; Kanal 1 (Leser 1) anwählen (Starter, gehört nicht zu den Bausteinen)'),
            zelle('1001', '0263', '025', '025 0263 ; B 1.1: alles Weitere liest B 1.1 vom Band'),
            zelle('1002', '0000', '020', '020 0 ; Stopp (beim Laden wird er nicht erreicht: das Laden hält vorher im Stopp sx)')]


def lauf(name):
    t.lauf(name, 'b22b25_%s.test' % name, zusatz=lambda: ', %d s seit Start' % int(time.time() - START))


# 0. B 2.2 assemblieren (Kopie, nur fuer die Symbole) und Ablage vergleichen
t.assembliere(ORT, 'bst2_2', pfad(ABL, 'bst2_2.obj'))
sym = t.symbole('bst2_2', ['einspr61', 'einspr65', 'einspr_k5', 'einspr_k9'])
sprung = lambda n: t.sprung(HLA, sym[n])


def mp_lage(name):
    with open(MPASM, encoding='utf-8', errors='replace') as f:
        for z in f:
            m = re.match(r'^%s: *abs *0*([0-7]*)' % name, z)
            if m and m.group(1):
                return m.group(1)
    t.meld('Lage von %s im Minimalprogramm nicht gefunden' % name)
    t.ende(3)


RAZ, LA1Z, PSZ, LACZ = (mp_lage(n) for n in ('RA', 'LA1', 'PS', 'LAC'))

# 1. Ausgangspunkt: die MP-Trommel
t.kopie(MPTROMMEL, t.w('trommel.txt'))
t.kopie(MPTROMMEL, t.w('trommel_mp.txt'))
t.meld('Ausgangspunkt: %s (KEP + BIS-Minimalprogramm)' % MPTROMMEL)

# 2. B 2.5 laden (Band = bst2_5.obj, enthaelt 210000. und den Sofortbefehl fuer init_25)
t.kopie(pfad(ABL, 'bst2_5.obj'), t.w('band_b25.bin'))
z = kopf('laden25', 'Band bst2_5.obj (210000., Baustein, Start von init_25); das Laden endet im Stopp sx', t.w('band_b25.bin'))
z += starter() + ['', 'Prüfungen:', 'BZ=0041 US=1   # init_25 kehrt nach PX1 (000 sx) zurück: Stopp sx (Zelle 0040), BZ = sx + 1']
for o in '7540 7565 7573 7577 0403 0410 0430 0437'.split():
    z.append('%s: %s   # B 2.5: Stopp 020 %s (Ansprung- bzw. Anschlusszelle noch ohne Baustein)' % (o, stopp(o), o))
t.schreibe('b22b25_laden25.test', z)
lauf('laden25')
t.kopie(t.w('trommel.txt'), t.w('trommel_b25.txt'))

# 3. B 2.2 laden (Band 212000. + bst2_2.obj) auf die Trommel mit B 2.5
t.text_bin('21%s.' % HLA, 'vorspann.txt', 'vorspann.bin')
t.cat(t.w('band_b22.bin'), t.w('vorspann.bin'), pfad(ABL, 'bst2_2.obj'))
z = kopf('laden22', 'Band 21%s. plus bst2_2.obj (Hauptleitadresse %s) nach B 2.5; das Laden endet im Stopp sx' % (HLA, HLA), t.w('band_b22.bin'))
z += starter() + ['', 'Prüfungen:',
                  'BZ=0041 US=1   # init_22 kehrt mit 000 rs nach PX1 (000 sx) zurück: Stopp sx',
                  '0205: %s   # Anschlusszelle K1 = 5: 000 HLA+einspr_k5 (unbedingter Sprung; B 1.1 ruft sie mit 025 0205 auf)' % sprung('einspr_k5'),
                  '0211: %s   # Anschlusszelle K1 = 9: 000 HLA+einspr_k9 (unbedingter Sprung; B 1.1 ruft sie mit 025 0211 auf)' % sprung('einspr_k9'),
                  '7573: %s   # Ansprungzelle +61: 000 HLA+einspr61 (unbedingter Sprung; B 1.1 ruft sie mit 025 7573 auf)' % sprung('einspr61'),
                  '7565: %s   # Ansprungzelle +65: 000 HLA+einspr65 (unbedingter Sprung; B 1.1 ruft sie mit 025 7565 auf)' % sprung('einspr65')]
for o in '7540 7577 0403 0410 0430 0437'.split():
    z.append('%s: %s   # B 2.5 bleibt: Stopp 020 %s' % (o, stopp(o), o))
t.schreibe('b22b25_laden22.test', z)
lauf('laden22')
t.kopie(t.w('trommel.txt'), t.w('trommel_b22.txt'))

# Zusatzpruefung: B-2.2-Zellen gegen die Assemblerliste; gegenueber der Trommel mit B 2.5 darf sich sonst nichts geaendert haben
if t.vergleich(t.w('asm', 'bst2_2.dmp'), t.w('trommel_b25.txt'), t.w('trommel_b22.txt'), HLA,
               {0o205, 0o211, 0o7573, 0o7565, 0o1000, 0o1001, 0o1002, 0o313}, bereich=0o1000,
               fremdtext='ausserhalb von B 2.2 geaendert', endtext=' (B 2.5 unversehrt)') != 0:
    t.fehler = 1

# 4. Test "satz": LA1 := 04000, K1 = 9 mit 10 Zahlen
ZAHLEN = [1, 12, 123, 1234, 12345, -123456, 31415, 2147483647, -2147483647, 1234567890]
TEXTE = ['1.', '12.', ',123.', ' 1234.', '12345.', '-123456.', '3,1415.', '2147483647.', '-2147483647.', '1234567890.']   # Komma und ZR werden ueberlesen
BANDTEXT = '21%s.9' % ZIEL + ''.join(TEXTE) + ':/'
t.text_bin(BANDTEXT, 'satz.txt', 'satz.bin')
t.kopie(t.w('trommel_b22.txt'), t.w('trommel.txt'))
z = kopf('satz', 'Band %s : LA1 := 0%s, K1 = 9 mit 10 Zahlen, Satzende :, Ablage ab 0%s im dwf-Format' % (BANDTEXT, ZIEL, ZIEL), t.w('satz.bin'))
z += starter() + ['', 'Prüfungen:', 'BZ=1003 US=1   # B 1.1 endet bei / im Stopp 1002']
for i in range(10):
    a = '%04o' % (int(ZIEL, 8) + i)
    z.append('%s: %s   # Zahl %d: %s = %d, dwf = 2 * Z (negativ: 2^33 - 2 * |Z|)%s'
             % (a, dwf(ZAHLEN[i]), i + 1, TEXTE[i], ZAHLEN[i], ' (letzte Zahl des Satzes, von B 1.1 gespeichert)' if i == 9 else ''))
z += ['%04o: 00000000000   # hinter der 10. Zahl nichts geschrieben (Zelle war 0)' % (int(ZIEL, 8) + 10),
      '%04o: 00000000000   # vor der 1. Zahl nichts geschrieben (Zelle war 0)' % (int(ZIEL, 8) - 1),
      '%s: 0000%04o000   # LA1 = 0%s * 01000' % (LA1Z, int(ZIEL, 8), ZIEL),
      '%s: %011o   # RA = 10 Worte * 01000 (B 2.2 setzt RA nach dem Satz)' % (RAZ, 10 * 0o1000),
      '%s: 0000%04o240   # PS = 240 auf das nächste Wort' % (PSZ, int(ZIEL, 8) + 10),
      '%s: 0000%04o240   # LAC = LA1 + 0240 unverändert' % (LACZ, int(ZIEL, 8))]
t.schreibe('b22b25_satz.test', z)
lauf('satz')

if t.fehler == 0:
    t.meld('ALLES IN ORDNUNG (%d s)' % int(time.time() - START))
    t.ende(0)
t.meld('FEHLER (siehe oben)')
t.ende(1)
