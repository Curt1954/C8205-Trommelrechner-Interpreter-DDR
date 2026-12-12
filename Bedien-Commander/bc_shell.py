#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""C 8205 - Bedien-Commander: Kommando-Uebersetzung fuer AUSFUEHREN (Linux-Syntax im Script, Windows-Kommandos beim Lauf unter Windows).

Version: 0.97-001

Erstbau 07.12.2026 (Wunsch des Inhabers: die Commander-Scripte bleiben in Linux-Syntax; der Commander macht je nach Betriebssystem,
unter dem er laeuft, Linux- ODER Windows-Kommandos daraus).

Zwei Aufgaben in einer Datei:
  1. uebersetze(kommando, ziel): ziel 'linux' gibt das Kommando unveraendert zurueck; ziel 'windows' macht aus einer Kommandozeile in
     Linux-Syntax eine Kommandozeile fuer cmd.exe. Nicht uebersetzbares (Shell-Variablen, $(...), `...`, { ... }, sh -c, bash -c,
     Hintergrundstart mit &) meldet UebersetzungsFehler; der Commander meldet es schon in der Vorabpruefung (nur auf dem Zielsystem Windows).
  2. Hilfsbefehle (Aufruf: python bc_shell.py <befehl> ...): rm, mkdir, test, cmp, printf, sleep, warte-grafik. Unter Windows ruft die
     Uebersetzung sie dort auf, wo cmd.exe keine gleichwertigen Rueckkehrcodes hat (rm -f, mkdir -p, test, cmp, printf) oder wo ein Platzhalter
     (*.obj) selbst aufzuloesen ist. Sie arbeiten mit Python (Standardbibliothek) und ueberall gleich.

Die Uebersetzung (Linux -> Windows), je einfacher Befehl einer Kommandozeile (getrennt durch &&, ||, |, ;):
    cd D                       cd /d D                          (Pfade: / wird zu \\)
    cp [-r..] Q.. Z            copy /Y /B Q Z >nul              (je Quelle; mit -r: Ordner kopieren ueber den Hilfsbefehl cpr)
    mv Q Z                     move /Y Q Z >nul
    cat D..                    type D..
    echo T..                   echo T..                          (Anfuehrungszeichen entfallen wie unter Linux; Sonderzeichen mit ^)
    pwd                        cd
    rm, mkdir, test, cmp, printf, sleep      Hilfsbefehle dieser Datei (python bc_shell.py ...)
    python3 .. / python ..     <python.exe des Commanders> ..
    ./x.sh .. / pfad/x.sh ..   call x.bat ..                    (Skript mit .sh: das .bat gleichen Namens)
    ./_Linux/c82ass ..         _Windows\\c82ass.exe ..
    sh -c 'while pgrep -f "[c]8205_grafik.py" > /dev/null; do sleep 1; done'     warte-grafik (Hilfsbefehl)
    > /dev/null, 2>/dev/null   > nul, 2>nul;  Umlenkungen >, >>, 2>, 2>&1, <      bleiben
Alles andere wird unveraendert uebernommen (z. B. ein Programm, das es unter Windows unter demselben Namen gibt).
"""
import glob
import os
import re
import shlex
import sys
import time

HIER = os.path.dirname(os.path.abspath(__file__))
HILFSDATEI = os.path.join(HIER, 'bc_shell.py')

OPERATOREN = ('&&', '||', '|', ';')
RE_NUR_ZEICHEN = re.compile(r'^[();<>|&]+$')
RE_GRAFIK_WARTEN = re.compile(r'^\s*while\s+pgrep\s+-f\s+["\']?\[c\]8205_grafik\.py["\']?\s*(>\s*/dev/null\s*)?;\s*do\s+sleep\s+\d+\s*;\s*done\s*$')
RE_SONDER = re.compile(r'[\s&|<>()^%!,;=]')


class UebersetzungsFehler(Exception):
    """Die Kommandozeile laesst sich nicht nach Windows uebersetzen."""


# ---------------------------------------------------------------- Zerlegen (Linux-Syntax)
def _zerlege(kommando):
    """Zerlegt in Woerter und Operatoren; Anfuehrungszeichen sind danach entfernt (Inhalt bleibt ein Wort)."""
    try:
        lex = shlex.shlex(kommando, posix=True, punctuation_chars=True)
        lex.whitespace_split = True
        lex.commenters = ''
        return list(lex)
    except ValueError as e:
        raise UebersetzungsFehler('Kommandozeile nicht lesbar (%s): %s' % (e, kommando))


def _segmente(woerter):
    """[(operator_davor, [woerter]), ...]; operator_davor ist '' beim ersten Segment."""
    segmente, aktuell, op = [], [], ''
    for w in woerter:
        if w in OPERATOREN:
            if not aktuell:
                raise UebersetzungsFehler('Operator %s ohne Befehl davor' % w)
            segmente.append((op, aktuell))
            aktuell, op = [], w
        elif RE_NUR_ZEICHEN.match(w) and w not in ('>', '>>', '<', '>&', '2>', '2>>'):
            raise UebersetzungsFehler('nicht uebersetzbares Zeichen %r (Hintergrundstart, Gruppen oder Unterschalen)' % w)
        else:
            aktuell.append(w)
    if not aktuell:
        raise UebersetzungsFehler('Kommandozeile endet mit einem Operator')
    segmente.append((op, aktuell))
    return segmente


def _umlenkungen(woerter):
    """Trennt die Umlenkungen ab: (Woerter ohne Umlenkung, [Umlenkungen als Windows-Text])."""
    rest, umleit, i = [], [], 0
    while i < len(woerter):
        w = woerter[i]
        nxt = woerter[i + 1] if i + 1 < len(woerter) else None
        if w.isdigit() and nxt in ('>', '>>', '>&') and i + 2 < len(woerter):
            w, nxt, i = w + nxt, woerter[i + 2], i + 1       # 2> datei, 2>&1
        if w in ('>', '>>', '<', '1>', '1>>', '2>', '2>>'):
            if nxt is None:
                raise UebersetzungsFehler('Umlenkung %s ohne Ziel' % w)
            ziel = 'nul' if nxt == '/dev/null' else _pfad(nxt)
            umleit.append('%s %s' % (w, _anf(ziel)))
            i += 2
        elif w in ('2>&', '1>&', '>&') and nxt is not None:
            umleit.append('%s%s' % (w, nxt))
            i += 2
        else:
            rest.append(w)
            i += 1
    return rest, umleit


# ---------------------------------------------------------------- Bausteine der Windows-Zeile
def _pfad(w):
    return w if w.startswith('-') else w.replace('/', '\\')


def _anf(w):
    if w == '':
        return '""'
    if '"' in w:
        raise UebersetzungsFehler('Anfuehrungszeichen im Wort nicht uebersetzbar: %s' % w)
    return '"%s"' % w if RE_SONDER.search(w) else w


def _anf_pfad(w):
    return _anf(_pfad(w))


def _echo_wort(w):
    return re.sub(r'([&|<>^()])', r'^\1', w)


def _optionen(woerter, erlaubt):
    """Trennt Optionen (-f, -rf ...) von den Operanden: (Menge der Buchstaben, Operanden)."""
    buchst, rest, ende = set(), [], False
    for w in woerter:
        if not ende and w == '--':
            ende = True
        elif not ende and len(w) > 1 and w[0] == '-' and w[1] != '-' and all(c in erlaubt for c in w[1:]):
            buchst.update(w[1:])
        elif not ende and w.startswith('-') and len(w) > 1:
            raise UebersetzungsFehler('Option %s nicht uebersetzbar' % w)
        else:
            rest.append(w)
    return buchst, rest


class _Ziel:
    def __init__(self, python, helfer):
        self.python = python
        self.helfer = helfer

    def hilfe(self, befehl, argumente):
        return ' '.join([_anf_pfad(self.python), _anf_pfad(self.helfer), befehl] + [_anf(a) for a in argumente])


def _befehl_windows(woerter, z):
    name = woerter[0]
    arg = woerter[1:]
    basis = name.replace('\\', '/').rsplit('/', 1)[-1]
    if any(('$' in w or '`' in w) for w in woerter):
        raise UebersetzungsFehler('Shell-Variable oder Befehlsersetzung ($, `) nicht uebersetzbar: %s' % ' '.join(woerter))
    if name in ('{', '}') or name.startswith('{') or '}' in woerter:
        raise UebersetzungsFehler('Gruppe { ... } nicht uebersetzbar (eigene Scriptzeilen oder ein Python-Skript benutzen)')
    if name in ('sh', 'bash'):
        if len(arg) == 2 and arg[0] == '-c' and RE_GRAFIK_WARTEN.match(arg[1]):
            return z.hilfe('warte-grafik', [])
        raise UebersetzungsFehler('%s -c nicht uebersetzbar (nur die Warteschleife auf GRAFIK); ein Python-Skript benutzen' % name)
    if name == 'cd':
        if len(arg) != 1:
            raise UebersetzungsFehler('cd: genau ein Ordner erwartet')
        return 'cd /d %s' % _anf_pfad(arg[0])
    if name == 'pwd' and not arg:
        return 'cd'
    if name == 'cp':
        buchst, ops = _optionen(arg, 'rRafpvu')
        if len(ops) < 2:
            raise UebersetzungsFehler('cp: Quelle und Ziel erwartet')
        if buchst & set('rRa'):
            return z.hilfe('cpr', ops)
        ziel = ops[-1]
        return ' && '.join('copy /Y /B %s %s >nul' % (_anf_pfad(q), _anf_pfad(ziel)) for q in ops[:-1])
    if name == 'mv':
        _, ops = _optionen(arg, 'fv')
        if len(ops) < 2:
            raise UebersetzungsFehler('mv: Quelle und Ziel erwartet')
        return ' && '.join('move /Y %s %s >nul' % (_anf_pfad(q), _anf_pfad(ops[-1])) for q in ops[:-1])
    if name == 'cat':
        if not arg:
            raise UebersetzungsFehler('cat: Datei erwartet')
        return 'type ' + ' '.join(_anf_pfad(a) for a in arg)
    if name == 'echo':
        ops = arg[1:] if arg and arg[0] == '-n' else arg
        return ('echo ' + ' '.join(_echo_wort(a) for a in ops)) if ops else 'echo.'
    if name in ('rm', 'mkdir', 'test', 'cmp', 'printf', 'sleep'):
        return z.hilfe(name, arg)
    if name in ('python3', 'python', 'py'):
        return ' '.join([_anf_pfad(z.python)] + [_anf(a) for a in arg])
    if basis.endswith('.sh'):
        bat = _pfad(name[:-3]) + '.bat'
        return 'call ' + ' '.join([_anf(bat)] + [_anf(a) for a in arg])
    if '/_Linux/' in name or name.startswith('_Linux/'):
        exe = _pfad(name.replace('_Linux/', '_Windows/', 1))
        return ' '.join([_anf(exe if os.path.splitext(exe)[1] else exe + '.exe')] + [_anf(a) for a in arg])
    return ' '.join(_anf(w) for w in woerter)


def uebersetze(kommando, ziel, python=None, helfer=None):
    """Kommandozeile in Linux-Syntax fuer das Zielsystem ('linux' oder 'windows') bereitstellen."""
    if ziel == 'linux':
        return kommando
    if ziel != 'windows':
        raise ValueError('Zielsystem linux oder windows erwartet: %r' % ziel)
    z = _Ziel(python or sys.executable, helfer or HILFSDATEI)
    teile = []
    for op, woerter in _segmente(_zerlege(kommando)):
        woerter, umleit = _umlenkungen(woerter)
        if not woerter:
            raise UebersetzungsFehler('Umlenkung ohne Befehl')
        text = ' '.join([_befehl_windows(woerter, z)] + umleit)
        teile.append(('&' if op == ';' else op, text))
    return ' '.join((op + ' ' + t) if op else t for op, t in teile)


# ---------------------------------------------------------------- Hilfsbefehle (laufen unter Windows und Linux gleich)
def _fehler(text):
    print(text, file=sys.stderr)
    return 1


def _optionen_h(arg, erlaubt):
    buchst, rest = set(), []
    for w in arg:
        if len(w) > 1 and w[0] == '-' and all(c in erlaubt for c in w[1:]):
            buchst.update(w[1:])
        else:
            rest.append(w)
    return buchst, rest


def _entferne(pfad):
    import shutil
    if os.path.isdir(pfad) and not os.path.islink(pfad):
        shutil.rmtree(pfad)
    else:
        os.remove(pfad)


def h_rm(arg):
    opt, ops = _optionen_h(arg, 'frRv')
    rc = 0
    for p in ops:
        treffer = glob.glob(p) or ([p] if os.path.lexists(p) else [])
        if not treffer:
            if 'f' not in opt:
                rc = _fehler('rm: %s: nicht vorhanden' % p)
            continue
        for t in treffer:
            if os.path.isdir(t) and not os.path.islink(t) and not opt & set('rR'):
                rc = _fehler('rm: %s: ist ein Ordner (-r fehlt)' % t)
                continue
            try:
                _entferne(t)
            except OSError as e:
                rc = _fehler('rm: %s: %s' % (t, e))
    return rc


def h_mkdir(arg):
    opt, ops = _optionen_h(arg, 'pv')
    rc = 0
    for p in ops:
        try:
            if 'p' in opt:
                os.makedirs(p, exist_ok=True)
            else:
                os.mkdir(p)
        except OSError as e:
            rc = _fehler('mkdir: %s: %s' % (p, e))
    return rc


def h_test(arg):
    if len(arg) != 2 or arg[0] not in ('-f', '-d', '-e', '-s', '-r', '-w', '-x', '-L'):
        return _fehler('test: -f|-d|-e|-s|-r|-w|-x|-L <pfad> erwartet')
    op, p = arg
    if op == '-f':
        ok = os.path.isfile(p)
    elif op == '-d':
        ok = os.path.isdir(p)
    elif op == '-e':
        ok = os.path.exists(p)
    elif op == '-s':
        ok = os.path.isfile(p) and os.path.getsize(p) > 0
    elif op == '-L':
        ok = os.path.islink(p)
    elif op == '-r':
        ok = os.access(p, os.R_OK)
    elif op == '-w':
        ok = os.access(p, os.W_OK)
    else:
        ok = os.access(p, os.X_OK)
    return 0 if ok else 1


def h_cmp(arg):
    opt, ops = _optionen_h(arg, 's')
    if len(ops) != 2:
        return _fehler('cmp: zwei Dateien erwartet')
    try:
        with open(ops[0], 'rb') as a, open(ops[1], 'rb') as b:
            gleich = a.read() == b.read()
    except OSError as e:
        if 's' not in opt:
            print('cmp: %s' % e, file=sys.stderr)
        return 2
    if not gleich and 's' not in opt:
        print('%s %s differ' % (ops[0], ops[1]))
    return 0 if gleich else 1


def h_cpr(arg):
    """cp -r Quelle Ziel (Ordner oder Datei; Ziel ein vorhandener Ordner: hinein kopieren, wie unter Linux)."""
    import shutil
    _, ops = _optionen_h(arg, 'rRafpvu')
    if len(ops) < 2:
        return _fehler('cp -r: Quelle und Ziel erwartet')
    ziel, rc = ops[-1], 0
    quellen = [t for q in ops[:-1] for t in (glob.glob(q) or [q])]
    if len(quellen) > 1 and not os.path.isdir(ziel):
        return _fehler('cp: Ziel %s ist kein Ordner' % ziel)
    for q in quellen:
        try:
            ziel_q = os.path.join(ziel, os.path.basename(os.path.normpath(q))) if os.path.isdir(ziel) else ziel
            if os.path.isdir(q):
                shutil.copytree(q, ziel_q, dirs_exist_ok=True)
            else:
                shutil.copy2(q, ziel_q)
        except (OSError, shutil.Error) as e:
            rc = _fehler('cp: %s: %s' % (q, e))
    return rc


def h_printf(arg):
    if not arg:
        return _fehler('printf: Format erwartet')
    fmt, werte = arg[0], list(arg[1:])
    fmt = fmt.replace('\\n', '\n').replace('\\t', '\t').replace('\\\\', '\\')
    teile, i = re.split(r'(%s)', fmt), 0
    aus = []
    for t in teile:
        if t == '%s':
            aus.append(werte[i] if i < len(werte) else '')
            i += 1
        else:
            aus.append(t.replace('%%', '%'))
    sys.stdout.buffer.write(''.join(aus).encode('utf-8'))
    sys.stdout.buffer.flush()
    return 0


def h_sleep(arg):
    try:
        time.sleep(float(arg[0]))
    except (IndexError, ValueError):
        return _fehler('sleep: Sekunden erwartet')
    return 0


def h_warte_grafik(arg):
    sys.path.insert(0, HIER)
    import bedien_commander as bc
    while True:
        pids = bc.grafik_laeuft()
        if not pids:
            return 0
        time.sleep(1)


HILFSBEFEHLE = {'rm': h_rm, 'mkdir': h_mkdir, 'test': h_test, 'cmp': h_cmp, 'cpr': h_cpr, 'printf': h_printf, 'sleep': h_sleep,
                'warte-grafik': h_warte_grafik}


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    if not argv or argv[0] not in HILFSBEFEHLE:
        print('Aufruf: bc_shell.py <%s> ...' % '|'.join(sorted(HILFSBEFEHLE)), file=sys.stderr)
        return 2
    return HILFSBEFEHLE[argv[0]](argv[1:])


if __name__ == '__main__':
    sys.exit(main())
