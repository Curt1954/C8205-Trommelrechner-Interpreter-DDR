#!/usr/bin/env python3
# starte_Beispiele.py - Menue zum Starten der Beispiele des C 8205 ueber eine zweistellige Nummer.
# Ersetzt den Einzelaufruf starte_Beispiel_Namenraten.sh: alle Startscripte stehen in der Menuedatei
# starte_Beispiels.menue (neben diesem Programm; die Datei gehoert dem Inhaber und wird hier nur gelesen);
# angezeigt wird je Eintrag der Zweck des Commanderablaufs (erste PRINT-Zeile des .commander, ohne "Testzweck:")
# und darunter alle weiteren PRINT-Zeilen des Ablaufs vor der ersten AUSFUEHREN-Zeile (z. B. "Achtung ! ...", Wartezeit).
# Menuedatei: je Zeile ein Startscript (Pfad ab Projektstamm, mit oder ohne .sh/.bat), # und ; beginnen einen Kommentar;
# wahlweise mit Nummer ('NN startscript' oder 'NN | startscript'), sonst wird in der Reihenfolge 01, 02, ... nummeriert;
# nach einem | oder ; darf der Ablauf (.commander) stehen, sonst liest ihn das Menue aus dem Startscript.
#
# Aufruf (Wrapper: starte_Beispiele.sh bzw. starte_Beispiele.bat, aus jedem Ordner):
#   starte_Beispiele                     Menue anzeigen, Nummer eintippen (zwei Ziffern, danach Enter; q = Ende)
#   starte_Beispiele NN [Schalter ...]   Eintrag NN ohne Menue starten; die Schalter gehen unveraendert an das
#                                        Startscript (z. B. --nur-pruefen, --ohne-fenster); Rueckgabewert = der des Scripts
#   starte_Beispiele --liste             Menue einmal anzeigen und enden
#   starte_Beispiele --menue <datei> ... andere Menuedatei benutzen (vor allen anderen Angaben)
#   starte_Beispiele -h                  diese Hilfe
# Rueckgabewerte: 0 in Ordnung; 2 falscher Aufruf; 16 Menuedatei oder Startscript fehlt oder fehlerhaft;
#   sonst der Rueckgabewert des gestarteten Startscripts.
# Das Startscript laeuft im Ordner dieses Programms (Projektstamm); unter Linux wird <Name>.sh mit sh gestartet,
# unter Windows <Name>.bat (nicht in der Cloud-Sitzung getestet). Nur Standardbibliothek, Python 3.11 genuegt.
import os
import re
import shutil
import subprocess
import sys
import textwrap

HIER = os.path.dirname(os.path.abspath(__file__))
MENUE_STANDARD = os.path.join(HIER, "starte_Beispiels.menue")
ENDUNG = ".bat" if os.name == "nt" else ".sh"
KEIN_ZWECK = "(kein Zweck im Ablauf gefunden)"


def ordner_endung_anpassen(pfad):
    """Ordnernamen mit Systemendung (Benutzerscripte_fuer_Tests.sh / .bat) auf die Endung dieses Systems stellen:
    die Menuedatei nennt den .sh-Ordner, unter Windows liegen die Startscripte im gleichnamigen .bat-Ordner (und umgekehrt)."""
    kopf, name = os.path.split(pfad)
    teile = kopf.split(os.sep)
    for i, t in enumerate(teile):
        for alt in (".sh", ".bat"):
            if t.lower().endswith(alt) and alt != ENDUNG:
                teile[i] = t[:-len(alt)] + ENDUNG
                break
    return os.path.join(os.sep.join(teile), name) if kopf else pfad


class Eintrag:
    """Ein Menueeintrag: Nummer, Startscript ohne Endung (absolut), Ablauf (.commander, absolut oder None)."""

    def __init__(self, nr, script, ablauf):
        self.nr = nr
        self.script = ordner_endung_anpassen(script)
        self.ablauf = ablauf

    def name(self):
        return os.path.basename(self.script)

    def scriptdatei(self):
        return self.script + ENDUNG


def projektpfad(text):
    """Pfad aus der Menuedatei (Schraegstriche, relativ zum Projektstamm) in einen Pfad dieses Systems wandeln."""
    teile = [t for t in text.replace("\\", "/").split("/") if t not in ("", ".")]
    if text.startswith("/") or re.match(r"^[A-Za-z]:", text):
        return os.path.normpath(text)
    return os.path.normpath(os.path.join(HIER, *teile))


def lies_menue(datei):
    """Menuedatei lesen. Je Zeile ein Startscript (ohne oder mit .sh/.bat); # und ; beginnen einen Kommentar.
    Erlaubt sind: 'startscript', 'NN startscript', 'NN | startscript' und '... | ablauf.commander' (Trenner | oder ;).
    Ohne NN werden die Zeilen in der Reihenfolge der Datei mit 01, 02, ... nummeriert (belegte Nummern ausgelassen)."""
    roh = []
    belegt = set()
    with open(datei, encoding="utf-8-sig", errors="replace") as f:
        for zeilennr, zeile in enumerate(f, 1):
            s = zeile.strip()
            if not s or s.startswith("#") or s.startswith(";"):
                continue
            nr = None
            m = re.match(r"^(\d\d)\s*[|:;=\t ]\s*(.+)$", s)
            if m:
                nr, s = m.group(1), m.group(2).strip()
            felder = [x.strip().strip("\"'") for x in re.split(r"[|;]", s)]
            script = felder[0]
            if not script:
                continue
            for endung in (".sh", ".bat"):
                if script.lower().endswith(endung):
                    script = script[: -len(endung)]
            ablauf = None
            if len(felder) > 1 and felder[1].lower().endswith(".commander"):
                ablauf = projektpfad(felder[1])
            if nr is not None:
                if nr in belegt:
                    raise ValueError("%s, Zeile %d: Nummer %s kommt doppelt vor (%s)" % (os.path.basename(datei), zeilennr, nr, zeile.strip()))
                belegt.add(nr)
            roh.append([nr, projektpfad(script), ablauf])
    frei = (("%02d" % i) for i in range(1, 100) if ("%02d" % i) not in belegt)
    eintraege = []
    for nr, script, ablauf in roh:
        if nr is None:
            try:
                nr = next(frei)
            except StopIteration:
                raise ValueError("%s: mehr als 99 Eintraege" % os.path.basename(datei))
        eintraege.append(Eintrag(nr, script, ablauf))
    eintraege.sort(key=lambda e: e.nr)
    return eintraege


def ablauf_aus_startscript(script):
    """Ablauf (.commander) aus dem Startscript lesen: erster Pfad auf .commander, $HIER/ und %~dp0 abgezogen."""
    for endung in (ENDUNG, ".sh", ".bat"):
        datei = script + endung
        if not os.path.isfile(datei):
            continue
        with open(datei, encoding="utf-8", errors="replace") as f:
            zeilen = f.read().splitlines()
        for zeile in zeilen:
            s = zeile.strip()
            if s.startswith("#") or s.startswith("::") or re.match(r"(?i)rem(\s|$)", s):
                continue  # Kommentarzeilen nennen den Ablauf ohne den Pfad des Aufrufs
            m = re.search(r"[^\s\"'<>|=]*\.commander", s)
            if not m:
                continue
            pfad = m.group(0).replace("\\", "/")
            pfad = re.sub(r"^(\$\{?HIER\}?/|%~dp0/?)", "", pfad)
            return os.path.normpath(os.path.join(os.path.dirname(datei), *pfad.split("/")))
    return None


def zweck_aus_ablauf(ablauf):
    """Liest den Ablauf bis zur ersten AUSFUEHREN-Zeile. Ergebnis: (Zweck, [weitere Zeilen]).
    Zweck = Text der Zeile 'PRINT:Testzweck: ...' (fehlt sie: der ersten PRINT-Zeile) ohne die Marke;
    weitere Zeilen = alle anderen PRINT-Zeilen davor (z. B. 'Achtung ! ...', Hinweis zur Wartezeit), in Reihenfolge."""
    prints = []
    try:
        with open(ablauf, encoding="utf-8", errors="replace") as f:
            for zeile in f:
                s = zeile.strip()
                if s.upper().startswith("AUSFUEHREN"):
                    break
                if s.upper().startswith("PRINT:") and s[6:].strip():
                    prints.append(s[6:].strip())
    except OSError:
        return None, []
    if not prints:
        return None, []
    index = 0
    for i, text in enumerate(prints):
        if re.match(r"(?i)testzweck\s*:", text):
            index = i
            break
    zweck_text = re.sub(r"(?i)^testzweck\s*:\s*", "", prints[index]).strip() or None
    return zweck_text, prints[:index] + prints[index + 1:]


def zweck(eintrag):
    """Ablauf suchen (Angabe in der Menuedatei, Pfad im Startscript, Namensgleichheit in den Ablaufordnern);
    Ergebnis: (Zweck, [weitere Zeilen])."""
    kandidaten = [eintrag.ablauf, ablauf_aus_startscript(eintrag.script)]
    for ordner in ("Commanderablaeufe", os.path.join("Commanderablaeufe", "Commanderablaeufe_fuer_Tests")):
        kandidaten.append(os.path.join(HIER, "Bedien-Commander", ordner, eintrag.name() + ".commander"))
    for ablauf in kandidaten:
        if ablauf and os.path.isfile(ablauf):
            text, hinweise = zweck_aus_ablauf(ablauf)
            return text or KEIN_ZWECK, hinweise
    return KEIN_ZWECK, []


def zeige_menue(eintraege):
    breite = max(50, min(shutil.get_terminal_size((100, 24)).columns, 110) - 8)
    print()
    print("C 8205 - Beispiele starten")
    print("=" * 26)
    for e in eintraege:
        fehlt = "" if os.path.isfile(e.scriptdatei()) else "   [Startscript fehlt: %s]" % os.path.relpath(e.scriptdatei(), HIER)
        print()
        print("  %s  %s%s" % (e.nr, e.name(), fehlt))
        text, hinweise = zweck(e)
        for z in textwrap.wrap(text, width=breite) or [""]:
            print("      " + z)
        for h in hinweise:
            for z in textwrap.wrap(h, width=breite, subsequent_indent="  "):
                print("      " + z)
    print()


def starte(eintrag, extra):
    datei = eintrag.scriptdatei()
    if not os.path.isfile(datei):
        print("FEHLER: Startscript fehlt: %s" % os.path.relpath(datei, HIER), file=sys.stderr)
        return 16
    befehl = ([datei] if os.name == "nt" else ["sh", datei]) + list(extra)
    print("Starte %s: %s" % (eintrag.nr, eintrag.name()))
    sys.stdout.flush()
    try:
        rc = subprocess.call(befehl, cwd=HIER)
    except KeyboardInterrupt:
        rc = 130
    except OSError as fehler:
        print("FEHLER: Start nicht moeglich: %s" % fehler, file=sys.stderr)
        return 16
    print("Rueckgabewert: %d" % rc)
    return rc


def hilfe():
    print("starte_Beispiele - Zweck: Waehlt ein Beispiel des C 8205 aus der Menuedatei starte_Beispiels.menue per zweistelliger Nummer und startet es.")
    print()
    print("Aufruf:  starte_Beispiele                     Menue zeigen, Nummer eintippen (zwei Ziffern, Enter; q = Ende)")
    print("         starte_Beispiele NN [Schalter ...]   Eintrag NN ohne Menue starten (Schalter gehen an das Startscript)")
    print("         starte_Beispiele --liste             Menue einmal zeigen")
    print("         starte_Beispiele --menue <datei> ... andere Menuedatei (vor allen anderen Angaben)")
    print("Menuedatei: je Zeile ein Startscript, wahlweise 'NN | startscript [| ablauf.commander]' (Pfade ab Projektstamm, # = Kommentar)")


def main(argv):
    try:
        sys.stdout.reconfigure(errors="replace")
        sys.stderr.reconfigure(errors="replace")
    except AttributeError:
        pass
    menue = MENUE_STANDARD
    args = list(argv)
    if args and args[0] == "--menue":
        if len(args) < 2:
            print("FEHLER: --menue braucht eine Datei.", file=sys.stderr)
            return 2
        menue = os.path.abspath(args[1])
        args = args[2:]
    if args and args[0] in ("-h", "--help"):
        hilfe()
        return 0
    if args and not (args[0] == "--liste" or re.fullmatch(r"\d{1,2}", args[0])):
        print("FEHLER: unbekannter Aufruf '%s' (Hilfe: -h)." % args[0], file=sys.stderr)
        return 2
    try:
        eintraege = lies_menue(menue)
    except (OSError, ValueError) as fehler:
        print("FEHLER: Menuedatei: %s" % fehler, file=sys.stderr)
        return 16
    if not eintraege:
        print("FEHLER: Die Menuedatei %s enthaelt keinen Eintrag." % os.path.basename(menue), file=sys.stderr)
        return 16
    nach_nr = {e.nr: e for e in eintraege}

    if args and args[0] == "--liste":
        zeige_menue(eintraege)
        return 0
    if args:
        nr = args[0].zfill(2)
        if nr not in nach_nr:
            print("FEHLER: Im Menue gibt es keine Nummer %s." % nr, file=sys.stderr)
            return 16
        return starte(nach_nr[nr], args[1:])

    zeige_menue(eintraege)
    while True:
        try:
            eingabe = input("Zweistellige Nummer waehlen (q = Ende): ").strip()
        except (EOFError, KeyboardInterrupt):
            print()
            return 0
        if eingabe.lower() in ("q", "quit", "x", "ende"):
            return 0
        if not eingabe:
            continue
        if not re.fullmatch(r"\d{1,2}", eingabe) or eingabe.zfill(2) not in nach_nr:
            print("Keine Nummer %s im Menue; erlaubt: %s" % (eingabe, " ".join(sorted(nach_nr))))
            continue
        starte(nach_nr[eingabe.zfill(2)], [])
        zeige_menue(eintraege)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
