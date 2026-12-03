#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
bis_zweigzeiten.py - zeigt, in welchen Zweigen des BIS-Minimalprogramms die Rechenzeit beim Lesen eines Lochstreifens bleibt.
Version: ZW-002 (01.12.2026: Ziffernschleife mit 3 Befehlen zs1 bis zs3 (016 tab, 006, 006), Wortende ueber die Tabellenzellen 006 k1h statt we; vorher ZW-001)

Aufruf (aus dem Projektstamm oder von ueberall):
    python3 testscripte/bis_zweigzeiten.py BAND                                   (Trommel/trommel.txt, Zeitmodell schnell)
    python3 testscripte/bis_zweigzeiten.py BAND --trommel Trommel/trommel.txt --qlst Assembler/Claude/BIS-Minimalprogramm/BIS-Minimalprogramm.qlst

Verfahren: bis_lesegeschwindigkeit.py (BL-004, --behalten) misst das Band und liefert das Taktprotokoll. Hier wird jeder ausgefuehrte Befehl mit
den Wortzeiten (104 us) belegt, die von seinem Holen (Zeile L, Knoten 9) bis zum Holen des naechsten Befehls vergehen (Warten auf die Trommel
beim Holen, Operandenzugriff, Phasen I und II des Folgebefehls); der Eingabe-Halt (Warten auf den Leser) steht still und zaehlt nicht mit.
Gemessen wird dasselbe Intervall wie bei bis_lesegeschwindigkeit.py (erster bis letzter Eingabebefehl des Bandes, ohne den Vorspann).
Die Zellen werden Zweigen zugeordnet nach Marken der Quellliste (.qlst, Zeilen "marke: op operand ; adresse wort ; text") und Abstand von der
Marke: Befehlsketten bleiben bei jeder Neuplatzierung zusammenhaengend, die Adressen nicht. Das Skript prueft, dass die Quellliste Zelle fuer
Zelle der Trommel (0040 bis 0377) entspricht; sonst bricht es mit Rueckgabecode 2 ab.

Zweige (je Wort laeuft: Wortanfang k1 .. k1a, K2 lesen k2x/k2, bei K2 <> 0 der Zweig k2ok, die Ziffernschleife zs1..zs3, Wortende und Speichern):
  Ziffernschleife       zs1 bis zs3 (auch das Lesen des Wortendezeichens in zs1)
  Wortende + Speichern  die Tabellenzellen 006 k1h (Wortende-Zeichen), k1h, h0, PS, PS1, inc
  Wortanfang            k1 .. k1a (K1 lesen)
  K2 lesen (K2 = 0)     k2x, k2 und der Sprung nach zs1
  K2 <> 0 (k2ok)        K2 * 01000, K2 <= 9?, Leitadresse holen, eing
  Sonstige Wege         alles andere im Minimalprogramm (K1 = 1, 2, >= 3, Start, Rueckkehr)
Wortarten (ein Wort reicht von k1 bis zum naechsten k1): K1 = 0 mit K2 = 0, K1 = 0 mit K2 <> 0, K1 = 1 (Sofortbefehl), K1 = 2 (Adresse
setzen), K1 >= 3 (Anschlusszelle), sonstige.

Ausgabe auf stdout (Tabellen), Meldungen und Fehler auf stderr. Rueckgabecodes: 0 in Ordnung, 2 Aufruf, Datei oder Lage falsch, 8 Messung fehlgeschlagen.
"""
import argparse
import collections
import os
import re
import shutil
import subprocess
import sys

WORTZEIT_S = 104e-6
VORSPANN_ZEILEN = 7
CODE_ZIFFER_2 = '00000010'
EINGABE_OPS = ('010', '011', '012', '013', '014', '015', '016', '017', '110', '111', '112', '113', '114', '115', '116', '117')


def fehler(text, code=2):
    sys.stderr.write('bis_zweigzeiten: ' + text + '\n')
    sys.exit(code)


def stamm():
    return os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def qlst_lesen(pfad):
    """Liefert (zellen, marken, texte): zellen[adresse] = (marke, wort), marken[name] = adresse (auch abs-Marken), texte[adresse] = (op, operand)."""
    zellen, marken, texte = {}, {}, {}
    try:
        fh = open(pfad, encoding='utf-8', errors='replace')
    except OSError as e:
        fehler('Quellliste nicht lesbar: %s' % e)
    with fh:
        for zeile in fh:
            zeile = zeile.rstrip('\n')
            m = re.match(r'^([A-Za-z0-9_]+):\s+abs\s+(0?[0-7]+)', zeile)
            if m:
                marken[m.group(1)] = int(m.group(2), 8)
                continue
            m = re.match(r'^([A-Za-z0-9_]*):?\s+(\S+)\s+(\S+)\s*;\s*([0-7]{4}) ([0-7]{11})', zeile)
            if m:
                a = int(m.group(4), 8)
                zellen[a] = (m.group(1), m.group(5))
                texte[a] = (m.group(2), m.group(3))
                if m.group(1):
                    marken[m.group(1)] = a
    return zellen, marken, texte


def lage_pruefen(zellen, trommel):
    """Quellliste und Trommel muessen in 0040..0377 uebereinstimmen (sonst gilt die Zuordnung nicht)."""
    tr = {}
    with open(trommel, encoding='utf-8') as fh:
        for z in fh:
            m = re.match(r'^([0-7]{4}): ([0-7]{11})\s*$', z)
            if m:
                tr[int(m.group(1), 8)] = m.group(2)
    if len(tr) != 0o10000:
        fehler('%s ist keine Trommeldatei (4096 Zeilen "aaaa: 11 Oktalziffern" erwartet, gefunden %d)' % (trommel, len(tr)))
    abw = [a for a, (_m, w) in zellen.items() if tr.get(a) != w]
    if abw:
        fehler('Trommel und Quellliste stimmen nicht ueberein (%d Zellen, erste: %04o): anderes Minimalprogramm auf der Trommel; '
               '--qlst und --trommel zusammen angeben' % (len(abw), min(abw)))


def gruppen(marken, zellen, texte):
    """Zuordnung Adresse -> Zweig nach Marken und Abstand (Ketten bleiben zusammenhaengend)."""
    g = {}

    def kette(name, von, bis, zweig):
        for k in range(von, bis + 1):
            g[marken[name] + k] = zweig
    ZS, WE, WA, K2, KOK = 'Ziffernschleife zs1..zs3', 'Wortende + Speichern', 'Wortanfang k1..k1a', 'K2 lesen (K2 = 0)', 'K2 <> 0 (k2ok)'
    kette('zs1', 0, 1, ZS)                      # zs1 (016 tab), zs2 (006 zs3)
    g[marken['zs3']] = ZS                       # zs3 (006 zs1)
    g[marken['k1h']] = WE                       # Zelle k1h (Sprungziel des Wortendes)
    for a, (op, operand) in texte.items():      # Tabellenzellen 006 k1h (Punkt, Doppelpunkt, Blockmarke, Tab): Wortende
        if 0o300 <= a <= 0o375 and op == '006' and operand == 'k1h':
            g[a] = WE
    kette('h0', 0, 1, WE)                       # 210 lak, 000 PS
    g[marken['PS']] = WE
    g[marken['PS1']] = WE
    kette('inc', 0, 4, WE)
    kette('k1', 0, 2, WA)                       # 241 lak, 311 kzz, 240 k1h
    kette('k1a', 0, 1, WA)
    kette('k2x', 0, 0, K2)
    kette('k2', 0, 1, K2)                       # 111 tab, 170 zs1
    kette('k2', 2, 7, KOK)                      # 616 nz_14, 330, 140 k2ok, 330, 170, 000 k2x
    kette('k2ok', 0, 4, KOK)
    kette('eing', 0, 0, KOK)
    return g


def protokoll_lesen(pfad, ueberspringen):
    """Liefert (Holeliste [(vt, adresse)], vt des ersten gezaehlten Eingabebefehls, vt des letzten)."""
    fetch = []
    n = 0
    holen = False
    t1 = t2 = None
    with open(pfad, encoding='utf-8') as fh:
        for z in fh:
            if z[0] == '#':
                continue
            c = z.rstrip('\n').split('\t')
            if len(c) < 11:
                continue
            art, kn = c[2], c[3]
            if art == 'L' and kn == '9':
                holen = True
                fetch.append((int(c[1]), int(c[10], 8)))
            elif art == 'T' and kn == '15' and holen:
                holen = False
                if c[7] in EINGABE_OPS:
                    n += 1
                    if n > ueberspringen:
                        t2 = int(c[1])
                        if t1 is None:
                            t1 = t2
    return fetch, t1, t2


def band_hat_leitadresse(band):
    with open(band, encoding='utf-8') as fh:
        for z in fh:
            z = z.strip()
            if z and not z.startswith('#'):
                return z == CODE_ZIFFER_2
    return False


def main():
    ap = argparse.ArgumentParser(description='Zeit je Zweig des BIS-Minimalprogramms beim Lesen eines Lochstreifens.')
    ap.add_argument('band', help='Lochstreifen (Textdatei, eine Zeile je Lochzeile)')
    ap.add_argument('--trommel', default=None, help='Trommeldatei mit dem Minimalprogramm (Vorgabe: Trommel/trommel.txt)')
    ap.add_argument('--qlst', default=None, help='Quellliste des Minimalprogramms (Vorgabe: Assembler/Claude/BIS-Minimalprogramm/BIS-Minimalprogramm.qlst)')
    ap.add_argument('--trommelzeit', choices=('echt', 'schnell'), default='schnell', help='Zeitmodell (gleiche Zahlen; schnell rechnet rund 4 mal schneller)')
    args = ap.parse_args()
    st = stamm()
    band = os.path.abspath(args.band)
    trommel = os.path.abspath(args.trommel) if args.trommel else os.path.join(st, 'Trommel', 'trommel.txt')
    qlst = os.path.abspath(args.qlst) if args.qlst else os.path.join(st, 'Assembler', 'Claude', 'BIS-Minimalprogramm', 'BIS-Minimalprogramm.qlst')
    for d, was in ((band, 'Band'), (trommel, 'Trommel'), (qlst, 'Quellliste')):
        if not os.path.isfile(d):
            fehler('%s nicht gefunden: %s' % (was, d))
    zellen, marken, texte = qlst_lesen(qlst)
    for n in ('zs1', 'zs3', 'k1h', 'h0', 'PS', 'PS1', 'inc', 'k1', 'k1a', 'k2x', 'k2', 'k2ok', 'eing', 'h1', 'h2', 'anschl'):
        if n not in marken:
            fehler('Marke %s fehlt in der Quellliste' % n)
    lage_pruefen(zellen, trommel)
    grp = gruppen(marken, zellen, texte)

    env = dict(os.environ)
    if os.name != 'nt':
        env['LC_ALL'] = 'C.UTF-8'
    cmd = [sys.executable, os.path.join(st, 'testscripte', 'bis_lesegeschwindigkeit.py'), band, '--trommel', trommel,
           '--trommelzeit', args.trommelzeit, '--info', '--behalten']
    r = subprocess.run(cmd, cwd=st, env=env, capture_output=True, text=True, encoding='utf-8', errors='replace')
    if r.returncode != 0:
        fehler('Messung fehlgeschlagen (rc %d): %s' % (r.returncode, r.stderr.strip()[-500:]), 8)
    m = re.search(r'temporaerer Ordner: (.+)', r.stderr)
    if not m:
        fehler('Ordner des Taktprotokolls nicht gefunden: %s' % r.stderr.strip()[-300:], 8)
    ordner = m.group(1).strip()
    try:
        ueberspringen = 0 if band_hat_leitadresse(band) else VORSPANN_ZEILEN
        fetch, t1, t2 = protokoll_lesen(os.path.join(ordner, 'takt.tsv'), ueberspringen)
    finally:
        shutil.rmtree(ordner, ignore_errors=True)
    if t1 is None or t2 is None or t2 <= t1:
        fehler('kein auswertbares Intervall im Protokoll', 8)

    ADR = {n: marken[n] for n in ('k1', 'h1', 'h2', 'anschl', 'k2ok', 'zs1')}
    SONST = 'Sonstige Wege'
    zweig = collections.Counter()
    worte = []                                     # je Wort: Zeit, Ziffernzeit, Ziffern, Besuche
    cur = None
    ziffer_zeit, ziffer_n = 0, 0
    zs_folge = [marken['zs1'], marken['zs1'] + 1, marken['zs3']]
    gesamt = 0
    for i in range(len(fetch) - 1):
        vt, a = fetch[i]
        if vt < t1 or vt >= t2:
            continue
        d = fetch[i + 1][0] - vt
        gesamt += d
        z = grp.get(a, SONST)
        zweig[z] += d
        if a == ADR['k1']:
            cur = {'zeit': 0, 'ziffer': 0, 'besuch': set(), 'ziffern': 0}
            worte.append(cur)
        if cur is not None:
            cur['zeit'] += d
            if z.startswith('Ziffernschleife'):
                cur['ziffer'] += d
            if a in (ADR['h1'], ADR['h2'], ADR['anschl'], ADR['k2ok']):
                cur['besuch'].add(a)
        if a == zs_folge[0] and i + 3 < len(fetch) and [x[1] for x in fetch[i:i + 3]] == zs_folge and fetch[i + 3][1] == zs_folge[0]:
            ziffer_zeit += fetch[i + 3][0] - vt      # ein voller Durchlauf zs1..zs3 = eine Ziffer
            ziffer_n += 1
            if cur is not None:
                cur['ziffern'] += 1

    print('Band %s, Trommel %s' % (os.path.basename(band), os.path.basename(trommel)))
    print('Intervall: %d Wortzeiten (%.4f s), %d Befehle ausgewertet, Summe %d' % (t2 - t1, (t2 - t1) * WORTZEIT_S, len(fetch), gesamt))
    print()
    print('%-28s %10s %7s' % ('Zweig', 'Wortzeiten', 'Anteil'))
    for z, c in zweig.most_common():
        print('%-28s %10d %6.1f%%' % (z, c, 100.0 * c / gesamt))
    if ziffer_n:
        print()
        print('Ziffern (voller Durchlauf zs1..zs3): %d, je Ziffer %.1f Wortzeiten (%.2f ms)' % (ziffer_n, ziffer_zeit / ziffer_n, ziffer_zeit / ziffer_n * WORTZEIT_S * 1000))
    arten = collections.OrderedDict()
    for w in worte:
        b = w['besuch']
        if ADR['h2'] in b:
            art = 'K1 = 2 (Adresse setzen)'
        elif ADR['h1'] in b:
            art = 'K1 = 1 (Sofortbefehl)'
        elif ADR['anschl'] in b:
            art = 'K1 >= 3 (Anschlusszelle)'
        elif w['ziffern'] == 0 and w['zeit'] < 200:
            art = 'sonstige (Ende, Start)'
        elif ADR['k2ok'] in b:
            art = 'K1 = 0, K2 <> 0'
        else:
            art = 'K1 = 0, K2 = 0'
        arten.setdefault(art, []).append(w)
    print()
    print('%-28s %7s %10s %7s %9s %8s %9s %9s' % ('Wortart', 'Woerter', 'Wortzeiten', 'Anteil', 'je Wort', 'Ziffern', 'ohne Zif.', 'je Wort'))
    gw = sum(w['zeit'] for w in worte)
    for art, ws in sorted(arten.items(), key=lambda x: -sum(w['zeit'] for w in x[1])):
        n = len(ws)
        c = sum(w['zeit'] for w in ws)
        zf = sum(w['ziffern'] for w in ws)
        zz = sum(w['ziffer'] for w in ws)
        print('%-28s %7d %10d %6.1f%% %9.1f %8.2f %9d %9.1f' % (art, n, c, 100.0 * c / gw, c / n, zf / n, c - zz, (c - zz) / n))
    print()
    print('(je Wort = Wortzeiten je Wort; Ziffern = Ziffern je Wort; ohne Zif. = Wortzeiten ohne die Ziffernschleife, darunter je Wort)')


if __name__ == '__main__':
    main()
