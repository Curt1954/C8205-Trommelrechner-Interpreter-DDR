#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""C 8205 - Bedien-Commander: Zellen einer Trommeldatei setzen und pruefen (TROMMEL:ZELLE).

Version: 0.97-014

0.97-014, 08.12.2026: neu (Festlegung des Inhabers 08.12.2026: ein Test stellt vorher selbst her, was er pruefen will; kein Zusatzprogramm je Ablauf). Ersetzt die Unterbefehle
            herstellen und trommel des Zusatzprogramms bst2_2_nach_b25_satztest_pruefung.py; die Sollwerte stehen als Zahlen im Ablauf.

Anweisungen im Commander-Script (Einhaengestellen in bedien_commander.py: parse_anw, zustandsmenge, anw):

    TROMMEL:ZELLE <datei> <zelle>=<wert>[,<wert> ...] [<zelle>=<wert>[,<wert> ...] ...]
        SETZEN. Schreibt die Werte in die Zellen der Trommeldatei <datei> (im Ablauf Trommel/trommel.txt). Muss laufen, BEVOR GRAFIK startet: GRAFIK liest die Trommel beim
        Start und schreibt die Datei erst beim Netz-Aus zurueck. Ersetzt wird nur der Wert der genannten Zeilen, alles andere bleibt, das Zeilenende (LF oder CRLF) bleibt
        wie vorgefunden. Fehlt die Datei oder eine der Zellen, endet das Script mit Fehler (ein Test, der nichts herstellt, prueft nichts).
    $<VAR>=TROMMEL:ZELLE <datei> <zelle>=<wert>[,<wert> ...] [<zelle>=<wert>[,<wert> ...] ...]
        PRUEFEN. Vergleicht die Zellen der Trommeldatei mit den Sollwerten. Ergebnis in $<VAR>:
            JA (alle Zellen gleich dem Sollwert) · NEIN (mindestens eine weicht ab; die Anzeige nennt bis zu fuenf abweichende Zellen mit Soll und Ist)
            · FEHLT (die Datei oder eine der Zellen gibt es nicht; nichts zu vergleichen).
        Danach wie bei jeder Variable:  ABBRUCH:$<VAR>=NEIN <text>  oder  IF:$<VAR>=JA <anweisung>.
    <zelle>   Zelladresse, 1 bis 4 Oktalziffern (wird vierstellig geschrieben: 3777, 0205, 205).
    <wert>    Zellinhalt, genau 11 Oktalziffern (33 Bit, wie in der Trommeldatei).
    Mit Komma getrennte Werte gehoeren zu aufeinanderfolgenden Zellen ab <zelle> (Oktalzaehlung: 4007, 4010, ...); ein Wert ueber die Zelle 7777 hinaus ist ein Fehler.
    Dieselbe Zelle darf in einer Anweisung nur einmal stehen. Es ist nur eine Dateioperation (kein Pult-Port noetig), auch hinter IF (die Zuweisung nicht).
Eine Zeile der Trommeldatei hat die Form "aaaa: wwwwwwwwwww" (aaaa vierstellig oktal, danach ein Leerzeichen und 11 Oktalziffern); steht eine Zelle doppelt, gilt die erste Zeile.

Nur Python 3.11 mit der Standardbibliothek.
"""
import os
import re

import bc_datei

ZUSTAENDE = bc_datei.ZUSTAENDE                                       # JA, NEIN, FEHLT (wie bei DATEI:...)
RE_ZUW = re.compile(r'^\$([A-Za-z_][A-Za-z0-9_]*)=TROMMEL:(.*)$', re.IGNORECASE)
RE_WORT = re.compile(r'"([^"]*)"|(\S+)')
RE_ANGABE = re.compile(r'^([0-7]{1,4})=([0-7]{11}(?:,[0-7]{11})*)$')
RE_ZEILE = re.compile(rb'^([0-7]{4}):( *)(.*?)(\r?)$')
MAX_ZEILEN_NEIN = 5                                                  # so viele abweichende Zellen nennt die Anzeige bei NEIN
KOMMANDOS = ('TROMMEL',)


def _angaben(worte, was, nr, fehler):
    """Die Angaben <zelle>=<wert>[,...] auswerten: Liste (Zelle als Zahl, Wert) oder None (Fehler stehen in fehler)."""
    liste, gesehen = [], set()
    for w in worte:
        m = RE_ANGABE.match(w)
        if not m:
            fehler.append((nr, '%s: <zelle>=<wert>[,<wert> ...] erwartet (Zelle 1 bis 4 Oktalziffern, Wert genau 11 Oktalziffern), erhalten: %r' % (was, w)))
            return None
        zelle = int(m.group(1), 8)
        for wert in m.group(2).split(','):
            if zelle > 0o7777:
                fehler.append((nr, '%s: die Werte von %r reichen ueber die Zelle 7777 hinaus' % (was, w)))
                return None
            if zelle in gesehen:
                fehler.append((nr, '%s: Zelle %04o steht mehrfach in der Anweisung' % (was, zelle)))
                return None
            gesehen.add(zelle)
            liste.append((zelle, wert))
            zelle += 1
    return liste


def parse(nr, orig, t, vars_, fehler, if_ok, Anw):
    """TROMMEL:ZELLE (setzen) oder $<VAR>=TROMMEL:ZELLE (pruefen) pruefen: False, wenn t keine TROMMEL-Anweisung ist (dann macht der Commander normal weiter),
    sonst die Anw oder None (Fehler stehen in fehler als (Zeile, Text))."""
    m = RE_ZUW.match(t)
    var, rest = None, None
    if m:
        var, rest = m.group(1), m.group(2).strip()
    elif re.match(r'^TROMMEL\s*:', t, re.IGNORECASE):
        rest = t.split(':', 1)[1].strip()
    else:
        return False
    if var is not None and not if_ok:
        fehler.append((nr, 'Zuweisung hinter IF nicht erlaubt'))
        return None
    was = ('$%s=TROMMEL:ZELLE' % var) if var is not None else 'TROMMEL:ZELLE'
    teile = rest.split(None, 1)
    if not teile or teile[0].upper() != 'ZELLE':
        fehler.append((nr, 'TROMMEL:ZELLE <datei> <zelle>=<wert> ... erwartet, erhalten: TROMMEL:%s' % rest))
        return None
    if '"' in re.sub(r'"[^"]*"', '', teile[1] if len(teile) > 1 else ''):
        fehler.append((nr, '%s: Anführungszeichen nicht paarig' % was))
        return None
    worte = [w.group(1) if w.group(1) is not None else w.group(2) for w in RE_WORT.finditer(teile[1])] if len(teile) > 1 else []
    if len(worte) < 2 or worte[0] == '':
        fehler.append((nr, '%s <datei> <zelle>=<wert>[,<wert> ...] [...] erwartet (ein Pfad mit Leerzeichen steht in Anführungszeichen)' % was))
        return None
    liste = _angaben(worte[1:], was, nr, fehler)
    if liste is None:
        return None
    if var is None:
        return Anw(nr, orig, 'TROMMEL', var=None, key=None, datei=worte[0], zellen=liste)
    key = ('TROMMEL', 'ZELLE')
    vars_[var] = key
    return Anw(nr, orig, 'TROMMEL', var=var, key=key, datei=worte[0], zellen=liste)


def lies_zellen(pfad):
    """Zelle (Zahl) -> Wert (11 Oktalziffern ohne Leerzeichen) der Trommeldatei; bei doppelter Zelle gilt die erste Zeile."""
    zellen = {}
    with open(pfad, 'rb') as f:
        for z in f.read().split(b'\n'):
            m = RE_ZEILE.match(z)
            if m and int(m.group(1), 8) not in zellen:
                zellen[int(m.group(1), 8)] = m.group(3).replace(b' ', b'').decode('ascii', 'replace')
    return zellen


def setze(pfad, liste):
    """Die Werte der Liste (Zelle, Wert) in die Trommeldatei schreiben (Rest und Zeilenende bleiben). OSError: Datei nicht lesbar oder nicht schreibbar;
    KeyError(Zelle): die Zelle steht nicht in der Datei (dann ist nichts geschrieben)."""
    with open(pfad, 'rb') as f:
        zeilen = f.read().split(b'\n')                               # das Zeilenende (LF oder CRLF) bleibt in den Zeilen erhalten
    soll = dict(liste)
    gefunden = set()
    for i, z in enumerate(zeilen):
        m = RE_ZEILE.match(z)
        if m:
            zelle = int(m.group(1), 8)
            if zelle in soll and zelle not in gefunden:
                zeilen[i] = m.group(1) + b':' + (m.group(2) or b' ') + soll[zelle].encode('ascii') + m.group(4)
                gefunden.add(zelle)
    for zelle, _ in liste:
        if zelle not in gefunden:
            raise KeyError(zelle)
    tmp = pfad + '.neu'
    with open(tmp, 'wb') as f:
        f.write(b'\n'.join(zeilen))
    os.replace(tmp, pfad)


def pruefe(pfad, liste):
    """(Ergebnis, abweichend): JA, NEIN oder FEHLT (Datei oder eine Zelle fehlt); abweichend = Liste (Zelle, Soll, Ist) bei NEIN. OSError bei unlesbarer Datei."""
    if not os.path.isfile(pfad):
        return 'FEHLT', []
    zellen = lies_zellen(pfad)
    if any(zelle not in zellen for zelle, _ in liste):
        return 'FEHLT', []
    schlecht = [(zelle, wert, zellen[zelle]) for zelle, wert in liste if zellen[zelle] != wert]
    return ('NEIN' if schlecht else 'JA'), schlecht


def fuehre_aus(c, a, Fehler):
    """Die Anweisung a im Commander c ausfuehren (c.vars, c.zeig); Fehler ist die Fehlerklasse des Commanders (Datei oder Zelle fehlt beim Setzen bricht ab)."""
    pfad = os.path.expanduser(a.datei)
    if a.var is None:
        if not os.path.isfile(pfad):
            raise Fehler('TROMMEL:ZELLE: Trommeldatei fehlt: %s' % pfad)
        try:
            setze(pfad, a.zellen)
        except KeyError as e:
            raise Fehler('TROMMEL:ZELLE: Zelle %04o fehlt in %s' % (e.args[0], pfad))
        except OSError as e:
            raise Fehler('TROMMEL:ZELLE: %s nicht lesbar oder nicht schreibbar: %s' % (pfad, e))
        c.zeig(a.orig, '-> %d Zellen gesetzt (%s)' % (len(a.zellen), os.path.basename(pfad)))
        return
    try:
        erg, schlecht = pruefe(pfad, a.zellen)
    except OSError as e:
        raise Fehler('TROMMEL:ZELLE: %s nicht lesbar: %s' % (pfad, e))
    c.vars[a.var] = erg
    if erg == 'FEHLT':
        c.zeig(a.orig, '-> FEHLT (Datei oder Zelle fehlt in %s)' % pfad)
        return
    c.zeig(a.orig, '-> %s (%d Zellen, %s)' % (erg, len(a.zellen), os.path.basename(pfad)))
    for zelle, soll, ist in schlecht[:MAX_ZEILEN_NEIN]:
        c.zeig('Abweichung: Zelle %04o soll %s ist %s' % (zelle, soll, ist))
    if len(schlecht) > MAX_ZEILEN_NEIN:
        c.zeig('... und %d weitere abweichende Zellen' % (len(schlecht) - MAX_ZEILEN_NEIN))
