#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
bis_platzierung_anwenden.py - legt BIS-Minimalprogramm.asm nach einer Lage-JSON von bis_platzierung.py um.
Version: BA-006 (01.12.2026; Checkpoint 083: Platzhalter `dbn 1` ohne Einheit (Loch 0217 seit Entwicklungsstand 3b) werden weggelassen statt als Fehler gemeldet; davor BA-005 (30.11.2026; Listen aus bis_platzierung.py BG-008 (c_jb entfaellt, inc-Lauf 28); davor BA-004 (29.11.2026; Druckkern bp.KERN_N Zellen (Umbau G); davor BA-003: Zellenzahl-Pruefung gegen alle Zellen der Quelle; Listen aus bis_platzierung.py BG-004; davor BA-002: Arbeitszellen aus SFAEHIG duerfen auch in die 16 freien Zellen der Spur 7640..7677). Aendert keinen Befehl und keine Konstante ausser c_la0 und c_lq (haengen an der Lage von RA).

Was es tut: liest die .asm, ordnet jede Zelle des Programmbereichs (0040..0377) einer Einheit zu (Listen FEST, EINZEL, LAEUFE aus bis_platzierung.py),
setzt jede bewegliche Einheit auf die Adresse der Lage-JSON, schreibt die Zellen in aufsteigender Adressfolge mit `equ`-Zeilen und setzt die
`abs`-Adressen der Arbeitszellen (Gruppen ARBEIT) auf die Lage. Quelle und Lage duerfen einen beliebigen konsistenten Stand haben
(die alten Adressen kommen aus der Quelle selbst, nicht aus einer .sym), das Werkzeug ist daher wiederholbar.
Kommentare: ein fuehrendes `NNNN: ` im Kommentar einer bewegten Zelle wird entfernt (die Adresse stimmt dann nicht mehr).
Nur `--kern fest` (Druckkern 0102..0136 bleibt).

Aufruf: python3 testscripte/bis_platzierung_anwenden.py <lage.json> <MP.asm> [--aus <neue.asm>]   (ohne --aus: nur pruefen und berichten)
"""
import sys, os, re, json, argparse

HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HIER)
import bis_platzierung as bp

OP = re.compile(r'^(?:(\w+):)?\s*(\S+)?\s*([^;]*)')
KOM_ADR = re.compile(r';\s*[0-7]{4}( bis [0-7]{4})?:\s*')


def lese(asm):
    zeilen = open(asm, encoding='utf-8').read().split('\n')
    if zeilen and zeilen[-1] == '':
        zeilen.pop()
    return zeilen


def zerlege(zeilen):
    """Liefert (kopf, abszeilen{label: index}, zellen{adr: (label, text)}, ersteadr_index)."""
    zellen = {}
    absz = {}
    adr = None
    erste = None
    for i, z in enumerate(zeilen):
        code = z.split(';', 1)[0]
        m = OP.match(code)
        if not m or (m.group(1) is None and m.group(2) is None):
            continue
        lab, op, arg = m.group(1), m.group(2), m.group(3).strip()
        if op == 'abs':
            absz[lab] = i
            continue
        if op == 'equ':
            adr = int(arg, 8)
            if erste is None:
                erste = i
            continue
        if op in ('begin', 'bend', 'end', 'start'):
            continue
        if erste is None or adr is None:
            continue
        assert adr not in zellen, ('doppelt', oct(adr))
        zellen[adr] = (lab, z.rstrip())
        adr += 1
    assert erste is not None, 'erste equ-Zeile des Programmbereichs nicht gefunden'
    return absz, zellen, erste


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('lage')
    ap.add_argument('asm')
    ap.add_argument('--aus')
    a = ap.parse_args()
    lage = json.load(open(a.lage))
    zeilen = lese(a.asm)
    absz, zellen, erste = zerlege(zeilen)
    label = {}
    for ad, (lab, _) in zellen.items():
        if lab:
            label[lab] = ad
    neu = {}                                   # neue Adresse -> (label, text, bewegt)

    def setze(ad, lab_text, bewegt):
        assert bp.PLO <= ad <= bp.PHI, ('ausserhalb', oct(ad))
        assert ad not in neu, ('Kollision', oct(ad), lab_text[0], neu[ad][0])
        neu[ad] = (lab_text[0], lab_text[1], bewegt)

    for n, s, l in bp.FEST:
        for k in range(l):
            setze(s + k, zellen[s + k], False)
    s0 = label['ab']
    for k in range(bp.KERN_N):
        setze(s0 + k, zellen[s0 + k], False)
    for n in bp.EINZEL:
        alt = label[n]
        setze(lage[n], zellen[alt], lage[n] != alt)
    for n, s, l in bp.LAEUFE:
        if n == 'kern':
            continue
        alt = label[s]
        for k in range(l):
            setze(lage[n] + k, zellen[alt + k], lage[n] != alt)
    # alle Zellen des Programmbereichs muessen untergebracht sein; Platzhalter `dbn 1` ohne Marke, die zu keiner Einheit gehoeren (Loecher, z. B. 0217 seit
    # Entwicklungsstand 3b), werden weggelassen (BA-006): die equ-Zeilen halten die Adressen der anderen Zellen fest
    benutzt = set()
    for n, s, l in bp.FEST:
        benutzt.update(range(s, s + l))
    benutzt.update(range(s0, s0 + bp.KERN_N))
    benutzt.update(label[n] for n in bp.EINZEL)
    for n, s, l in bp.LAEUFE:
        if n != 'kern':
            benutzt.update(range(label[s], label[s] + l))
    platzhalter = [ad for ad in zellen if ad not in benutzt]
    for ad in platzhalter:
        lab, text = zellen[ad]
        if lab is not None or not re.match(r'^\s*dbn\s+1\s*(;.*)?$', text):
            print('FEHLER: Zelle %04o gehoert zu keiner Einheit und ist kein Platzhalter `dbn 1`: %s' % (ad, text.strip()))
            sys.exit(16)
    if len(neu) + len(platzhalter) != len(zellen):
        print('FEHLER: %d Zellen untergebracht, Quelle hat %d (davon %d Platzhalter)' % (len(neu), len(zellen), len(platzhalter)))
        sys.exit(16)
    if platzhalter:
        print('Platzhalter ohne Einheit weggelassen: %s' % ' '.join('%04o' % ad for ad in sorted(platzhalter)))
    # Arbeitszellen
    abswert = {}
    for n, syms in bp.ARBEIT:
        for i, sname in enumerate(syms):
            abswert[sname] = lage[n] + i
            assert bp.arbeit_ok(lage[n] + i), ('Arbeitszelle ausserhalb', sname, oct(lage[n] + i))
            assert not (lage[n] + i in bp.SFREI and n not in bp.SFAEHIG), ('Arbeitszelle nicht fuer die Spur geeignet', sname)
    # Ausgabe
    out = list(zeilen[:erste])
    for sname, wert in abswert.items():
        i = absz[sname]
        z = out[i]
        out[i] = re.sub(r'(abs\s+)0?[0-7]+', lambda m: m.group(1) + '0' + format(wert, 'o'), z, count=1)
    ra = abswert['RA']
    cl, cq = ra << 9, ((ra + 1) << 9) | 0o240
    nextadr = None
    for ad in sorted(neu):
        lab, text, bew = neu[ad]
        if ad != nextadr:
            out.append('                equ     %04o' % ad)
        if bew:
            text = KOM_ADR.sub('; ', text)
        if lab == 'c_la0':
            text = re.sub(r'(dw\s+)\S+', lambda m: m.group(1) + '0' + format(cl, 'o'), text, count=1)
        if lab == 'c_lq':
            text = re.sub(r'(dw\s+)\S+', lambda m: m.group(1) + '0' + format(cq, 'o'), text, count=1)
        out.append(text)
        nextadr = ad + 1
    out.append('')
    out.append('                end')
    print('Zellen im Programmbereich: %d, bewegt: %d, Arbeitszellen: %d, RA = %04o, c_la0 = 0%o, c_lq = 0%o'
          % (len(neu), sum(1 for v in neu.values() if v[2]), len(abswert), ra, cl, cq))
    if a.aus:
        open(a.aus, 'w', encoding='utf-8', newline='\n').write('\n'.join(out) + '\n')
        print('geschrieben:', a.aus)


if __name__ == '__main__':
    main()
