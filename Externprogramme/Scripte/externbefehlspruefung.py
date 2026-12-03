#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Externbefehlspruefung (BIS)

Version: 0.01-012

Prueft Externbefehle des BIS und gibt sie als R300-Lochstreifen im BIS-Objektcodeformat aus
(Eingabe mit Kennzeichen, Format des BIS-Minimalprogramms; dasselbe Format wie die .obj-Datei des
Assemblers c82ass). Beschreibung: Externprogramme/Dokumentation/C8205_Externbefehlserfassung_Dokumentation.md

Aufruf (analog c82ass):
    python3 externbefehlspruefung.py -p <Projektpfad> -s <Quellprogramm>

    -p  Projektverzeichnis (zuerst relativ zum aktuellen Verzeichnis, sonst relativ zu
        Externprogramme/Projekte/); dort liegt das Quellprogramm, dorthin kommen die Ausgaben
    -s  Quellprogramm im Projektverzeichnis; die Endung .ext darf entfallen (.ebf wird noch gefunden)

Ausgabe im Projektverzeichnis: <name>.obj (Lochstreifen, je Zeichen eine Zeile aus 8 Ziffern 0/1,
Spurfolge w v u p 8 4 2 1) und <name>.lst (Listing mit Pruefmeldungen).

Rueckgabecodes: 0 fehlerfrei (Warnungen erlaubt) · 16 Fehler im Quellprogramm · 2 Aufruf oder Datei falsch.
Bei einem Fehler entsteht keine .obj; eine aeltere wird geloescht.
"""

import argparse
import os
import re
import sys

VERSION = '0.01-012'

RC_OK, RC_FEHLER, RC_AUFRUF = 0, 16, 2

# --- Kodetabelle 1 (R300), Lage Klbuch: Zeichen -> Lochbild (oktal), nur die hier vorkommenden Zeichen
# (identisch zu ZEICHEN_TABELLE in Hilfsprogramme/c8205_lochstreifen_umwandlung.py; die Lochbilder
# enthalten die ungerade Paritaet in der Spur p)
KODE = {
    '1': 0o001, '2': 0o002, '3': 0o023, '4': 0o004, '5': 0o025,
    '6': 0o026, '7': 0o007, '8': 0o010, '9': 0o031, '0': 0o020,
    '+': 0o040, '.': 0o073, '/': 0o141, '-': 0o100, ',': 0o153,
}

# --- Externbefehle des BIS (Baustein B 2.5, BIS-Dokumentation 5.2)
# Zweiziffern-Code -> Anzahl der Parameterbuchstaben (je Buchstabe ein 4-Bit-Feld = eine Ziffer, Wortstellen z0-z3 D, z4-z7 V, z8-z11 N; +3612. = +36 V=1 N=2;
# hoechstens 3 Parameterziffern, BIS 1.5.2 und 5.2; fuehrende Nullen duerfen entfallen: weniger Ziffern sind zulaessig, mindestens 1)
EXTERN_PARAM = {}
for _c in ('01 02 03 04 11 12 13 14 21 22 23 24 31 32 33 34 41 42 43 51 52 53 54 55 56 57 '
           '61 62 63 65 70 71 72 73 74 75 76').split():
    EXTERN_PARAM[_c] = 0
for _c in ('15 16 25 26 64 66').split():      # q bzw. M
    EXTERN_PARAM[_c] = 1
for _c in ('35 36 44').split():               # V N
    EXTERN_PARAM[_c] = 2
for _c in ('45 46 47').split():               # D V N
    EXTERN_PARAM[_c] = 3
# Parameterbuchstaben je Externbefehl, von links nach rechts (p3 p2 p1; die Ziffern stehen rechtsbuendig: letzte Ziffer = letzter Buchstabe)
# und zulaessiger Wertebereich als Externbefehl (BIS 5.2, Tabelle 37: V N 0(1)15, D 0(1)9, M 1(1)15, q 0(1)7; je Buchstabe ein 4-Bit-Feld,
# eingegeben als eine Dezimalziffer, also hoechstens 9; q ist eine Triade, hoechstens 7)
PARAM_NAMEN = {}
for _c in ('15 16 25 26',):
    for _k in _c.split():
        PARAM_NAMEN[_k] = ('q',)
for _k in ('35', '36', '44'):
    PARAM_NAMEN[_k] = ('V', 'N')
for _k in ('45', '46', '47'):
    PARAM_NAMEN[_k] = ('D', 'V', 'N')
for _k in ('64', '66'):
    PARAM_NAMEN[_k] = ('M',)
PARAM_BEREICH = {'q': (0, 7), 'V': (0, 9), 'N': (0, 9), 'D': (0, 9), 'M': (1, 9)}
NUR_GIS = ('17', '27')                         # "nur im GIS vorhanden": kein Externbefehl des BIS

ZIFFERN_PRO_PARAMETER = 1                      # je Parameterbuchstabe ein 4-Bit-Feld = eine Ziffer; weniger Ziffern: fuehrende Nullen entfallen
MAX_KOMMENTAR = 255
MAX_ZEILENNUMMER = 0o7777
# Kommentar ohne Semikolon (Regel des Inhabers 19.11.2026): nach der Wortmarke ".", die eine gueltige Definition
# abschliesst, mindestens so viele Leerzeichen/Tabulatoren (Tabulator zaehlt 1), und, falls eine Kopfzeile mit
# "<AC>" vorausging, beginnt der Text in oder rechts von deren Spalte. Wert ist eine Annahme.
MIN_FREIRAUM = 4
AC_MARKE = '<AC>'

# Befehlszeile: Zeilennummer (1 bis 4 Oktalziffern), Trennzeichen, danach Ziffer oder +
RE_BEFEHLSZEILE = re.compile(r'^([0-7]{1,4})[ \t]+(?=[0-9+])(.*)$')
RE_NUR_OKTAL = re.compile(r'^[0-7]+$')
RE_NUR_DEZIMAL = re.compile(r'^[0-9]+$')
NUR_TRIADE = ('15', '16', '25', '26')          # ein Parameter q als Triade: Wert 0 bis 7 (8 und 9 verfaelschen ihn)


class Meldung:
    def __init__(self, art, zeile, text):
        self.art, self.zeile, self.text = art, zeile, text

    def __str__(self):
        return f'Zeile {self.zeile}: {self.art}: {self.text}'


class Ergebnis:
    def __init__(self):
        self.meldungen = []
        self.band = []          # Textstuecke des Bandes (ohne Endezeichen)
        self.parameter = []     # (Quellzeilennummer, Bandtext, Zerlegung) je Externbefehl mit Parametern
        self.zeilen = []        # (Quellzeilennummer, Quelltext, Relativadresse oder None, Bandtext oder None)

    def fehler(self, nr, text):
        self.meldungen.append(Meldung('Fehler', nr, text))

    def warnung(self, nr, text):
        self.meldungen.append(Meldung('Warnung', nr, text))

    @property
    def anzahl_fehler(self):
        return sum(1 for m in self.meldungen if m.art == 'Fehler')

    @property
    def anzahl_warnungen(self):
        return sum(1 for m in self.meldungen if m.art == 'Warnung')


class PruefFehler(Exception):
    """Fehler in einer Befehlszeile (Text steht fuer die Meldung)."""


# --------------------------------------------------------------------------------------------------
# Pruefung der einzelnen Kennzeichen; jede Funktion liefert den Bandtext ohne Wortmarke "."
# --------------------------------------------------------------------------------------------------

def _adresse4(a):
    """Adresse 1 bis 8 Oktalziffern, auf mindestens 4 Stellen mit Nullen aufgefuellt."""
    if not RE_NUR_OKTAL.match(a):
        raise PruefFehler(f'Adresse "{a}" besteht nicht nur aus Oktalziffern (1 bis 8 Stellen)')
    if len(a) > 8:
        raise PruefFehler(f'Adresse "{a}" hat mehr als 8 Oktalziffern')
    return a.zfill(4)


def pruefe_kz0(body):
    """body beginnt mit 0: '0' allein (freie Zelle) oder 0 K2 <trenn> adresse [<trenn>] operationsteil."""
    if body == '0':
        return '0'
    k2 = body[1]
    if not k2.isdigit():
        raise PruefFehler(f'Kennzeichen 0: K2 muss eine Ziffer sein, gefunden "{k2}"')
    rest = body[2:]
    if not rest or rest[0] not in ' \t':
        raise PruefFehler('Kennzeichen 0: nach K2 fehlt das Trennzeichen (Leerzeichen oder Tabulator)')
    teile = rest.split()
    if len(teile) == 2:
        adr, op = teile
        if not op.isdigit() or not RE_NUR_OKTAL.match(op) or len(op) != 3:
            raise PruefFehler(f'Kennzeichen 0: Operationsteil "{op}" muss genau 3 Oktalziffern haben')
    else:
        # ein Teil oder mehr als zwei Teile: verkuerzte Darstellung; Trennzeichen gliedern nur die Ziffern
        # (Vorlage Schulungsbeispiel 6: "00 3777 7777 777.", Vierergruppen), sie werden zu einer Ziffernfolge zusammengesetzt
        # zweite zulaessige Gruppierung (Schulungsbeispiel 45, Zeile 0043 "00 222 7561 025."): Rest (1 bis 4 Ziffern),
        # Adresse (genau 4), Operationsteil (genau 3), also genau drei Teile in der Aufteilung Rest | Adresse | Operationsteil
        rest_adr_op = (len(teile) == 3 and 1 <= len(teile[0]) <= 4 and len(teile[1]) == 4 and len(teile[2]) == 3)
        if len(teile) > 2 and not rest_adr_op and not (all(len(p) == 4 for p in teile[:-1]) and 1 <= len(teile[-1]) <= 4):
            raise PruefFehler('Kennzeichen 0: nur Adresse und Operationsteil erlaubt (mehr als zwei Teile); '
                              'Ziffern in Gruppen nur als Vierergruppen, die letzte Gruppe 1 bis 4 Ziffern '
                              '(oder Rest 1 bis 4 Ziffern, Adresse 4, Operationsteil 3)')
        z = ''.join(teile)
        if not z.isdigit():
            raise PruefFehler('Kennzeichen 0: Adresse und Operationsteil bestehen nur aus Ziffern')
        if not RE_NUR_OKTAL.match(z):
            raise PruefFehler(f'Kennzeichen 0: "{z}" enthaelt Ziffern 8 oder 9 (nur Oktalziffern)')
        if len(z) > 11:
            raise PruefFehler(f'Kennzeichen 0: ohne Trennzeichen sind 1 bis 11 Oktalziffern zulaessig, gefunden {len(z)}')
        z = z.zfill(11)                           # verkuerzte Darstellung: links mit Nullen auf 11 Stellen
        adr, op = z[:-3].lstrip('0') or '0', z[-3:]
    return '0' + k2 + _adresse4(adr) + op


def pruefe_kz20(body):
    a = body[2:].strip(' \t')
    if not a:
        raise PruefFehler('Kennzeichen 20: Adresse fehlt')
    return '20' + _adresse4(a), int(a, 8)


def pruefe_extern(body):
    z = body[1:].lstrip(' \t')
    if not z:
        raise PruefFehler('Externbefehl fehlt nach "+"')
    if not RE_NUR_DEZIMAL.match(z):
        raise PruefFehler(f'Externbefehl "{z}": nur Ziffern erlaubt, keine Trennzeichen')
    if not RE_NUR_OKTAL.match(z[:2]):
        raise PruefFehler(f'Externbefehl "{z}": die Operationsziffern O1 O2 muessen Oktalziffern (0 bis 7) sein')
    if len(z) < 2:
        raise PruefFehler(f'Externbefehl "{z}": mindestens 2 Ziffern')
    code = z[:2]
    if code in NUR_GIS:
        raise PruefFehler(f'Externbefehl +{code}: nur im GIS vorhanden, kein Externbefehl des BIS')
    if code not in EXTERN_PARAM:
        raise PruefFehler(f'Externbefehl +{code}: unbekannt (Tabelle der BIS-Externbefehle, BIS-Dokumentation 5.2)')
    # Parameterziffern (Handbuch, Abschnitt Externbefehle): je Parameter eine Tetrade, Wert 0 bis 9;
    # bei 15, 16, 25, 26 ein Parameter als Triade, nur 0 bis 7 (8 oder 9 wuerde den Parameter verfaelschen)
    if code in NUR_TRIADE and z[2:] and not RE_NUR_OKTAL.match(z[2:]):
        raise PruefFehler(f'Externbefehl +{code}: Parameter q ist eine Triade, nur Ziffern 0 bis 7 erlaubt, gefunden "{z[2:]}"')
    soll = EXTERN_PARAM[code] * ZIFFERN_PRO_PARAMETER
    ist = len(z) - 2
    if soll == 0 and ist != 0:
        raise PruefFehler(f'Externbefehl +{code}: hat keine Parameter, gefunden {ist} Ziffern')
    # Parameter q (15, 16, 25, 26): q = 0 darf ganz entfallen (Schulungsbeispiel 46: "+ 15.", Text der Vorlage: p1 = 0);
    # bei den uebrigen Befehlen mit Parametern ist mindestens eine Ziffer verlangt (Annahme)
    mindest = 0 if code in NUR_TRIADE else 1
    if soll and not mindest <= ist <= soll:
        raise PruefFehler(f'Externbefehl +{code}: {mindest} bis {soll} Parameterziffern erwartet '
                          f'(je Parameterbuchstabe {ZIFFERN_PRO_PARAMETER}, fuehrende Nullen duerfen entfallen), '
                          f'gefunden {ist}')
    namen = PARAM_NAMEN.get(code, ())
    if namen:
        for n, w in zerlege_parameter(code, z[2:]).items():
            lo, hi = PARAM_BEREICH[n]
            if not lo <= w <= hi:
                raise PruefFehler(f'Externbefehl +{code}: Parameter {n} = {w} ausserhalb {lo} bis {hi} '
                                  f'(als Externbefehl; Tabelle 37 der BIS-Dokumentation)')
        pw = zerlege_parameter(code, z[2:])
        # Beziehung der Parameter der Fk-Ausgabe (aus der Grafik der Originaldoku gefolgert, von allen Beispielen eingehalten):
        # Variante 1 (+44): V Stellen vor, N nach dem Komma, aus den 10 Ziffern f9..f0 von links: V + N <= 10.
        # Variante 2 (+45 bis +47): die D-te Ziffer (f(D-1)) wird zuerst gedruckt, V zaehlt die Vorzeichenstelle mit, es werden
        # V - 1 + N Ziffern gedruckt, die letzte ist f(D-V-N+1) und muss existieren (>= f0): V + N <= D + 1.
        if code == '44' and pw['V'] + pw['N'] > 10:
            raise PruefFehler(f'Externbefehl +{code}: V + N = {pw["V"] + pw["N"]} groesser als 10 (die Zahl hat 10 Ziffern f9 bis f0)')
        if code in ('45', '46', '47') and pw['V'] + pw['N'] > pw['D'] + 1:
            raise PruefFehler(f'Externbefehl +{code}: V + N = {pw["V"] + pw["N"]} groesser als D + 1 = {pw["D"] + 1} '
                              f'(es wuerden Ziffern unterhalb f0 gedruckt; Variante 2 druckt V-1+N Ziffern ab der D-ten)')
    return '+' + z


def zerlege_parameter(code, ziffern):
    """Ziffern hinter dem Code -> {Buchstabe: Wert}; rechtsbuendig, links fehlende Buchstaben = 0 (fuehrende Nullen entfallen)."""
    namen = PARAM_NAMEN.get(code, ())
    werte = [0] * (len(namen) - len(ziffern)) + [int(c) for c in ziffern]
    return dict(zip(namen, werte))


_RE3 = re.compile(r'^[ \t]*(-)?[ \t]*([0-9]+)(?:,([0-9]+))?$')
_RE4 = re.compile(r'^[ \t]*(-)?[ \t]*([0-9]+)(?:\.[ \t]*(-)?[ \t]*([0-9]+))?$')
_RE57 = re.compile(r'^[ \t]*(-)?([0-9]+)$')
_RE6 = re.compile(r'^[ \t]*([0-9]+)$')


def pruefe_kz3(body):
    m = _RE3.match(body[1:])
    if not m:
        raise PruefFehler('Kennzeichen 3: Form [-] zahl[,zahl] erwartet')
    vz, ganz, nach = m.group(1), m.group(2), m.group(3)
    alle = ganz + (nach or '')
    sig = alle.lstrip('0')
    if not sig:                                   # Wert Null
        if vz or nach is not None or ganz != '0':
            raise PruefFehler('Kennzeichen 3: Null nur als "3 0."')
        return '30'
    if len(sig) > 8:
        raise PruefFehler(f'Kennzeichen 3: hoechstens 8 Ziffern ab der ersten von Null verschiedenen, gefunden {len(sig)}')
    ganz_sig = ganz.lstrip('0')
    if len(ganz_sig) > 8:
        raise PruefFehler('Kennzeichen 3: ganzer Teil hat mehr als 8 Stellen')
    if not ganz_sig and nach is not None:
        nullen = len(nach) - len(nach.lstrip('0'))
        if nullen > 8:
            raise PruefFehler(f'Kennzeichen 3: bei |z| < 1 hoechstens 8 Nullen nach dem Komma, gefunden {nullen}')
    return '3' + (vz or '') + ganz + (',' + nach if nach is not None else '')


def pruefe_kz4(body):
    m = _RE4.match(body[1:])
    if not m:
        raise PruefFehler('Kennzeichen 4: Form [-] mantisse[.[-] exponent] erwartet')
    vz, mant, evz, exp = m.group(1), m.group(2), m.group(3), m.group(4)
    if mant == '0' or not mant.strip('0'):
        if mant != '0' or vz or exp is not None:
            raise PruefFehler('Kennzeichen 4: Null nur als "4 0."')
        return '40'
    if len(mant) > 8:
        raise PruefFehler(f'Kennzeichen 4: Mantisse hoechstens 8 Ziffern, gefunden {len(mant)}')
    if mant[0] == '0':
        raise PruefFehler('Kennzeichen 4: erste Ziffer der Mantisse darf nicht 0 sein')
    if exp is None:
        exp, evz = '0', None                      # Annahme 3: fehlender Exponent = 0
    if int(exp) > 32:
        raise PruefFehler(f'Kennzeichen 4: Exponent {exp} ausserhalb 0 bis 32')
    return '4' + (vz or '') + mant + '.' + (evz or '') + exp


def pruefe_kz5(body):
    m = _RE57.match(body[1:])
    if not m:
        raise PruefFehler('Kennzeichen 5: Form [-]zahl erwartet')
    vz, z = m.group(1), m.group(2)
    if len(z) > 10:
        raise PruefFehler(f'Kennzeichen 5: hoechstens 10 Ziffern, gefunden {len(z)}')
    if int(z) > 2147483647:
        raise PruefFehler('Kennzeichen 5: Betrag groesser als 2147483647')
    return '5' + (vz or '') + z


def pruefe_kz6(body):
    m = _RE6.match(body[1:])
    if not m:
        raise PruefFehler('Kennzeichen 6: nur eine ganze positive Zahl erlaubt')
    z = m.group(1)
    if len(z) > 8:
        raise PruefFehler(f'Kennzeichen 6: hoechstens 8 Ziffern, gefunden {len(z)}')
    return '6' + z


def pruefe_kz7(body):
    m = _RE57.match(body[1:])
    if not m:
        raise PruefFehler('Kennzeichen 7: Form [-]zahl erwartet')
    vz, z = m.group(1), m.group(2)
    if len(z) > 8:
        raise PruefFehler(f'Kennzeichen 7: hoechstens 8 Ziffern, gefunden {len(z)}')
    return '7' + (vz or '') + z


# --------------------------------------------------------------------------------------------------
# Zeilenverarbeitung
# --------------------------------------------------------------------------------------------------

def _definition(code):
    """code: Text bis einschliesslich Wortmarke. Liefert (Bandtext, neue_relativadresse, speichert_wort)."""
    body = code[:-1]
    if not body:
        raise PruefFehler('Kennzeichen fehlt')
    k = body[0]
    if k == '0':
        return pruefe_kz0(body) + '.', None, True
    if k == '2':
        if body[:2] != '20':
            raise PruefFehler(f'Kennzeichen {body[:2]}: nicht zulaessig (nur 20)')
        text, adr = pruefe_kz20(body)
        return text + '.', adr, False
    if k == '+':
        return pruefe_extern(body) + '.', None, True
    tab = {'3': pruefe_kz3, '4': pruefe_kz4, '5': pruefe_kz5, '6': pruefe_kz6, '7': pruefe_kz7}
    if k in tab:
        return tab[k](body) + '.', None, True
    raise PruefFehler(f'Kennzeichen "{k}" nicht zulaessig '
                      f'(erlaubt: 0 mit K2, +, 3, 4, 5, 6, 7, 20)')


def verarbeite_befehl(rest, spalte=0, ac_spalte=None):
    """rest: Text nach Zeilennummer und Trennzeichen (mit Wortmarke und Kommentar); spalte: Spalte (ab 0), in der
    rest in der Zeile beginnt; ac_spalte: Spalte der letzten Kopfzeile mit <AC> oder None.
    Liefert (Bandtext mit Wortmarke, neue_relativadresse oder None, speichert_wort)."""
    if ';' in rest:
        code, _komm = rest.split(';', 1)
        if not code or code[-1] not in ' \t':
            raise PruefFehler('Zeilenkommentar ";" muss nach einem Trennzeichen (Leerzeichen/Tabulator) stehen')
        code = code.rstrip(' \t')
        if code.endswith('.'):
            return _definition(code)
        rest = code                               # Kommentar ohne Semikolon vor dem Semikolon: weiter unten
    # ohne Semikolon: Kommentar erkannt am Freiraum nach einer Wortmarke, die eine gueltige Definition abschliesst
    erster_fehler = None
    for i, ch in enumerate(rest):
        if ch != '.':
            continue
        nach = rest[i + 1:]
        if nach.strip(' \t') == '':
            kommentar = False
        else:
            gap = len(nach) - len(nach.lstrip(' \t'))
            if gap < MIN_FREIRAUM:
                continue
            if ac_spalte is not None and spalte + i + 1 + gap < ac_spalte:
                continue
            kommentar = True
        try:
            return _definition(rest[:i + 1])
        except PruefFehler as e:
            if erster_fehler is None:
                erster_fehler = e
            if not kommentar:
                break
    if erster_fehler is not None:
        raise erster_fehler
    raise PruefFehler('Wortmarke "." am Ende des Befehls fehlt (Kommentar ohne ";" nur nach mindestens '
                      f'{MIN_FREIRAUM} Leerzeichen' + (f' und ab Spalte {ac_spalte + 1} (<AC>)' if ac_spalte is not None else '') + ')')


def verarbeite(zeilen):
    """zeilen: Liste von Quelltextzeilen (ohne Zeilenende)."""
    erg = Ergebnis()
    rel = 0
    ac_spalte = None
    for nr, roh in enumerate(zeilen, 1):
        zeile = roh.rstrip('\r')
        if not zeile.strip():
            erg.zeilen.append((nr, zeile, None, None))
            continue
        m = RE_BEFEHLSZEILE.match(zeile)
        if not m:
            # Kommentarzeile; eine Kopfzeile mit <AC> legt die Kommentarspalte fest
            if AC_MARKE in zeile:
                ac_spalte = zeile.index(AC_MARKE)
                if zeile[:ac_spalte].rstrip().endswith(';'):      # Kopfzeile "; <AC>": die Spalte des ";" gilt
                    ac_spalte = len(zeile[:ac_spalte].rstrip()) - 1
            if len(zeile) > MAX_KOMMENTAR:
                erg.fehler(nr, f'Kommentar hat {len(zeile)} Zeichen (hoechstens {MAX_KOMMENTAR})')
            if zeile.lstrip()[:1].isdigit():
                erg.warnung(nr, 'Zeile beginnt mit einer Ziffer, wird aber als Kommentar gelesen '
                                '(Zeilennummer 1 bis 4 Oktalziffern, dann Trennzeichen und Kennzeichen?)')
            erg.zeilen.append((nr, zeile, None, None))
            continue
        nummer = int(m.group(1), 8)
        try:
            band, neu, speichert = verarbeite_befehl(m.group(2), m.start(2), ac_spalte)
        except PruefFehler as e:
            erg.fehler(nr, str(e))
            erg.zeilen.append((nr, zeile, None, None))
            continue
        if band.startswith('+') and band[1:3] in PARAM_NAMEN:
            zl = zerlege_parameter(band[1:3], band[3:-1])
            erg.parameter.append((nr, band, ' '.join(f'{k}={v}' for k, v in zl.items())))
        if speichert:
            if nummer != rel:
                erg.warnung(nr, f'Zeilennummer {nummer:04o} weicht von der laufenden Relativadresse {rel:04o} ab')
            erg.zeilen.append((nr, zeile, rel, band))
            rel += 1
            if rel > MAX_ZEILENNUMMER + 1:
                erg.warnung(nr, 'Relativadresse ueberschreitet 7777')
        else:
            # Kennzeichen 20 setzt die Relativadresse, speichert nichts; die Zeilennummer wird nicht geprueft
            erg.zeilen.append((nr, zeile, neu, band))
            rel = neu
        erg.band.append(band)
    return erg


def kodiere(text):
    """Bandtext (nur Zeichen der Kodetabelle) -> Liste von Lochbildern."""
    return [KODE[z] for z in text]


def band_text(erg):
    return ''.join(erg.band) + '/'


def obj_text(erg):
    return ''.join(format(c, '08b') + '\n' for c in kodiere(band_text(erg)))


def lst_text(erg, quelle, rc):
    z = [f'Externbefehlspruefung {VERSION} · Quelle: {quelle}', '']
    z.append('Zeile  Rel.  Band                          Quelltext')
    for nr, text, rel, band in erg.zeilen:
        if band is None:
            z.append(f'{nr:5d}  {"":4}  {"":28}  {text}')
        else:
            z.append(f'{nr:5d}  {rel:04o}  {band:28}  {text}')
    z.append('')
    if erg.parameter:
        z.append('Parameter der Externbefehle (rechtsbuendig, je Buchstabe eine Ziffer):')
        for nr, band, zl in erg.parameter:
            z.append(f'  Zeile {nr}: {band} = {zl}')
        z.append('')
    for m in erg.meldungen:
        z.append(str(m))
    z.append(f'{erg.anzahl_fehler} Fehler, {erg.anzahl_warnungen} Warnungen, Rueckgabecode {rc}')
    if rc == RC_OK:
        z.append('Band: ' + band_text(erg))
    return '\n'.join(z) + '\n'


# --------------------------------------------------------------------------------------------------
# Aufruf
# --------------------------------------------------------------------------------------------------

def projektpfad(p):
    if os.path.isdir(p):
        return p
    skript = os.path.dirname(os.path.abspath(__file__))
    alt = os.path.join(skript, '..', 'Projekte', p)
    if os.path.isdir(alt):
        return os.path.normpath(alt)
    return None


def main(argv=None):
    ap = argparse.ArgumentParser(description='Externbefehlspruefung (BIS): prueft BIS-Externbefehle und '
                                 'erzeugt den R300-Lochstreifen (.obj) und ein Listing (.lst).')
    ap.add_argument('-p', dest='projekt', required=True, metavar='Projektpfad',
                    help='Projektverzeichnis (relativ zum aktuellen Verzeichnis oder zu Externprogramme/Projekte/)')
    ap.add_argument('-s', dest='quelle', required=True, metavar='Quellprogramm',
                    help='Datei mit BIS-Externbefehlen (Endung .ext darf entfallen)')
    ap.add_argument('--version', action='version', version='Externbefehlspruefung ' + VERSION)
    ap.add_argument('--keine-lst', action='store_true', help='kein Listing schreiben')
    args = ap.parse_args(argv)

    proj = projektpfad(args.projekt)
    if proj is None:
        print(f'Fehler: Projektpfad "{args.projekt}" nicht gefunden', file=sys.stderr)
        return RC_AUFRUF
    quelle = os.path.join(proj, args.quelle)
    for endung in ('.ext', '.ebf'):
        if not os.path.isfile(quelle) and os.path.isfile(quelle + endung):
            quelle += endung
    if not os.path.isfile(quelle):
        print(f'Fehler: Quellprogramm "{quelle}" nicht gefunden', file=sys.stderr)
        return RC_AUFRUF
    name = os.path.splitext(quelle)[0]
    obj, lst = name + '.obj', name + '.lst'

    try:
        with open(quelle, encoding='utf-8') as f:
            zeilen = f.read().split('\n')
    except (OSError, UnicodeDecodeError) as e:
        print(f'Fehler: Quellprogramm nicht lesbar: {e}', file=sys.stderr)
        return RC_AUFRUF
    if zeilen and zeilen[-1] == '':
        zeilen.pop()

    erg = verarbeite(zeilen)
    if not erg.band and erg.anzahl_fehler == 0:
        erg.fehler(0, 'Quellprogramm enthaelt keinen Befehl')
    rc = RC_FEHLER if erg.anzahl_fehler else RC_OK

    for m in erg.meldungen:
        print(f'{os.path.basename(quelle)}: {m}', file=sys.stderr)
    if os.path.exists(obj):
        os.remove(obj)                            # alte Datei nie stehen lassen
    if rc == RC_OK:
        with open(obj, 'w', encoding='ascii', newline='\n') as f:
            f.write(obj_text(erg))
    if not args.keine_lst:
        with open(lst, 'w', encoding='utf-8', newline='\n') as f:
            f.write(lst_text(erg, os.path.basename(quelle), rc))
    print(f'{erg.anzahl_fehler} Fehler, {erg.anzahl_warnungen} Warnungen'
          + (f' · {os.path.basename(obj)} geschrieben ({len(band_text(erg))} Zeichen)' if rc == RC_OK else ''))
    return rc


if __name__ == '__main__':
    sys.exit(main())
