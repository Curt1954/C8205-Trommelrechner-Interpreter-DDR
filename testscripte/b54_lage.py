#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""b54_lage.py - Aufbau und Lagesuche fuer den BIS-Baustein B 5.4 (Festkommamultiplikation c = a * b * 10^(-p1)); erzeugt bst5_4.asm.
Kopie von b55_lage.py (gleiches Verfahren der Lage, gleicher Divisionsteil, Teiler D = 10^p1 statt Zb).

Zeitmodell wie testscripte/trommel_zeitmodell.py und fk_div_lage.py (Sektor n bei Takt 5n mod 32; Einzelbefehl: Operand ab Holzeit+2,
naechstes Holen 2 nach dem Operandzugriff; Sprung: naechstes Holen +4). Die Lage gilt nur bei einer Hauptleitadresse, die ein
Vielfaches von 040 ist (Sektor = Relativadresse mod 040).
Der Baustein steht hier als Liste von Ketten (KETTEN): gerade Befehlsfolgen, bedingte Spruenge fuehren aus der Kette heraus, jede Kette
endet mit einem unbedingten Sprung. Die Ketten werden nacheinander gelegt (Strahlsuche je Kette, Fuellspruenge erlaubt); Konstanten
liegen in Kopien auf dem jeweils guenstigsten Sektor; die Arbeitszellen werden aus den freien Zellen gewaehlt (Zufallssuche mit festem Keim).
Aufruf (aus dem Projektstamm):
  python3 testscripte/b54_lage.py einbau [<versuche=40> [<keim=1> [<endstrahl> [<anzahl=6>]]]]   sucht (Strahl B54_BEAM, Vorgabe 40), legt die besten <anzahl> Belegungen mit <endstrahl> neu und schreibt Assembler/BIS-Bausteine/Bst5.4/bst5_4.asm
  B54_BEAMS=40,120,400 vor dem Aufruf: jede Kette wird mit allen genannten Strahlbreiten gelegt, die mit den kleinsten Kosten bleibt (Nachbewertung je Kette)
  python3 testscripte/b54_lage.py bewerten                            nur Modellzeit einer Lage mit den gespeicherten Arbeitszellen
Die erzeugte .asm ist maßgeblich fuer den Assembler; geaendert wird der Baustein hier (KETTEN, KOPF) und dann neu erzeugt.
Die abgelegte Lage kommt aus testscripte/b54_lage_sa.py (oertliche Suche ueber die ganze Lage, Aufbau von hier). einbau ueberschreibt sie mit einer
langsameren Ausgangslage; danach b54_lage_sa.py suchen. Aendert sich in KETTEN eine Entscheidung, auch spur() in b54_lage_sa.py nachfuehren.
"""
import copy, os, random, sys

HIER = os.path.dirname(os.path.abspath(__file__))
ZIEL = os.environ.get('B54_ZIEL') or os.path.join(HIER, '..', 'Assembler', 'BIS-Bausteine', 'Bst5.4', 'bst5_4.asm')   # B54_ZIEL: andere Ausgabedatei (Versuche)
W = 0o600                      # Fenster 0000 bis 0577 (Relativadressen)
BEAM = int(os.environ.get('B54_BEAM', '40'))   # Strahlbreite der Kettensuche (Vorgabe 40)
BEAMS = [int(x) for x in os.environ.get('B54_BEAMS', '').split(',') if x.strip()]   # B54_BEAMS=40,120,400: jede Kette mit allen Breiten legen, die mit den kleinsten Kosten behalten
SPR = ('000', '040', '050', '170')

# freie Arbeitszellen fuer Bausteine (Tabelle 11 der BIS-Dokumentation: ohne gesperrte Zellen, ohne jw0 bis jw9 von B 4.4, ohne 7770 bis 7777)
FREI = [0o7700, 0o7701, 0o7702, 0o7704, 0o7710, 0o7733, 0o7734, 0o7735, 0o7736, 0o7737, 0o7742, 0o7743, 0o7744, 0o7745, 0o7746,
        0o7747, 0o7751, 0o7752, 0o7753, 0o7754, 0o7755, 0o7757, 0o7760, 0o7761, 0o7763, 0o7764, 0o7765, 0o7766, 0o7767]
ARBEIT = ['rs', 'mod', 'za', 'ua', 'ub', 'dd', 'ddm', 'dsh', 'lo', 'hi', 'cn', 't']
ARBTEXT = {'rs': 'Rueckkehrwort', 'mod': '0 = ohne Rueckspeicherung, sonst mit', 'za': 'Multiplikand Zc (der groessere Betrag / 2)',
           'ua': '|a| (Wort)', 'ub': '|b| (Wort)', 'dd': 'Teiler D = 10^p1', 'ddm': 'D - 1',
           'dsh': 'Schieberegister der Bits des Multiplikators (mit Endmarke)', 'lo': 'Produkt P, niederer Teil (Basis 2^31); in der Division Schieberegister y',
           'hi': 'Produkt P, hoeherer Teil; in der Division Rest r', 'cn': 'Zaehler der Division (215 je Schritt)', 't': 'Zwischenzelle (Ergebniswort)'}
FEST = {'r1': 0o7773, 'r3': 0o7774, 'z12': 0o7644}
KONST = {'c_eins': ('dw', '1', '1'), 'c_zwei': ('dw', '2', '2'), 'c_null': ('dw', '0', '0 (214 c_null: AC := 2 AC)'), 'c_e1': ('dw', '01000', 'Adresseneinheit'),
         'm_p1': ('dw', '07000', 'Maske der Bits 9 bis 11 (p1 * 01000)'), 'c_tab': ('000', 'tab', 'Adresse der Tabelle 10^p1 im Adressfeld (wird verschoben)'),
         'c31': ('dw', '020000000000', '2^31'), 'c_sent': ('dw', '040000000000', 'nur Bit 32: Endmarke im Schieberegister dsh'),
         'c_cn': ('dw', '037777777774', 'Zaehler: 31 Durchlaeufe der Division'), 'c_max': ('dw', '037777777777', '2^32 - 1')}


HEADM = [('215', 'dsh', 'naechstes Bit des Multiplikators nach Bit 32'), ('240', 'dsh', ''), ('040', '@m1', 'Bit 1 (oder Endmarke)'), ('000', '@m0', 'Bit 0')]


def tail(k):
    """Ende eines Divisionsschritts: y ablegen, Zaehler schieben, je nach naechstem Dividendenbit nach d0 oder d1 (verdoppelt, kein Kopf)."""
    return [('240', 'lo', 'y := neues y'), ('040', '@x%d' % k, 'naechstes Dividendenbit 1'), ('215', 'cn', 'Zaehler schieben'),
            ('240', 'cn', ''), ('040', '@d0', 'weiter, Bit 0'), ('000', '@dx', 'fertig')]


def xkette(k):
    return ('x%d' % k, [('215', 'cn', 'Zaehler schieben'), ('240', 'cn', ''), ('040', '@d1', 'weiter, Bit 1'), ('000', '@dx', 'fertig')])


# Ketten: (Marke, Gewicht, Befehle). Gewicht: geschaetzte Durchlaeufe je Aufruf (nur fuer die Kettensuche; b54_lage_sa.py zaehlt genau).
KETTEN = [
    ('d0', 15.5, [('215', 'hi', 'Dividendenbit 0: AC := 2 r'), ('220', 'dd', '2 r - D'), ('040', '@n0', 'negativ: Quotientenbit 0'),
                  ('240', 'hi', 'r := 2 r - D'), ('215', 'lo', 'y := 2 y'), ('210', 'c_eins', '+ Quotientenbit 1')] + tail(0)),
    (*xkette(0)[:1], 7.75, xkette(0)[1]),
    ('n0', 7.75, [('210', 'dd', 'AC := 2 r'), ('240', 'hi', 'r := 2 r'), ('215', 'lo', 'y := 2 y (Quotientenbit 0)')] + tail(1)),
    (*xkette(1)[:1], 3.9, xkette(1)[1]),
    ('d1', 15.5, [('215', 'hi', 'Dividendenbit 1: AC := 2 r'), ('220', 'ddm', '2 r + 1 - D'), ('040', '@n1', 'negativ: Quotientenbit 0'),
                  ('240', 'hi', 'r := 2 r + 1 - D'), ('215', 'lo', 'y := 2 y'), ('210', 'c_eins', '+ Quotientenbit 1')] + tail(2)),
    (*xkette(2)[:1], 7.75, xkette(2)[1]),
    ('n1', 7.75, [('210', 'dd', 'AC := 2 r + 1'), ('240', 'hi', 'r := 2 r + 1'), ('215', 'lo', 'y := 2 y (Quotientenbit 0)')] + tail(3)),
    (*xkette(3)[:1], 3.9, xkette(3)[1]),
    ('fl', 16, [('214', 'c_null', 'hoechstes Bit suchen: AC := 2 AC'), ('050', '@fl', 'noch nicht in Bit 32'),
                ('214', 'c_null', 'hoechstes Bit hinaus, naechstes nach Bit 32')] + HEADM[1:]),
    ('m0', 3, [('215', 'lo', 'Bit 0: P := 2 P; AC := 2 lo'), ('220', 'c31', '2 lo - 2^31'), ('040', '@m0n', 'negativ: kein Uebertrag'),
                 ('240', 'lo', 'lo := 2 lo - 2^31'), ('215', 'hi', 'hi := 2 hi + 1'), ('210', 'c_eins', ''), ('240', 'hi', '')] + HEADM),
    ('m0n', 1.5, [('210', 'c31', 'AC := 2 lo'), ('240', 'lo', 'lo := 2 lo'), ('215', 'hi', 'hi := 2 hi'), ('240', 'hi', '')] + HEADM),
    ('m1', 4, [('330', 'c_sent', 'Endmarke? (Vergleich AC mit nur Bit 32, keine Operation)'), ('170', '@mfert', 'ja: Produkt fertig'),
                 ('215', 'lo', 'Bit 1: P := 2 P + Zc; AC := 2 lo'), ('220', 'c31', '2 lo - 2^31'), ('040', '@m1n', 'negativ: kein Uebertrag aus 2 lo'),
                 ('210', 'za', '2 lo - 2^31 + Zc'), ('220', 'c31', '2 lo - 2^32 + Zc'), ('040', '@m1c', 'negativ: ein Uebertrag'),
                 ('240', 'lo', 'zwei Uebertraege: lo := 2 lo + Zc - 2^32'), ('215', 'hi', 'hi := 2 hi + 2'), ('210', 'c_zwei', ''), ('240', 'hi', '')] + HEADM),
    ('m1c', 0.8, [('210', 'c31', 'AC := 2 lo + Zc - 2^31'), ('240', 'lo', 'lo'), ('215', 'hi', 'hi := 2 hi + 1'), ('210', 'c_eins', ''), ('240', 'hi', '')] + HEADM),
    ('m1n', 1.5, [('210', 'za', 'AC := 2 lo + Zc - 2^31'), ('040', '@m1o', 'negativ: kein Uebertrag'), ('240', 'lo', 'lo := 2 lo + Zc - 2^31'),
                   ('215', 'hi', 'hi := 2 hi + 1'), ('210', 'c_eins', ''), ('240', 'hi', '')] + HEADM),
    ('m1o', 0.8, [('210', 'c31', 'AC := 2 lo + Zc'), ('240', 'lo', 'lo := 2 lo + Zc'), ('215', 'hi', 'hi := 2 hi'), ('240', 'hi', '')] + HEADM),
    ('beginn', 1, [('211', 'rs', 'Rueckkehrwort'), ('220', 'c_e1', 'AC := Adresse der Aufrufzelle (Folgeadresse - 1) im Adressfeld'),
                   ('251', '0', 'R-Lesebefehl: AC := Aufrufwort p1 * 2^30 + 754x * 01000 + 025'), ('616', 'z12', '12 mal links drehen (Nullspur): p1 auf die Bits 9 bis 11'),
                   ('200', 'm_p1', 'p1 * 01000 ausblenden'), ('210', 'c_tab', '+ Adresse der Tabelle'), ('251', '0', 'R-Lesebefehl: AC := D = 10^p1'),
                   ('240', 'dd', 'dd := D'), ('220', 'c_eins', ''), ('240', 'ddm', 'ddm := D - 1'), ('311', 'r1', 'a = 0?'), ('170', '@esp', 'ja: Ergebnis 0 (AC = 0)'),
                   ('050', '@aw', 'a > 0: AC = |a|'), ('221', 'r1', 'AC := -a = |a|'), ('000', '@aw', '')]),
    ('aw', 1, [('240', 'ua', 'ua := |a|'), ('241', 'hi', 'hi := 0'), ('311', 'r3', 'b = 0?'), ('170', '@esp', 'ja: Ergebnis 0 (AC = 0)'),
               ('050', '@bw', 'b > 0: AC = |b|'), ('221', 'r3', 'AC := -b = |b|'), ('000', '@bw', '')]),
    ('bw', 1, [('240', 'ub', 'ub := |b|'), ('220', 'ua', '|b| - |a|'), ('050', '@ma', '|b| >= |a|: Multiplikator a'),
               ('213', 'ua', 'Multiplikator b: AC := |a| / 2 = Zc'), ('240', 'za', ''), ('240', 'lo', 'P := Zc (hoechstes Bit des Multiplikators)'),
               ('211', 'ub', ''), ('210', 'c_eins', 'AC := |b| + 1 (Endmarke in Bit 0)'), ('000', '@fl', '')]),
    ('ma', 0.5, [('213', 'ub', 'AC := |b| / 2 = Zc'), ('240', 'za', ''), ('240', 'lo', 'P := Zc (hoechstes Bit des Multiplikators)'),
                 ('211', 'ua', ''), ('210', 'c_eins', 'AC := |a| + 1 (Endmarke in Bit 0)'), ('000', '@fl', '')]),
    ('mfert', 1, [('211', 'hi', 'Ueberlauf, wenn Hochteil >= D (dann P / D >= 2^31)'), ('220', 'dd', ''), ('050', '@ueber', ''),
                  ('311', 'ddm', 'p1 = 0 (D = 1)?'), ('170', '@dx', 'ja: Ergebnis ist lo, keine Division'),
                  ('211', 'c_cn', 'Zaehler'), ('240', 'cn', ''), ('211', 'lo', 'y := 4 lo: die 31 Bits von lo ab Bit 32'), ('214', 'lo', '(lo + lo) * 2'),
                  ('240', 'lo', ''), ('040', '@d1', 'erstes Dividendenbit 1'), ('000', '@d0', 'erstes Dividendenbit 0')]),
    ('ueber', 0.01, [('211', 'c_max', 'kuenstlicher Ueberlauf: AC := 2^32 - 1'), ('210', 'c_eins', '+ 1: Ueberlauf (FUE, US), Halt vor dem naechsten Befehl'),
                     ('000', 'rs', 'Wiederaufnahme: Rueckkehr ohne Ergebnis')]),
    ('dx', 1, [('215', 'lo', 'Wort := 2 * Quotient'), ('240', 't', ''), ('211', 'r1', 'a'), ('050', '@sp', 'a >= 0'), ('211', 'r3', 'a < 0: b'),
               ('050', '@neg', 'b >= 0: negativ'), ('000', '@pos', '')]),
    ('sp', 0.5, [('211', 'r3', 'a >= 0: b'), ('050', '@pos', 'b >= 0: positiv'), ('000', '@neg', '')]),
    ('neg', 0.5, [('221', 't', 'AC := -Wort'), ('000', '@esp', '')]),
    ('pos', 0.5, [('211', 't', 'AC := Wort'), ('000', '@esp', '')]),
    ('esp', 1, [('240', 't', 't := Ergebnis'), ('311', 'mod', 'mit Rueckspeicherung?'), ('170', '@eend', 'nein'), ('211', 't', ''), ('240', 'r1', 'R1 := Ergebnis'),
                ('000', '@eend', '')]),
    ('eend', 1, [('211', 't', 'AC := Ergebnis'), ('000', 'rs', 'Rueckkehr')]),
]
FIXKETTEN = [('einspr_o', 1, [('240', 'rs', '7542: Rueckkehrwort 000 <Folgeadresse> sichern'), ('241', 'mod', 'mod := 0 (ohne Rueckspeicherung)'), ('000', '@beginn', '')]),
             ('einspr_m', 4, [('240', 'rs', '7543: Rueckkehrwort sichern'), ('211', 'c_eins', 'AC := 1'), ('240', 'mod', 'mod := 1 (mit Rueckspeicherung)'), ('000', '@beginn', '')])]


def nxt(t, s):
    return t + ((5 * s - t) % 32)


class Lage:
    def __init__(self, arb):
        self.arb = arb                      # logischer Name -> Adresse
        self.zell = {}                      # Relativadresse -> (op, operand, kommentar, marke)
        self.konst = {}                     # Relativadresse -> Konstantenname
        self.zop = {}                       # Relativadresse eines Befehls -> Adresse der Konstantenkopie
        self.marke = {}                     # Marke -> Relativadresse
        self.eintritt = {}                  # Marke -> Liste (Holzeit des Sprungs, Gewicht)
        self.kosten = 0.0

    def osek(self, od):
        if od in self.arb: return self.arb[od] & 31
        if od in FEST: return FEST[od] & 31
        return None

    def belegt(self, a):
        return a in self.zell or a in self.konst or a == 0


def konst_wahl(lage, extra_k, extra_b, c, a, t, op='211'):
    """Kopie der Konstanten c fuer den Befehl in a (geholt bei t): (Operandzeit, Adresse, neu?).
    Guenstig sind die Sektoren a+26 und a+7 (der naechste Befehl folgt dann ohne Wartezeit); frei werdende Kopien liegen von oben nach unten."""
    best = None
    d = 1 if op == '330' else 2
    kop = [x for x, n in list(lage.konst.items()) + list(extra_k.items()) if n == c]
    for x in kop:
        ot = nxt(t + d, x & 31)
        if best is None or ot < best[0]: best = (ot, x, False)
    gut = ((a + 26) % 32, (a + 7) % 32, (a + 20) % 32)
    for rang, s in enumerate(list(gut) + [q for q in range(32) if q not in gut]):
        ot = nxt(t + d, s)
        if best is not None and best[0] <= ot: continue
        for x in range(W - 32 + s, 0, -32):        # von oben: Code waechst von unten
            if not lage.belegt(x) and x not in extra_b:
                best = (ot, x, True); break
        if best is not None and rang >= 2 and best[2] is not None: break
    return best


def schritt(lage, st, op, od, gew):
    """Fuehrt den Befehl op in Zustand st aus; liefert (Zeitpunkt fruehestes naechstes Holen, neuer Zustand ohne Adresse)."""
    t, a, lst, bel, kz, pen = st
    kz = dict(kz); bel = set(bel); lst = list(lst)
    if op in SPR:
        e = t + 4
        if od.startswith('@') and od[1:] in lage.marke and op != '000':
            z = lage.marke[od[1:]]
            pen += gew * 0.5 * (nxt(t + 4, z & 31) - (t + 4))
        lst.append((a, op, od, None))
        return e, (t, a, lst, bel, kz, pen)
    if op == '251':
        e = t + 2 + 16 + 2
        lst.append((a, op, od, None)); return e, (t, a, lst, bel, kz, pen)
    s = lage.osek(od)
    d = 1 if op == '330' else 2                 # 330: Operandzugriff ab +1, naechstes Holen 3 danach
    if s is not None:
        ot = nxt(t + d, s)
        oz = None
    else:
        ot, oz, neu = konst_wahl(lage, kz, bel, od, a, t, op)
        if neu:
            kz[oz] = od; bel.add(oz)
    e = ot + (3 if op == '330' else 2) + (12 if op == '616' else 0)
    lst.append((a, op, od, oz))
    return e, (t, a, lst, bel, kz, pen)


def kette_legen(lage, marke, gew, bef, fest=None):
    """Strahlsuche fuer eine Kette; legt das Ergebnis in lage fest."""
    ein = lage.eintritt.get(marke, [])
    if fest is not None:
        anf = [fest]
    else:
        anf = [x for x in range(1, W) if not lage.belegt(x)]
    def tstart(x):
        if not ein: return 5 * (x & 31) - 32, 0.0
        tot = sum(g for _, g in ein)
        tj, gj = max(ein, key=lambda e: e[1])
        t0 = nxt(tj + 4, x & 31)
        pen = sum(g * (nxt(tj2 + 4, x & 31) - tj2) for tj2, g in ein if (tj2, g) != (tj, gj))
        return t0, pen + gj * (t0 - tj) - 0.0 * tot
    st = []
    je_sektor = {}
    for x in anf:                                   # je Sektor ein Anfang (der kleinste freie Platz), sonst fuellen gleiche Sektoren die Strahlbreite
        je_sektor.setdefault(x & 31, x)
    for x in je_sektor.values():
        t0, pen = tstart(x)
        st.append((t0, x, [], {x}, {}, pen))
    st.sort(key=lambda s: gew * s[0] + s[5]); st = st[:BEAM * 2]
    t_ref = {id(s): s[0] for s in st}
    st = [(s, s[0]) for s in st]                 # (Zustand, Startzeit)
    for i, (op, od, _) in enumerate(bef):
        neu = []
        letzt = i == len(bef) - 1
        for s, t0 in st:
            e, s2 = schritt(lage, s, op, od, gew)
            t, a, lst, bel, kz, pen = s2
            if letzt:
                # Ende: unbedingter Sprung
                if od.startswith('@') and od[1:] in lage.marke:
                    ende = nxt(e, lage.marke[od[1:]] & 31)
                elif od == 'rs':
                    ende = nxt(e, lage.arb['rs'] & 31)
                else:
                    ende = e
                neu.append(((ende, a, lst, bel, kz, pen), t0))
                continue
            n = a + 1
            if n < W and not lage.belegt(n) and n not in bel:
                tn = nxt(e, n & 31)
                b2 = set(bel); b2.add(n)
                neu.append(((tn, n, lst, b2, kz, pen), t0))
                # Fuellsprung in n nach b
                kand = {}
                for b in range(1, W):
                    if not lage.belegt(b) and b not in bel and b != n:
                        kand.setdefault(b & 31, b)
                for b in sorted(kand.values(), key=lambda b: nxt(tn + 4, b & 31))[:2]:
                    b3 = set(bel); b3.update((n, b))
                    neu.append(((nxt(tn + 4, b & 31), b, lst + [(n, '000', '=%d' % b, None)], b3, kz, pen), t0))
        neu.sort(key=lambda z: gew * (z[0][0] - z[1]) + z[0][5] + (z[1] if not ein else 0) * 0)
        st = neu[:BEAM]
        if not st:
            raise RuntimeError('keine Lage fuer Kette ' + marke)
    (tend, a, lst, bel, kz, pen), t0 = st[0]
    # festschreiben
    erste = lst[0][0]
    lage.marke[marke] = erste
    kom = {j: c for j, (_, _, c) in enumerate(bef)}
    j = 0
    for x, op, od, oz in lst:
        if od.startswith('='):
            lage.zell[x] = ('000', '@' + str(od[1:]), 'Fuellsprung', None)
            continue
        lage.zell[x] = (op, od, kom[j], marke if j == 0 else None)
        if oz is not None: lage.zop[x] = oz
        j += 1
    for x, c in kz.items():
        lage.konst[x] = c
    # Eintritte der Ziele vermerken (Holzeiten im festgeschriebenen Weg nachrechnen)
    tt = t0; ki = 0
    for idx, (x, op, od, oz) in enumerate(lst):
        tf = nxt(tt, x & 31) if idx else t0
        if od.startswith('='):
            tt = tf + 4; continue
        if op in SPR:
            if od.startswith('@') and od[1:] not in lage.marke:
                lage.eintritt.setdefault(od[1:], []).append((tf, gew * (1.0 if op == '000' else 0.5)))
            tt = tf + 4
        elif op == '251':
            tt = tf + 20
        else:
            s = lage.osek(od)
            ot = nxt(tf + (1 if op == '330' else 2), s if s is not None else (oz & 31))
            tt = ot + (3 if op == '330' else 2) + (12 if op == '616' else 0)
    lage.kosten += gew * (tend - t0) + pen
    return tend - t0


def legen(arb):
    lage = Lage(arb)
    for k in range(8):                           # Tabelle 10^p1 ganz oben (nicht zeitkritisch, 251 liest sie einmal je Aufruf)
        lage.konst[W - 8 + k] = 'tab%d' % k
    lage.marke['tab'] = W - 8
    # feste Einsprungketten (0001 und 0004); Zelle 0000 bleibt frei
    for marke, gew, bef in FIXKETTEN:
        adr = 1 if marke == 'einspr_o' else 4
        t = 5 * adr
        a = adr
        for i, (op, od, c) in enumerate(bef):
            if i == 0: lage.marke[marke] = a
            if op in SPR:
                if od.startswith('@') and od[1:] not in lage.marke:
                    lage.eintritt.setdefault(od[1:], []).append((t, 0.5))
                lage.zell[a] = (op, od, c, marke if i == 0 else None)
                t = nxt(t + 4, (a + 1) & 31)
            else:
                s = lage.osek(od)
                if s is None:
                    ot, oz, neu = konst_wahl(lage, {}, set(), od, a, t, op)
                    if neu: lage.konst[oz] = od
                    lage.zop[a] = oz
                    s = oz & 31
                lage.zell[a] = (op, od, c, marke if i == 0 else None)
                t = nxt(nxt(t + 2, s) + 2, (a + 1) & 31)
            a += 1
    zeiten = {}
    global BEAM
    for marke, gew, bef in KETTEN:
        if not BEAMS:
            zeiten[marke] = kette_legen(lage, marke, gew, bef)
            continue
        beste = None
        b0 = BEAM
        for b in BEAMS:                          # je Kette mehrere Strahlbreiten, kleinste Kosten behalten
            BEAM = b
            l2 = copy.deepcopy(lage)
            try:
                z = kette_legen(l2, marke, gew, bef)
            except RuntimeError:
                continue
            if beste is None or l2.kosten < beste[0].kosten:
                beste = (l2, z)
        BEAM = b0
        if beste is None: raise RuntimeError('keine Lage fuer Kette ' + marke)
        lage, zeiten[marke] = beste
    return lage, zeiten


KOPF = [
    '; bst5_4.asm - BIS-Baustein B 5.4 (Festkommamultiplikation c = a * b * 10^(-p1)), ladbarer Streifen mit Hilfscode init_54',
    ';             ERZEUGT von testscripte/b54_lage.py (Aufbau und Lage); nicht von Hand aendern, sondern dort aendern und neu erzeugen.',
    ';',
    '; Zweck:    Externbefehl-Anschluss 7542 (ohne Rueckspeicherung) und 7543 (mit Rueckspeicherung), Aufruf 025 <Anschlusszelle>, Korrekturfaktor p1 (0 bis 7) in z0 bis z2 des Aufrufworts',
    ';           (p1 * 2^30 + Ansprungzelle * 01000 + 025). a = R1 (7773), b = R3 (7774), Zahlen im Festkommaformat dwf (Wort = 2 * Z, |Z| <= 2147483647).',
    ';           7542: AC := a * b * 10^(-p1), R1 und R3 unveraendert. 7543: R1 := AC := a * b * 10^(-p1), R3 bleibt.',
    '; Verfahren: D = 10^p1 aus einer Tabelle (R-Lesebefehl 251 ueber c_tab). Betraege |a|, |b|; Multiplikator ist der kleinere Betrag (kuerzere Horner-Schleife),',
    ';           Multiplikand Zc = der andere Betrag / 2 (213: Laden mit Rechtsverschiebung). Hoechstes Bit des Multiplikators: AC := |m| + 1 (Endmarke in Bit 0),',
    ';           Linksschieben mit 214 c_null, bis Bit 32 gesetzt ist; zweiwortiges Produkt P = Zc * Zm (Basis 2^31) nach Horner ueber die Bits von oben:',
    ';           P := 2 P bzw. 2 P + Zc, die Bits stehen mit der Endmarke im Schieberegister dsh (wie B 5.5). Ueberlaufpruefung: P / D >= 2^31 genau dann, wenn Hochteil >= D;',
    ';           p1 = 0 (D = 1): Ergebnis ist der niedere Teil, keine Division; sonst Division P / D in 31 Schritten wie B 5.5 (Schieberegister y, Rest r < D,',
    ';           Vergleich 2 r - D bzw. 2 r + 1 - D). Ergebnis abgeschnitten (gegen Null), Vorzeichen zuletzt aus R1 und R3. a = 0 oder b = 0 liefert 0 (Weg ueber esp).',
    ';           Der Operand Z = -2^31 (Wort -2^32) fuehrt (ausser mit 0) ueber die Negation zum Ueberlauf (wie bei fk_mul).',
    '; Ueberlauf: |Ergebnis| > 2^31 - 1: kuenstlicher Ueberlauf (AC := 2^32 - 1, + 1): FUE und US, Halt vor dem naechsten Befehl; die Wiederaufnahme kehrt ohne Ergebnis zurueck (R1 bleibt).',
    '; Lage:     zeitoptimiert (Sektor n bei Takt 5n mod 32, Modell testscripte/trommel_zeitmodell.py); wirkt nur bei einer Hauptleitadresse, die ein Vielfaches',
    ';           von 040 ist (sonst rechnet der Baustein richtig, nur langsamer). Einsprung einspr_o = 0001, einspr_m = 0004 (fest).',
    '; Read-only: Der Baustein schreibt zur Laufzeit nur in nicht gesperrte Zellen des Arbeitsbereichs 7700 bis 7777 (Tabelle 11 der BIS-Dokumentation), nie unter 02000 und',
    ';           nicht in die dauerhaften Zellen jw0 bis jw9 von B 4.4. Drehbefehl 616 ueber die Nullspur 7644 des Minimalprogramms (12 Drehungen, nur gelesen).',
    '; Laden:    Hauptleitadresse vom Bediener (2 1 aaaa .), beliebig (der Baustein ist ganz relativ geschrieben, K2 = 1). Hilfscode init_54 wird mit Aufruf gestartet',
    ';           (Sofortbefehl 11 "init_54" 025), traegt 7542 und 7543 ein und kehrt mit 000 rs zurueck (Halt im Stopp sx, wie bei B 2.3 und B 4.4).',
    '; Anschluss: 7542 = 000 <HLA + einspr_o>, 7543 = 000 <HLA + einspr_m> (unbedingte Spruenge).',
    '; Hinweis:  Die Zelle 0000 und alles ab init_54 gehoert nach dem Laden nicht mehr zum Baustein.',
    '; Assemblieren: wie alle BIS-Bausteine (ausser B 1.1) immer mit ;#VERSCHIEBEGRENZE=07540 und --BAUSTEIN, dazu --OHNE-ENDEKZ: c82ass -WARN=ALLE --BAUSTEIN --OHNE-ENDEKZ --QLISTE.',
    ';#POSTCOMMAND=11"init_54"025.',
    ';#VERSCHIEBEGRENZE=07540',
    ';#ASMOPTIONEN --BAUSTEIN --OHNE-ENDEKZ',
    ';',
]
FUSS = [
    '; Hilfscode: nur beim Laden gebraucht, liegt hinter allen bleibenden Zellen und ist nach dem Laden frei',
    'anschl_o:       abs     07542            ; Ansprungzelle ohne Rueckspeicherung',
    'anschl_m:       abs     07543            ; Ansprungzelle mit Rueckspeicherung',
    'init_54:        240     rs               ; Hilfscode ab hier, nach dem Laden frei (Start mit 025): Rueckkehrwort (AC) sichern',
    '                211     upruf_o          ; Sprung 000 einspr_o holen (Ansprungzelle 7542: unbedingter Sprung)',
    '                240     anschl_o         ; in Zelle 7542 schreiben',
    '                211     upruf_m          ; Sprung 000 einspr_m holen (Ansprungzelle 7543: unbedingter Sprung)',
    '                240     anschl_m         ; in Zelle 7543 schreiben',
    '                000     rs               ; Rueckkehr: Folgezelle der Ausfuehrungszelle des Sofortbefehls (Stopp sx)',
    'upruf_o:        000     einspr_o         ; Inhalt der Ansprungzelle 7542',
    'upruf_m:        000     einspr_m         ; Inhalt der Ansprungzelle 7543',
    '                end',
]




def einfach(arb):
    """Einfache Lage (Pruefstand fuer den Aufbau, ohne Zeitoptimierung): Ketten hintereinander, jede Konstante einmal."""
    lage = Lage(arb)
    a = 1
    for marke, gew, bef in FIXKETTEN + [(m, g, b) for m, g, b in KETTEN]:
        lage.marke[marke] = a
        for i, (op, od, c) in enumerate(bef):
            lage.zell[a] = (op, od, c, marke if i == 0 else None)
            a += 1
    lage.marke['tab'] = a
    for k in range(8):
        lage.konst[a + k] = 'tab%d' % k
    a += 8
    for c in KONST:
        lage.konst[a] = c; a += 1
    return lage, {}


def operandname(lage, x, od, knam):
    if od.startswith('@'):
        ziel = od[1:]
        if ziel.isdigit():
            return lage.zell[int(ziel)][3] or 'f%o' % int(ziel)
        return ziel
    if od in lage.arb or od in FEST or od == '0':
        return od
    if od in ('rs',):
        return od
    # Konstante: gewaehlte Kopie, sonst die erste
    y = lage.zop.get(x)
    if y is None:
        y = min(k for k, n in lage.konst.items() if n == od)
    return knam[y]


def gesamt(lage, zeiten):
    L = list(KOPF)
    L.append('                start                    ; Zaehlung beginnt bei 0000 (relativ zur Hauptleitadresse)')
    L.append('; Arbeitszellen (Arbeitsbereich, nie verschoben; ohne die gesperrten Zellen der Tabelle 11 und ohne jw0 bis jw9 von B 4.4; Wahl nach Sektor)')
    for n in ARBEIT:
        L.append('%-15s abs     0%o            ; %s' % (n + ':', lage.arb[n], ARBTEXT[n]))
    L.append('r1:             abs     07773            ; R1 (a, Ergebnis bei Rueckspeicherung)')
    L.append('r3:             abs     07774            ; R3 (b)')
    L.append('z12:            abs     07644            ; Nullzelle des Minimalprogramms: 616 dreht 12 mal links')
    L.append('; ---- Fenster (erzeugt von testscripte/b54_lage.py, nicht von Hand aendern). Zeit vor Speicher; jede Zelle mit spa auf ihrem Versatz.')
    L.append(';      Konstanten liegen in Kopien auf dem Sektor, den der Befehl braucht (Name <konstante>_<relativadresse>).')
    if zeiten:
        # Zeilen hoechstens 255 Zeichen (Assembler); hier je 8 Ketten, damit auch eine lange Kettenliste passt
        zl = ['%s %d' % (m, z) for m, z in zeiten.items()]
        for i in range(0, len(zl), 8):
            L.append(';      Modellzeiten je Kette (Takte, ein Durchlauf): ' + ', '.join(zl[i:i + 8]) if i == 0 else ';      ' + ', '.join(zl[i:i + 8]))
    knam = {x: (c if c.startswith('tab') else '%s_%o' % (c, x)) for x, c in lage.konst.items()}
    ziele = set()
    for x, (op, od, c, m) in lage.zell.items():
        if od.startswith('@') and od[1:].isdigit(): ziele.add(int(od[1:]))
    blk = 0
    for x in sorted(set(lage.zell) | set(lage.konst)):
        while x // 0o100 > blk:
            blk += 1
            L.append('                equ100  *                ; naechster 0100-Block')
        L.append('                spa     %03o              ; Versatz %04o' % (x % 0o100, x))
        if x in lage.zell:
            op, od, c, m = lage.zell[x]
            marke = (m + ':') if m else (('f%o:' % x) if x in ziele else '')
            L.append('%-15s %s     %-16s ; %s' % (marke, op, operandname(lage, x, od, knam), c or 'Sprung'))
        else:
            c = lage.konst[x]
            if c.startswith('tab'):
                k = int(c[3:])
                L.append('%-15s dw      0%011o     ; 10^%d = %d (Teiler D)' % ('tab:' if k == 0 else '', 10 ** k, k, 10 ** k))
            else:
                art, wert, txt = KONST[c]
                L.append('%-15s %s     %-16s ; %s' % (knam[x] + ':', art, wert, txt))
    L.extend(FUSS)
    return '\n'.join(L) + '\n'


def arbeitszellen(keim=0):
    """Arbeitszellen aus FREI: Vorgabe in Reihenfolge (fuer die einfache Lage)."""
    return dict(zip(ARBEIT, FREI))


def bewerten(arb):
    try:
        lage, z = legen(arb)
    except RuntimeError:
        return None
    return lage.kosten, lage, z


ALLE = []   # (Kosten, Belegung) aller bewerteten Versuche der Suche (fuer die Nachbewertung mit breitem Strahl)


def suche(versuche, keim):
    rnd = random.Random(keim)
    best = None
    cur = None
    for i in range(versuche):
        if cur is None or rnd.random() < 0.15:
            arb = dict(zip(ARBEIT, rnd.sample(FREI, len(ARBEIT))))
        else:
            arb = dict(cur[1])
            k = rnd.choice(ARBEIT)
            if rnd.random() < 0.5:
                k2 = rnd.choice(ARBEIT); arb[k], arb[k2] = arb[k2], arb[k]
            else:
                frei = [x for x in FREI if x not in arb.values()]
                arb[k] = rnd.choice(frei)
        r = bewerten(arb)
        if r is None: continue
        ALLE.append((r[0], dict(arb)))
        if cur is None or r[0] <= cur[0]:
            cur = (r[0], arb)
        if best is None or r[0] < best[0]:
            best = (r[0], arb, r[1], r[2])
            print('Versuch %d: Kosten %.0f' % (i, r[0]), flush=True)
    return best


def main(argv):
    if len(argv) > 1 and argv[1] == 'einfach':
        lage, z = einfach(arbeitszellen())
    elif len(argv) > 1 and argv[1] == 'einbau':
        versuche = int(argv[2]) if len(argv) > 2 else 40
        keim = int(argv[3]) if len(argv) > 3 else 1
        best = suche(versuche, keim)
        if best is None: raise SystemExit('keine Lage gefunden')
        if len(argv) > 4:   # Nachbewertung: die besten Belegungen mit breitem Strahl neu legen
            global BEAM
            BEAM = int(argv[4]); top = []
            for k, a in sorted(ALLE, key=lambda x: x[0]):
                if a not in [t[1] for t in top]: top.append((k, a))
                if len(top) >= (int(argv[5]) if len(argv) > 5 else 6): break
            for k, a in top:
                r = bewerten(a)
                if r is not None:
                    print('Nachbewertung Strahl %d: %.0f -> %.0f' % (BEAM, k, r[0]), flush=True)
                    if r[0] < best[0]: best = (r[0], a, r[1], r[2])
        _, arb, lage, z = best
    else:
        raise SystemExit(__doc__)
    text = gesamt(lage, z)
    open(ZIEL, 'w', encoding='utf-8', newline='\n').write(text)
    print('geschrieben:', os.path.normpath(ZIEL), '(%d Zellen)' % (len(lage.zell) + len(lage.konst)))


if __name__ == '__main__':
    main(sys.argv)
