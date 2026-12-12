#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""C 8205 - Bedien-Commander: generische Dateipruefung (DATEI:ENTHAELT, DATEI:GLEICH).

Version: 0.97-013

0.97-010, 08.12.2026: neu (Wunsch des Inhabers: kein Zusatzscript je Ablauf, der Commander prueft selbst, ueber eine allgemeine Funktion mit Parametern).
0.97-013, 08.12.2026: DATEI:GLEICH (Vergleich einer Datei, z. B. der Stanzer-Datei, mit einer Soll-Datei; ersetzt die Shellzeilen mit bash -c und diff,
            die unter Windows nicht uebersetzbar waren).

Anweisung im Commander-Script (Einhaengestellen in bedien_commander.py: parse_anw, zustandsmenge, anw):
    $<VAR>=DATEI:ENTHAELT "<muster>" "<text>" [GENAU]
        <muster>  Dateiname oder Pfad; nur im Dateinamen duerfen * (beliebig viele Zeichen) und ? (ein Zeichen) stehen, der Ordner davor ohne Muster.
                  Treffen mehrere Dateien zu, gilt die mit der juengsten Aenderungszeit (bei Gleichstand der groesste Name; nicht nur der Name,
                  denn Dateien aus einer anderen Zeitzone tragen eine spaetere Uhrzeit im Namen).
        <text>    der gesuchte Text; ohne Anfuehrungszeichen nur ein Wort, mit Anfuehrungszeichen darf er Leerzeichen enthalten.
        GENAU     Gross-/Kleinschreibung beachten (ohne GENAU ist sie gleich).
    Ergebnis in $<VAR>:  JA (die Datei enthaelt den Text) · NEIN (sie enthaelt ihn nicht) · FEHLT (keine Datei passt zum Muster).
    Danach wie bei jeder Variable:  ABBRUCH:$<VAR>=NEIN <text>   oder   IF:$<VAR>=JA <anweisung>.
    Die Zeile im Fenster nennt die gelesene Datei; bei NEIN folgt eine Zeile mit dem Ende der Datei. Es ist nur eine Dateioperation (kein Pult-Port noetig).
    $<VAR>=DATEI:GLEICH "<muster>" "<soll>"
        <muster>  wie bei ENTHAELT (die juengste passende Datei); <soll> die Soll-Datei (ein fester Pfad, ohne * und ?).
        Verglichen wird Zeile fuer Zeile; ein Zeilenende CRLF gilt als LF (Dateien unter Windows und Linux sind gleich), sonst muss alles gleich sein.
    Ergebnis in $<VAR>:  JA (gleich) · NEIN (verschieden; die Anzeige nennt die erste abweichende Zeile) · FEHLT (keine Datei zum Muster).
    Fehlt die Soll-Datei oder laesst sie sich nicht lesen, endet das Script mit Fehler (ein Test ohne Sollwert prueft nichts).
Weitere Funktionen der Art DATEI:<name> haengen sich in FUNKTIONEN und fuehre_aus ein.

Nur Python 3.11 mit der Standardbibliothek.
"""
import os
import re

ZUSTAENDE = ('JA', 'NEIN', 'FEHLT')                                  # Ergebnis von DATEI:ENTHAELT
FUNKTIONEN = ('ENTHAELT', 'GLEICH')
RE_DATEI = re.compile(r'^\$([A-Za-z_][A-Za-z0-9_]*)=DATEI:(.*)$', re.IGNORECASE)
RE_WORT = re.compile(r'"([^"]*)"|(\S+)')                             # ein Wort ohne Leerzeichen oder in Anfuehrungszeichen
ENDE_ZEICHEN = 160                                                   # so viele Zeichen vom Dateiende zeigt die Meldung bei NEIN


def parse(nr, orig, t, vars_, fehler, if_ok, Anw):
    """Eine Zuweisung $<VAR>=DATEI:... pruefen: False, wenn t keine DATEI-Zuweisung ist (dann macht der Commander normal weiter),
    sonst die Anw oder None (Fehler stehen in fehler als (Zeile, Text))."""
    m = RE_DATEI.match(t)
    if not m:
        return False
    if not if_ok:
        fehler.append((nr, 'Zuweisung hinter IF nicht erlaubt'))
        return None
    var, rest = m.group(1), m.group(2).strip()
    teile = rest.split(None, 1)
    funktion = teile[0].upper() if teile else ''
    if funktion not in FUNKTIONEN:
        fehler.append((nr, 'DATEI:%s unbekannt (erlaubt: %s)' % (teile[0] if teile else '', ', '.join(FUNKTIONEN))))
        return None
    worte = [w.group(1) if w.group(1) is not None else w.group(2) for w in RE_WORT.finditer(teile[1])] if len(teile) > 1 else []
    if any('"' in w for w in worte):
        fehler.append((nr, 'DATEI:%s: Anführungszeichen nicht paarig' % funktion))
        return None
    if funktion == 'GLEICH':
        if len(worte) != 2:
            fehler.append((nr, 'DATEI:GLEICH "<muster>" "<soll>" erwartet (ein Pfad mit Leerzeichen steht in Anführungszeichen)'))
            return None
        muster, soll = worte
        if muster == '' or soll == '':
            fehler.append((nr, 'DATEI:GLEICH: Muster und Soll-Datei dürfen nicht leer sein'))
            return None
        if re.search(r'[*?]', os.path.dirname(muster)):
            fehler.append((nr, 'DATEI:GLEICH: * und ? gehen nur im Dateinamen, nicht im Ordner (%s)' % os.path.dirname(muster)))
            return None
        if re.search(r'[*?]', soll):
            fehler.append((nr, 'DATEI:GLEICH: die Soll-Datei ist ein fester Pfad ohne * und ? (%s)' % soll))
            return None
        key = ('DATEI', funktion)
        vars_[var] = key
        return Anw(nr, orig, 'DATEI', var=var, key=key, funktion=funktion, muster=muster, text=soll, genau=False)
    genau = len(worte) == 3 and worte[2].upper() == 'GENAU'
    if len(worte) not in (2, 3) or (len(worte) == 3 and not genau):
        fehler.append((nr, 'DATEI:ENTHAELT "<muster>" "<text>" [GENAU] erwartet (ein Pfad oder Text mit Leerzeichen steht in Anführungszeichen)'))
        return None
    muster, text = worte[0], worte[1]
    if muster == '' or text == '':
        fehler.append((nr, 'DATEI:ENTHAELT: Muster und Text dürfen nicht leer sein'))
        return None
    if re.search(r'[*?]', os.path.dirname(muster)):
        fehler.append((nr, 'DATEI:ENTHAELT: * und ? gehen nur im Dateinamen, nicht im Ordner (%s)' % os.path.dirname(muster)))
        return None
    key = ('DATEI', funktion)
    vars_[var] = key
    return Anw(nr, orig, 'DATEI', var=var, key=key, funktion=funktion, muster=muster, text=text, genau=genau)


def _namensmuster(name):
    """Dateinamenmuster mit * und ? als regulaerer Ausdruck (alles andere woertlich; unter Windows ohne Unterschied der Schreibung)."""
    teile = ['.*' if c == '*' else '.' if c == '?' else re.escape(c) for c in name]
    return re.compile(''.join(teile) + r'\Z', re.IGNORECASE if os.name == 'nt' else 0)


def neueste_datei(muster):
    """Die zum Muster passende Datei mit der juengsten Aenderungszeit (bei Gleichstand der groesste Name) oder None."""
    pfad = os.path.expanduser(muster)
    ordner = os.path.dirname(pfad) or '.'
    name = os.path.basename(pfad)
    if not os.path.isdir(ordner):
        return None
    if not re.search(r'[*?]', name):
        return pfad if os.path.isfile(pfad) else None
    rx = _namensmuster(name)
    treffer = [os.path.join(ordner, n) for n in os.listdir(ordner) if rx.match(n) and os.path.isfile(os.path.join(ordner, n))]
    if not treffer:
        return None
    treffer.sort(key=lambda p: (os.path.getmtime(p), os.path.basename(p)))
    return treffer[-1]


def enthaelt(muster, text, genau=False):
    """(Ergebnis, Pfad, Inhalt): Ergebnis JA, NEIN oder FEHLT; Pfad und Inhalt sind bei FEHLT None."""
    pfad = neueste_datei(muster)
    if pfad is None:
        return 'FEHLT', None, None
    with open(pfad, 'rb') as f:
        inhalt = f.read().decode('utf-8', 'replace')
    gefunden = (text in inhalt) if genau else (text.lower() in inhalt.lower())
    return ('JA' if gefunden else 'NEIN'), pfad, inhalt


def _zeilen(pfad):
    """Die Zeilen einer Datei als Liste von Bytes ohne Zeilenende (CRLF gilt wie LF; ein fehlendes Zeilenende am Ende der Datei ist gleich einem vorhandenen)."""
    with open(pfad, 'rb') as f:
        roh = f.read().replace(b'\r\n', b'\n')
    if roh.endswith(b'\n'):
        roh = roh[:-1]
    return roh.split(b'\n')


def gleich(muster, soll):
    """(Ergebnis, Pfad, Meldung): JA, NEIN oder FEHLT (keine Datei zum Muster); bei NEIN die Meldung mit der ersten abweichenden Zeile.
    Eine fehlende oder unlesbare Soll-Datei ist ein OSError (der Aufrufer bricht ab)."""
    pfad = neueste_datei(muster)
    sollpfad = os.path.expanduser(soll)
    zs = _zeilen(sollpfad)                                           # zuerst die Soll-Datei: ohne sie gibt es nichts zu pruefen
    if pfad is None:
        return 'FEHLT', None, None
    zi = _zeilen(pfad)
    for i in range(max(len(zi), len(zs))):
        ist = zi[i] if i < len(zi) else None
        sol = zs[i] if i < len(zs) else None
        if ist != sol:
            f = lambda b: 'fehlt' if b is None else repr(b.decode('utf-8', 'replace'))[:60]
            return 'NEIN', pfad, 'Zeile %d: ist %s, soll %s (%d Zeilen, Soll %d)' % (i + 1, f(ist), f(sol), len(zi), len(zs))
    return 'JA', pfad, '%d Zeilen' % len(zi)


def fuehre_aus(c, a, Fehler):
    """Die Anweisung a im Commander c ausfuehren (c.vars, c.zeig); Fehler ist die Fehlerklasse des Commanders (Lesefehler bricht ab)."""
    if a.funktion == 'GLEICH':
        try:
            erg, pfad, meldung = gleich(a.muster, a.text)
        except OSError as e:
            raise Fehler('DATEI:GLEICH: %s nicht lesbar: %s' % (e.filename or a.text, e.strerror or e))
        c.vars[a.var] = erg
        if pfad is None:
            c.zeig(a.orig, '-> FEHLT (keine Datei zu %s)' % a.muster)
            return
        c.zeig(a.orig, '-> %s (%s)' % (erg, os.path.basename(pfad)))
        c.zeig(('gleich der Soll-Datei: ' if erg == 'JA' else 'Abweichung: ') + meldung)
        return
    try:
        erg, pfad, inhalt = enthaelt(a.muster, a.text, a.genau)
    except OSError as e:
        raise Fehler('DATEI:ENTHAELT: %s nicht lesbar: %s' % (a.muster, e))
    c.vars[a.var] = erg
    if pfad is None:
        c.zeig(a.orig, '-> FEHLT (keine Datei zu %s)' % a.muster)
        return
    c.zeig(a.orig, '-> %s (%s)' % (erg, os.path.basename(pfad)))
    if erg == 'NEIN':
        c.zeig('Ende von %s: %r' % (os.path.basename(pfad), inhalt[-ENDE_ZEICHEN:]))
