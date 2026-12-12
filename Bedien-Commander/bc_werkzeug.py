#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""C 8205 - Bedien-Commander: eingebaute Werkzeug-Anweisung BAND:BAUEN.

Version: 0.97-015

0.97-015, 08.12.2026: ASSEMBLIEREN gestrichen (Festlegung des Inhabers: ein Commander-Test assembliert nicht, Assemblieren gehoert ins Assembler-Projekt, die Baender
            liegen fertig in Lochstreifen/); es bleibt BAND:BAUEN.
0.97-013, 08.12.2026: neu (Anweisung des Inhabers "mache 1 2 und 3"): Die Tests unter Commanderablaeufe_fuer_Tests/ bauten ihre Baender mit langen Shellzeilen
            (mktemp, $(...), Klammergruppen), die unter Windows nicht uebersetzbar waren und in jedem Ablauf wieder dastanden. BAND:BAUEN ist in Python geschrieben
            und laeuft unter Linux und Windows gleich (die erste Fassung hatte noch ASSEMBLIEREN, seit 0.97-015 gestrichen).

Anweisungen im Commander-Script (Einhaengestellen in bedien_commander.py: parse_anw, anw, Ablauf.shell_warten):

    BAND:BAUEN <ziel> <teil> [<teil> ...]
        Baut einen Lochstreifen (binaer codiert, eine Lochungszeile je Zeichen, wie ihn der Leser liest) aus Teilen in der angegebenen Reihenfolge und
        legt ihn unter <ziel> ab (dessen Ordner muss vorhanden sein; vorhandene Datei wird ersetzt). Die Datei entsteht erst unter einem Punktnamen
        im Zielordner und erhaelt ihren Namen erst, wenn sie fertig ist (der Leser nimmt Punktdateien nicht und liest nie eine halbe Datei).
        Teile:
          TEXT "<text>"             Lochstreifentext (Zeichen des R300-Kodes, z. B. die Leitadresse "212000."), wird mit dem Hilfsprogramm
                                    Hilfsprogramme/c8205_lochstreifen_umwandlung.py (--IN-BIN) in Lochungszeilen umgewandelt
          TEXTDATEI <datei> [OHNE=<n>]
                                    Datei mit Lochstreifentext (z. B. eine .soll); Leerraum an den Enden entfaellt; OHNE=<n> laesst die letzten n Zeichen
                                    weg (Beispiel: das Schluss-/ einer .soll, wenn danach ein Startbefehl folgt)
          DATEI <datei>             schon binaer codierter Lochstreifen (z. B. eine .obj), wird unveraendert angehaengt
        Aufeinanderfolgende TEXT- und TEXTDATEI-Teile werden vor der Umwandlung zu einem Text zusammengefasst (die Zeichenlage KB/GB wird so nur einmal
        gefuehrt). Ein Zeichen, das nicht im R300-Kode steht, ist ein Fehler (der Lochstreifen waere sonst stillschweigend falsch).

BAND:BAUEN ist eine Dateioperation ohne Pult-Port und darf hinter IF stehen.

Nur Python 3.11 mit der Standardbibliothek.
"""
import os
import re
import shlex
import shutil
import subprocess
import sys
import tempfile

WURZEL = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))       # Projektstamm (der Commander liegt in Bedien-Commander/)
UMWANDLUNG = os.path.join(WURZEL, 'Hilfsprogramme', 'c8205_lochstreifen_umwandlung.py')
KOMMANDOS = ('BAND',)
RE_WORT = re.compile(r'"([^"]*)"|(\S+)')
RE_UMWANDLUNG_ERG = re.compile(r'(\d+) Zeichen übersprungen')
RE_OHNE = re.compile(r'^OHNE=(\d+)$', re.IGNORECASE)


def _worte(rest):
    return [m.group(1) if m.group(1) is not None else m.group(2) for m in RE_WORT.finditer(rest)]


def _kommandozeile(liste):
    return subprocess.list2cmdline(liste) if os.name == 'nt' else shlex.join(liste)


def parse(nr, orig, kw, rest, fehler, Anw):
    """BAND:BAUEN pruefen: die Anw oder None (Fehler stehen in fehler als (Zeile, Text))."""
    if '"' in re.sub(r'"[^"]*"', '', rest):
        fehler.append((nr, '%s: Anführungszeichen nicht paarig' % kw))
        return None
    worte = _worte(rest)
    # BAND:BAUEN <ziel> <teil> ...
    if not worte or worte[0].upper() != 'BAUEN':
        fehler.append((nr, 'BAND:BAUEN <ziel> <teil> [<teil> ...] erwartet, erhalten: BAND:%s' % rest))
        return None
    worte = worte[1:]
    if len(worte) < 3 or worte[0] == '':
        fehler.append((nr, 'BAND:BAUEN <ziel> und mindestens ein Teil (TEXT "<text>", TEXTDATEI <datei>, DATEI <datei>) erwartet'))
        return None
    ziel, teile, i, ok = worte[0], [], 1, True
    while i < len(worte):
        art = worte[i].upper()
        if art not in ('TEXT', 'TEXTDATEI', 'DATEI') or i + 1 >= len(worte):
            fehler.append((nr, 'BAND:BAUEN: Teil TEXT "<text>", TEXTDATEI <datei> [OHNE=<n>] oder DATEI <datei> erwartet, erhalten: %r' % worte[i]))
            return None
        arg = worte[i + 1]
        i += 2
        if arg == '':
            fehler.append((nr, 'BAND:BAUEN: %s ohne Angabe' % art))
            ok = False
            continue
        if art == 'TEXTDATEI':
            ohne = 0
            if i < len(worte) and RE_OHNE.match(worte[i]):
                ohne = int(RE_OHNE.match(worte[i]).group(1))
                i += 1
            teile.append(('TEXTDATEI', arg, ohne))
        else:
            teile.append((art, arg))
    return Anw(nr, orig, 'BAND', ziel=ziel, teile=teile) if ok else None


def _letzte_zeilen(text, n=3):
    return [z for z in text.splitlines() if z.strip()][-n:]


def _text_zu_lochung(c, text, Fehler):
    """Lochstreifentext -> Bytes der Lochungszeilen (Hilfsprogramm); Fehler bei unbekannten Zeichen."""
    if not os.path.isfile(UMWANDLUNG):
        raise Fehler('BAND:BAUEN: Hilfsprogramm nicht gefunden: %s' % UMWANDLUNG)
    ordner = tempfile.mkdtemp(prefix='bc_band_')
    try:
        ein, aus = os.path.join(ordner, 'text.txt'), os.path.join(ordner, 'band.bin')
        with open(ein, 'w', encoding='utf-8', newline='') as f:
            f.write(text)
        rc, ausgabe = c.shell_warten(_kommandozeile([sys.executable, '-I', UMWANDLUNG, '--LS-LESER', ein, '--LS-STANZER', aus, '--IN-BIN']))
        if rc != 0:
            raise Fehler('BAND:BAUEN: Umwandlung endete mit Rückkehrcode %s%s' % (rc, ''.join('\n  ' + z for z in _letzte_zeilen(ausgabe))))
        m = RE_UMWANDLUNG_ERG.search(ausgabe)
        if m and int(m.group(1)) > 0:
            raise Fehler('BAND:BAUEN: %s Zeichen des Textes stehen nicht im R300-Kode (Text %r)' % (m.group(1), text[:60]))
        with open(aus, 'rb') as f:
            return f.read()
    except OSError as e:
        raise Fehler('BAND:BAUEN: Umwandlung nicht möglich: %s' % e)
    finally:
        shutil.rmtree(ordner, ignore_errors=True)


def baue_band(c, a, Fehler):
    stuecke, text = [], None                       # stuecke: Bytes in Bandreihenfolge; text: der laufende Textblock (oder None)
    for t in a.teile:
        if t[0] in ('TEXT', 'TEXTDATEI'):
            if t[0] == 'TEXT':
                s = t[1]
            else:
                try:
                    with open(os.path.expanduser(t[1]), 'rb') as f:
                        s = f.read().decode('utf-8').strip()
                except (OSError, UnicodeDecodeError) as e:
                    raise Fehler('BAND:BAUEN: TEXTDATEI %s nicht lesbar: %s' % (t[1], e))
                if t[2] > len(s):
                    raise Fehler('BAND:BAUEN: TEXTDATEI %s hat nur %d Zeichen, OHNE=%d' % (t[1], len(s), t[2]))
                s = s[:len(s) - t[2]]
            text = (text or '') + s
            continue
        if text is not None:                       # ein binaerer Teil beendet den Textblock
            stuecke.append(_text_zu_lochung(c, text, Fehler))
            text = None
        try:
            with open(os.path.expanduser(t[1]), 'rb') as f:
                stuecke.append(f.read())
        except OSError as e:
            raise Fehler('BAND:BAUEN: DATEI %s nicht lesbar: %s' % (t[1], e))
    if text is not None:
        stuecke.append(_text_zu_lochung(c, text, Fehler))
    daten = b''.join(stuecke)
    ziel = os.path.abspath(os.path.expanduser(a.ziel))
    ordner, name = os.path.split(ziel)
    if not os.path.isdir(ordner):
        raise Fehler('BAND:BAUEN: Zielordner fehlt: %s' % ordner)
    vorlaeufig = os.path.join(ordner, '.%s.neu' % name)
    try:
        with open(vorlaeufig, 'wb') as f:
            f.write(daten)
        os.replace(vorlaeufig, ziel)
    except OSError as e:
        try:
            os.remove(vorlaeufig)
        except OSError:
            pass
        raise Fehler('BAND:BAUEN: %s lässt sich nicht schreiben: %s' % (ziel, e))
    c.zeig(a.orig, '-> %s, %d Lochungszeilen' % (name, daten.count(b'\n')))


def fuehre_aus(c, a, Fehler):
    baue_band(c, a, Fehler)
