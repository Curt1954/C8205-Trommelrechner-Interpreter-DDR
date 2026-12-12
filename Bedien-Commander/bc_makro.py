#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""C 8205 - Bedien-Commander: Makros und Einbinden im Script (MAKRO, RUFE, EINBINDEN).

Version: 0.97-018

0.97-018, 08.12.2026: nur der Kopfkommentar (kein Eingriff in den Programmtext): die Beschreibung der Probe nennt, wie bedien_commander.py 0.97-018 sie prueft (eine Zeile mit
            einer Angabe oder einem <NAME> des Ablaufs wird nur auf ein bekanntes Kommando geprueft, nicht auf unbekannte Namen); sonst unveraendert.
0.97-017, 08.12.2026: Entscheidung des Inhabers zu den drei Befunden aus 0.97-016 ("2x ja mache es"): (1) ein BOM am Anfang des Scripts oder einer eingebundenen
            Datei wird uebergangen (vorher "unbekanntes Kommando"); (2) ein Makro, das nie gerufen wird, wird zur Probe eingesetzt und geprueft (expandiere(..., probe=[]),
            die Vorabpruefung prueft den Probetext und fuehrt ihn nicht aus); (3) Text hinter MAKROENDE ist ein eigener Fehler an dieser Zeile und beendet die
            Definition dort (vorher galt die Zeile nicht als MAKROENDE, der Rest des Scripts fiel in den Rumpf und es kam "MAKROENDE fehlt").
0.97-016, 08.12.2026: Einmalpruefung der Fehlerfaelle (Anweisung des Inhabers "mache mit 1 weiter"): (1) relatives EINBINDEN in einem Makro gilt ab dem Ordner der Datei, in der das
            Makro DEFINIERT ist (vorher ab dem Ordner des Aufrufers, gegen die Regel unten); (2) ein Makro mit Fehler in der Definition (MAKRO im Rumpf, MAKROENDE fehlt, falscher Name
            oder Parametername) wird nicht definiert und ein RUFE darauf meldet keinen Folgefehler mehr; (3) <NAME> im Pfad von EINBINDEN: eigene Meldung; (4) nicht geschlossene
            Anfuehrungszeichen bei einer Angabe: Fehler (vorher als Wort mit Anfuehrungszeichen angenommen); (5) RUFE, EINBINDEN, MAKRO, MAKROENDE hinter IF: eigene Meldung statt
            "unbekanntes Kommando"; (6) die Rekursionsmeldung nennt die Makronamen wie definiert.
0.97-015, 08.12.2026: neu (Auftrag des Inhabers "mache 1 2 und 3", Punkt 2 = Luecke (d) der Analyse 052: die Folge Neustart / auf E warten /
            Leitadresse / Band ablegen / K1 / Ende abwarten steht in allen Ablaeufen einzeln ausgeschrieben; ein Makro haelt sie einmal fest).

Anweisungen im Commander-Script (die Vorverarbeitung laeuft VOR der Vorabpruefung; bedien_commander.py: vorab, lies_definitionen):

    MAKRO:<name> [<p1> <p2> ...]      Anfang einer Makrodefinition; <name> und die Parameternamen sind Namen wie bei <NAME> (Buchstaben, Ziffern, _).
        ... Anweisungen ...           Der Rumpf: beliebige Anweisungen des Scripts, darin <p1>, <p2> ... als Platzhalter fuer die Angaben des Aufrufs.
    MAKROENDE                         Ende der Definition. Die Definition selbst fuehrt nichts aus.
    RUFE:<name> [<angabe> ...]        Aufruf: setzt den Rumpf an dieser Stelle ein, die Platzhalter <p1> ... durch die Angaben ersetzt. Eine Angabe ist ein
                                      Wort ohne Leerzeichen oder steht in Anfuehrungszeichen (dann sind Leerzeichen erlaubt, die Anfuehrungszeichen
                                      gehoeren nicht zur Angabe). Anzahl der Angaben = Anzahl der Parameter, sonst Fehler.
    EINBINDEN:<datei>                 setzt den Inhalt der Datei an dieser Stelle ein, als stuende er im Script (Makrodefinitionen, Zuweisungen,
                                      Anweisungen). Ein relativer Pfad gilt ab dem Ordner der Datei, in der die Zeile steht (nicht ab dem Ordner des Aufrufers).
                                      Kein <NAME> im Pfad (die Ersetzung der <NAME> kommt erst nach dem Einsetzen). ~ wird aufgeloest.

Regeln: Ein Makro muss vor dem ersten RUFE definiert sein (auch in einer eingebundenen Datei, die vorher eingebunden wird). Kein MAKRO im Rumpf eines Makros,
kein zweites Makro desselben Namens (Gross-/Kleinschreibung zaehlt nicht), keine Rekursion (ein Makro ruft sich weder selbst noch ueber andere), Tiefe
hoechstens 20, kein Kreis beim Einbinden. RUFE und EINBINDEN nicht hinter IF. Die Platzhalter gelten nur im Rumpf des Makros und verschwinden mit dem Aufruf
(keine Spur in den <NAME> des Scripts); eine Zuweisung <NAME>=wert im Rumpf gilt dagegen wie jede Zuweisung weiter (global).

Ergebnis von expandiere(): Liste (nr, zeile, ort). nr ist die Zeilennummer der Zeile im Script, bei eingesetztem Inhalt die der aeussersten
RUFE-/EINBINDEN-Zeile im Script; ort ist leer fuer eine Zeile des Scripts selbst, sonst "[Makro <name>, Zeile <k>]" oder "[Datei <pfad>, Zeile <k>]"
(k = Zeile in der Datei, in der der Text steht), das die Vorabpruefung vor jede Fehlermeldung zu dieser Zeile setzt. Leerzeilen und Kommentarzeilen (#) entfallen.
Ein BOM (U+FEFF) am Anfang des Scripts oder einer eingebundenen Datei wird uebergangen (0.97-017).
Probe (0.97-017): Ein Makro, das nie gerufen wird, setzt expandiere() am Ende zur Probe ein, wenn die Liste probe uebergeben wird: je Makro ein Eintrag
(name, [(nr, zeile, ort), ...]); nr ist die Zeile der MAKRO-Zeile im Script (bei einem Makro aus einer eingebundenen Datei die der EINBINDEN-Zeile), ort
"[Makro <name> (nie gerufen), Zeile <k>]". Jeder Platzhalter steht dort als PROBE + name + PROBE (eine Zeile mit PROBE haengt von einer Angabe ab);
ein RUFE oder EINBINDEN, dessen Name oder Pfad von einer Angabe abhaengt, wird in der Probe uebergangen. Die Vorabpruefung (bedien_commander.vorab, _pruefe_probe) prueft
den Probetext wie das Script, fuehrt ihn nicht aus und aendert damit keine Zuweisung des Scripts. Ausnahme (seit 0.97-018): eine Zeile mit einer Angabe (PROBE) oder mit
einem <NAME> des Ablaufs prueft sie nur auf ein bekanntes Kommando, nicht auf unbekannte Namen oder Werte; ein Makro einer gemeinsamen Datei (bedienfolgen.inc) darf
<NAME> des Ablaufs benutzen (z. B. <BANDPAUSE>), die ein Ablauf, der das Makro nie ruft, nicht definiert, und das ist dort kein Fehler. Steht die Angabe oder der <NAME>
vor dem Doppelpunkt (das Kommando selbst haengt davon ab, auch eine Zuweisung <NAME>=...), wird die Zeile gar nicht geprueft.

Nur Python 3.11 mit der Standardbibliothek.
"""
import os
import re

MAX_TIEFE = 20                                                       # Schachtelungstiefe von RUFE und EINBINDEN
RE_KW = re.compile(r'^(MAKRO|RUFE|EINBINDEN)\s*:(.*)$', re.IGNORECASE)
RE_MAKROENDE = re.compile(r'^MAKROENDE(?![A-Za-z0-9_])', re.IGNORECASE)    # MAKROENDE, auch mit Text dahinter (der ist ein Fehler, 0.97-017)
RE_NAME = re.compile(r'^[A-Za-z_][A-Za-z0-9_]*$')
RE_PLATZ = re.compile(r'<([A-Za-z_][A-Za-z0-9_]*)>')
RE_WORT = re.compile(r'"([^"]*)"(?=\s|$)|(\S+)')                     # ein Wort ohne Leerzeichen oder in Anfuehrungszeichen (danach Leerzeichen oder Ende)
RE_IF_KW = re.compile(r'^IF\s*:\s*\S+\s+(MAKROENDE|MAKRO|RUFE|EINBINDEN)\b', re.IGNORECASE)   # eine der Makro-Anweisungen hinter IF
RE_IF = re.compile(r'^IF\s*:', re.IGNORECASE)
KOMMANDOS = ('MAKRO', 'RUFE', 'EINBINDEN')
PROBE = '\x01'                                                       # Marke eines Platzhalters in der Probe eines nie gerufenen Makros (0.97-017)
RE_PROBE = re.compile('\x01[^\x01]*\x01')
BOM = '\ufeff'


class _Kontext:
    """Wo wir gerade sind: Quelle der Zeilen, aeusserste Aufrufzeile, Platzhalter, Aufrufkette."""

    def __init__(self, herkunft, basis, aussen, ersetze, makros_kette, dateien_kette):
        self.herkunft = herkunft          # '' (Script), 'Makro x' oder 'Datei y'
        self.basis = basis                # Ordner fuer relative Pfade bei EINBINDEN
        self.aussen = aussen              # Zeilennummer der aeussersten Aufrufzeile im Script oder None
        self.ersetze = ersetze            # {Parameter: Angabe} oder None
        self.makros_kette = makros_kette  # Namen der gerade expandierten Makros (Rekursion)
        self.dateien_kette = dateien_kette  # absolute Pfade der gerade eingebundenen Dateien (Kreis)

    def nr(self, k):
        return self.aussen if self.aussen is not None else k

    def ort(self, k):
        return '[%s, Zeile %d]' % (self.herkunft, k) if self.herkunft else ''


def _platzhalter(text, ersetze):
    return RE_PLATZ.sub(lambda m: ersetze.get(m.group(1), m.group(0)), text)


def _worte(rest):
    return [w.group(1) if w.group(1) is not None else w.group(2) for w in RE_WORT.finditer(rest)]


def _offen(rest):
    """Ein Wort faengt mit Anfuehrungszeichen an, ist aber nicht geschlossen (oder nicht von Leerzeichen gefolgt)?"""
    return any(w.group(2) is not None and w.group(2).startswith('"') for w in RE_WORT.finditer(rest))


def expandiere(text, basis, fehler, probe=None):
    """Das Script (Text) mit eingesetzten Makros und Dateien: Liste (nr, zeile, ort). Fehler landen in fehler als (nr, text).
    basis: Ordner des Scripts (fuer relatives EINBINDEN); None = Arbeitsordner.
    probe: None oder eine Liste; dann haengt expandiere je nie gerufenem Makro (name, [(nr, zeile, ort), ...]) an (0.97-017, Kopf der Datei)."""
    z = {'makros': {}, 'defekt': set(), 'gerufen': set(), 'aus': [], 'fehler': fehler}
    basis = os.path.abspath(basis) if basis else os.getcwd()
    k0 = _Kontext('', basis, None, None, (), ())
    _lauf(z, [(k, r) for k, r in enumerate(_ohne_bom(text).splitlines(), 1)], k0)
    aus = z['aus']
    if probe is not None:
        _probe(z, probe)
    return aus


def _ohne_bom(text):
    """Ein BOM am Anfang (Windows-Editor) uebergehen (0.97-017; vorher \"unbekanntes Kommando '\\ufeffPRINT'\")."""
    return text[1:] if text.startswith(BOM) else text


def _probe(z, probe):
    """Jedes nie gerufene Makro zur Probe einsetzen, die Platzhalter als PROBE + name + PROBE (0.97-017)."""
    for schl in [s for s in z['makros'] if s not in z['gerufen']]:
        if schl in z['gerufen']:                  # schon als inneres Makro einer frueheren Probe eingesetzt (und dort geprueft)
            continue
        z['gerufen'].add(schl)
        mname, params, rumpf, aus_datei, basis_def, nr_def = z['makros'][schl]
        herkunft = 'Makro %s' % mname + (' in %s' % aus_datei[len('Datei '):] if aus_datei else '') + ' (nie gerufen)'
        z['aus'] = []
        _lauf(z, rumpf, _Kontext(herkunft, basis_def, nr_def, {p: PROBE + p + PROBE for p in params}, (schl,), ()))
        probe.append((mname, z['aus']))


def ohne_probe(zeile, ersatz='0'):
    """Eine Probezeile mit einem Ersatzwert statt jeder Platzhalter-Marke (fuer die Pruefung des Kennworts)."""
    return RE_PROBE.sub(ersatz, zeile)


def _fehler(z, ctx, k, text):
    ort = ctx.ort(k)
    z['fehler'].append((ctx.nr(k), (ort + ' ' if ort else '') + text))


def _lauf(z, zeilen, ctx):
    i = 0
    while i < len(zeilen):
        k, roh = zeilen[i]
        i += 1
        s = roh.strip()
        if ctx.ersetze:
            s = _platzhalter(s, ctx.ersetze)
        if not s or s.startswith('#'):
            continue
        if RE_MAKROENDE.match(s):
            _fehler(z, ctx, k, 'MAKROENDE ohne MAKRO davor')
            continue
        mi = RE_IF_KW.match(s)
        if mi:
            _fehler(z, ctx, k, '%s hinter IF ist nicht erlaubt (Makros und eingebundene Dateien werden vor der Ausfuehrung eingesetzt; die Bedingung gehoert in die Anweisungen im Rumpf)' % mi.group(1).upper())
            continue
        m = RE_KW.match(s)
        if not m:
            z['aus'].append((ctx.nr(k), s, ctx.ort(k)))
            continue
        kw, rest = m.group(1).upper(), m.group(2).strip()
        if kw == 'MAKRO':
            i = _definiere(z, zeilen, i, ctx, k, rest)
        elif kw == 'RUFE':
            _rufe(z, ctx, k, rest)
        else:
            _binde_ein(z, ctx, k, rest)


def _definiere(z, zeilen, i, ctx, k, rest):
    """MAKRO:<name> [<p>...]: den Rumpf bis MAKROENDE sammeln; Rueckgabe: Index der Zeile hinter MAKROENDE."""
    if ctx.makros_kette:
        _fehler(z, ctx, k, 'MAKRO im Rumpf eines Makros ist nicht erlaubt')
    worte = _worte(rest)
    name, params = (worte[0], worte[1:]) if worte else ('', [])
    ok = True
    if _offen(rest):
        _fehler(z, ctx, k, 'MAKRO: Anfuehrungszeichen nicht geschlossen (oder nicht von einem Leerzeichen gefolgt)')
        ok = False
    if not RE_NAME.match(name):
        _fehler(z, ctx, k, 'MAKRO: Makroname fehlt oder ist kein Name (Buchstaben, Ziffern, _): %r' % name)
        ok = False
    for p in params:
        if not RE_NAME.match(p):
            _fehler(z, ctx, k, 'MAKRO %s: Parametername %r ist kein Name (Buchstaben, Ziffern, _, ohne < >)' % (name, p))
            ok = False
    if len(set(p for p in params)) != len(params):
        _fehler(z, ctx, k, 'MAKRO %s: ein Parametername kommt doppelt vor' % name)
        ok = False
    rumpf = []
    ende = False
    while i < len(zeilen):
        k2, roh = zeilen[i]
        i += 1
        s = roh.strip()
        if RE_MAKROENDE.match(s):
            ende = True
            dahinter = s[len('MAKROENDE'):].strip()
            if dahinter:                          # 0.97-017: eigener Fehler an dieser Zeile, die Definition endet trotzdem hier
                _fehler(z, ctx, k2, 'MAKROENDE: Text dahinter ist nicht erlaubt: %r (MAKROENDE steht allein in der Zeile; ein Kommentar steht in einer eigenen Zeile mit #)' % dahinter)
                ok = False
            break
        if re.match(r'^MAKRO\s*:', s, re.IGNORECASE):
            _fehler(z, ctx, k2, 'MAKRO im Rumpf eines Makros ist nicht erlaubt (MAKROENDE zu %s fehlt?)' % (name or 'MAKRO'))
            ok = False
        rumpf.append((k2, roh))
    if not ende:
        _fehler(z, ctx, k, 'MAKRO %s: MAKROENDE fehlt' % name)
    if ok and ende:
        schl = name.upper()
        if schl in z['makros']:
            _fehler(z, ctx, k, 'MAKRO %s ist schon definiert' % name)
        else:
            z['makros'][schl] = (name, params, rumpf, ctx.herkunft if ctx.herkunft.startswith('Datei') else '', ctx.basis, ctx.nr(k))
    elif RE_NAME.match(name) and name.upper() not in z['makros']:
        z['defekt'].add(name.upper())             # Fehler in der Definition ist gemeldet; ein RUFE darauf meldet nichts mehr dazu
    return i


def _rufe(z, ctx, k, rest):
    worte = _worte(rest)
    if not worte:
        _fehler(z, ctx, k, 'RUFE: Makroname fehlt')
        return
    if _offen(rest):
        _fehler(z, ctx, k, 'RUFE %s: Anfuehrungszeichen nicht geschlossen (oder nicht von einem Leerzeichen gefolgt)' % worte[0])
        return
    name, angaben = worte[0], worte[1:]
    if PROBE in name:                             # nur in der Probe: der Makroname haengt von einer Angabe ab, nicht pruefbar
        return
    if len(ctx.makros_kette) + len(ctx.dateien_kette) >= MAX_TIEFE:
        _fehler(z, ctx, k, 'RUFE %s: Schachtelung tiefer als %d' % (name, MAX_TIEFE))
        return
    schl = name.upper()
    if schl not in z['makros']:
        if schl not in z['defekt']:
            _fehler(z, ctx, k, 'RUFE: Makro %s ist nicht definiert (MAKRO muss vor RUFE stehen)' % name)
        return
    if schl in ctx.makros_kette:
        _fehler(z, ctx, k, 'RUFE %s: Rekursion (%s)' % (name, ' > '.join(z['makros'][s][0] for s in ctx.makros_kette + (schl,))))
        return
    mname, params, rumpf, aus_datei, basis_def, _nr_def = z['makros'][schl]
    if len(angaben) != len(params):
        _fehler(z, ctx, k, 'RUFE %s: %d Angaben erwartet (%s), erhalten: %d' % (
            mname, len(params), ' '.join(params) if params else 'keine', len(angaben)))
        return
    z['gerufen'].add(schl)
    herkunft = 'Makro %s' % mname + (' in %s' % aus_datei[len('Datei '):] if aus_datei else '')
    sub = _Kontext(herkunft, basis_def, ctx.nr(k), dict(zip(params, angaben)), ctx.makros_kette + (schl,), ctx.dateien_kette)   # basis_def: Ordner der Datei, in der das Makro steht
    _lauf(z, rumpf, sub)


def _binde_ein(z, ctx, k, rest):
    worte = _worte(rest)
    if _offen(rest):
        _fehler(z, ctx, k, 'EINBINDEN: Anfuehrungszeichen nicht geschlossen (oder nicht von einem Leerzeichen gefolgt)')
        return
    if len(worte) != 1:
        _fehler(z, ctx, k, 'EINBINDEN: genau eine Datei erwartet (Pfad mit Leerzeichen in Anführungszeichen), erhalten: %d Angaben' % len(worte))
        return
    if PROBE in worte[0]:                         # nur in der Probe: der Pfad haengt von einer Angabe ab, nicht pruefbar
        return
    if RE_PLATZ.search(worte[0]):
        _fehler(z, ctx, k, 'EINBINDEN %s: ein <NAME> im Pfad ist nicht erlaubt (die Ersetzung der <NAME> kommt erst nach dem Einsetzen; die Parameter eines Makros gehen)' % worte[0])
        return
    pfad = os.path.expanduser(worte[0])
    voll = os.path.abspath(pfad if os.path.isabs(pfad) else os.path.join(ctx.basis, pfad))
    if len(ctx.makros_kette) + len(ctx.dateien_kette) >= MAX_TIEFE:
        _fehler(z, ctx, k, 'EINBINDEN %s: Schachtelung tiefer als %d' % (worte[0], MAX_TIEFE))
        return
    if voll in ctx.dateien_kette:
        _fehler(z, ctx, k, 'EINBINDEN %s: Kreis (die Datei bindet sich selbst ein)' % worte[0])
        return
    try:
        with open(voll, 'rb') as f:
            inhalt = _ohne_bom(f.read().decode('utf-8'))
    except (OSError, UnicodeDecodeError) as e:
        _fehler(z, ctx, k, 'EINBINDEN %s: Datei nicht lesbar: %s' % (worte[0], e))
        return
    sub = _Kontext('Datei %s' % worte[0], os.path.dirname(voll), ctx.nr(k), None, ctx.makros_kette, ctx.dateien_kette + (voll,))
    _lauf(z, [(n, r) for n, r in enumerate(inhalt.splitlines(), 1)], sub)
