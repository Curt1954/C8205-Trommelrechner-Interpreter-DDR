#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""tasten_tk_probe.py - Messhilfe fuer den Befund "nach mt-0001 gehen im Terminal keine Tasten mehr" (Linux, X11).

Zweck: Klaeren, ob schon ein ganz gewoehnliches Tk-Fenster (ohne jeden Projektcode) die Tastatur des Terminals lahmlegt
(Eingabemethode XIM/IBus, Tastatur-Grab) oder erst der Projektcode.

Aufruf (aus jedem Ordner, im Terminal, das danach getestet wird):
    python3 testscripte/tasten_tk_probe.py                  nur Umgebung melden (Sitzungsart, Eingabemethode, Terminal-Programm)
    python3 testscripte/tasten_tk_probe.py --fenster 3      ausserdem ein leeres Tk-Fenster 3 s zeigen und schliessen
    python3 testscripte/tasten_tk_probe.py --fenster 3 --ohne-im   dasselbe mit XMODIFIERS=@im=none (Tk ohne Eingabemethode)
Danach im selben Terminal tippen: kommen die Tasten an? Ergebnis (mit/ohne --ohne-im) mit der gemeldeten Umgebung zurueckmelden.
Rueckgabecode 0, 2 falscher Aufruf, 16 kein Tk oder kein Display.
"""
import os
import sys

IM_NAMEN = ('ibus', 'fcitx', 'scim', 'uim', 'gcin', 'hime', 'nabi')


def proc_name_ppid(pid):
    try:
        with open('/proc/%d/stat' % pid, 'rb') as f:
            roh = f.read().decode('utf-8', 'replace')
        return roh[roh.index('(') + 1:roh.rindex(')')], int(roh[roh.rindex(')') + 2:].split()[1])
    except (OSError, ValueError):
        return '?', 0


def umgebung():
    print('Sitzungsart      :', os.environ.get('XDG_SESSION_TYPE', '(nicht gesetzt)'), '| DISPLAY =', os.environ.get('DISPLAY', '(nicht gesetzt)'),
          '| WAYLAND_DISPLAY =', os.environ.get('WAYLAND_DISPLAY', '(nicht gesetzt)'))
    print('Desktop          :', os.environ.get('XDG_CURRENT_DESKTOP', '(nicht gesetzt)'))
    for n in ('XMODIFIERS', 'GTK_IM_MODULE', 'QT_IM_MODULE', 'TERM', 'TERM_PROGRAM'):
        print('%-17s: %s' % (n, os.environ.get(n, '(nicht gesetzt)')))
    kette, pid = [], os.getpid()
    for _ in range(8):
        name, ppid = proc_name_ppid(pid)
        kette.append(name)
        if ppid <= 1:
            break
        pid = ppid
    print('Prozesskette     :', ' <- '.join(kette), '(zuletzt: das Terminal-Programm)')
    im = sorted({proc_name_ppid(int(n))[0] for n in os.listdir('/proc') if n.isdigit()
                 if proc_name_ppid(int(n))[0].lower().startswith(IM_NAMEN)})
    print('Eingabemethoden  :', ', '.join(im) if im else '(keine laufend)')


def fenster(sek):
    try:
        import tkinter as tk
        root = tk.Tk()
    except Exception as e:
        print('FEHLER: kein Tk oder kein Display (%s)' % e, file=sys.stderr)
        return 16
    root.title('tasten_tk_probe')
    tk.Label(root, text='Leeres Tk-Testfenster, schliesst in %g s' % sek, padx=30, pady=20).pack()
    root.after(int(sek * 1000), root.destroy)
    root.mainloop()
    print('Fenster geschlossen. Jetzt im Terminal tippen: kommen die Tasten an?')
    return 0


def main(argv):
    sek, ohne_im = None, False
    i = 0
    while i < len(argv):
        if argv[i] in ('-h', '--help'):
            print(__doc__)
            return 0
        if argv[i] == '--fenster' and i + 1 < len(argv):
            try:
                sek = float(argv[i + 1])
            except ValueError:
                print('FEHLER: --fenster erwartet Sekunden', file=sys.stderr)
                return 2
            i += 2
        elif argv[i] == '--ohne-im':
            ohne_im = True
            i += 1
        else:
            print('FEHLER: unbekannter Schalter %s (Hilfe: -h)' % argv[i], file=sys.stderr)
            return 2
    if ohne_im:
        os.environ['XMODIFIERS'] = '@im=none'
    umgebung()
    return fenster(sek) if sek is not None else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
