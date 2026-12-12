#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""k2_zeichenlage_pruefen.py - meldet Ausgabe auf K2 (Schreibwerk) ohne Umschaltung der Zeichenlage.

Version: 0.01-001

Zweck: Das Schreibwerk kann zur Laufzeit in Kleinbuchstaben (KB) oder Grossbuchstaben (GB) stehen; der
Assembler weiss das nicht (er nimmt beim ersten dt KB an). Ziffern und Satzzeichen erscheinen im Zustand GB
als andere Zeichen. Ein Programm, das nach der Anwahl von K2 Zeichen ausgibt, muss deshalb zuerst die
Zeichenlage setzen (`dz $inkb`, `dz $ingb`, Makro `KB`, Makro `GB` oder `dtm`). Befund aus mt-0001
(07.12.2026): PRG0001b druckte Ziffern ueber B 4.4 ohne `dz $inkb` und zeigte am Pult Sonderzeichen.
Quelle der Regel: Assemblerdokumentation 3.3.9 (dt, dto, dtm), Absatz "Daraus folgt".

Aufruf:
    python3 testscripte/k2_zeichenlage_pruefen.py [-q] [--liste] [Datei.asm | Ordner ...]
    python3 testscripte/k2_zeichenlage_pruefen.py --selbsttest
Ohne Pfad werden `Assembler/` und `Bedien-Commander/` (relativ zum Projektstamm) durchsucht.
Rueckgabecode: 0 kein Befund, 1 mindestens ein Befund, 2 Aufruf falsch.

Befunde (je Zeile `datei:zeile: text`):
  K2-1  Zeichenausgabe nach der Anwahl von K2 (`ANWAHL K2`, `030 4500`, `030 <Symbol = abs 04500>`), bevor
        die Zeichenlage gesetzt wurde: Bausteinmakros `BST_..._AUS...` (B 4.4 u. a.), `dz` mit Satzzeichen
        (`: + , . -`) sowie `dt` und `dto`.
  K2-2  Neue Folge von `dt` (nicht `dto`: das setzt nie Umschaltzeichen), der nicht unmittelbar ein Umschaltbefehl vorangeht (Assemblerdoku 3.3.9:
        "Das gilt fuer jede Folge neu"); `dtm` ersetzt den Umschaltbefehl.

Grenzen (Absicht: Warnung, kein Beweis): Der Quelltext wird in seiner Reihenfolge gelesen, es gibt keine
Flussanalyse (Sprung, Schleife, Unterprogramm). Ein Befund kann also ein Fehlalarm sein, ein Programm ohne
Befund kann trotzdem falsch liegen (Zeichenlage ueber ein Unterprogramm gesetzt). Ein bewusst richtiger
Fall wird mit `;#ZEICHENLAGE-OK` in der betroffenen Zeile ausgenommen. Kat4/5/6-Ausgabemakros fuehren die Lage
ueber ihre KB/GB-Zelle selbst und werden nicht geprueft.
"""
import os
import re
import sys
import tempfile

K2 = 0o4500
AUSNAHME = ';#ZEICHENLAGE-OK'
# Makros/Bausteine, die Zeichen ausgeben und die Zeichenlage voraussetzen (Namensmuster)
LAGE_ABHAENGIG = re.compile(r'^BST_[A-Z0-9_]*AUS[A-Z0-9_]*$')
SATZZEICHEN = {':', '+', ',', '.', '-'}


def zerlege(zeile):
    """(hatte_label, label, mnemonic, operand, hat_ausnahme) oder None bei Leer-/Kommentarzeile."""
    s = zeile.rstrip('\r\n')
    ausnahme = AUSNAHME in s
    # Kommentar ausserhalb von \...\ abtrennen
    code, in_bs = [], False
    for ch in s:
        if ch == '\\':
            in_bs = not in_bs
        if ch == ';' and not in_bs:
            break
        code.append(ch)
    code = ''.join(code)
    if not code.strip():
        return None
    if code.lstrip().startswith(('#', '$')):      # Direktive/Makro-Kopfzeile
        return None
    label = None
    if code[0] not in ' \t':
        teile = code.split(None, 1)
        label = teile[0].rstrip(':')
        code = teile[1] if len(teile) > 1 else ''
        if not code.strip():
            return (True, label, '', '', ausnahme)
    teile = code.strip().split(None, 1)
    mnem = teile[0]
    op = teile[1].strip() if len(teile) > 1 else ''
    return (label is not None, label, mnem, op, ausnahme)


def wert(tok, symtab):
    t = tok.strip().lstrip('#').strip()
    try:
        return int(t, 8)
    except ValueError:
        return symtab.get(t.lower())


def pruefe_text(zeilen, name):
    """Gibt (Befunde, hat_k2) zurueck; Befunde = Liste (zeile, kennung, text)."""
    symtab = {}
    for z in zeilen:                                   # erster Durchgang: abs/equ-Symbole
        p = zerlege(z)
        if p and p[1] and p[2].lower() in ('abs', 'equ'):
            try:
                symtab[p[1].lower()] = int(p[3].split()[0], 8)
            except (ValueError, IndexError):
                pass
    befunde, hat_k2 = [], False
    in_k2 = False          # K2 ist (im Quelltext gelesen) angewaehlt
    lage_gesetzt = False   # seit der Anwahl wurde die Zeichenlage gesetzt
    folge = False          # vorheriger Befehl gehoert zu einer dt-Folge
    vorher_umschalt = False  # vorheriger Befehl war ein Umschaltbefehl (dz $inkb/$ingb, KB, GB)
    for nr, z in enumerate(zeilen, 1):
        p = zerlege(z)
        if p is None:
            continue
        _, label, mnem, op, ausnahme = p
        if not mnem:                                   # nur Marke in der Zeile
            continue
        m, ml = mnem, mnem.lower()
        opl = op.split()[0].lower() if op else ''
        ereignis = None
        # --- Kanalwechsel ---
        if m == '030' or ml == 'anwahl':
            ziel = None
            if ml == 'anwahl':
                ziel = K2 if opl in ('k2', 'sw2', 'lsl2', 'sw1o') else wert(opl, symtab)
                if opl in ('k0', 'k1', 'k3'):
                    ziel = 0
            else:
                ziel = wert(opl, symtab)
            if ziel == K2:
                in_k2, lage_gesetzt, hat_k2 = True, False, True
            elif ml == 'anwahl' or (ziel is not None and 0o4000 <= ziel <= 0o4777):
                in_k2 = False
            folge, vorher_umschalt = False, False
            continue
        if ml == 'wrzl':                               # waehlt danach K0 an
            in_k2, folge, vorher_umschalt = False, False, False
            continue
        # --- Umschaltbefehle ---
        if ml == 'dz' and opl in ('$inkb', '$ingb'):
            lage_gesetzt, folge, vorher_umschalt = True, False, True
            continue
        if m.upper() in ('KB', 'GB'):
            lage_gesetzt, folge, vorher_umschalt = True, False, True
            continue
        if ml == 'dtm':
            lage_gesetzt, folge, vorher_umschalt = True, True, False
            continue
        # --- lageabhaengige Ausgabe ---
        if ml in ('dt', 'dto'):
            if in_k2 and not lage_gesetzt and not ausnahme:
                befunde.append((nr, 'K2-1', 'Text (%s) nach Anwahl von K2, vorher keine Zeichenlage gesetzt '
                                '(dz $inkb / dz $ingb / KB / GB / dtm)' % ml))
            elif ml == 'dt' and not folge and not vorher_umschalt and not ausnahme:
                befunde.append((nr, 'K2-2', 'Neue dt-Folge ohne unmittelbar vorangehenden Umschaltbefehl '
                                '(dz $inkb / dz $ingb / KB / GB) oder dtm als erste Anweisung'))
            folge, vorher_umschalt = True, False
            continue
        if LAGE_ABHAENGIG.match(m.upper()):
            if in_k2 and not lage_gesetzt and not ausnahme:
                befunde.append((nr, 'K2-1', 'Ausgabe %s nach Anwahl von K2, vorher keine Zeichenlage gesetzt '
                                '(dz $inkb / dz $ingb / KB / GB)' % m))
            folge, vorher_umschalt = False, False
            continue
        if ml == 'dz' and op.strip() in SATZZEICHEN:
            if in_k2 and not lage_gesetzt and not ausnahme:
                befunde.append((nr, 'K2-1', 'Satzzeichen (dz %s) nach Anwahl von K2, vorher keine '
                                'Zeichenlage gesetzt' % op.strip()))
            folge, vorher_umschalt = False, False
            continue
        folge, vorher_umschalt = False, False
    return befunde, hat_k2


def sammle(pfade):
    dateien = []
    for p in pfade:
        if os.path.isdir(p):
            for wurzel, _, namen in os.walk(p):
                dateien += [os.path.join(wurzel, n) for n in sorted(namen) if n.lower().endswith('.asm')]
        elif os.path.isfile(p):
            dateien.append(p)
        else:
            print('k2_zeichenlage_pruefen: nicht gefunden: %s' % p, file=sys.stderr)
            return None
    return sorted(dateien)


def selbsttest():
    """Kleine Faelle mit bekanntem Ergebnis; rc 0 = alle wie erwartet."""
    faelle = [
        # (Name, Quelltext, erwartete Kennungen)
        ('k2 ohne lage, B 4.4', "  030 04500\n  BST_FK_AUS_I - 10 0\n", ['K2-1']),
        ('k2 mit dz $inkb', "  030 04500\n  dz $inkb\n  BST_FK_AUS_I - 10 0\n", []),
        ('Symbol a_k2', "a_k2: abs 04500\n  030 a_k2\n  BST_GK_AUS - 1 0\n", ['K2-1']),
        ('Symbol a_k2 mit KB', "a_k2: abs 04500\n  030 a_k2\n  KB\n  BST_GK_AUS - 1 0\n", []),
        ('ANWAHL K2 mit dtm', "  ANWAHL K2\n  dtm Hallo\n  WRZL\n", []),
        ('ANWAHL K2 mit dt ohne Lage', "  ANWAHL K2\n  dt hallo 1\n  WRZL\n", ['K2-1']),
        ('dt-Folge ohne Umschaltung (K2 unbekannt)', "  dt abc\n", ['K2-2']),
        ('dt-Folge nach dz $inkb', "  dz $inkb\n  dt abc\n  dt def\n", []),
        ('zwei Folgen, zweite ohne Umschaltung', "  dz $inkb\n  dt abc\n  020 0\n  dt def\n", ['K2-2']),
        ('Kanal K1: keine Befunde fuer BST', "  030 04600\n  BST_FK_AUS_I - 10 0\n", []),
        ('dto-Folge: kein K2-2', "  dto 123\n", []),
        ('dto nach K2 ohne Lage', "  ANWAHL K2\n  dto 123\n", ['K2-1']),
        ('Ausnahme im Kommentar', "  030 04500\n  BST_FK_AUS_I - 10 0 ;#ZEICHENLAGE-OK\n", []),
        ('Satzzeichen ohne Lage', "  ANWAHL K2\n  dz :\n", ['K2-1']),
        ('dz $wrzl ist lageunabhaengig', "  ANWAHL K2\n  dz $wrzl\n", []),
        ('Kanalwechsel beendet K2', "  ANWAHL K2\n  dz $inkb\n  ANWAHL K0\n  BST_FK_AUS_I - 10 0\n", []),
        ('erneute Anwahl braucht neue Lage', "  ANWAHL K2\n  dz $inkb\n  ANWAHL K0\n  ANWAHL K2\n"
         "  BST_FK_AUS_I - 10 0\n", ['K2-1']),
    ]
    fehler = 0
    for name, text, erwartet in faelle:
        b, _ = pruefe_text(text.splitlines(), name)
        ist = [k for _, k, _ in b]
        if ist != erwartet:
            fehler += 1
            print('  SELBSTTEST FALSCH: %s: erwartet %s, gemeldet %s' % (name, erwartet, ist))
    print('k2_zeichenlage_pruefen: Selbsttest %d Faelle, %d falsch' % (len(faelle), fehler))
    return 1 if fehler else 0


def main(argv):
    stumm, liste, pfade = False, False, []
    for a in argv:
        if a in ('-h', '--help'):
            print(__doc__)
            return 0
        if a == '--selbsttest':
            return selbsttest()
        if a == '-q':
            stumm = True
        elif a == '--liste':
            liste = True
        elif a.startswith('-'):
            print('k2_zeichenlage_pruefen: unbekannte Option %s (-h zeigt die Hilfe)' % a, file=sys.stderr)
            return 2
        else:
            pfade.append(a)
    if not pfade:
        wurzel = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        pfade = [os.path.join(wurzel, d) for d in ('Assembler', 'Bedien-Commander')
                 if os.path.isdir(os.path.join(wurzel, d))]
    dateien = sammle(pfade)
    if dateien is None:
        return 2
    gesamt, mit_k2, mit_befund = 0, 0, 0
    for d in dateien:
        try:
            with open(d, encoding='utf-8', errors='replace') as f:
                zeilen = f.read().splitlines()
        except OSError as e:
            print('k2_zeichenlage_pruefen: %s: %s' % (d, e), file=sys.stderr)
            return 2
        b, k2 = pruefe_text(zeilen, d)
        mit_k2 += 1 if k2 else 0
        if liste and k2:
            print('K2: %s' % d)
        if b:
            mit_befund += 1
            gesamt += len(b)
            if not stumm:
                for nr, kennung, text in b:
                    print('%s:%d: %s: %s' % (d, nr, kennung, text))
    print('k2_zeichenlage_pruefen: %d Dateien, %d mit K2-Anwahl, %d Befunde in %d Dateien'
          % (len(dateien), mit_k2, gesamt, mit_befund))
    return 1 if gesamt else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
