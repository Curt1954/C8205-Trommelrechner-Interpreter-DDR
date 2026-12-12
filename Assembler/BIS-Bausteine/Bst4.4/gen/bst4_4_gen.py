#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""bst4_4_gen.py - erzeugt bst4_4.asm (BIS-Baustein B 4.4, Ziffernausgabe mit Befehl 520), Version 0.01-011, 06.12.2026

Aenderungen: 0.01-011 Kopf des erzeugten Quelltextes: Zeile "Laden" auf drei Zeilen umgebrochen (war 363 Zeichen, c82ass erlaubt 255 je Zeile; Code und Plan unveraendert, .obj gleich 0.01-010); 0.01-010 Kopf des erzeugten Quelltextes: Messwerte des neuen Stands (Plan aus Lieferung 034), X1 keine dauerhafte Zelle mehr, ptr ohne Funktion, V = 0 und N = 0; Code und Plan unveraendert (.obj gleich 0.01-009); 0.01-009 Patchen kuerzer (Rueckkehr direkt ueber X1 statt ptr; kein Komma-Patch bei V = 0 oder N = 0), Platzierungsplan neu noetig; 0.01-008 Kopf des erzeugten Quelltextes: Messwerte des abgenommenen Stands (Plan 4), Read-only-Betrieb, Arbeitszellen; Code und Plan unveraendert; 0.01-007 Kopf des erzeugten Quelltextes (Anlauf, Patchen hinter dem ersten Zeichen, Platzierung); 0.01-006 kuerzere Vorbereitung (Vorzeichen erst bei p2, T = 0 nur im Zweig V = 0);
0.01-005 Patchen der Sprungzellen hinter dem ersten Zeichen (Leerschritt oder Komma), Anfangswert der Sprungzelle erst am Komma und am Ende; 0.01-004 Konstanten c_e und tb je Verwendung als eigene Zelle;
0.01-003 Modulvariable EINSPRUNG; 0.01-002 Kette bei einem ungeraden Vielfachen von 040 (Befehl 251 verknuepft mit ODER).

Aufruf: python3 gen/bst4_4_gen.py   (schreibt ../bst4_4.asm); wird von Assembler/asm_und_test.sh vor dem Assemblieren selbst ausgefuehrt.
Die Funktion baustein() liefert den Rumpf (Quelltextzeilen ab Zelle 0001) und wird auch vom direkten Testrahmen direkt/gen/direkt_gen.py benutzt.
Aufbau siehe Kopf von bst4_4_kette.py (Stufenkette) und den Kommentar im erzeugten Quelltext. Alle Adressen relativ (K2 = 1), Hauptleitadresse = Vielfaches von 0100 (251 040 verknuepft ODER).
"""
import os, sys
HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HIER)
from bst4_4_kette import Kette, sek, pos

S0A = int(os.environ.get('B44_S0A', '3'))                # Anfangssektor des Fensters A (zulaessig: 3, 4, 9, 10, 16, 22, 23, 29)
CODE0 = 0o001                                             # erste Zelle des Codes
EINSPRUNG = CODE0                                         # Adresse von einspr44 (ohne Plan = CODE0; mit Plan setzt lege_platz die neue Lage), vom direkten Testrahmen fuer das Aufrufwort gebraucht

# Arbeitszellen im Arbeitsbereich (abs, nie verschoben): Der Baustein schreibt nie in seine eigenen Spuren (Bahnsperrenschalter gesetzt, Read-only-Spuren).
# Dauerhaft (beim Laden von init_44 angelegt, nach jedem Aufruf wiederhergestellt): jw0 bis jw9; X1 seit 0.01-009 nicht mehr (jeder Patch schreibt das Rueckkehrwort neu, init_44 legt weiter 000 ptr an, ohne Funktion). Zellen, die weder das BIS (Tabelle 11) noch ein anderer Baustein belegt.
# Je Aufruf (Temporaere): freie Zellen und nicht gesperrte Zellen der Tabelle 11, die das BIS bei jedem Eintritt neu belegt (pr, k2adr, pm, pw, wort).
PERSIST = {'X': 0o7700, 'X1': 0o7701}
for _i, _a in enumerate((0o7703, 0o7706, 0o7707, 0o7711, 0o7712, 0o7713, 0o7714, 0o7716, 0o7731, 0o7732)): PERSIST['jw%d' % _i] = _a
TEMP = {'rs': 0o7735, 'r': 0o7736, 'iv': 0o7737, 'it': 0o7744, 'lzc': 0o7746,
        'dfv': 0o7760, 'ptr': 0o7767, 'aw': 0o7733, 'nsp': 0o7734, 'nz': 0o7743, 'nv': 0o7753, 'dum': 0o7754}      # 0.01-004: nidx, sx, exv, exe, dfe entfallen (Anlauf kuerzer)
ABSZ = dict(PERSIST); ABSZ.update(TEMP)
PLATZ_DATEI = os.path.join(HIER, 'bst4_4_platz.json')
PLAN = None
ENDE_BAUSTEIN = 0o1000
if not os.environ.get('B44_OHNE_PLATZ') and os.path.exists(PLATZ_DATEI):          # Platzierung (gen/bst4_4_platz.py): Arbeitszellen umsetzen
    import json
    PLAN = json.load(open(PLATZ_DATEI, encoding='utf-8'))
    for _n, _a in PLAN['work'].items():
        if _n in PERSIST: PERSIST[_n] = _a
        if _n in TEMP: TEMP[_n] = _a
    ABSZ = dict(PERSIST); ABSZ.update(TEMP)
COMMA, SP, MINUS, ZERO = '01530030', '0320030', '01000030', '0200030'    # Ausgabebefehle 030 "," / Leerschritt / "-" / Ziffer 0


def zeile(marke, op, opnd, kom):
    return '%-16s%-8s%-17s; %s' % (marke + (':' if marke else ''), op, opnd, kom)


def codezellen(L):
    """Zerlegt den Codebereich der Quelltextzeilen L (hinter 'equ 0001', vor der Stufenkette) in Zellen: Liste von dict(adr, marke, op, opnd, kom, zeile)."""
    zellen, adr, im_code = [], None, False
    for z in L:
        if 'Stufenkette (7 Spuren)' in z: break
        if z[16:24].strip() == 'equ':
            adr = int(z[24:41].split()[0], 8); im_code = True; continue
        if not im_code or z[16:24].strip() == 'abs': continue
        zellen.append({'adr': adr, 'marke': z[:16].strip().rstrip(':'), 'op': z[16:24].strip(), 'opnd': z[24:41].strip(), 'zeile': z})
        adr += 1
    return zellen


def codehash(zellen):
    import hashlib
    return hashlib.sha1('\n'.join('%s|%s|%s' % (z['marke'], z['op'], z['opnd']) for z in zellen).encode()).hexdigest()[:12]


def lege_platz(L, plan):
    """Setzt die Codezellen nach dem Plan (Zellenindex -> relative Adresse) neu in L; die Stufenkette folgt hinter der hoechsten Adresse (Vielfaches von 040)."""
    zellen = codezellen(L)
    if plan['hash'] != codehash(zellen):
        print('bst4_4_gen: Platzierungsplan passt nicht zum Code (Hash), wird ignoriert', file=sys.stderr)
        return None
    kopf = [z for z in L if z[16:24].strip() == 'abs']
    global EINSPRUNG
    for i, z in enumerate(zellen):
        if z['marke'] == 'einspr44': EINSPRUNG = plan['code'][str(i)]
    neu = sorted(((plan['code'][str(i)], z['zeile']) for i, z in enumerate(zellen)), key=lambda t: t[0])
    assert len({a for a, _ in neu}) == len(neu), 'Platzierungsplan: doppelte Adresse'
    out, naechste = list(kopf), None
    for a, zeile_ in neu:
        if a != naechste: out.append('                equ     0%o             ; Code ab Zelle %04o (Platzierung nach Sektoren)' % (a, a))
        out.append(zeile_)
        naechste = a + 1
    return out, neu[-1][0] + 1


def baustein(endmarke=True):
    """Liefert (zeilen, kette): Quelltextzeilen des Bausteins von Zelle 0001 bis hinter alle Spuren (ohne Hilfscode init_44)."""
    L = []
    a = L.append
    kopien = {}                                                # 0.01-004: c_e und tb je Verwendung als eigene Zelle (jede Kopie frei platzierbar)
    def C(marke, op, opnd, kom):
        if opnd in ('c_e', 'tb') and not os.environ.get('B44_OHNE_KOPIEN'):
            kopien[opnd] = kopien.get(opnd, 0) + 1
            opnd = '%s%d' % (opnd, kopien[opnd])
        a(zeile(marke, op, opnd, kom))
    for n, ad in sorted(ABSZ.items(), key=lambda t: t[1]):
        a(zeile(n, 'abs', '%05o' % ad, 'Arbeitszelle im Arbeitsbereich (nie verschoben, nicht in den Bausteinspuren)'))
    a('                equ     0%o             ; Code (Einsprung einspr44 = Zelle 0001)' % CODE0)
    # --- Vorbereitung: Rueckkehrwort, Betrag, Aufrufwort, Parameterindizes
    C('einspr44', '240', 'rs', '+44VN: Rückkehrwort 000 <Folgeadresse> sichern')
    C('', '220', 'c_e', 'AC := Adresse der Aufrufzelle (Folgeadresse - 1) im Adreßfeld')
    C('', '251', '0', 'R-Lesebefehl: AC := Aufrufwort 0 V N 7557 025')
    C('', '240', 'aw', 'Aufrufwort merken')
    C('', '200', 'm_v', 'V * 2^25 ausblenden')
    C('', '616', 'z17', '17 mal links drehen (Nullspur): V * 2^9, V als Index im Adreßfeld')
    C('', '240', 'iv', 'Index V')
    C('', '211', 'aw', 'Aufrufwort')
    C('', '200', 'm_n', 'N * 2^21 ausblenden')
    C('', '616', 'z21', '21 mal links drehen (Nullspur): N * 2^9')
    C('', '210', 'iv', 'V + N (N steht im AC)')
    C('', '240', 'it', 'Index T = V + N (Stellen insgesamt)')
    # --- Patch Komma/Ende ueber die Arbeitszellen jw (Speicherbefehl in der Arbeitszelle X, Rueckkehrwort in X1)
    def stor(marke, ix, wert, ret, text):
        C(marke, '211', ix, 'Index')
        C('', '210', 'tb', 'Tabellenbasis tti addieren (251 wird beim Laden nicht verschoben)')
        C('', '251', '0', 'AC := 240 jw(i-1) (Tabelle INS; i = 0 und i > 10: dum)')
        C('', '240', 'X', 'Speicherbefehl in die Arbeitszelle X (Ausführung dort; Folgezelle X1 enthält das Rückkehrwort)')
        C('', '211', 'c_' + ret, 'Rückkehrziel')
        C('', '240', 'X1', 'Rückkehrwort direkt in X1 (Ausführung: 240 jw in X, dann 000 Rückkehr in X1)')
        C('', '211', wert, text)
        C('', '000', 'X', 'ausführen: 240 jw: Sprungzelle patchen')
    # --- Fuehrende Nullen: Stellenzahl ueber 520 mit der Schwellenspur (Blatt n = Zahl der Stellen), s = min(10 - n, V - 1) Leerschritte
    C('p2', '211', 'iv', 'Index V')
    C('', '220', 'c_e', 'V - 1')
    C('', '040', 'v0', 'V = 0: Komma zuerst, keine Leerschritte')
    C('', '240', 'nsp', 'V - 1 merken')
    C('', '211', 'r1', 'Zahl (Wort = 2 * Z)')
    C('', '040', 'negat', 'negativ')
    C('', '240', 'r', 'Betrag (bleibt im AC)')
    C('', '000', 'thrb', 'Stellenzahl bestimmen (520 über die Schwellenspur; das Blatt lädt 10 - n)')
    C('cont', '240', 'lzc', 'führende Nullen (Index)')
    C('', '211', 'nsp', 'V - 1')
    C('', '220', 'lzc', '(V - 1) - führende Nullen')
    C('', '050', 'sok', 'V - 1 >= führende Nullen: s = führende Nullen')
    C('', '211', 'nsp', 'sonst s = V - 1')
    C('', '240', 'lzc', '')
    C('sok', '211', 'lzc', 's = Zahl der Leerschritte (bleibt in lzc fuer den Nachlauf)')
    C('', '210', 'tb', 'Tabellenbasis tti addieren')
    C('', '251', '040', 'AC := 000 b(s): Einsprung in die Stufe s (Tabelle JT)')
    C('', '240', 'dfv', 'Einsprung 000 b(s) merken (dfv: wird erst am Komma wieder gebraucht)')
    C('', '211', 'lzc', 's')
    C('', '220', 'c_e', 's - 1')
    C('', '040', 'go0', 's = 0: kein Leerschritt, Sprungzellen patchen')
    a(zeile('', 'dw', SP, 'ERSTES ZEICHEN: Leerschritt (AC bleibt s - 1); das Patchen läuft während der Ausgabe'))
    C('', '240', 'nz', 'verbleibende Leerschritte (der Zähler muss das Patchen überstehen)')
    # --- Patch Komma/Ende ueber die Arbeitszellen jw (Speicherbefehl in der Arbeitszelle X, Rueckkehrwort in X1)
    C('pat', '211', 'it', 'T')
    C('', '220', 'iv', 'N = T - V')
    C('', '220', 'c_e', 'N - 1')
    C('', '040', 'p1', 'N = 0: kein Komma, J(V-1) ist J(T-1): nur das Ende patchen')
    stor('patk', 'iv', 'wk', 'p1', 'Patchwort 000 komma_rtn')
    stor('p1', 'it', 'we', 'p2b', 'Patchwort 000 ende_rtn')
    C('p2b', '211', 'nz', 'verbleibende Leerschritte (Zähler in der Schleife im AC: 4 statt 6 Befehle je Leerschritt)')
    C('sl', '220', 'c_e', 'einer weniger')
    C('', '040', 'go', 'keiner mehr')
    a(zeile('', 'dw', SP, 'Ausgabebefehl Leerschritt (AC bleibt der Zähler)'))
    C('', '000', 'sl', '')
    C('go', '211', 'r', 'Betrag in den AC: Rest für die Kette')
    C('', '000', 'dfv', 'Einsprung in die Kette: dfv = 000 b(s)')
    C('go0', '241', 'nz', 's = 0: AC := 0, keine weiteren Leerschritte')
    C('', '000', 'pat', 'Sprungzellen patchen')
    C('v0', '211', 'it', 'V = 0: T = N')
    C('', '220', 'c_e', 'T - 1')
    C('', '040', 'vzeich', 'T = 0: nur das Vorzeichen')
    C('', '241', 'lzc', 's = 0, AC := 0')
    a(zeile('', 'dw', COMMA, 'ERSTES ZEICHEN: Ausgabebefehl Komma (T > 0, also N > 0)'))
    C('', '240', 'nz', 'keine Leerschritte')
    C('', '211', 'c_b0', 'Einsprung 000 b0')
    C('', '240', 'dfv', 'merken')
    C('', '211', 'r1', 'Zahl (Wort = 2 * Z)')
    C('', '040', 'negv', 'negativ')
    C('', '240', 'r', 'Betrag')
    C('', '000', 'p1', 'V = 0: kein Komma-Patch, nur das Ende patchen, danach über p2b und go in die Kette ab Stufe 0')
    C('negv', '221', 'r1', 'AC := -Wort')
    C('', '240', 'r', 'Betrag')
    C('', '000', 'p1', 'V = 0: nur das Ende patchen')
    # --- Komma hinter der letzten Stelle vor dem Komma (die Sprungzelle J(V-1) fuehrt hierher); weiter mit dem gesicherten Anfangswert der Sprungzelle
    a(zeile('komma_rtn', 'dw', COMMA, 'Ausgabebefehl Komma (AC bleibt der Rest)'))
    C('', '240', 'r', 'Rest retten (r wird nach dem Anlauf nicht mehr gebraucht)')
    C('', '211', 'iv', 'Index V')
    C('', '210', 'tb', 'Tabellenbasis tti addieren')
    C('', '251', '040', 'AC := Anfangswert von J(V-1) = 000 b(V) (Tabelle JT)')
    C('', '240', 'dfv', 'merken')
    C('', '211', 'r', 'Rest')
    C('', '000', 'dfv', 'weiter mit der nächsten Stufe')
    # --- Ende: Sprungzellen zuruecksetzen, Vorzeichen
    # Vorzeichen zuerst (kuerzester Abstand zur letzten Ziffer), danach die Sprungzellen zuruecksetzen (rst), dann Ruecksprung
    C('ende_rtn', '211', 'r1', 'Vorzeichen der Zahl')
    C('', '040', 'minus2', 'negativ')
    a(zeile('', 'dw', SP, 'Ausgabebefehl Leerschritt (030 $zr)'))
    C('', '000', 'rst', 'Sprungzellen zurücksetzen')
    C('minus2', 'dw', MINUS, 'Ausgabebefehl Minus (030 "-")')
    def rueck(marke, ix, ret):
        C(marke, '211', 'c_' + ret, 'Rückkehrziel')
        C('', '240', 'X1', 'Rückkehrwort direkt in X1 (Ausführung: 240 jw in X, dann 000 Rückkehr in X1)')
        C('', '211', ix, 'Index')
        C('', '210', 'tb', 'Tabellenbasis tti addieren')
        C('', '251', '0', 'AC := 240 jw(i-1) (Tabelle INS)')
        C('', '240', 'X', 'in die Arbeitszelle X')
        C('', '211', ix, 'Index')
        C('', '210', 'tb', 'Tabellenbasis tti addieren')
        C('', '251', '040', 'AC := Anfangswert der Sprungzelle (Tabelle JT)')
        C('', '000', 'X', 'ausführen: Sprungzelle zurücksetzen')
    rueck('rst', 'iv', 'p3')
    rueck('p3', 'it', 'p4')
    C('p4', '000', 'rs', 'Rücksprung')
    # T = 0: nur das Vorzeichen, nichts gepatcht, nichts zurückzusetzen
    C('vzeich', '211', 'r1', 'Vorzeichen der Zahl')
    C('', '040', 'minus', 'negativ')
    a(zeile('', 'dw', SP, 'Ausgabebefehl Leerschritt (030 $zr)'))
    C('', '000', 'rs', 'Rücksprung')
    C('minus', 'dw', MINUS, 'Ausgabebefehl Minus (030 "-")')
    C('', '000', 'rs', 'Rücksprung')
    C('negat', '221', 'r1', 'AC := -Wort')
    C('', '240', 'r', 'Betrag (bleibt im AC)')
    C('', '000', 'thrb', 'Stellenzahl bestimmen')
    # --- Nachlauf: Stellen hinter d0 (T > 10 oder V > 10), alle 0; Leerschritte bei Z = 0 und V > 10; Komma hinter der V-ten Stelle
    C('nach', '211', 'lzc', 's')
    C('', '220', 'c_10i', 's - 10')
    C('', '040', 'nn1', 's < 10: keine Leerschritte hinter d0')
    C('', '211', 'iv', 'Z = 0 und V >= 11: hinter d0 noch V - 11 Leerschritte')
    C('', '220', 'c_11i', 'V - 11')
    C('', '240', 'nsp', '')
    C('np', '211', 'nsp', '')
    C('', '220', 'c_e', 'einer weniger')
    C('', '040', 'np2', 'keiner mehr')
    C('', '240', 'nsp', '')
    a(zeile('', 'dw', SP, 'Ausgabebefehl Leerschritt'))
    C('', '000', 'np', '')
    C('np2', '211', 'it', 'T')
    C('', '220', 'iv', 'N = T - V')
    C('', '210', 'c_e', 'N + 1 Stellen bleiben (die letzte vor dem Komma, N hinter dem Komma)')
    C('', '240', 'nz', '')
    C('', '211', 'c_e', 'Komma hinter einer Null')
    C('', '240', 'nv', '')
    C('', '000', 'nl', '')
    C('nn1', '211', 'it', 'T')
    C('', '220', 'c_10i', 'T - 10 Nullen')
    C('', '240', 'nz', '')
    C('', '211', 'iv', 'V')
    C('', '220', 'c_10i', 'V - 10: Nullen bis zum Komma (<= 0: Komma schon gedruckt)')
    C('', '240', 'nv', '')
    C('nl', 'dw', ZERO, 'Ausgabebefehl Ziffer 0')
    C('', '211', 'nz', 'Zähler der Nullen')
    C('', '220', 'c_e', 'eine weniger')
    C('', '240', 'nz', '')
    C('', '220', 'c_e', 'noch eine übrig?')
    C('', '040', 'ende_rtn', 'nein: Ende')
    C('', '211', 'nv', 'Zähler bis zum Komma')
    C('', '220', 'c_e', 'einer weniger')
    C('', '240', 'nv', '')
    C('', '040', 'nl', 'schon vorbei')
    C('', '220', 'c_e', 'genau jetzt?')
    C('', '050', 'nl', 'noch nicht')
    a(zeile('', 'dw', COMMA, 'Ausgabebefehl Komma'))
    C('', '000', 'nl', '')
    # --- Konstanten (Arbeitszellen: abs am Anfang)
    if not kopien: C('c_e', 'dw', '01000', 'Adresseneinheit (1 im Adreßfeld)')
    C('c_10i', 'dw', '012000', '10 im Adreßfeld')
    C('c_11i', 'dw', '013000', '11 im Adreßfeld')
    C('m_v', 'dw', '03600000000', 'Maske der Bits 2^25 bis 2^28 (V)')
    C('m_n', 'dw', '0170000000', 'Maske der Bits 2^21 bis 2^24 (N)')
    C('c_b0', '000', 'b0', 'Einsprung in die Kette ab Stufe 0')
    for n in ('p1', 'p2b', 'p3', 'p4'):
        C('c_' + n, '000', n, 'Rückkehrziel')
    C('wk', '000', 'komma_rtn', 'Patchwort: Sprung zum Komma')
    C('we', '000', 'ende_rtn', 'Patchwort: Sprung zum Ende')
    if not kopien: C('tb', '000', 'tti', 'Tabellenbasis (Befehlswort mit K2 = 1: beim Laden um die Hauptleitadresse verschoben); Index + tb ergibt die Zelladresse für 251')
    for n in sorted(kopien):                                  # Kopien der Konstanten (je Verwendung eine Zelle)
        for k in range(1, kopien[n] + 1):
            if n == 'c_e': a(zeile('c_e%d' % k, 'dw', '01000', 'Adresseneinheit (1 im Adreßfeld), Kopie %d' % k))
            else: a(zeile('tb%d' % k, '000', 'tti', 'Tabellenbasis tti (K2 = 1), Kopie %d' % k))
    n_code = len(L) - 1 - len(ABSZ)                                   # Zellen des Codes (ohne die erste equ-Zeile)
    basis = ((CODE0 + n_code + 0o37) // 0o40) * 0o40       # erste Spur der Kette: Vielfaches von 040 hinter dem Code
    if PLAN:                                                  # Platzierung nach Sektoren (gen/bst4_4_platz.py)
        r = lege_platz(L, PLAN)
        if r:
            L[:] = r[0]
            basis = ((r[1] + 0o37) // 0o40) * 0o40
    if (basis // 0o40) % 2 == 0:                              # 251 040 verknuepft die Adresse mit 040 durch ODER (keine Addition): ttj = tti + 040 = tti | 040 verlangt tti = basis + 7 * 040 als Vielfaches von 0100,
        basis += 0o40                                         # also basis als ungerades Vielfaches von 040 (eine leere Spur davor; Sektorlagen aendern sich nicht)
    assert (basis + 0o40 * 7) % 0o100 == 0
    k = Kette(basis, S0A, endziel='nach', jw=True)
    global ENDE_BAUSTEIN
    ENDE_BAUSTEIN = max(0o1000, basis + 0o40 * 11)           # Hilfscode hinter der letzten Spur (11 Spuren ab basis)
    tti, ttj, zt, lt = basis + 0o40 * 7, basis + 0o40 * 8, basis + 0o40 * 9, basis + 0o40 * 10
    a('                equ     0%o             ; Stufenkette (7 Spuren)' % basis)
    L.extend(k.zeilen())
    # --- Tabellen: INS (240 J(i-1)), JT (000 b(i)), Nullspur mit Schwellenspur, Blattspur der Schwellenspur
    a('                equ     0%o             ; Tabelle INS: Speicherbefehl 240 J(i-1), i = 0 bis 31 (i = 0 und i > 10: Ersatzzelle dum)' % tti)
    for i in range(32):
        C('tti' if i == 0 else '', '240', 'jw%d' % (i - 1) if 1 <= i <= 10 else 'dum', 'INS(%d)' % i)
    a('                equ     0%o             ; Tabelle JT: Anfangswerte der Sprungzellen 000 b(i), i = 0 bis 15 (i >= 10: Nachlauf)' % ttj)
    for i in range(16):
        C('ttj' if i == 0 else ('jt%d' % i if 1 <= i <= 10 else ''), '000', 'b%d' % i if i < 10 else 'nach', 'JT(%d)' % i)
    # Nullspur: Positionen 0 bis 10 Schwellen t(1) bis t(11), Positionen 11 bis 31 Nullen (Drehung, Zusatzzelle der Schwellenspur)
    th = [None, 1] + [9 * 10 ** (j - 2) for j in range(2, 11)] + [1200000000]     # dwf-Werte: Wort = 2 * Wert; Summe der Worte bis j = 2 * 10^(j-1)
    zc = {}
    for j in range(1, 12):
        zc[sek(j - 1)] = ('thr' if j == 1 else '', 'dwf', '%d' % th[j], 'Schwelle t(%d): Summe bis hier 2 * 10^%d' % (j, j - 1))
    for p in range(11, 32):
        zc[sek(p)] = ('z21' if p == 11 else ('z17' if p == 15 else ''), 'dw', '0', 'Nullzelle (Drehbefehl 616 über die Nullspur)' + (', Position 11: 21 Drehungen' if p == 11 else ', Position 15: 17 Drehungen' if p == 15 else ''))
    a('                equ     0%o             ; Nullspur mit Schwellenspur (Positionen 0 bis 10) und Nullzellen (Positionen 11 bis 31)' % zt)
    # (nach Sektor geordnet ausgeben)
    for s in range(32):
        m, op, opnd, kom = zc[s]
        C(m, op, opnd, kom)
    # Blattspur der Schwellenspur: Blatt n (n = 0 bis 10) auf Sektor sek(n + 3): 211 kz(n) mit kz(n) = (10 - n) im Adreßfeld; 520 thr auf Sektor 29, Sprung auf Sektor 31
    lt_cells = {}
    for n in range(11):
        lt_cells[sek(n + 3)] = ('', '211', 'kz%d' % n, 'Blatt n = %d Stellen: AC := %d führende Nullen' % (n, 10 - n))
    lt_cells[29] = ('thrb', '520', 'thr', 'Stellenzahl: AC := Betrag - (n+2) Schwellen, Blatt auf Position 3 + n der Spur dieser Zelle + 1')
    lt_cells[30] = ('', 'dw', '0', 'wird von 520 übersprungen')
    lt_cells[31] = ('', '000', 'cont', 'hinter dem Blatt: weiter im Code')
    frei = [s for s in range(32) if s not in lt_cells]
    for n in range(11):
        lt_cells[frei[n]] = ('kz%d' % n, 'dw', '0%o' % ((10 - n) << 9), 'Konstante: %d führende Nullen im Adreßfeld' % (10 - n))
    a('                equ     0%o             ; Blattspur der Schwellenspur' % lt)
    for s in range(32):
        if s in lt_cells:
            m, op, opnd, kom = lt_cells[s]
            C(m, op, opnd, kom)
        else:
            C('', 'dw', '0', 'frei')
    return L, k


def kopf(ende_text=True):
    return """; bst4_4.asm - BIS-Baustein B 4.4 (Ausgabe von Festkommazahlen in Dezimalschreibweise, Variante I), ladbarer Streifen mit Hilfscode init_44 - erzeugt von gen/bst4_4_gen.py, nicht von Hand ändern
;
; Zweck:    Externbefehl +44VN, Ansprungzelle 7557 (Aufruf 0 "V" "N" 7557 025). Gibt die Festkommazahl in R1 (7773) als Dezimalzahl aus:
;           von d9 an V Ziffern vor und N Ziffern nach dem Komma (Rest abgeschnitten, nicht gerundet), führende Nullen als Leerschritt
;           (die Ziffer vor dem Komma immer), Komma nur bei N > 0, am Ende Vorzeichen: Minus bei negativ, sonst Leerschritt.
; Zahl:     FIPS-Festkomma (Wort = 2 * Z, negativ im Zweierkomplement über 33 Stellen, |Z| <= 2147483647), vorher kommagerecht aufbereitet.
; Verfahren (zeitoptimal, Befehl 520): Je Ziffer eine Stufe [520 Potenzspur | frei | 210 2p | Sprung zur nächsten Stufe]: 520 zieht die Potenz p so oft ab, bis der AC negativ ist, und
;           holt den nächsten Befehl auf einem Sektor, der von der Ziffer abhängt (das Blatt 030 <Ziffer>, ohne einen Befehl je Abzug); 210 stellt den Rest wieder her.
;           Komma und Ende der Ausgabe werden durch Patchen der Sprungzellen J(V-1) und J(T-1) (T = V + N) angezeigt, die Zellen werden am Ende zurückgesetzt (Tabellen INS und JT, Index im
;           Adreßfeld durch Drehen mit 616 über eine Nullspur). Führende Nullen: Stellenzahl über 520 mit der Schwellenspur, dann s Leerschritte und Einsprung in die Stufe s.
;           Anlauf: Das erste Zeichen (Leerschritt, bei V = 0 das Komma) wird vor dem Patchen ausgegeben; das Patchen läuft, während das Gerät dieses Zeichen ausgibt. Nur bei s = 0 (die erste Ziffer
;           ist das erste Zeichen) wird vor der Kette gepatcht. Den Anfangswert einer Sprungzelle holt erst komma_rtn (Komma) beziehungsweise rst (Ende) aus der Tabelle JT.
;           Bei V = 0 entfällt der Komma-Patch (der Weg springt zum Ende-Patch), bei N = 0 ebenfalls (Test T - V - 1 < 0 vor dem ersten Patch).
;           Lage: Codezellen, Konstanten (je Verwendung eine Kopie von c_e und tb) und Arbeitszellen liegen nach gen/bst4_4_platz.json (gen/bst4_4_platz.py, Simulated Annealing über die Sektorlage der
;           aufgezeichneten Anlaufpfade); gemessen mit GRAFIK (Wortzeit 104 us, 23 Aufrufe, 180 Zeichen, ohne Gerätezeit): Anlauf (Aufruf bis erstes Zeichen) im Mittel 91 ms (47 bis 153 ms),
;           Abstand Zeichen zu Zeichen im Mittel 16 ms (größter 59 ms beim Patchen hinter dem ersten Zeichen), Dauerleistung 64,4 Zeichen/s (Stanzer 50 Zeichen/s, Schreibwerk 12 Zeichen/s).
; Read-only:  Der Baustein schreibt zur Laufzeit in keine Zelle seiner eigenen Spuren (laden unter Bahnsperrenschalter 100000, ausführen unter 111111). Alle Zustände liegen in Arbeitszellen
;           des Arbeitsbereichs 7700 bis 7777: dauerhaft (von init_44 beim Laden angelegt, nach jedem Aufruf wiederhergestellt) jw0 bis jw9,
;           je Aufruf X, X1 (jeder Patch beschreibt es neu mit dem Rückkehrwort) und die Temporären (Lage im Kopf der abs-Zeilen).
;           Die Stufenkette springt über feste Zellen 000 jw<k> in die Arbeitszellen jw0 bis jw9; Komma und Ende zeigt der Baustein an, indem ein Speicherbefehl 240 jw<i>, in der Arbeitszelle X
;           ausgeführt, dort den Sprung auf komma_rtn beziehungsweise ende_rtn einträgt (Rückkehr über das Rückkehrwort in X1); rst stellt die Anfangswerte aus der Tabelle JT wieder her.
;           V > 10 oder V + N > 10: die Stellen hinter d0 sind 0 (Nachlauf); V > 10: die Zahl steht um 10^(V-10) größer vor dem Komma (Kommastellung gilt ab d9).
; Laden:    Hauptleitadresse vom Bediener (2 1 aaaa .), Vielfaches von 0100 (oktal; ein ungerades Vielfaches von 040 wie 0640, 0740, 1040 oder 1140 geht NICHT:
;           der Befehl 251 040 verknuepft ODER, dazu muss Bit 5 der absoluten Adresse von tti 0 sein; die Sektoren der Spuren müssen beim Laden erhalten bleiben).
;           Der Baustein ist ganz relativ geschrieben (K2 = 1).
;           Der Hilfscode init_44 wird mit Aufruf gestartet (Sofortbefehl 11 "init_44" 025), trägt die Anschlusszelle 7557 ein und kehrt mit 000 rs zurück (Halt im Stopp sx, wie bei B 2.3).
; Anschluss: 7557 = 000 <HLA + einspr44> (unbedingter Sprung).
; Hinweis:  Die Zelle 0000 und alles ab init_44 gehört nach dem Laden nicht mehr zum Baustein.
; Prüfung:  bst4_4_ladetest.sh in diesem Ordner (Rückgabecode 0): Laden über das BIS, Vergleich mit der Assemblerliste, Betrieb mit den Fällen auf dem Schreibwerk.
; Assemblieren: wie alle BIS-Bausteine (außer B 1.1) immer mit ;#VERSCHIEBEGRENZE=07540 und --BAUSTEIN, dazu --OHNE-ENDEKZ: c82ass -WARN=ALLE --BAUSTEIN --OHNE-ENDEKZ --QLISTE.
;#POSTCOMMAND=11"init_44"025.
;#VERSCHIEBEGRENZE=07540
;
                start                    ; Zählung beginnt bei 0000 (relativ zur Hauptleitadresse)
"""


def schluss():
    return """                equ     0%o             ; Hilfscode hinter allen bleibenden Zellen
; Hilfscode: nur beim Laden gebraucht, liegt hinter allen bleibenden Zellen und ist nach dem Laden frei
anschl44:       abs     07557            ; Ansprungzelle +44VN
r1:             abs     07773            ; R1, Übergabezelle der Zahl
init_44:        240     rs               ; Hilfscode ab hier, nach dem Laden frei (Start mit 025): Rückkehrwort (AC) sichern
                211     upruf_44         ; Sprung 000 einspr44 holen (Ansprungzelle 7557: unbedingter Sprung)
                240     anschl44         ; in Zelle 7557 schreiben
                211     cx1_44           ; 000 ptr: Anfangswert von X1 (ohne Funktion seit 0.01-009, jeder Patch schreibt X1 neu)
                240     X1               ; in X1 (Arbeitsbereich; jeder Patch schreibt X1 neu)
                211     jt1             ; Anfangswert 000 b(1) der Sprungzelle jw0
                240     jw0             ; dauerhaft in die Arbeitszelle jw0
                211     jt2             ; Anfangswert 000 b(2) der Sprungzelle jw1
                240     jw1             ; dauerhaft in die Arbeitszelle jw1
                211     jt3             ; Anfangswert 000 b(3) der Sprungzelle jw2
                240     jw2             ; dauerhaft in die Arbeitszelle jw2
                211     jt4             ; Anfangswert 000 b(4) der Sprungzelle jw3
                240     jw3             ; dauerhaft in die Arbeitszelle jw3
                211     jt5             ; Anfangswert 000 b(5) der Sprungzelle jw4
                240     jw4             ; dauerhaft in die Arbeitszelle jw4
                211     jt6             ; Anfangswert 000 b(6) der Sprungzelle jw5
                240     jw5             ; dauerhaft in die Arbeitszelle jw5
                211     jt7             ; Anfangswert 000 b(7) der Sprungzelle jw6
                240     jw6             ; dauerhaft in die Arbeitszelle jw6
                211     jt8             ; Anfangswert 000 b(8) der Sprungzelle jw7
                240     jw7             ; dauerhaft in die Arbeitszelle jw7
                211     jt9             ; Anfangswert 000 b(9) der Sprungzelle jw8
                240     jw8             ; dauerhaft in die Arbeitszelle jw8
                211     jt10             ; Anfangswert 000 b(10) der Sprungzelle jw9
                240     jw9             ; dauerhaft in die Arbeitszelle jw9
                000     rs               ; Rückkehr: Folgezelle der Ausführungszelle des Sofortbefehls (Stopp sx)
upruf_44:       000     einspr44         ; Inhalt der Ansprungzelle 7557: unbedingter Sprung zum Baustein
cx1_44:         000     ptr              ; Anfangswert von X1: Sprung in die Arbeitszelle ptr (ohne Funktion)
                end
""" % ENDE_BAUSTEIN


def main():
    L, k = baustein()
    text = kopf() + '\n'.join(L) + '\n' + schluss()
    open(os.path.join(HIER, '..', 'bst4_4.asm'), 'w', encoding='utf-8', newline='\n').write(text)
    print('bst4_4.asm geschrieben (%d Zeilen), Stufen auf den Sektoren %s' % (text.count('\n'), [k.b[i] & 31 for i in range(10)]))


if __name__ == '__main__':
    main()
