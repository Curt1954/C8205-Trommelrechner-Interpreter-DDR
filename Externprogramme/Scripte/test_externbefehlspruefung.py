#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Tests der Externbefehlspruefung (Version 0.01-012).

Aufruf: python3 Externprogramme/Scripte/test_externbefehlspruefung.py   (Rueckgabecode 0 = alle wahr)
Prueft: Beispiel der Beschreibung (Abschnitt 9), jedes Kennzeichen (gueltig/ungueltig), Zeilennummer-
Warnung, Antworten des Inhabers (je Parameterbuchstabe ein 4-Bit-Feld = eine Ziffer), Rueckgabecodes, Loeschen
der alten .obj, Vergleich der Kodierung mit einer vom Assembler c82ass erzeugten .obj.
"""
import os
import shutil
import sys
import tempfile
import unittest

HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HIER)
import externbefehlspruefung as E  # noqa: E402


def lauf(*zeilen):
    return E.verarbeite(list(zeilen))


def fehler(erg):
    return [m for m in erg.meldungen if m.art == 'Fehler']


def warn(erg):
    return [m for m in erg.meldungen if m.art == 'Warnung']


def band(*zeilen):
    erg = lauf(*zeilen)
    assert not fehler(erg), [str(m) for m in erg.meldungen]
    return E.band_text(erg)


class Beispiel(unittest.TestCase):
    def test_beispiel_abschnitt_9(self):
        pfad = os.path.join(HIER, '..', 'Projekte', 'beispiel', 'beispiel.ext')
        with open(pfad, encoding='utf-8') as f:
            erg = E.verarbeite(f.read().split('\n')[:-1])
        self.assertEqual(erg.meldungen, [])
        self.assertEqual(E.band_text(erg),
                         '+71.+51.+01.+72.+73.+31.+71.+41.010001000.3-12,5.412345678.-3.5100.0./')

    def test_lochbilder(self):
        obj = E.obj_text(lauf('0000 +71.'))
        self.assertEqual(obj.split(), ['00100000', '00000111', '00000001', '00111011', '01100001'])

    def test_vergleich_assembler_obj(self):
        # .obj des Assemblers c82ass (Claude/mini): Text zuerst ueber die Kodetabelle des Hilfsprogramms
        # zurueckgewandelt, dann mit der eigenen Kodierung neu erzeugt: muss Byte fuer Byte gleich sein
        with open(os.path.join(HIER, 'testdaten', 'mini_assembler.obj'), encoding='ascii') as f:
            soll = f.read()
        umkehr = {format(c, '08b'): z for z, c in E.KODE.items()}
        text = ''.join(umkehr[z] for z in soll.split())
        self.assertTrue(text.endswith('/'))
        self.assertEqual(''.join(format(c, '08b') + '\n' for c in E.kodiere(text)), soll)
        # Wiedereinlesen der Assembler-Bandtexte als Quelle ist nicht moeglich (Band hat kein Zeilenformat);
        # die Befehle daraus werden einzeln geprueft:
        self.assertEqual(band('0000 01 0003 000.'), '010003000./')

    def test_lochbilder_gegen_hilfsprogramm(self):
        h = os.path.join(HIER, '..', '..', 'Hilfsprogramme')
        if not os.path.isfile(os.path.join(h, 'c8205_lochstreifen_umwandlung.py')):
            self.skipTest('Hilfsprogramme nicht neben Externprogramme')
        sys.path.insert(0, h)
        import c8205_lochstreifen_umwandlung as U
        for z, c in E.KODE.items():
            self.assertEqual(U.ZEICHEN[z][1], c, z)


# Vorlagen mit Zeilennummern, die nicht fortlaufen (Warnungen wie gedruckt): erwartete Anzahl
ERWARTETE_WARNUNGEN = {'schulungsbeispiel43': 4}


class Projekte(unittest.TestCase):
    def test_alle_projekte_gegen_soll(self):
        # jedes Projekt Projekte/<n>/<n>.ext muss fehlerfrei sein und den Bandtext der handgeleiteten <n>.soll ergeben
        wurzel = os.path.join(HIER, '..', 'Projekte')
        namen = sorted(n for n in os.listdir(wurzel) if os.path.isfile(os.path.join(wurzel, n, n + '.ext')))
        self.assertGreaterEqual(len(namen), 3)
        for n in namen:
            with open(os.path.join(wurzel, n, n + '.ext'), encoding='utf-8') as f:
                erg = E.verarbeite(f.read().split('\n')[:-1])
            self.assertEqual(fehler(erg), [], n)
            self.assertEqual(len(warn(erg)), ERWARTETE_WARNUNGEN.get(n, 0), n)
            with open(os.path.join(wurzel, n, n + '.soll'), encoding='utf-8') as f:
                self.assertEqual(E.band_text(erg), f.read().strip(), n)


class BandFormat(unittest.TestCase):
    def test_alle_projekte_obj_ist_reines_band(self):
        # Die wirklich geschriebene .obj jedes Projekts wird zurueckgewandelt (Kodetabelle umgekehrt) und muss ein reines Band sein: nur Ziffern, + - , . /; keine Zeilennummern-Zeilen, keine
        # Trennzeichen, kein Zeilenende (WRZL), kein Semikolon, kein Kommentar; jedes Wort endet mit '.', genau ein '/' am Ende.
        wurzel = os.path.join(HIER, '..', 'Projekte')
        # Kodetabelle: E.KODE; dass sie mit dem Hilfsprogramm uebereinstimmt, prueft test_lochbilder_gegen_hilfsprogramm
        umkehr = {format(c, '08b'): z for z, c in E.KODE.items()}
        namen = sorted(n for n in os.listdir(wurzel) if os.path.isfile(os.path.join(wurzel, n, n + '.ext')))
        self.assertGreaterEqual(len(namen), 3)
        for n in namen:
            d = tempfile.mkdtemp()
            try:
                shutil.copy(os.path.join(wurzel, n, n + '.ext'), d)
                self.assertEqual(E.main(['-p', d, '-s', n]), 0, n)
                with open(os.path.join(d, n + '.obj'), encoding='ascii') as f:
                    zeilen = f.read().split('\n')
                self.assertEqual(zeilen[-1], '', n)                       # die Datei endet mit dem Zeilenende der letzten Lochzeile
                zeilen = zeilen[:-1]
                for z in zeilen:
                    self.assertRegex(z, r'^[01]{8}$', n)                   # je Zeichen genau eine Lochzeile
                text = ''.join(umkehr[z] for z in zeilen)
                self.assertEqual(len(text), len(zeilen), n)
                self.assertRegex(text, r'^[0-9+\-,.]*/$', n)               # nur diese Zeichen, genau ein / am Ende
                self.assertTrue(text[:-1].endswith('.'), n)               # das letzte Wort ist mit . abgeschlossen
                with open(os.path.join(d, n + '.ext'), encoding='utf-8') as f:
                    erg = E.verarbeite(f.read().split('\n')[:-1])
                self.assertTrue(all(w.endswith('.') for w in erg.band), n)   # jedes Wort endet mit .
                self.assertEqual(text, ''.join(erg.band) + '/', n)
                with open(os.path.join(wurzel, n, n + '.soll'), encoding='utf-8') as f:
                    self.assertEqual(text, f.read().strip(), n)          # und stimmt mit dem von Hand geleiteten Band ueberein
            finally:
                shutil.rmtree(d)


class Schulungsbeispiel(unittest.TestCase):
    def test_schulungsbeispiel_3(self):
        pfad = os.path.join(HIER, '..', 'Projekte', 'schulungsbeispiel3', 'schulungsbeispiel3.ext')
        with open(pfad, encoding='utf-8') as f:
            erg = E.verarbeite(f.read().split('\n')[:-1])
        self.assertEqual(erg.meldungen, [])
        self.assertEqual(E.band_text(erg),
                         '+72.001170031.+01.+73.010024240.+3612.+75.020000025.+01.+3617.010024211.+01.'
                         '010023211.+02.+21.010022330.010003140.007777021.31,57.30,01.0./')


class NeueRegeln(unittest.TestCase):
    # Regeln des Inhabers 19.11.2026 (zusaetzlich)
    def test_verkuerzt_links_mit_nullen_auf_11_stellen(self):
        self.assertEqual(band('0000 01 123.'), '010000123./')            # nur Operationsteil
        self.assertEqual(band('0000 01 1000.'), '010001000./')           # Adresse 1, Operationsteil 000
        self.assertEqual(band('0000 01 7.'), '010000007./')
        self.assertEqual(band('0000 01 00000000123.'), '010000123./')    # 11 Stellen
        self.assertEqual(band('0000 01 12345670123.'), '0112345670123./')  # 8 Stellen Adresse
        self.assertTrue(fehler(lauf('0000 01 123456701234.')))           # 12 Stellen

    def test_kommentar_ohne_semikolon_nach_freiraum(self):
        self.assertEqual(band('0000 +71.      Anwahl Kanal 1'), '+71./')
        self.assertEqual(band('0000 3 -12,5.    Dezimalzahl mit Punkt.'), '3-12,5./')
        self.assertEqual(band('0000 4 12345678.-3.    Mantisse 12345678.'), '412345678.-3./')
        self.assertEqual(band('0000 01 0001 000.\t\t\t\tSprung'), '010001000./')
        self.assertEqual(band('0000 4 5. - 7.'), '45.-7./')              # Freiraum zu klein: kein Kommentar
        self.assertTrue(fehler(lauf('0000 +71.  zu wenig Freiraum')))
        self.assertTrue(fehler(lauf('0000 +99.      Anwahl')))          # Definition ungueltig
        self.assertTrue(fehler(lauf('0000 +71     ohne Wortmarke')))
        self.assertEqual(band('0000 +71.      Text ; mit Semikolon'), '+71./')

    def test_kommentar_ab_spalte_ac(self):
        kopf = '; Zeile  Befehl         <AC>   Bemerkung'
        spalte = kopf.index('<AC>')
        zeile = '0000 +71.'.ljust(spalte) + 'Kommentar'
        self.assertEqual(band(kopf, zeile), '+71./')
        links = '0000 +71.' + ' ' * 5 + 'Kommentar'                    # Freiraum ok, aber links von <AC>
        self.assertTrue(len(links) - len('Kommentar') < spalte)
        self.assertTrue(fehler(lauf(kopf, links)))
        self.assertEqual(band(links), '+71./')                          # ohne Kopfzeile genuegt der Freiraum


class Kennzeichen(unittest.TestCase):
    def test_nullwort(self):
        self.assertEqual(band('0000 0.'), '0./')

    def test_kz0(self):
        self.assertEqual(band('0000 01 0001 000.'), '010001000./')
        self.assertEqual(band('0000 07 7 123.'), '0700071 23.'.replace(' ', '') + '/')  # Adresse aufgefuellt
        self.assertEqual(band('0000 00 12345670123.'), '0012345670123./')            # 11 Ziffern ohne Trennzeichen
        for q in ('0000 01 0001 00.', '0000 01 0001 0000.', '0000 01 0001 008.', '0000 0A 0001 000.',
                  '0000 010001000.', '0000 01 123456789 000.', '0000 01 1 2 3.', '0000 01 123456789012.'):
            self.assertTrue(fehler(lauf(q)), q)

    def test_kz0_ziffern_in_gruppen_wie_vorlage(self):
        # Schulungsbeispiel 6: Datenworte in Vierergruppen; Trennzeichen gliedern nur, die Ziffern werden zusammengesetzt
        self.assertEqual(band('0000 00 4000 0000 0.'), '00400000000./')
        self.assertEqual(band('0000 00 3777 7777 777.'), '0037777777777./')
        self.assertEqual(band('0000 00 400000000.'), '00400000000./')
        self.assertTrue(fehler(lauf('0000 00 4000 0000 0000.')))    # mehr als 11 Ziffern
        self.assertTrue(fehler(lauf('0000 00 4000 0008 0.')))       # keine Oktalziffer
        self.assertTrue(fehler(lauf('0000 00 40 0000 0.')))         # nur Vierergruppen

    def test_kz0_rest_adresse_operationsteil(self):
        # Schulungsbeispiel 45, Zeile 0043: "00 222 7561 025." = Rest 222 (V=9, N=2), Adresse 7561, Operationsteil 025
        self.assertEqual(band('0000 00 222 7561 025.'), '002227561025./')
        self.assertEqual(band('0000 00 2 7561 025.'), '00 2 7561 025'.replace(' ', '') + './')
        self.assertTrue(fehler(lauf('0000 00 222 7561 02.')))       # Operationsteil nicht 3 Ziffern
        self.assertTrue(fehler(lauf('0000 00 222 756 025.')))       # Adresse nicht 4 Ziffern
        self.assertTrue(fehler(lauf('0000 00 22222 7561 025.')))    # Rest laenger als 4 Ziffern
        self.assertTrue(fehler(lauf('0000 00 222 7568 025.')))      # keine Oktalziffer

    def test_kz20(self):
        erg = lauf('0000 20 100.', '0100 +01.', '0101 +01.')
        self.assertEqual(E.band_text(erg), '200100.+01.+01./')
        self.assertEqual(erg.meldungen, [])
        for q in ('0000 20.', '0000 20 18.', '0000 20 123456789.', '0000 21 5.', '0000 29 5.'):
            self.assertTrue(fehler(lauf(q)), q)

    def test_kz_nicht_zulaessig(self):
        for k in ('1 5.', '8 5.', '9 5.', '2 5.'):
            self.assertTrue(fehler(lauf('0000 ' + k)), k)
        for k in ('B.', 'D.', 'ZR.', '/'):
            erg = lauf('0000 ' + k)
            # beginnt nicht mit Ziffer/+ nach der Zeilennummer: Kommentar, kein Band
            self.assertEqual(erg.band, [], k)

    def test_kz3(self):
        self.assertEqual(band('0000 3 -12,5.'), '3-12,5./')
        self.assertEqual(band('0000 3 12.'), '312./')
        self.assertEqual(band('0000 3 - 12,5.'), '3-12,5./')
        self.assertEqual(band('0000 3 0.'), '30./')
        self.assertEqual(band('0000 3 12345678.'), '312345678./')
        self.assertEqual(band('0000 3 0,000000001.'), '30,000000001./')   # genau 8 Nullen
        for q in ('3 123456789.', '3 0,0.', '3 -0.', '3 1,2,3.', '3 ,5.', '3 12,.', '3 0,0000000001.',
                  '3.', '3 1 2.', '3 1a.', '3 +5.'):
            self.assertTrue(fehler(lauf('0000 ' + q)), q)

    def test_kz4(self):
        self.assertEqual(band('0000 4 12345678.-3.'), '412345678.-3./')
        self.assertEqual(band('0000 4 123.'), '4123.0./')           # fehlender Exponent = 0
        self.assertEqual(band('0000 4 -5. 32.'), '4-5.32./')
        self.assertEqual(band('0000 4 5. - 7.'), '45.-7./')
        self.assertEqual(band('0000 4 0.'), '40./')
        for q in ('4 123456789.', '4 012.', '4 5.33.', '4 5.-33.', '4 0.1.', '4 5..', '4 -0.', '4 1.2.3.', '4.', '4 1,1.', '4 1,5.2.'):   # Komma ist bei Kennzeichen 4 nicht zulaessig
            self.assertTrue(fehler(lauf('0000 ' + q)), q)

    def test_kz5_6_7(self):
        self.assertEqual(band('0000 5 100.'), '5100./')
        self.assertEqual(band('0000 5 -2147483647.'), '5-2147483647./')
        self.assertEqual(band('0000 6 12345678.'), '612345678./')
        self.assertEqual(band('0000 7 -12345678.'), '7-12345678./')
        for q in ('5 2147483648.', '5 12345678901.', '5 1,5.', '5 - 5.', '6 -5.', '6 123456789.', '6 1,5.',
                  '7 123456789.', '7 1,5.', '5.', '7 x.'):
            self.assertTrue(fehler(lauf('0000 ' + q)), q)


class Extern(unittest.TestCase):
    def test_ohne_parameter(self):
        for c in ('01 02 03 04 11 12 13 14 21 22 23 24 31 32 33 34 41 42 43 51 52 53 54 55 56 57 '
                  '61 62 63 65 70 71 72 73 74 75 76').split():
            self.assertEqual(band('0000 +%s.' % c), '+%s./' % c, c)
            self.assertTrue(fehler(lauf('0000 +%s5.' % c)), c)

    def test_eine_ziffer_je_parameterbuchstabe(self):
        # Grafik der Originaldoku: D z0-z3, V z4-z7, N z8-z11, je Buchstabe ein 4-Bit-Feld = eine Ziffer (hoechstens 3 Ziffern);
        # Schulungsbeispiel 3: "+ 3612." = +36 mit V=1, N=2
        for c, n in (('15', 1), ('16', 1), ('25', 1), ('26', 1), ('64', 1), ('66', 1),
                     ('35', 2), ('36', 2), ('44', 2), ('45', 3), ('46', 3), ('47', 3)):
            voll = n
            for k in range(1, voll + 1):                       # 1 bis n Ziffern gueltig, Band wie getippt
                ziff = {1: '1', 2: '10', 3: '743'}[k] if c in ('45', '46', '47') else '1234567'[:k]   # D V N: V + N <= D + 1
                t = '+%s%s.' % (c, ziff)
                self.assertEqual(band('0000 ' + t), t + '/', t)
            if c in ('15', '16', '25', '26'):                   # q = 0 darf entfallen (Schulungsbeispiel 46: "+ 15.")
                self.assertEqual(band('0000 +%s.' % c), '+%s./' % c, c)
            else:
                self.assertTrue(fehler(lauf('0000 +%s.' % c)), c)  # ohne Ziffer: keine Definition
            self.assertTrue(fehler(lauf('0000 +%s%s.' % (c, '1' * (voll + 1)))), c)

    def test_parameterwerte_und_zerlegung(self):
        # Tabelle 37 (als Externbefehl): M 1 bis 9, q 0 bis 7, D V N 0 bis 9; Ziffern rechtsbuendig (letzte Ziffer = letzter Buchstabe)
        for t in ('+640.', '+660.', '+6400.'):
            self.assertTrue(fehler(lauf('0000 ' + t)), t)
        for t in ('+641.', '+649.', '+669.'):
            self.assertEqual(fehler(lauf('0000 ' + t)), [], t)
        self.assertEqual(E.zerlege_parameter('36', '12'), {'V': 1, 'N': 2})
        self.assertEqual(E.zerlege_parameter('36', '2'), {'V': 0, 'N': 2})
        self.assertEqual(E.zerlege_parameter('46', '982'), {'D': 9, 'V': 8, 'N': 2})
        self.assertEqual(E.zerlege_parameter('46', '82'), {'D': 0, 'V': 8, 'N': 2})
        self.assertEqual(E.zerlege_parameter('64', '3'), {'M': 3})
        self.assertEqual(E.zerlege_parameter('25', '3'), {'q': 3})
        # das Listing nennt die Zerlegung
        lst = E.lst_text(E.verarbeite(['0000 +46982.', '0001 +3612.']), 'x', 0)
        self.assertIn('Zeile 1: +46982. = D=9 V=8 N=2', lst)
        self.assertIn('Zeile 2: +3612. = V=1 N=2', lst)

    def test_beziehung_d_v_n_der_fk_ausgabe(self):
        # Grafik Originaldoku: Variante 2 (D=7, V=4, N=3) druckt V-1+N Ziffern ab der D-ten: V + N <= D + 1;
        # Variante 1 (V=3, N=4) aus den 10 Ziffern f9..f0: V + N <= 10
        for t in ('+45743.', '+46982.', '+46422.', '+45010.', '+45120.', '+47753.'):       # gueltig, auch Gleichheit
            self.assertEqual(fehler(lauf('0000 ' + t)), [], t)
        for t in ('+45983.', '+46983.', '+45130.', '+45020.', '+47993.', '+46893.'):
            self.assertTrue(fehler(lauf('0000 ' + t)), t)
        for t in ('+4434.', '+4455.', '+4482.', '+4419.'):                   # V + N <= 10
            self.assertEqual(fehler(lauf('0000 ' + t)), [], t)
        for t in ('+4466.', '+4429.', '+4483.'):
            self.assertTrue(fehler(lauf('0000 ' + t)), t)

    def test_unbekannt_und_gis(self):
        for c in ('00', '05', '10', '17', '27', '30', '40', '50', '60', '67', '77', '80', '99'):
            self.assertTrue(fehler(lauf('0000 +%s.' % c)), c)

    def test_nur_oktalziffern_und_form(self):
        for q in ('+71 .', '+7 1.', '+8.', '+71a.', '+.', '+7.', '+3512.5.', '+35 12.', '+35 1 2.'):
            self.assertTrue(fehler(lauf('0000 ' + q)), q)

    def test_parameter_8_und_9(self):
        # Handbuch: Parameter p_i = 0 bis 9 (Tetraden); nur bei 15, 16, 25, 26 ein Triadenparameter 0 bis 7
        for t in ('+3589.', '+46982.', '+46780.', '+46890.', '+649.', '+669.'):
            self.assertEqual(band('0000 ' + t), t + '/', t)
            self.assertEqual(fehler(lauf('0000 ' + t)), [], t)
        for t in ('+158.', '+169.', '+258.', '+269.', '+159.'):
            self.assertTrue(fehler(lauf('0000 ' + t)), t)
        for t in ('+157.', '+267.', '+150.'):
            self.assertEqual(band('0000 ' + t), t + '/', t)
        # die Operationsziffern O1 O2 bleiben oktal
        for t in ('+89.', '+98.', '+8912.', '+78.', '+4812.'):
            self.assertTrue(fehler(lauf('0000 ' + t)), t)


class Zeilen(unittest.TestCase):
    def test_zeilennummer_abweichung_ist_warnung(self):
        erg = lauf('0000 +71.', '0002 +72.')
        self.assertEqual(len(warn(erg)), 1)
        self.assertEqual(fehler(erg), [])
        self.assertIn('0002', warn(erg)[0].text)
        self.assertIn('0001', warn(erg)[0].text)

    def test_zeilennummer_nach_20(self):
        erg = lauf('0000 20 100.', '0100 +71.', '0101 +72.')
        self.assertEqual(erg.meldungen, [])
        erg = lauf('0000 20 100.', '0000 +71.')
        self.assertEqual(len(warn(erg)), 1)

    def test_zeilennummer_form(self):
        self.assertEqual(E.band_text(lauf('0 +71.')), '+71./')
        # fuenf Stellen, 8/9 oder Buchstabe: Kommentar mit Warnung (beginnt mit Ziffer)
        for q in ('00000 +71.', '0008 +71.', '0O12 +71.', '12345 +71.'):
            erg = lauf(q)
            self.assertEqual(erg.band, [], q)
            self.assertEqual(len(warn(erg)), 1, q)

    def test_kommentar_und_leerzeilen(self):
        erg = lauf('; Kommentar', '', 'Text mit Umlauten äöü', '0000 +71.  ; noch ein Kommentar', '   ')
        self.assertEqual(erg.meldungen, [])
        self.assertEqual(E.band_text(erg), '+71./')
        self.assertTrue(fehler(lauf('x' * 256)))
        self.assertEqual(fehler(lauf('x' * 255)), [])

    def test_wortmarke_und_zeilenkommentar(self):
        for q in ('0000 +71', '0000 +71.;x', '0000 +71 ; x.', '0000 +71.x'):
            self.assertTrue(fehler(lauf(q)), q)
        self.assertEqual(band('0000 +71.\t;x'), '+71./')
        self.assertEqual(band('0000\t+71. \t ; x'), '+71./')
        self.assertEqual(band('0000 +71.'), '+71./')

    def test_trennzeichen_nie_auf_band(self):
        b = band('0000 3 - 12,5.', '0001 4 5. - 7.', '0002 01 0001 000.')
        self.assertNotIn(' ', b)
        self.assertNotIn('\t', b)
        self.assertNotIn('\n', b)


class Aufruf(unittest.TestCase):
    def setUp(self):
        self.d = tempfile.mkdtemp()

    def tearDown(self):
        shutil.rmtree(self.d)

    def schreibe(self, name, text):
        with open(os.path.join(self.d, name), 'w', encoding='utf-8', newline='\n') as f:
            f.write(text)

    def test_rc0_und_dateien(self):
        self.schreibe('a.ext', '0000 +71.\n0001 +41.\n')
        self.assertEqual(E.main(['-p', self.d, '-s', 'a']), 0)
        self.assertTrue(os.path.isfile(os.path.join(self.d, 'a.obj')))
        self.assertTrue(os.path.isfile(os.path.join(self.d, 'a.lst')))
        with open(os.path.join(self.d, 'a.obj'), encoding='ascii') as f:
            self.assertEqual(len(f.read().split()), len('+71.+41./'))

    def test_rc0_mit_warnung(self):
        self.schreibe('a.ext', '0000 +71.\n0002 +41.\n')
        self.assertEqual(E.main(['-p', self.d, '-s', 'a.ext']), 0)
        self.assertTrue(os.path.isfile(os.path.join(self.d, 'a.obj')))

    def test_rc16_loescht_alte_obj(self):
        self.schreibe('a.ext', '0000 +71.\n')
        self.assertEqual(E.main(['-p', self.d, '-s', 'a']), 0)
        self.schreibe('a.ext', '0000 +71.\n0001 +99.\n')
        self.assertEqual(E.main(['-p', self.d, '-s', 'a']), 16)
        self.assertFalse(os.path.exists(os.path.join(self.d, 'a.obj')))
        self.assertTrue(os.path.isfile(os.path.join(self.d, 'a.lst')))

    def test_rc16_leere_quelle(self):
        self.schreibe('a.ext', '; nur Kommentar\n')
        self.assertEqual(E.main(['-p', self.d, '-s', 'a']), 16)

    def test_rc2(self):
        self.assertEqual(E.main(['-p', self.d, '-s', 'gibtsnicht']), 2)
        self.assertEqual(E.main(['-p', os.path.join(self.d, 'gibtsnicht'), '-s', 'a']), 2)
        with self.assertRaises(SystemExit) as c:
            E.main(['-p', self.d])
        self.assertEqual(c.exception.code, 2)

    def test_crlf(self):
        with open(os.path.join(self.d, 'a.ext'), 'w', encoding='utf-8', newline='') as f:
            f.write('0000 +71.\r\n0001 +41.\r\n')
        self.assertEqual(E.main(['-p', self.d, '-s', 'a']), 0)


if __name__ == '__main__':
    unittest.main(verbosity=1)
