#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""C 8205 - Mini-Tests des Bedien-Commanders: Starthelfer fuer einen Test oder alle Tests nacheinander.

Die Mini-Tests sind nicht versioniert; es gilt immer der aktuelle Stand.

Aufruf (aus jedem Ordner; sonst benutzt man start.sh/start.bat im Testordner und run_all.sh/run_all.bat):
    python3 Bedien-Commander/Mini-Tests/mt_lauf.py <Testordner> [Schalter des Commanders]
    python3 Bedien-Commander/Mini-Tests/mt_lauf.py --alle [--ab NNNN] [--bis NNNN] [--warte-max SEK] [Schalter des Commanders]

Was der Helfer tut (die Logik steht nur hier, nicht in den Startscripten):
  1. Er arbeitet im Testordner (relative Pfade im Commander-Script gelten ab dort).
  2. Er liest ablauf.commander (gibt es das nicht, nacheinander alle ablauf_*.commander in Namensreihenfolge),
     ersetzt die Platzhalter @BASIS@ (Projektstamm), @TESTORDNER@ (Ordner des Tests) und @TESTNAME@ (Name des Ordners)
     durch absolute Pfade mit Schraegstrich und gibt dem Commander die ersetzte Kopie (in einem Temporaerordner,
     die Zeilennummern bleiben gleich). Der Grund: c8205_grafik.sh wechselt selbst in den Projektstamm, GRAFIK braucht
     deshalb absolute Pfade.
  3. Er startet bedien_commander.py (derselbe Python-Interpreter, PYTHONDONTWRITEBYTECODE=1 wie in bedien_commander.sh)
     mit den Schaltern, die hinter dem Testordner stehen (z. B. --ohne-fenster, --nur-pruefen, --nachlauf 0).
  4. Er vergleicht den Rueckkehrcode mit dem erwarteten. Erwartet wird 0, wenn im Script keine Zeile
         # ERWARTET-RC: <0..255>
     steht (Kommentarzeile, der Commander ueberliest sie). Fuer einen Lauf mit --nur-pruefen gilt entsprechend
         # ERWARTET-VORPRUEFUNG: <0..255>
     (Standard 0; 16 fuer ein Script, das die Vorabpruefung absichtlich nicht besteht). Fehlerfall-Tests tragen also
     z. B. "# ERWARTET-RC: 16" und gelten bei Rueckkehrcode 16 als bestanden.
  4a. Vor dem ersten Lauf (auch bei -h und --nur-pruefen) gibt er je Script die Zeile '<Testname> - Testzweck: <Satz>' aus, Pflicht:
      jedes Script hat genau eine Zeile PRINT:Testzweck: <ein Satz>, sonst Rueckgabewert 2 und Fehlermeldung.
  4b. Jeder Testordner hat sein eigenes start.sh und start.bat (Pflicht, Kopie aus _vorlage); fehlt eines, Rueckgabewert 2
      und Fehlermeldung, auch bei -h und --nur-pruefen und im Sammellauf --alle.
  5. Bei mehreren ablauf_*.commander bricht der Helfer beim ersten Script ab, dessen Code vom erwarteten abweicht.

Schalter nur fuer diesen Helfer (gehen nicht an den Commander; Messhilfen zum Befund 08.12.2026 "nach mt-0001 keine Tasten im Terminal"):
    --ohne-xim   Commander und GRAFIK laufen mit XMODIFIERS=@im=none (Tk ohne Eingabemethode XIM/IBus). Bleiben die Tasten dann im Terminal,
                 liegt der Fehler in der Eingabemethode; sonst nicht. Gilt auch bei --alle.
    Nach jedem Lauf meldet der Helfer (nur Linux mit DISPLAY) eine Zeile "HINWEIS X11: ..." mit dem Eingabefokus (xdotool oder xprop) und eine
    Zeile mit Prozessen dieses Laufs, die noch leben; beides ohne Eingriff.

--alle: startet die Ordner mt-NNNN_<Kurzname> neben diesem Script nacheinander (nie parallel). Vor jedem Test wartet es,
bis kein GRAFIK mehr laeuft (derselbe Test wie im Commander, Abschnitt 7 der Beschreibung); laeuft GRAFIK nach --warte-max
Sekunden (Standard 600) noch, endet der Sammellauf mit 3. Mit --nur-pruefen wird nicht gewartet (kein GRAFIK noetig).

Rueckgabecodes:  0 bestanden (--alle: alle)  1 Abweichung  2 falscher Aufruf  3 GRAFIK laeuft noch  16 Abbruch (Strg+C)
"""
import os
import re
import signal
import subprocess
import sys
import tempfile
import time

sys.dont_write_bytecode = True

HIER = os.path.dirname(os.path.abspath(__file__))        # .../Bedien-Commander/Mini-Tests
COMMANDER_ORDNER = os.path.dirname(HIER)                  # .../Bedien-Commander
BASIS = os.path.dirname(COMMANDER_ORDNER)                 # Projektstamm
COMMANDER = os.path.join(COMMANDER_ORDNER, 'bedien_commander.py')

RC_ABWEICHUNG = 1
RC_AUFRUF = 2
RC_GRAFIK = 3
RC_ABBRUCH = 16

RE_TESTORDNER = re.compile(r'^mt-(\d{4})_\S+$')
RE_ERWARTET_RC = re.compile(r'^#\s*ERWARTET-RC\s*:\s*(\d+)\s*$', re.IGNORECASE)
RE_ERWARTET_VOR = re.compile(r'^#\s*ERWARTET-VORPRUEFUNG\s*:\s*(\d+)\s*$', re.IGNORECASE)


class Aufruffehler(Exception):
    pass


def schraegstrich(pfad):
    """Absoluter Pfad mit / (laeuft in Shell, Python und cmd)."""
    p = os.path.abspath(pfad)
    return p.replace(os.sep, '/') if os.sep != '/' else p


def lies(pfad):
    with open(pfad, encoding='utf-8-sig', newline=None) as f:
        return f.read()


def erwartet(skript, nur_pruefen):
    """Erwarteter Rueckkehrcode aus der Kommentarzeile des Scripts (Standard 0)."""
    muster = RE_ERWARTET_VOR if nur_pruefen else RE_ERWARTET_RC
    for zeile in lies(skript).split('\n'):
        m = muster.match(zeile.strip())
        if m:
            wert = int(m.group(1))
            if wert > 255:
                raise Aufruffehler('%s: erwarteter Rueckkehrcode %d liegt ausserhalb 0 bis 255' % (os.path.basename(skript), wert))
            return wert
    return 0


def skripte_des_tests(ordner):
    einzeln = os.path.join(ordner, 'ablauf.commander')
    if os.path.isfile(einzeln):
        return [einzeln]
    return sorted(os.path.join(ordner, n) for n in os.listdir(ordner)
                  if n.startswith('ablauf_') and n.endswith('.commander') and os.path.isfile(os.path.join(ordner, n)))


def tty_merken():
    """Zustand des Terminals der Standardeingabe vor dem Lauf merken (nur Linux/macOS und nur, wenn die Standardeingabe ein Terminal ist).
    Rueckgabe (Dateinummer, termios-Attribute, Vordergrundgruppe) oder None. Hintergrund: Befund 08.12.2026, nach mt-0001 reagierten im Terminal
    keine Tasten mehr; ob das Terminal selbst verstellt war, ist die erste Frage (siehe tty_nachpruefen)."""
    if os.name == 'nt':
        return None
    try:
        import termios
        fd = sys.stdin.fileno()
        if not os.isatty(fd):
            return None
        return fd, termios.tcgetattr(fd), os.tcgetpgrp(fd)
    except Exception:
        return None


def _prozesse_am_terminal(fd):
    """Prozesse, die dasselbe Terminal als Steuerterminal haben (aus /proc/<pid>/stat): Liste (pid, name, zustand, gruppe, sitzung)."""
    aus = []
    try:
        tty_nr = os.fstat(fd).st_rdev
        for n in os.listdir('/proc'):
            if not n.isdigit():
                continue
            try:
                with open('/proc/%s/stat' % n, 'rb') as f:
                    roh = f.read().decode('utf-8', 'replace')
            except OSError:
                continue
            klein = roh[roh.rindex(')') + 2:].split()          # ab Feld 3: Zustand, ppid, pgrp, session, tty_nr, tpgid
            if int(klein[4]) == tty_nr:
                aus.append((int(n), roh[roh.index('(') + 1:roh.rindex(')')], klein[0], int(klein[2]), int(klein[3])))
    except Exception:
        return []
    return aus


def tty_nachpruefen(vorher):
    """Nach dem Lauf des Commanders das Terminal mit dem gemerkten Zustand vergleichen. Ist es verstellt, eine Zeile melden und den alten
    Zustand herstellen (Modus, Vordergrundgruppe); gibt es Prozesse, die dieses Terminal noch halten und nicht zu diesem Lauf gehoeren,
    nennt eine Zeile sie (sie koennten Tasten lesen). Ohne Befund bleibt es still."""
    if vorher is None:
        return
    fd, attr, pgrp = vorher
    try:
        import termios
        meldungen = []
        if termios.tcgetattr(fd) != attr:
            meldungen.append('Terminal-Modus (Echo, Zeilenmodus, Signaltasten) war verstellt, alter Zustand hergestellt')
            termios.tcsetattr(fd, termios.TCSANOW, attr)
        if os.tcgetpgrp(fd) != pgrp:
            meldungen.append('Vordergrundgruppe des Terminals war %d statt %d, wiederhergestellt' % (os.tcgetpgrp(fd), pgrp))
            alt = signal.signal(signal.SIGTTOU, signal.SIG_IGN)      # tcsetpgrp aus einer Hintergruppe wuerde sonst stoppen
            try:
                os.tcsetpgrp(fd, pgrp)
            finally:
                signal.signal(signal.SIGTTOU, alt)
        sid = os.getsid(0)
        fremde = [q for q in _prozesse_am_terminal(fd)
                  if q[3] != pgrp and q[0] != sid and q[2] not in ('Z', 'X')]      # nicht dieser Lauf, nicht die Shell (Sitzungsfuehrer)
        if fremde:
            meldungen.append('Prozesse, die dieses Terminal noch halten: ' + ', '.join('%d %s (%s, Gruppe %d)' % q[:4] for q in fremde))
        for m in meldungen:
            print('HINWEIS Terminal: ' + m, file=sys.stderr)
    except Exception as e:
        print('HINWEIS Terminal: Pruefung nach dem Lauf nicht moeglich (%s)' % e, file=sys.stderr)


def _kommando(cmd, sek=3):
    """Ausgabe eines Kommandos als Text; None, wenn es fehlt, nicht endet oder scheitert. Nie Eingabe, nie laenger als sek Sekunden."""
    try:
        r = subprocess.run(cmd, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, timeout=sek)
    except (OSError, subprocess.SubprocessError):
        return None
    return r.stdout.decode('utf-8', 'replace').strip() if r.returncode == 0 else None


def x11_messen():
    """Nach dem Lauf: wo steht der X11-Eingabefokus (xdotool oder xprop), und leben Prozesse dieses Laufs noch (GRAFIK, Commander, Abspieler)?
    Nur Linux mit DISPLAY; je Befund eine Zeile 'HINWEIS X11: ...' auf stderr; veraendert nichts. Messhilfe zum Befund 08.12.2026 (keine Tasten im Terminal)."""
    if os.name == 'nt' or not os.environ.get('DISPLAY'):
        return
    try:
        fokus = None
        kennung = _kommando(['xdotool', 'getwindowfocus'])
        if kennung:
            name = _kommando(['xdotool', 'getwindowname', kennung]) or '?'
            pid = _kommando(['xdotool', 'getwindowpid', kennung]) or '?'
            fokus = 'Eingabefokus (xdotool): Fenster %s "%s", Prozess %s' % (kennung, name, pid)
        else:
            akt = _kommando(['xprop', '-root', '_NET_ACTIVE_WINDOW'])
            m = re.search(r'(0x[0-9a-fA-F]+)', akt or '')
            if m and int(m.group(1), 16) != 0:
                info = _kommando(['xprop', '-id', m.group(1), 'WM_CLASS', '_NET_WM_NAME', '_NET_WM_PID']) or '?'
                fokus = 'aktives Fenster (xprop): %s %s' % (m.group(1), ' | '.join(info.split('\n')))
            elif akt is not None:
                fokus = 'aktives Fenster (xprop): keines (%s)' % akt
        if fokus is None:
            fokus = 'weder xdotool noch xprop vorhanden oder DISPLAY nicht erreichbar: Eingabefokus nicht messbar'
        print('HINWEIS X11: ' + fokus, file=sys.stderr)
        liste = _kommando(['ps', '-eo', 'pid,pgid,sid,stat,tty,etimes,args'])
        if liste:
            muster = re.compile(r'c8205_grafik|bedien_commander|mt_lauf|\b(pw-cat|paplay|aplay|ffplay|xclip|xsel)\b')
            eigene = str(os.getpid())
            treffer = [z.strip() for z in liste.split('\n')[1:]
                       if muster.search(z) and not z.split()[0] == eigene and ' ps -eo ' not in z]
            if treffer:
                print('HINWEIS X11: Prozesse, die noch leben (pid pgid sid stat tty sek args): ' + ' || '.join(t[:110] for t in treffer), file=sys.stderr)
    except Exception as e:
        print('HINWEIS X11: Messung nicht moeglich (%s)' % e, file=sys.stderr)


def lauf_skript(ordner, skript, schalter, env_zusatz=None):
    """Platzhalter ersetzen, Commander starten, Rueckkehrcode liefern."""
    text = lies(skript)
    text = (text.replace('@BASIS@', schraegstrich(BASIS))
                .replace('@TESTORDNER@', schraegstrich(ordner))
                .replace('@TESTNAME@', os.path.basename(os.path.abspath(ordner))))
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE='1', **(env_zusatz or {}))
    with tempfile.TemporaryDirectory(prefix='mt_') as tmp:
        ziel = os.path.join(tmp, os.path.basename(skript))
        with open(ziel, 'w', encoding='utf-8', newline='\n') as f:
            f.write(text)
        vorher = tty_merken()
        try:
            return subprocess.run([sys.executable, COMMANDER] + schalter + [ziel], cwd=ordner, env=env).returncode
        finally:
            tty_nachpruefen(vorher)
            x11_messen()


def zweck_zeilen(name, skripte):
    """Pflicht (Festlegung des Inhabers, 07.12.2026: ein Test darf nicht stumm laufen): jedes Script hat genau eine Zeile
    PRINT:Testzweck: <ein Satz>. Rueckgabe: je Script die Zeile '<Testname> - Testzweck: <Satz>'; fehlt sie, Aufruffehler."""
    aus = []
    for s in skripte:
        zz = [z.strip()[len('PRINT:'):] for z in lies(s).split('\n') if z.strip().startswith('PRINT:Testzweck:')]
        if len(zz) != 1 or not zz[0][len('Testzweck:'):].strip():
            raise Aufruffehler('%s: %s hat nicht genau eine Zeile PRINT:Testzweck: mit einem Satz (Pflicht, siehe Mini-Tests_README.md)'
                               % (name, os.path.basename(s)))
        aus.append('%s - %s' % (name, zz[0].replace('@TESTNAME@', name)))
    return aus


def fuehre_test_aus(ordner, schalter):
    """Alle Scripte des Tests nacheinander. Rueckgabe (bestanden, Text)."""
    name = os.path.basename(os.path.abspath(ordner))
    skripte = skripte_des_tests(ordner)
    if not skripte:
        raise Aufruffehler('%s: weder ablauf.commander noch ablauf_*.commander gefunden' % name)
    fehlt = [n for n in ('start.sh', 'start.bat') if not os.path.isfile(os.path.join(ordner, n))]
    if fehlt:                                                 # Pflicht: jeder Mini-Test hat eigene Startscripte
        raise Aufruffehler('%s: %s fehlt im Testordner (Pflicht: jeder Mini-Test hat eigenes start.sh und start.bat; Kopie aus _vorlage)'
                           % (name, ' und '.join(fehlt)))
    for zeile in zweck_zeilen(name, skripte):                 # Zweck zuerst, auch bei -h und --nur-pruefen
        print(zeile, flush=True)
    env_zusatz = None
    if '--ohne-xim' in schalter:                              # Messhilfe, nur fuer diesen Helfer (nicht an den Commander)
        schalter = [a for a in schalter if a != '--ohne-xim']
        env_zusatz = {'XMODIFIERS': '@im=none'}
        print('Hinweis: --ohne-xim: Commander und GRAFIK laufen mit XMODIFIERS=@im=none (Tk ohne Eingabemethode).', flush=True)
    nur_pruefen = '--nur-pruefen' in schalter
    teile = []
    for skript in skripte:
        soll = erwartet(skript, nur_pruefen)
        rc = lauf_skript(ordner, skript, schalter, env_zusatz)
        teile.append('%s rc %d' % (os.path.basename(skript), rc))
        if rc != soll:
            return False, '%s: ABWEICHUNG, %s, erwartet %d' % (name, ', '.join(teile), soll)
    art = 'Vorabpruefung' if nur_pruefen else 'Lauf'
    return True, '%s: bestanden (%s: %s, wie erwartet)' % (name, art, ', '.join(teile))


def grafik_pruefer():
    sys.path.insert(0, COMMANDER_ORDNER)
    try:
        import bedien_commander
        return bedien_commander.grafik_laeuft
    except Exception:                                    # Pruefung nicht moeglich: dann nicht warten
        return None


def warte_auf_grafik(pruefer, max_s):
    """True, wenn kein GRAFIK (mehr) laeuft oder sich das nicht pruefen laesst; False nach Ablauf von max_s."""
    if pruefer is None:
        return True
    beginn = letzte_meldung = time.time()
    gemeldet = False
    while True:
        pids = pruefer()
        if pids is None:
            print('Hinweis: ob GRAFIK noch laeuft, laesst sich nicht pruefen; es wird nicht gewartet.')
            return True
        if not pids:
            return True
        if not gemeldet or time.time() - letzte_meldung >= 30:
            print('Warte auf das Ende von GRAFIK (PID %s): Netz aus oder Fenster schliessen.' % ', '.join(pids))
            gemeldet, letzte_meldung = True, time.time()
        if time.time() - beginn > max_s:
            return False
        time.sleep(1)


def testordner_aufloesen(angabe):
    ordner = os.path.abspath(angabe)
    if not os.path.isdir(ordner):
        ordner = os.path.join(HIER, angabe)
    if not os.path.isdir(ordner):
        raise Aufruffehler('Testordner nicht gefunden: %s' % angabe)
    return ordner


def alle(rest):
    ab, bis, warte_max, schalter = 0, 9999, 600, []
    i = 0
    while i < len(rest):
        a = rest[i]
        if a in ('--ab', '--bis', '--warte-max'):
            if i + 1 >= len(rest) or not rest[i + 1].isdigit():
                raise Aufruffehler('%s braucht eine ganze Zahl' % a)
            wert = int(rest[i + 1])
            if a == '--ab':
                ab = wert
            elif a == '--bis':
                bis = wert
            else:
                warte_max = wert
            i += 2
        else:
            schalter.append(a)
            i += 1
    tests = sorted(n for n in os.listdir(HIER)
                   if os.path.isdir(os.path.join(HIER, n)) and RE_TESTORDNER.match(n)
                   and ab <= int(RE_TESTORDNER.match(n).group(1)) <= bis)
    if not tests:
        print('Keine Mini-Tests gefunden (Ordner mt-NNNN_<Kurzname> neben mt_lauf.py).')
        return 0
    pruefer = None if '--nur-pruefen' in schalter else grafik_pruefer()
    ergebnis, rc_gesamt = [], 0
    for n, name in enumerate(tests, 1):
        print('=== Mini-Test %d von %d: %s' % (n, len(tests), name))
        if not warte_auf_grafik(pruefer, warte_max):
            ergebnis.append((name, False, '%s: GRAFIK laeuft noch (nach %d s), Sammellauf abgebrochen' % (name, warte_max)))
            rc_gesamt = RC_GRAFIK
            break
        ok, text = fuehre_test_aus(os.path.join(HIER, name), schalter)
        ergebnis.append((name, ok, text))
        if not ok and rc_gesamt == 0:
            rc_gesamt = RC_ABWEICHUNG
    print()
    print('Mini-Tests: Ergebnis')
    for _, ok, text in ergebnis:
        print('  ' + text)
    schlecht = sum(1 for _, ok, _ in ergebnis if not ok)
    print('%d von %d Tests ausgefuehrt, %d bestanden, %d mit Abweichung' % (len(ergebnis), len(tests), len(ergebnis) - schlecht, schlecht))
    return rc_gesamt


def main(argv):
    if not argv:
        print(__doc__)
        return RC_AUFRUF
    if argv[0] in ('-h', '--hilfe', '--help'):
        print(__doc__)
        return 0
    if argv[0] == '--alle':
        return alle(argv[1:])
    ordner = testordner_aufloesen(argv[0])
    ok, text = fuehre_test_aus(ordner, argv[1:])
    print(text)
    return 0 if ok else RC_ABWEICHUNG


if __name__ == '__main__':
    try:
        sys.stdout.reconfigure(errors='replace')
        sys.exit(main(sys.argv[1:]))
    except Aufruffehler as e:
        print('FEHLER: %s' % e, file=sys.stderr)
        sys.exit(RC_AUFRUF)
    except KeyboardInterrupt:
        print('Abbruch durch den Bediener.', file=sys.stderr)
        sys.exit(RC_ABBRUCH)
