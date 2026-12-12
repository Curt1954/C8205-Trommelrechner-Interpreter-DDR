#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""C 8205 - Bedien-Commander.

Version: 0.97-023

Erstbau BC-001, 04.12.2026; die Nummer 0.97-001 gilt seit 05.12.2026 (Festlegung des Inhabers, Schema y.xx-zzz wie die uebrigen Dateien).
0.97-002, 05.12.2026: PRINT, LOG, NOLOG (Wunsch des Inhabers).
0.97-003, 05.12.2026: MKLICK (Wunsch des Inhabers).
0.97-004, 07.12.2026: AUSFUEHREN-Zeilen bleiben in Linux-Syntax; unter Windows uebersetzt der Commander sie in Windows-Kommandos (bc_shell.py);
            Schalter --system linux|windows (Zielsystem der Uebersetzung; Standard: das System, auf dem der Commander laeuft).
0.97-005, 07.12.2026: PAUSE (Wunsch des Inhabers): das Script haelt an und arbeitet nach einem Tastendruck im Terminal weiter.
0.97-006, 07.12.2026: nur Kommentar: die Anforderungsdatei Anforderungen_Pult_Signalschnittstelle.md ist aufgeloest, ihre Festlegungen stehen in der Beschreibung (Abschnitt 11); Verhalten unveraendert.
0.97-007, 08.12.2026: das Anzeigefenster behaelt seine Position zwischen mehreren Starts (Wunsch des Inhabers; neues Modul bc_fensterlage.py,
            Datei commander_fensterlage.json im Benutzerordner, C8205_COMMANDER_FENSTERLAGE=aus schaltet das Merken ab); Ablauf der Scripte unveraendert.
0.97-008, 08.12.2026: HWCHECK:BZ, HWCHECK:BR, HALT:ART, HALT:ADRESSE (Wunsch des Inhabers): Befehlszaehler und Befehlsregister wie im
            HW-Check-Fenster und den Halt-Zustand lesen (braucht grafik_pultport.py PP-004).
0.97-009, 08.12.2026: ABBRUCH, STANZER:VERWERFEN, STANZER:KORB (Wunsch des Inhabers): ABBRUCH = IF + PRINT + EXIT:16 in einer Zeile; die zwei
            Stanzer-Anweisungen verwerfen die Stanzer-Datei stanzer.ls eines Ordners oder legen sie in den Unterordner STANZERKORB (reine Dateioperation, kein Port).
0.97-012, 08.12.2026: LESER:KORB <ordner> und Geraete-Verhalten des Commanders (Anweisung des Inhabers, Beschreibung Abschnitt 3.6): der Commander macht jeden
            benutzten Leser beim Scriptstart leer (alle Lochstreifen in den LOCHSTREIFENKORB, nicht loeschen) und legt die Stanzer-Datei jedes benutzten Stanzers
            beim Scriptstart und am Scriptende in den STANZERKORB; benutzt = Parameter <LESER1>, <LESER2>, <STANZER>, <STANZER1> im Script; das Schreibwerk
            raeumt er nie von selbst (PAPIER:KORB nur nach Aufgabenstellung).
0.97-011, 08.12.2026: PAPIER:KORB <ordner> (Wunsch des Inhabers): die Papierdateien SW<n>-ENDLOSPAPIER_*.txt eines Schreibwerk-Ordners (SW1, spaeter SW2)
            in dessen Unterordner PAPIERKORB legen (reine Dateioperation, kein Port; der Ordner ist ein Parameter, GRAFIK legt nie selbst in den Papierkorb).
0.97-010, 08.12.2026: $<VAR>=DATEI:ENTHAELT "<muster>" "<text>" [GENAU] (Wunsch des Inhabers: kein Zusatzscript je Ablauf, der Commander prueft selbst,
            ueber eine allgemeine Funktion mit Parametern); neues Modul bc_datei.py.
0.97-013, 08.12.2026: (Anweisung des Inhabers "mache 1 2 und 3", Punkt 1) $<VAR>=DATEI:GLEICH "<muster>" "<soll>" (Datei gegen Soll-Datei, ersetzt bash -c/diff),
            BAND:BAUEN <ziel> <teil> ... (Lochstreifen aus Text und Baendern bauen, ersetzt mktemp/printf/Umwandlung/cat), ASSEMBLIEREN:<ordner> <datei.asm>
            [<option> ...] (c82ass des Systems aufrufen); neues Modul bc_werkzeug.py; alle in Python, unter Windows nichts zu uebersetzen.
0.97-015, 08.12.2026: (Anweisung des Inhabers "mache 1 2 und 3", Punkt 2) MAKRO, RUFE, EINBINDEN im Script (Modul bc_makro.py): eine Vorverarbeitung vor der
            Vorabpruefung setzt Makros und eingebundene Dateien ein; vorab() und lies_definitionen() arbeiten auf dem eingesetzten Text; Fehler nennen die Stelle.
0.97-014, 08.12.2026: (Festlegung des Inhabers: ein Commander-Test assembliert nicht, Assemblieren gehoert ins Assembler-Projekt; die Baender liegen fertig in Lochstreifen/)
            ASSEMBLIEREN gestrichen (bc_werkzeug.py 0.97-015, es bleibt BAND:BAUEN). Neu: TROMMEL:ZELLE <datei> <zelle>=<wert>[,<wert> ...] (Zellen der Trommeldatei vor
            dem Start von GRAFIK setzen) und $<VAR>=TROMMEL:ZELLE ... (Zellen gegen Sollwerte pruefen: JA, NEIN, FEHLT); neues Modul bc_trommel.py, ersetzt das Zusatzprogramm
            bst2_2_nach_b25_satztest_pruefung.py (bst4_4_test entfaellt ganz).
0.97-016, 08.12.2026: (Anweisung des Inhabers "mache mit 1 weiter") Einmalpruefung der Fehlerfaelle von MAKRO/RUFE/EINBINDEN: Korrekturen in bc_makro.py (relatives EINBINDEN im Makro ab
            dem Ordner der Definition, kein Folgefehler nach einem fehlerhaften MAKRO, <NAME> im Pfad, offene Anfuehrungszeichen, Makro-Anweisung hinter IF); die Konstante
            VERSION_COMMANDER stand noch auf 0.97-014 und zeigte bei --version die falsche Nummer (jetzt gleich der Zeile Version: im Kopf).
0.97-017, 08.12.2026: (Entscheidung des Inhabers zu den drei Befunden aus 0.97-016, "2x ja mache es") mit bc_makro.py 0.97-017: ein BOM am Anfang des Scripts
            oder einer eingebundenen Datei wird uebergangen; ein nie gerufenes Makro wird zur Probe eingesetzt und von vorab geprueft (nicht ausgefuehrt; Zeilen mit
            einer Angabe nur auf ein bekanntes Kommando); Text hinter MAKROENDE ist ein eigener Fehler.
0.97-018, 08.12.2026: (Umstellung der Ablaeufe auf die gemeinsame Makrodatei Commanderablaeufe/bedienfolgen.inc) die Probe eines nie gerufenen Makros prueft auch
            Zeilen mit einem <NAME> nur auf ein bekanntes Kommando: ein Makro einer gemeinsamen Datei darf <NAME> des Ablaufs benutzen (z. B. <BANDPAUSE>), die ein
            Ablauf, der es nicht ruft, nicht definiert; vorher gab das dort "nicht definierter Name".
0.97-019, 08.12.2026: (Wunsch des Inhabers, Aufgabe 066) SW<x>KLICK:\\<zeichen>\\ und MSW<x>KLICK:\\<text>\\ (x = 1 bis 9; GRAFIK kennt zurzeit nur SW1 und weist andere ab):
            Text am Schreibwerk SW<x> tippen, wie von der Tastatur des Schreibwerks. Signal sw_tippen {sw, text}, danach wartet der Commander auf die Quittung sw_getippt
            (grafik_pultport.py PP-005, c8205_grafik.py G4-038). Kein Lesen vom Schreibwerk; was es druckt, prueft DATEI:ENTHAELT an der Papierdatei. Keine Zeichenpruefung im Script:
            was im R300-Code nicht vorkommt, wirkt kommentarlos nicht. Ist die Quittung ok false (kein SW<x>, nicht K0 und Wippe SW, Halt ohne Eingabebefehl, Kanalwechsel)
            oder bleibt sie aus (SW_QUITTUNG_MAX_S), endet das Script mit Fehler.
0.97-022, 12.12.2026: (Befund des Inhabers: unter Windows brach bis-laden_nim21_bedienbar ab, weil <BASIS> im Ablauf fest auf den Linux-Pfad stand; "das muss sich von allein an das Betriebssystem anpassen")
            <BASIS> ist jetzt immer der Projektstamm (Ordner ueber Bedien-Commander/), vom Commander selbst bestimmt und vorbelegt; die Zeile <BASIS>=... im Script
            wird ignoriert (alte Scripte laufen unveraendert), mit der Umgebungsvariablen C8205_BASIS laesst sich der Ordner ausnahmsweise von aussen vorgeben.
            Der Pfad steht mit Schraegstrichen (Python und bc_shell verstehen sie auch unter Windows).
0.97-023, 12.12.2026: (Wunsch des Inhabers: "die klick-waertezeit auf 500 ms, und SWxKLICK auf 80 ms") der Klickabstand zwischen zwei Bedienungen am Pult
            (KLICK, MKLICK, DRUECKEN, LOSLASSEN, NETZ, Frage HWCHECK) steigt von 200 ms auf 500 ms (KLICKABSTAND_S); vor SW<x>KLICK und MSW<x>KLICK gilt ein eigener,
            kuerzerer Abstand zur letzten Bedienung von 80 ms (SW_KLICKABSTAND_S). Der Abstand richtet sich nach der Bedienung, die als naechste kommt: ein KLICK nach einem
            SW<x>KLICK wartet wieder 500 ms. Sonst unveraendert.
0.97-021, 10.12.2026: (Befund des Inhabers: im Ablauf fk_wurzeltabelle kam keine Messzeile, weil das Hauptband sich per POSTCOMMAND selbst startet) neue Anweisung
            MESSUNG:SCHARF: macht die Messung ausdruecklich scharf, ohne Befehlsgrenze (messung_scharf mit ohne_frist, grafik_pultport.py PP-007); die naechste Ausfuehrung von
            PX (Sprung des Bandes mit Sofortbefehl) beginnt die Zaehlung. Steht vor dem Laden des Bandes, dessen POSTCOMMAND das Programm startet; Bausteine und UP-Baender
            davor bleiben ungemessen. Ergebnis wie bei MKLICK als Zeile im Fenster und im Log.
0.97-020, 10.12.2026: (Wunsch des Inhabers, Aufgabe 158) Geschwindigkeitsmessung: tippt ein MKLICK einen Sofortbefehl (Text beginnt mit 1 und endet mit .),
            sendet der Commander vorher messung_scharf; startet der Sofortbefehl ein Programm (Sprung auf PX), zaehlt GRAFIK dessen Befehle bis zum naechsten Halt
            und meldet messung (grafik_pultport.py PP-006). Der Commander zeigt das Ergebnis als Zeile "Messung ab <adr>: ... Befehle/s" im Fenster und im Log.
            Nur ausdruecklich vom Commander gestartete Programme; Starts durch ein POSTCOMMAND (Bausteininitialisierung, Band mit Sofortbefehl) misst er nicht.

Bedient das Pult des GRAFIK-Interpreters ueber den Pult-Port (grafik_pultport.py, --PULTPORT) wie ein Bediener und arbeitet dazu
ein Commander-Script ab (Endung .commander). Der Commander prueft die Bedienung nicht selbst: Sperren und Abweisungen liegen beim Pult.

Aufruf (aus jedem Ordner):
    python3 Bedien-Commander/bedien_commander.py [--port NNNN] [--ohne-fenster] [--nur-pruefen] [--nachlauf SEK] [--system linux|windows] SCRIPT.commander
    Bedien-Commander/bedien_commander.sh SCRIPT.commander        (Linux)       bedien_commander.bat SCRIPT.commander   (Windows)
Rueckgabecode: EXIT:<rc> des Scripts (0 bis 255), ohne EXIT am Ende 0; Fehler und Abbruch 16; falscher Aufruf 2.

Anweisungen des Scripts (eine je Zeile; Leerzeilen und Zeilen mit # am Anfang sind Kommentar; Gross-/Kleinschreibung der Schluesselwoerter,
Elementnamen und Zustaende ist gleich, nicht aber bei <NAME>, $NAME und Shellbefehlen):
    <NAME>=wert                          Zuweisung; <NAME> wird in allen folgenden Zeilen ersetzt (auch in AUSFUEHREN)
    AUSFUEHREN:<shellkommando>           Kommando in Linux-Syntax (unter Windows macht der Commander Windows-Kommandos daraus, bc_shell.py); wartet auf das Ende (rc ungleich 0 = Abbruch). Ein Kommando mit c8205_grafik
                                         startet GRAFIK abgeloest (laeuft nach dem Ende des Commanders weiter, Ausgabe nach grafik_ausgabe.txt)
    WARTEN:<ms>                          Zeit abwarten
    $<VAR>=FLAGTEST:<flag>               Flag in eine Variable (EIN, AUS, UNBEKANNT): NETZ, B (BEREIT), E, A, T, SW, K1, K2, K3, FE, FUE, BS, US, H
    $<VAR>=TASTE:<taste>                 Zustand einer Taste: K0..K3, SP, BS, LS, SW_umschalt, H, R, T, SW (EIN/AUS); TSW (T oder SW); HR (H oder R)
    $<VAR>=HWCHECK:BZ                    Befehlszaehler wie im HW-Check-Fenster, 4 Oktalziffern (oder UNBEKANNT); --HWCHECK ist dafuer nicht noetig
    $<VAR>=HWCHECK:BR                    Befehlsregister wie im HW-Check-Fenster, 7 Oktalziffern ohne Leerzeichen: Adressteil (4) und OR (3)
                                         (beide stimmig nur im Halt, nicht geprueft; im Eingabe-Halt zeigt HW-Check den zuletzt fertigen Befehl)
    $<VAR>=HALT:ART                      Halt: US, BS, UEBERLAUF, FEHLER_EINGABE, EINGABE_HALT, SONSTIG; KEIN (laeuft oder nicht im Betrieb), UNBEKANNT
    $<VAR>=HALT:ADRESSE                  Adresse des wartenden Befehls im Eingabe-Halt (4 Oktalziffern), sonst KEINE
    $<VAR>=DATEI:ENTHAELT "<muster>" "<text>" [GENAU]
                                         Dateipruefung (bc_datei.py): JA, NEIN oder FEHLT; <muster> = Datei oder Dateiname mit * und ?, bei mehreren Treffern die juengste Datei;
                                         <text> ohne Beachtung der Schreibung, mit GENAU mit; nur Dateioperation, kein Port
    $<VAR>=DATEI:GLEICH "<muster>" "<soll>"
                                         Datei (juengste zum Muster) Zeile fuer Zeile gegen die Soll-Datei <soll> vergleichen (CRLF gilt wie LF): JA, NEIN (die Anzeige nennt
                                         die erste abweichende Zeile) oder FEHLT (keine Datei zum Muster); fehlt die Soll-Datei, endet das Script mit Fehler
    BAND:BAUEN <ziel> <teil> [<teil> ...]
                                         Lochstreifen bauen (bc_werkzeug.py): Teile TEXT "<text>", TEXTDATEI <datei> [OHNE=<n>] (Lochstreifentext, wird umgewandelt) und DATEI <datei>
                                         (schon binaer, z. B. .obj), in der Reihenfolge; <ziel> erst unter Punktnamen geschrieben, dann umbenannt; nur Dateioperation, kein Port
    TROMMEL:ZELLE <datei> <zelle>=<wert>[,<wert> ...] [<zelle>=<wert> ...]
                                         Zellen der Trommeldatei (im Ablauf Trommel/trommel.txt) setzen, VOR dem Start von GRAFIK (bc_trommel.py); Zelle 1 bis 4 Oktalziffern, Wert
                                         11 Oktalziffern, mit Komma getrennte Werte gehoeren zu aufeinanderfolgenden Zellen; fehlt Datei oder Zelle, endet das Script mit Fehler
    $<VAR>=TROMMEL:ZELLE <datei> <zelle>=<wert>[,<wert> ...] [<zelle>=<wert> ...]
                                         dieselben Zellen gegen die Werte pruefen: JA (alle gleich), NEIN (die Anzeige nennt abweichende Zellen mit Soll und Ist) oder FEHLT (Datei
                                         oder Zelle fehlt); nur Dateioperation, kein Port
    IF:$<VAR>=<zustand> <anweisung>      die eine Anweisung dahinter nur bei wahrer Bedingung
    WARTENBIS:<abfrage>=<zustand> [WEILE=<ms>] [MAX=<ms>]    <abfrage> = FLAGTEST:<flag>, TASTE:<taste>, HALT:ART oder HALT:ADRESSE (nicht HWCHECK)
    KLICK:<element>   DRUECKEN:M   LOSLASSEN:M   NETZ:EIN   NETZ:AUS
    MESSUNG:SCHARF                       Geschwindigkeitsmessung ausdruecklich scharf machen (vor dem Laden des Bandes, dessen POSTCOMMAND das Programm startet); Ergebnis als Zeile "Messung ab ..."; ein MKLICK mit Sofortbefehl (1...) macht sie von selbst scharf
    EXIT[:<rc>]
    ABBRUCH:$<VAR>=<zustand> <text>      bei wahrer Bedingung den Text hell als "ABBRUCH: <text>" ausgeben und das Script mit Rueckkehrcode 16 beenden (= IF + PRINT + EXIT:16; nicht hinter IF)
    STANZER:VERWERFEN <ordner>           Stanzer-Datei <ordner>/stanzer.ls loeschen (fehlt sie, bleibt es still wie rm -f; GRAFIK haengt immer an)
    STANZER:KORB <ordner> [name]         Stanzer-Datei in <ordner>/STANZERKORB legen: Name Zeitstempel JJJJMMTT_HHMMSS.ls, oder <name> (ueberschreibt); fehlt die Datei, nur Hinweis in der Zeile
                                         (<ordner> und <name> in Anfuehrungszeichen, wenn sie Leerzeichen enthalten; nur Dateioperation, kein Port, beides auch hinter IF)
    LESER:KORB <ordner>                  alle Lochstreifen (Dateien, keine Punktdateien) aus dem Leserordner <ordner> in <ordner>/LOCHSTREIFENKORB legen (wie der Leser selbst: gleichnamige
                                         Datei im Korb wird ueberschrieben); keine Datei: nur Hinweis in der Zeile (nur Dateioperation, kein Port, auch hinter IF)
    (selbsttaetig, ohne Anweisung: Scriptstart: Leser <LESER1>, <LESER2> leeren, Stanzer <STANZER>, <STANZER1> in den STANZERKORB; Scriptende: Stanzer in den STANZERKORB)
    PAPIER:KORB <ordner>                 Papierdateien SW<n>-ENDLOSPAPIER_*.txt aus <ordner> (Schreibwerk-Ordner, z.B. SW1 oder SW2) nach <ordner>/PAPIERKORB legen, Name bleibt;
                                         keine Datei: nur Hinweis in der Zeile (<ordner> in Anfuehrungszeichen, wenn er Leerzeichen enthaelt; nur Dateioperation, kein Port, auch hinter IF)
    MKLICK:"<zeichen>"                   mehrere Tasten nacheinander klicken; erlaubt sind + . 0 bis 9 : (+ = PLUS, . = PUNKT, : = DOPPELPUNKT); jedes Zeichen wie ein KLICK im Zeitregime (mindestens 500 ms Abstand)
    SW<x>KLICK:\\<zeichen>\\              ein Zeichen am Schreibwerk SW<x> tippen, wie von der Tastatur des Schreibwerks (x = 1; GRAFIK weist andere Nummern ab); genau ein Zeichen zwischen den \\;
                                         der Rechner liest die Tastatur nur bei K0 und Wippe SW (nicht bei K1 bis K3); der Commander wartet auf die Quittung von GRAFIK, kommt der Text nicht an, endet das Script;
                                         Abstand zur letzten Bedienung vorher mindestens 80 ms (statt 500 ms)
    MSW<x>KLICK:\\<text>\\                Text am Schreibwerk SW<x> tippen, ein Zeichen nach dem anderen (sonst wie SW<x>KLICK); Zeichen, die im R300-Code nicht vorkommen, wirken kommentarlos nicht;
                                         das Zeichen \\ kommt im R300-Code nicht vor, deshalb gibt es keine Maskierung; <n> im Text wird wie sonst ersetzt
    PRINT:<text>                         Text im Fenster ausgeben, heller als die uebrigen Zeilen (auch hinter IF; <n> wird ersetzt; PRINT: ohne Text = Leerzeile)
    PAUSE[:<text>]                       Script anhalten, bis im Terminal (Konsole, aus der der Commander gestartet wurde) eine Taste gedrueckt wird; der optionale Text steht
                                         vorher hell im Fenster wie PRINT (auch hinter IF; <n> wird ersetzt). Vorher getippte Tasten zaehlen nicht; Strg+C oder Schliessen des Fensters bricht ab
    LOG:<Dateiname>                      Log in diese Datei (mit Pfad) legen und gleichzeitig einschalten (die Datei wird beim ersten Mal im Lauf neu angelegt)
    LOG                                  Log wieder einschalten (die Datei muss vorher mit LOG:<Dateiname> festgelegt sein)
    NOLOG                                Log unterbrechen bis zum naechsten LOG. Das Log spiegelt nur die Zeilen des Fensters; das Fenster bleibt davon unberuehrt.
Quelle der Festlegungen: Bedien-Commander/Dokumentation/C8205_Bedien-Commander_Beschreibung.md, Abschnitte 11.5 (Protokolltabelle) und 11.7 (Anweisungen).
Nur Python 3.11 mit der Standardbibliothek (tkinter nur fuer das Anzeigefenster; fehlt es oder gibt es kein Display, laeuft die Anzeige in der Konsole).
"""
import argparse
import collections
import fnmatch
import json
import os
import queue
import re
import select
import signal
import socket
import subprocess
import sys
import textwrap
import threading
import time

HIER_PFAD = os.path.dirname(os.path.abspath(__file__))
if HIER_PFAD not in sys.path:
    sys.path.insert(0, HIER_PFAD)
import bc_shell                              # Uebersetzung der AUSFUEHREN-Kommandos Linux -> Windows (0.97-004)
import bc_fensterlage                        # Position des Anzeigefensters zwischen Starts merken (0.97-007)
import bc_datei                              # Dateipruefung DATEI:ENTHAELT (0.97-010), DATEI:GLEICH (0.97-013)
import bc_werkzeug                           # BAND:BAUEN (0.97-013; ASSEMBLIEREN seit 0.97-014 gestrichen)
import bc_trommel                            # TROMMEL:ZELLE setzen und pruefen (0.97-014)
import bc_makro                              # MAKRO, RUFE, EINBINDEN: Vorverarbeitung des Scripts (0.97-015)

VERSION_COMMANDER = '0.97-023'               # muss mit der Zeile Version: im Kopf uebereinstimmen
HIER = os.path.dirname(os.path.abspath(__file__))


def basis_pfad():
    """<BASIS> = Projektstamm (Ordner ueber Bedien-Commander/), vom Betriebssystem unabhaengig (0.97-022); C8205_BASIS ueberschreibt von aussen."""
    p = os.environ.get('C8205_BASIS') or os.path.dirname(HIER)
    return os.path.abspath(os.path.expanduser(p)).replace('\\', '/')
HOST = '127.0.0.1'                           # AL-07
PORT_STANDARD = 8205                         # 9.2
RC_FEHLER = 16
RC_AUFRUF = 2
KLICKABSTAND_S = 0.5                         # 9.11: 500 ms zwischen zwei Bedienungen am Pult (KLICK, DRUECKEN, LOSLASSEN, NETZ); seit 0.97-023 (vorher 200 ms)
SW_KLICKABSTAND_S = 0.08                     # 0.97-023: 80 ms zur letzten Bedienung vor SW<x>KLICK und MSW<x>KLICK
ABFRAGETAKT_S = 0.005                        # 9.11: Abfragetakt hoechstens 5 ms
VERBINDEN_MAX_S = 30.0                       # F2: Verbindungsversuche bis 30 s
VERBINDEN_TAKT_S = 0.1                       # F2: alle 100 ms
ERSTE_ZEILE_S = 5.0                          # so lange wartet der Commander nach dem Verbinden auf den Gesamtzustand
ZIELSYSTEM = 'windows' if os.name == 'nt' else 'linux'     # Zielsystem der AUSFUEHREN-Kommandos (Schalter --system)
GRAFIK_KENNUNG = 'c8205_grafik'              # F1/F6: ein Kommando mit diesem Namen gilt als Start von GRAFIK
AUSGABEDATEI = os.path.join(HIER, 'grafik_ausgabe.txt')
SPALTEN, ZEILEN = 80, 25                     # F7: Anzeigefenster
STANZER_DATEI = 'stanzer.ls'                 # Dateiname der Stanzerausgabe von GRAFIK (steht in den Ablaeufen; der Commander importiert GRAFIK nicht)
PAPIER_MUSTER = 'SW*-ENDLOSPAPIER_*.txt'     # Papierdatei eines Schreibwerks (so legt GRAFIK sie an, grafik_papier.dateiname; der Commander importiert GRAFIK nicht)
PAPIERKORB = 'PAPIERKORB'                    # Unterordner des Schreibwerk-Ordners fuer PAPIER:KORB (Festlegung des Inhabers, 08.12.2026)
LESERKORB = 'LOCHSTREIFENKORB'               # Unterordner des Leserordners (so legt GRAFIK/der Leser ihn an, grafik_geraete.KORB; der Commander importiert GRAFIK nicht)
GERAETE_LESER = ('LESER1', 'LESER2')         # Parameternamen im Script, die einen benutzten Leser nennen (Beschreibung 3.6)
GERAETE_STANZER = ('STANZER', 'STANZER1')    # Parameternamen im Script, die einen benutzten Stanzer nennen (Beschreibung 3.6)
STANZERKORB = 'STANZERKORB'                  # Unterordner des Stanzer-Ordners fuer STANZER:KORB (Festlegung des Inhabers, 08.12.2026)

# ---------------------------------------------------------------- Elemente (Namen wie grafik_pultport.py, 9.1)
KANAL = ('K0', 'K1', 'K2', 'K3')
SELEKTOREN = ('SP', 'BS', 'LS', 'SW_umschalt')
ZUSTANDSELEMENTE = KANAL + SELEKTOREN + ('H', 'R', 'T', 'SW')
ELEMENTE_MIT_ZUSTAND = ('NETZ',) + ZUSTANDSELEMENTE
EINGABETASTEN = ('0', '1', '2', '3', '4', '5', '6', '7', '8', '9', 'B', 'D', 'PLUS', 'MINUS', 'KOMMA', 'PUNKT', 'DOPPELPUNKT',
                 'ZR', 'WM', 'IS', 'IB')
KLICKTASTEN = ('E', 'M', 'G', 'UE', 'ST') + EINGABETASTEN
ALLE_ELEMENTE = ELEMENTE_MIT_ZUSTAND + KLICKTASTEN
FLAG_LAMPEN = ('E', 'A', 'T', 'SW', 'K1', 'K2', 'K3', 'FE', 'FUE', 'BS', 'US', 'H')                 # ZS-06
_ELEMENT_NAMEN = {n.upper(): n for n in ALLE_ELEMENTE}
_ELEMENT_NAMEN['\u00dc'] = 'UE'
_FLAG_NAMEN = {n: n for n in ('NETZ', 'B') + FLAG_LAMPEN}
_FLAG_NAMEN['BEREIT'] = 'B'                                                                           # 9.11 Anweisung 3, Lesart 0.01-021
ALLE_SCHLUESSEL = ([('FLAGTEST', n) for n in sorted(set(_FLAG_NAMEN.values()))]
                   + [('TASTE', n) for n in ALLE_ELEMENTE] + [('TASTE', 'TSW'), ('TASTE', 'HR')]
                   + [('HALT', 'ART'), ('HALT', 'ADRESSE')])          # HWCHECK steht nicht hier: wird erfragt, nicht gespiegelt
ABFRAGEARTEN = ('FLAGTEST', 'TASTE', 'HWCHECK', 'HALT')
HALT_ARTEN = ('US', 'BS', 'UEBERLAUF', 'FEHLER_EINGABE', 'EINGABE_HALT', 'SONSTIG', 'KEIN', 'UNBEKANNT')
OKTALWERTE = {('HWCHECK', 'BZ'): (4, ('UNBEKANNT',)), ('HWCHECK', 'BR'): (7, ('UNBEKANNT',)),
              ('HALT', 'ADRESSE'): (4, ('KEINE', 'UNBEKANNT'))}       # Schluessel -> (Stellenzahl, Woerter)
SW_QUITTUNG_MAX_S = 60.0                        # 0.97-019: so lange wartet der Commander auf die Quittung sw_getippt (der Rechner muss den Text annehmen)
HWCHECK_MAX_S = 5.0                          # so lange wartet der Commander auf die Antwort des Pults


def element_name(s):
    return _ELEMENT_NAMEN.get(s.upper())


def abfrage_schluessel(art, name):
    """(art, name) der Abfrage oder None bei unbekanntem Namen. art ist eine der ABFRAGEARTEN."""
    if art in ('HWCHECK', 'HALT'):
        n = name.upper()
        return (art, n) if n in (('BZ', 'BR') if art == 'HWCHECK' else ('ART', 'ADRESSE')) else None
    if art == 'FLAGTEST':
        n = _FLAG_NAMEN.get(name.upper())
        return ('FLAGTEST', n) if n else None
    if name.upper() in ('TSW', 'HR'):
        return ('TASTE', name.upper())
    n = element_name(name)
    return ('TASTE', n) if n else None


def zustand_passt(schluessel, soll):
    if schluessel in OKTALWERTE:
        stellen, woerter = OKTALWERTE[schluessel]
        return soll in woerter or (len(soll) == stellen and all(c in '01234567' for c in soll))
    return soll in zustandsmenge(schluessel)


def zustand_erlaubt(schluessel):
    if schluessel in OKTALWERTE:
        stellen, woerter = OKTALWERTE[schluessel]
        return '%d Oktalziffern, %s' % (stellen, ', '.join(woerter))
    return ', '.join(zustandsmenge(schluessel))


def zustandsmenge(schluessel):
    art, n = schluessel
    if art in ('DATEI', 'TROMMEL'):
        return bc_datei.ZUSTAENDE
    if schluessel == ('HALT', 'ART'):
        return HALT_ARTEN
    if art == 'TASTE' and n == 'TSW':
        return ('T', 'SW', 'UNBEKANNT')
    if art == 'TASTE' and n == 'HR':
        return ('H', 'R', 'UNBEKANNT')
    return ('EIN', 'AUS', 'UNBEKANNT')


# ---------------------------------------------------------------- Ende, Fehler, Abbruch
class Ende(Exception):
    """Das Script endet (EXIT) mit Rueckkehrcode rc."""
    def __init__(self, rc, text=None):
        Exception.__init__(self, text or '')
        self.rc = rc
        self.text = text


class Fehler(Ende):
    def __init__(self, text):
        Ende.__init__(self, RC_FEHLER, text)


class Abbruch(Fehler):
    def __init__(self):
        Fehler.__init__(self, 'Abbruch durch den Bediener')


# ---------------------------------------------------------------- Vorabpruefung (F4)
RE_NAME = re.compile(r'<([A-Za-z_][A-Za-z0-9_]*)>')
RE_SWKLICK = re.compile(r'^(M?)SW([1-9])KLICK$')              # 0.97-019: SW<x>KLICK und MSW<x>KLICK (Schluesselwort nach dem Grossschreiben)
RE_DEF = re.compile(r'^<([A-Za-z_][A-Za-z0-9_]*)>=(.*)$')
RE_ZUW = re.compile(r'^\$([A-Za-z_][A-Za-z0-9_]*)=([A-Za-z]+):(\S+)$')
RE_ZAHL = re.compile(r'^[0-9]+$')
RE_WORT = re.compile(r'"([^"]*)"|(\S+)')                    # ein Wort ohne Leerzeichen oder in Anfuehrungszeichen (dann sind Leerzeichen erlaubt)
UNZULAESSIG_IM_NAMEN = '\\/:*?"<>|'                           # in einem Dateinamen (name bei STANZER:KORB) auf Linux und Windows nicht erlaubt
MKLICK_ZEICHEN = dict({'+': 'PLUS', '.': 'PUNKT', ':': 'DOPPELPUNKT'}, **{c: c for c in '0123456789'})     # MKLICK: Zeichen -> Element


def lies_definitionen(text, basis=None):
    """Die Zuweisungen <NAME>=wert des Scripts (nach dem Einsetzen von Makros und Dateien), Namen darin schon ersetzt (wie vorab); nur fuer das Raeumen der Geraete."""
    defs = {'BASIS': basis_pfad()}
    for _nr, roh, _ort in bc_makro.expandiere(text, basis, []):
        z = roh.strip()
        m = RE_DEF.match(z) if z and not z.startswith('#') else None
        if m and m.group(1) != 'BASIS':      # <BASIS> kommt vom Commander (0.97-022), nie aus dem Script
            defs[m.group(1)] = ersetze_namen(m.group(2).strip(), defs)[0]
    return defs


def leser_in_den_korb(ordner):
    """Alle Lochstreifen des Leserordners in <ordner>/LOCHSTREIFENKORB legen (Regel des Lesers, grafik_geraete.alle_in_den_korb: Dateien, keine
    Unterordner, keine Punktdateien; gleichnamige Datei im Korb wird ueberschrieben). Rueckgabe: Liste der Namen; fehlt der Ordner: leer. OSError wird gereicht."""
    ordner = os.path.abspath(os.path.expanduser(ordner))
    try:
        namen = sorted(n for n in os.listdir(ordner)
                       if not n.startswith('.') and n != LESERKORB and os.path.isfile(os.path.join(ordner, n)))
    except FileNotFoundError:
        return []
    if not namen:
        return []
    korb = os.path.join(ordner, LESERKORB)
    os.makedirs(korb, exist_ok=True)
    for n in namen:
        os.replace(os.path.join(ordner, n), os.path.join(korb, n))
    return namen


class Anw:
    def __init__(self, nr, orig, art, **p):
        self.nr, self.orig, self.art = nr, orig, art
        self.__dict__.update(p)


def ersetze_namen(text, defs):
    unbekannt = []

    def ers(m):
        n = m.group(1)
        if n in defs:
            return defs[n]
        unbekannt.append(n)
        return m.group(0)
    return RE_NAME.sub(ers, text), unbekannt


def _zahl(s, fehler, nr, was):
    if not RE_ZAHL.match(s):
        fehler.append((nr, '%s: ganze Zahl in ms erwartet, erhalten: %r' % (was, s)))
        return None
    return int(s)


def parse_anw(nr, orig, text, vars_, fehler, if_ok=True):
    """Eine Anweisung (nach dem Ersetzen der <NAME>) in eine Anw uebersetzen; Fehler landen in fehler als (Zeile, Text)."""
    t = text.strip()
    a_datei = bc_datei.parse(nr, orig, t, vars_, fehler, if_ok, Anw)      # $<VAR>=DATEI:... (0.97-010); False = keine DATEI-Zuweisung
    if a_datei is not False:
        return a_datei
    a_trommel = bc_trommel.parse(nr, orig, t, vars_, fehler, if_ok, Anw)    # TROMMEL:ZELLE setzen, $<VAR>=TROMMEL:ZELLE pruefen (0.97-014); False = keine TROMMEL-Anweisung
    if a_trommel is not False:
        return a_trommel
    m = RE_ZUW.match(t)
    if m:
        if not if_ok:
            fehler.append((nr, 'Zuweisung hinter IF nicht erlaubt'))
            return None
        var, art, name = m.group(1), m.group(2).upper(), m.group(3)
        if art not in ABFRAGEARTEN:
            fehler.append((nr, 'Abfrage FLAGTEST, TASTE, HWCHECK oder HALT erwartet, erhalten: %s' % m.group(2)))
            return None
        key = abfrage_schluessel(art, name)
        if key is None:
            fehler.append((nr, 'unbekannter Name %r in %s' % (name, art)))
            return None
        vars_[var] = key
        return Anw(nr, orig, 'ZUW', var=var, key=key)
    kw, _, rest = t.partition(':')
    kw = kw.strip().upper()
    rest = rest.strip()
    if kw == 'AUSFUEHREN':
        if not rest:
            fehler.append((nr, 'AUSFUEHREN: Shellkommando fehlt'))
            return None
        try:
            kommando = bc_shell.uebersetze(rest, ZIELSYSTEM)
        except bc_shell.UebersetzungsFehler as e:
            fehler.append((nr, 'AUSFUEHREN unter %s nicht uebersetzbar: %s' % (ZIELSYSTEM, e)))
            return None
        return Anw(nr, orig, 'AUSF', cmd=rest, cmd_sys=kommando)
    if kw == 'WARTEN':
        ms = _zahl(rest, fehler, nr, 'WARTEN')
        return None if ms is None else Anw(nr, orig, 'WARTEN', ms=ms)
    if kw == 'IF':
        if not if_ok:
            fehler.append((nr, 'IF hinter IF nicht erlaubt'))
            return None
        teile = rest.split(None, 1)
        if len(teile) < 2 or not teile[0].startswith('$') or '=' not in teile[0]:
            fehler.append((nr, 'IF:$<variable>=<zustand> <anweisung> erwartet'))
            return None
        var, _, soll = teile[0][1:].partition('=')
        soll = soll.upper()
        if var not in vars_:
            fehler.append((nr, 'Variable $%s ist vorher nicht belegt' % var))
            return None
        if not zustand_passt(vars_[var], soll):
            fehler.append((nr, 'Zustand %r passt nicht zu $%s (erlaubt: %s)' % (soll, var, zustand_erlaubt(vars_[var]))))
            return None
        inner = parse_anw(nr, teile[1].strip(), teile[1], vars_, fehler, if_ok=False)
        return None if inner is None else Anw(nr, orig, 'IF', var=var, soll=soll, inner=inner)
    if kw == 'WARTENBIS':
        tok = rest.split()
        if not tok or ':' not in tok[0] or '=' not in tok[0]:
            fehler.append((nr, 'WARTENBIS:<abfrage>=<zustand> [WEILE=<ms>] [MAX=<ms>] erwartet'))
            return None
        art, _, rest2 = tok[0].partition(':')
        art = art.upper()
        name, _, soll = rest2.partition('=')
        soll = soll.upper()
        if art == 'HWCHECK':
            fehler.append((nr, 'WARTENBIS: HWCHECK geht nicht; erst WARTENBIS:HALT:ART=..., dann $<VAR>=HWCHECK:... lesen'))
            return None
        key = abfrage_schluessel(art, name) if art in ABFRAGEARTEN else None
        if key is None:
            fehler.append((nr, 'WARTENBIS: unbekannte Abfrage %s:%s' % (art, name)))
            return None
        if not zustand_passt(key, soll):
            fehler.append((nr, 'WARTENBIS: Zustand %r passt nicht zu %s:%s (erlaubt: %s)' % (soll, art, name, zustand_erlaubt(key))))
            return None
        weile, mx, ok = 0, None, True
        for x in tok[1:]:
            k, _, v = x.partition('=')
            k = k.upper()
            if k not in ('WEILE', 'MAX') or not _:
                fehler.append((nr, 'WARTENBIS: WEILE=<ms> oder MAX=<ms> erwartet, erhalten: %r' % x))
                ok = False
                continue
            z = _zahl(v, fehler, nr, 'WARTENBIS ' + k)
            if z is None:
                ok = False
            elif k == 'WEILE':
                weile = z
            else:
                mx = z
        return Anw(nr, orig, 'WARTENBIS', key=key, soll=soll, weile=weile, max=mx) if ok else None
    if kw == 'KLICK':
        n = element_name(rest)
        if n is None:
            fehler.append((nr, 'KLICK: unbekanntes Element %r' % rest))
            return None
        if n == 'NETZ':
            fehler.append((nr, 'KLICK: der Netzschalter heisst NETZ:EIN oder NETZ:AUS'))
            return None
        return Anw(nr, orig, 'KLICK', element=n)
    if kw in ('DRUECKEN', 'LOSLASSEN'):
        if rest.upper() != 'M':
            fehler.append((nr, '%s: nur fuer M' % kw))
            return None
        return Anw(nr, orig, kw)
    if kw == 'NETZ':
        if rest.upper() not in ('EIN', 'AUS'):
            fehler.append((nr, 'NETZ:EIN oder NETZ:AUS erwartet, erhalten: %r' % rest))
            return None
        return Anw(nr, orig, 'NETZ', ein=(rest.upper() == 'EIN'))
    if kw == 'MKLICK':
        if len(rest) < 2 or rest[0] != '"' or rest[-1] != '"':
            fehler.append((nr, 'MKLICK:"<zeichen>" erwartet (die Zeichen in Anführungszeichen)'))
            return None
        zeichen = rest[1:-1]
        if zeichen == '':
            fehler.append((nr, 'MKLICK: mindestens ein Zeichen zwischen den Anführungszeichen erwartet'))
            return None
        falsch = [c for c in zeichen if c not in MKLICK_ZEICHEN]
        if falsch:
            fehler.append((nr, 'MKLICK: unzulässiges Zeichen %s (erlaubt: + . 0 bis 9 :)' % ', '.join(repr(c) for c in dict.fromkeys(falsch))))
            return None
        return Anw(nr, orig, 'MKLICK', zeichen=zeichen, elemente=[MKLICK_ZEICHEN[c] for c in zeichen])
    m_sw = RE_SWKLICK.match(kw)
    if m_sw:                                # 0.97-019: Text am Schreibwerk tippen; keine Zeichenpruefung (Besprechung 066 Punkt 4), nur die Form \...\
        mehrfach, sw = m_sw.group(1) == 'M', int(m_sw.group(2))
        name = '%sSW%dKLICK' % ('M' if mehrfach else '', sw)
        if len(rest) < 2 or rest[0] != '\\' or rest[-1] != '\\':
            fehler.append((nr, '%s:\\<%s>\\ erwartet (%s zwischen zwei \\)' % (name, 'text' if mehrfach else 'zeichen', 'der Text' if mehrfach else 'ein Zeichen')))
            return None
        text = rest[1:-1]
        if text == '' or (not mehrfach and len(text) != 1):
            fehler.append((nr, '%s: %s zwischen den \\ erwartet' % (name, 'mindestens ein Zeichen' if mehrfach else 'genau ein Zeichen')))
            return None
        return Anw(nr, orig, 'SWKLICK', sw=sw, text=text, mehrfach=mehrfach)
    if kw == 'ABBRUCH':
        if not if_ok:
            fehler.append((nr, 'ABBRUCH hinter IF nicht erlaubt (ABBRUCH enthält die Bedingung schon)'))
            return None
        teile = rest.split(None, 1)
        if not teile or not teile[0].startswith('$') or '=' not in teile[0]:
            fehler.append((nr, 'ABBRUCH:$<variable>=<zustand> <text> erwartet'))
            return None
        var, _, soll = teile[0][1:].partition('=')
        soll = soll.upper()
        if var not in vars_:
            fehler.append((nr, 'Variable $%s ist vorher nicht belegt' % var))
            return None
        if not zustand_passt(vars_[var], soll):
            fehler.append((nr, 'Zustand %r passt nicht zu $%s (erlaubt: %s)' % (soll, var, zustand_erlaubt(vars_[var]))))
            return None
        if len(teile) < 2 or not teile[1].strip():
            fehler.append((nr, 'ABBRUCH: der Text fehlt (ABBRUCH:$<variable>=<zustand> <text>)'))
            return None
        return Anw(nr, orig, 'ABBRUCH', var=var, soll=soll, text=teile[1].strip())
    if kw == 'STANZER':
        teile = rest.split(None, 1)
        was = teile[0].upper() if teile else ''
        if was not in ('VERWERFEN', 'KORB'):
            fehler.append((nr, 'STANZER:VERWERFEN <ordner> oder STANZER:KORB <ordner> [name] erwartet, erhalten: %r' % rest))
            return None
        worte = [m.group(1) if m.group(1) is not None else m.group(2) for m in RE_WORT.finditer(teile[1])] if len(teile) > 1 else []
        if any('"' in w for w in worte):
            fehler.append((nr, 'STANZER:%s: Anführungszeichen nicht paarig' % was))
            return None
        if not worte or worte[0] == '':
            fehler.append((nr, 'STANZER:%s: der Ordner fehlt' % was))
            return None
        if len(worte) > (1 if was == 'VERWERFEN' else 2):
            fehler.append((nr, 'STANZER:%s: zu viele Angaben (Ordner%s; ein Pfad oder Name mit Leerzeichen steht in Anführungszeichen)'
                           % (was, '' if was == 'VERWERFEN' else ' und höchstens ein Name')))
            return None
        name = worte[1] if len(worte) > 1 else None
        if name is not None and (name == '' or name in ('.', '..') or any(c in UNZULAESSIG_IM_NAMEN or ord(c) < 32 for c in name)):
            fehler.append((nr, 'STANZER:KORB: %r ist kein Dateiname (kein Pfad, keines der Zeichen %s)' % (name, ' '.join(UNZULAESSIG_IM_NAMEN))))
            return None
        return Anw(nr, orig, 'STANZER', was=was, ordner=worte[0], name=name)
    if kw == 'LESER':
        teile = rest.split(None, 1)
        was = teile[0].upper() if teile else ''
        if was != 'KORB':
            fehler.append((nr, 'LESER:KORB <ordner> erwartet, erhalten: %r' % rest))
            return None
        worte = [m.group(1) if m.group(1) is not None else m.group(2) for m in RE_WORT.finditer(teile[1])] if len(teile) > 1 else []
        if any('"' in w for w in worte):
            fehler.append((nr, 'LESER:KORB: Anführungszeichen nicht paarig'))
            return None
        if not worte or worte[0] == '':
            fehler.append((nr, 'LESER:KORB: der Ordner fehlt'))
            return None
        if len(worte) > 1:
            fehler.append((nr, 'LESER:KORB: zu viele Angaben (nur der Ordner; ein Pfad mit Leerzeichen steht in Anführungszeichen)'))
            return None
        return Anw(nr, orig, 'LESER', ordner=worte[0])
    if kw == 'PAPIER':
        teile = rest.split(None, 1)
        was = teile[0].upper() if teile else ''
        if was != 'KORB':
            fehler.append((nr, 'PAPIER:KORB <ordner> erwartet, erhalten: %r' % rest))
            return None
        worte = [m.group(1) if m.group(1) is not None else m.group(2) for m in RE_WORT.finditer(teile[1])] if len(teile) > 1 else []
        if any('"' in w for w in worte):
            fehler.append((nr, 'PAPIER:KORB: Anführungszeichen nicht paarig'))
            return None
        if not worte or worte[0] == '':
            fehler.append((nr, 'PAPIER:KORB: der Ordner fehlt'))
            return None
        if len(worte) > 1:
            fehler.append((nr, 'PAPIER:KORB: zu viele Angaben (nur der Ordner; ein Pfad mit Leerzeichen steht in Anführungszeichen)'))
            return None
        return Anw(nr, orig, 'PAPIER', ordner=worte[0])
    if kw == 'PRINT':
        if ':' not in t:
            fehler.append((nr, 'PRINT:<text> erwartet'))
            return None
        return Anw(nr, orig, 'PRINT', text=rest)
    if kw == 'PAUSE':
        return Anw(nr, orig, 'PAUSE', text=rest)          # PAUSE oder PAUSE:<text>; der Text ist wie bei PRINT frei
    if kw == 'LOG':
        if ':' not in t:
            return Anw(nr, orig, 'LOG', datei=None)
        if rest == '':
            fehler.append((nr, 'LOG:<Dateiname> erwartet, der Dateiname fehlt (nur einschalten: LOG ohne Doppelpunkt)'))
            return None
        return Anw(nr, orig, 'LOG', datei=rest)
    if kw == 'MESSUNG':
        if rest.upper() != 'SCHARF':
            fehler.append((nr, 'MESSUNG:SCHARF erwartet, erhalten: %r' % rest))
            return None
        return Anw(nr, orig, 'MESSUNG')
    if kw == 'NOLOG':
        if ':' in t:
            fehler.append((nr, 'NOLOG hat keinen Parameter'))
            return None
        return Anw(nr, orig, 'NOLOG')
    if kw == 'EXIT':
        if rest == '':
            return Anw(nr, orig, 'EXIT', rc=0)
        if not RE_ZAHL.match(rest) or int(rest) > 255:
            fehler.append((nr, 'EXIT: ganze Zahl 0 bis 255 erwartet, erhalten: %r' % rest))
            return None
        return Anw(nr, orig, 'EXIT', rc=int(rest))
    if kw in bc_werkzeug.KOMMANDOS:                 # BAND:BAUEN (0.97-013)
        return bc_werkzeug.parse(nr, orig, kw, rest, fehler, Anw)
    fehler.append((nr, 'unbekanntes Kommando %r' % (kw if kw else t)))
    return None


def vorab(text, basis=None):
    """Das ganze Script lesen und pruefen, bevor etwas ausgefuehrt wird: (Programm, Fehlerliste).
    Zuerst setzt bc_makro MAKRO/RUFE und EINBINDEN ein (0.97-015); basis = Ordner des Scripts (relatives EINBINDEN)."""
    fehler, prog, defs, vars_ = [], [], {'BASIS': basis_pfad()}, {}
    log_datei_da = False                     # steht vor dieser Zeile schon ein LOG:<Datei>?
    probe = []                               # nie gerufene Makros, zur Probe eingesetzt (0.97-017)
    for nr, z, ort in bc_makro.expandiere(text, basis, fehler, probe):
        n0 = len(fehler)
        log_datei_da = _pruefe_zeile(nr, z, defs, vars_, fehler, prog, log_datei_da)
        if ort:                              # Fehler in eingesetztem Text nennen die Stelle (Makro oder Datei, Zeile dort)
            for i in range(n0, len(fehler)):
                fehler[i] = (fehler[i][0], ort + ' ' + fehler[i][1])
    for _name, zeilen in probe:
        _pruefe_probe(zeilen, dict(defs), dict(vars_), fehler, log_datei_da)
    return prog, sorted(fehler, key=lambda f: f[0])


def _pruefe_probe(zeilen, defs, vars_, fehler, log_datei_da):
    """Ein nie gerufenes Makro (Probetext aus bc_makro, 0.97-017) pruefen, nichts ausfuehren; Variablen ($...) vom Ende des Scripts (Kopie).
    Eine Zeile mit einer Angabe (Marke bc_makro.PROBE) oder einem <NAME> haengt von der Stelle des Aufrufs ab, die es nicht gibt: sie wird nur auf ein
    bekanntes Kommando geprueft, und nur, wenn das Kommando selbst nicht davon abhaengt (eine Makrodatei fuer mehrere Ablaeufe darf <NAME> des Ablaufs
    benutzen, die nicht jeder Ablauf definiert). Jede andere Zeile wird wie im Script geprueft."""
    for nr, z, ort in zeilen:
        tmp = []
        if bc_makro.PROBE in z or RE_NAME.search(z):
            stelle = min(i for i in (z.find(bc_makro.PROBE), z.find('<')) if i >= 0)
            if ':' not in z or stelle < z.find(':'):
                continue                     # das Kommando selbst (oder eine Zuweisung <NAME>=...) haengt davon ab
            _pruefe_zeile(nr, RE_NAME.sub('0', bc_makro.ohne_probe(z)), dict(defs), dict(vars_), tmp, [], log_datei_da)
            tmp = [f for f in tmp if f[1].startswith('unbekanntes Kommando')]
        else:
            log_datei_da = _pruefe_zeile(nr, z, defs, vars_, tmp, [], log_datei_da)
        fehler.extend((n, (ort + ' ' if ort else '') + t) for n, t in tmp)


def _pruefe_zeile(nr, z, defs, vars_, fehler, prog, log_datei_da):
    """Eine Zeile (schon ohne Kommentar und Leerzeilen) pruefen und uebersetzen; Rueckgabe: log_datei_da danach."""
    m = RE_DEF.match(z)
    if m:
        w, unb = ersetze_namen(m.group(2).strip(), defs)
        for u in unb:
            fehler.append((nr, 'nicht definierter Name <%s> in der Zuweisung' % u))
        if m.group(1) != 'BASIS':            # <BASIS> kommt vom Commander (0.97-022); eine Zeile <BASIS>=... im Script wird ignoriert
            defs[m.group(1)] = w
        return log_datei_da
    ex, unb = ersetze_namen(z, defs)
    if unb:
        for u in unb:
            fehler.append((nr, 'nicht definierter Name <%s>' % u))
        return log_datei_da
    a = parse_anw(nr, z, ex, vars_, fehler)
    if a is not None:
        kern = a.inner if a.art == 'IF' else a
        if kern.art == 'LOG':
            if kern.datei is not None:
                log_datei_da = True
            elif not log_datei_da:
                fehler.append((nr, 'LOG ohne Dateiname: vorher muss LOG:<Dateiname> stehen'))
        prog.append(a)
    return log_datei_da


# ---------------------------------------------------------------- Pult (Port, Spiegel des Signalstroms)
class Pult:
    """Verbindung zum Pult-Port. Der Commander fragt nie: er liest den Signalstrom mit (Gesamtzustand beim Verbinden, danach die Wechsel)."""

    def __init__(self, port):
        self.port = port
        self.s = None
        self.cv = threading.Condition()
        self.hat_stand = False
        self.getrennt = False
        self.netz = None
        self.stellung = {}
        self.lampen = {}
        self.halt = None                     # Halt wie im Gesamtzustand: dict(art[, adresse]) oder None (0.97-008)
        self.hw = {}                         # letzte Antwort 'hwcheck'
        self.hw_nr = 0                       # Zahl der Antworten 'hwcheck'
        self.hw_gewuenscht = False           # das Script liest HWCHECK: beim Verbinden ankuendigen
        self.sw = {}                         # 0.97-019: letzte Quittung 'sw_getippt'
        self.sw_nr = 0                       # Zahl der Quittungen 'sw_getippt'
        self.bei_messung = None              # 0.97-020: Rueckruf fuer die Meldung 'messung' (aus dem Lese-Thread)
        self.werte = {}
        self.seit = {}                       # Schluessel -> Pultzeit, seit der der Wert gilt
        self.versatz = None                  # lokale Zeit minus Pultzeit (kleinster Wert = geringste Laufzeit)
        self.t0 = time.monotonic()
        self.folge = 0

    def verbinden(self, grafik, abbruch):
        ende = time.monotonic() + VERBINDEN_MAX_S
        while True:
            if abbruch.is_set():
                raise Abbruch()
            try:
                s = socket.create_connection((HOST, self.port), timeout=1.0)
                break
            except OSError as e:
                grund = e
            if grafik is not None and grafik.poll() is not None:
                raise Fehler('GRAFIK endete vor dem Öffnen des Ports (Rückkehrcode %s)%s' % (grafik.returncode, letzte_zeilen_grafik()))
            if time.monotonic() >= ende:
                raise Fehler('keine Verbindung zum Pult auf Port %d nach %d s (%s)' % (self.port, VERBINDEN_MAX_S, grund))
            abbruch.wait(VERBINDEN_TAKT_S)
        s.settimeout(None)
        try:
            s.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)
        except OSError:
            pass
        self.s = s
        threading.Thread(target=self._lesen, name='commander-in', daemon=True).start()
        with self.cv:
            self.cv.wait_for(lambda: self.hat_stand or self.getrennt, ERSTE_ZEILE_S)
            if not self.hat_stand:
                raise Fehler('das Pult auf Port %d sendet keinen Gesamtzustand (läuft schon ein Commander?)' % self.port)
        if self.hw_gewuenscht:
            self.sende('hwcheck_beobachten')

    def frage_hwcheck(self):
        """BZ und BR beim Pult erfragen und auf die Antwort warten."""
        with self.cv:
            vor = self.hw_nr
        self.sende('frage_hwcheck')
        with self.cv:
            self.cv.wait_for(lambda: self.hw_nr > vor or self.getrennt, HWCHECK_MAX_S)
            if self.hw_nr == vor:
                raise Fehler('keine Antwort auf die HWCHECK-Abfrage (GRAFIK ohne grafik_pultport.py PP-004 oder beendet?)')
            return dict(self.hw)

    def sw_tippen(self, sw, text, max_s, abbruch):
        """Text am Schreibwerk tippen (0.97-019): Signal sw_tippen senden und auf die Quittung sw_getippt warten (GRAFIK sendet sie, wenn der Rechner das letzte
        Zeichen angenommen hat oder der Text nicht ankommen kann). Strg+C bricht das Warten ab. Liefert die Quittung (dict mit ok und grund)."""
        with self.cv:
            vor = self.sw_nr
        self.sende('sw_tippen', sw=sw, text=text)
        ende = time.monotonic() + max_s
        with self.cv:
            while self.sw_nr == vor and not self.getrennt:
                if abbruch.is_set():
                    raise Abbruch()
                rest = ende - time.monotonic()
                if rest <= 0:
                    raise Fehler('keine Quittung von GRAFIK nach %d s (der Rechner nimmt den Text nicht an, oder GRAFIK ohne grafik_pultport.py PP-005)' % max_s)
                self.cv.wait(min(0.2, rest))
            if self.sw_nr == vor:
                raise Fehler('Verbindung zum Pult beendet (GRAFIK beendet?)')
            return dict(self.sw)

    def schliessen(self):
        s, self.s = self.s, None
        if s is not None:
            for f in (lambda: s.shutdown(socket.SHUT_RDWR), s.close):
                try:
                    f()
                except OSError:
                    pass

    def _lesen(self):
        try:
            with self.s.makefile('rb') as f:
                for roh in f:
                    jetzt = time.monotonic()
                    try:
                        d = json.loads(roh.decode('utf-8'))
                    except ValueError:
                        continue
                    if isinstance(d, dict):
                        self._verarbeiten(d, jetzt)
        except (OSError, ValueError, AttributeError):
            pass
        with self.cv:
            self.getrennt = True
            self.cv.notify_all()

    def _verarbeiten(self, d, jetzt):
        sig, z = d.get('signal'), d.get('zeit')
        with self.cv:
            if isinstance(z, (int, float)):
                v = jetzt - z
                if self.versatz is None or v < self.versatz:
                    self.versatz = v
                zp = z
            else:
                zp = self.jetzt_pult(jetzt)
            if sig == 'gesamtzustand':
                self.netz = d.get('netz')
                self.stellung = dict(d.get('stellung') or {})
                self.lampen = dict(d.get('lampen') or {})
                self.halt = d.get('halt')
                self.hat_stand = True
            elif sig == 'netz':
                self.netz = d.get('zustand')
                self.halt = {'art': 'sonstig'} if self.netz == 'betrieb' else None      # wie das Pult: dafuer kommt kein Signal 'halt'
            elif sig == 'lauf':
                if d.get('laeuft'):
                    self.halt = None
            elif sig == 'halt':
                self.halt = {k: d[k] for k in ('art', 'adresse') if k in d}
            elif sig == 'hwcheck':
                self.hw = d
                self.hw_nr += 1
            elif sig == 'sw_getippt':
                self.sw = d
                self.sw_nr += 1
            elif sig == 'messung' and self.bei_messung is not None:
                try:
                    self.bei_messung(d)
                except Exception:
                    pass
            elif sig == 'stellung' and 'element' in d:
                self.stellung[d['element']] = bool(d.get('ein'))
            elif sig == 'lampen' and 'lampe' in d:
                self.lampen[d['lampe']] = bool(d.get('ein'))
            self._ableiten(zp)
            self.cv.notify_all()

    def jetzt_pult(self, jetzt=None):
        if self.versatz is None:
            return 0.0
        return (time.monotonic() if jetzt is None else jetzt) - self.versatz

    def _wert(self, key):
        art, n = key
        if not self.hat_stand:
            return 'UNBEKANNT'
        if art == 'HALT':
            h = self.halt or {}
            return str(h.get('art', 'kein')).upper() if n == 'ART' else str(h.get('adresse', 'KEINE'))
        if n == 'NETZ':                      # F3: EIN erst, wenn der Netzschalter betaetigt ist (Hochlauf = B rot, Betrieb = B gruen)
            return 'EIN' if self.netz in ('hochlauf', 'betrieb') else 'AUS'
        if art == 'FLAGTEST':
            if n == 'B':
                return 'EIN' if self.netz == 'betrieb' else 'AUS'
            return 'UNBEKANNT' if n not in self.lampen else ('EIN' if self.lampen[n] else 'AUS')
        st = self.stellung
        if n == 'TSW':
            return 'SW' if st.get('SW') else ('T' if st.get('T') else 'UNBEKANNT')
        if n == 'HR':
            return 'R' if st.get('R') else ('H' if st.get('H') else 'UNBEKANNT')
        if n in ZUSTANDSELEMENTE:
            return 'UNBEKANNT' if n not in st else ('EIN' if st[n] else 'AUS')
        return 'UNBEKANNT'                   # Klick-Taste: kein Zustand (9.7)

    def _ableiten(self, zp):
        neu = {k: self._wert(k) for k in ALLE_SCHLUESSEL}
        for k, v in neu.items():
            if self.werte.get(k) != v:
                self.seit[k] = zp
        self.werte = neu

    def wert(self, key):
        with self.cv:
            return self.werte.get(key, 'UNBEKANNT')

    def sende(self, signal_name, **felder):
        if self.getrennt or self.s is None:
            raise Fehler('Verbindung zum Pult beendet (GRAFIK beendet?)')
        self.folge += 1
        z = {'folge': self.folge, 'zeit': round(time.monotonic() - self.t0, 4), 'signal': signal_name}
        z.update(felder)
        try:
            self.s.sendall((json.dumps(z, ensure_ascii=False, separators=(',', ':')) + '\n').encode('utf-8'))
        except OSError:
            raise Fehler('Verbindung zum Pult beendet (GRAFIK beendet?)')


def letzte_zeilen_grafik(n=3):
    try:
        with open(AUSGABEDATEI, 'rb') as f:
            zeilen = [z.decode('utf-8', 'replace').rstrip() for z in f.read().splitlines() if z.strip()]
    except OSError:
        return ''
    return ''.join('\n  grafik_ausgabe.txt: ' + z for z in zeilen[-n:])


def grafik_laeuft():
    """F6: Liste der PIDs laufender GRAFIK-Prozesse (ohne den Commander und seine Shell) oder None, wenn nicht pruefbar."""
    eigene = (os.getpid(), os.getppid())
    try:
        if os.name == 'nt':
            ps = ("Get-CimInstance Win32_Process | Where-Object { $_.CommandLine -like '*%s*' -and $_.ProcessId -ne $PID "
                  "-and $_.ProcessId -ne %d -and $_.CommandLine -notlike '*bedien_commander*' } | ForEach-Object { $_.ProcessId }"
                  % (GRAFIK_KENNUNG, os.getpid()))
            r = subprocess.run(['powershell', '-NoProfile', '-NonInteractive', '-Command', ps], stdin=subprocess.DEVNULL,
                               stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, timeout=30)
            if r.returncode != 0:
                return None
            return [z.strip() for z in r.stdout.decode('utf-8', 'replace').splitlines() if z.strip().isdigit()]
        r = subprocess.run(['ps', '-eo', 'pid,args'], stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, timeout=15)
        if r.returncode != 0:
            return None
        pids = []
        for zeile in r.stdout.decode('utf-8', 'replace').splitlines()[1:]:
            teile = zeile.strip().split(None, 1)
            if len(teile) == 2 and teile[0].isdigit() and int(teile[0]) not in eigene:
                if GRAFIK_KENNUNG in teile[1].lower() and 'bedien_commander' not in teile[1]:
                    pids.append(teile[0])
        return pids
    except (OSError, subprocess.SubprocessError):
        return None


# ---------------------------------------------------------------- Anzeige (F7)
def kuerze(text, n):
    return text if len(text) <= n else text[:max(n - 1, 1)] + '\u2026'


def formatiere(text, ergebnis=''):
    pre = time.strftime('%H:%M:%S') + ' '
    if ergebnis:
        return pre + kuerze(text, max(SPALTEN - len(pre) - len(ergebnis) - 1, 10)) + ' ' + ergebnis
    return pre + kuerze(text, SPALTEN - len(pre))


class KonsoleAnzeige:
    """Ohne Fenster: dieselben Zeilen in der Konsole."""
    fenster = False

    def __init__(self):
        self._id = 0

    def zeile(self, text, hell=False):
        self._id += 1
        if hell and os.name != 'nt' and sys.stdout.isatty() and not os.environ.get('NO_COLOR'):
            text = '\x1b[1;97m' + text + '\x1b[0m'           # PRINT: heller (nur auf einem Linux-Terminal)
        print(text, flush=True)
        return self._id

    def ersetze(self, ident, text):
        print('         ' + text.split(' ', 1)[-1], flush=True)

    def fehler(self, text):
        for z in textwrap.wrap('FEHLER: ' + text, SPALTEN, subsequent_indent='  ', replace_whitespace=False) or ['FEHLER']:
            print(z, file=sys.stderr, flush=True)

    def ende(self, rc, nachlauf):
        pass


class FensterAnzeige:
    """tkinter-Fenster 80 x 25 Zeichen; die aelteste Zeile faellt weg. Laeuft im Hauptthread, das Script im Arbeitsthread."""
    fenster = True

    def __init__(self, titel):
        import tkinter as tk                 # ImportError ohne tkinter
        self.tk = tk
        self.root = tk.Tk()                  # TclError ohne Display
        self.root.title(titel)
        self.root.resizable(False, False)
        self.text = tk.Text(self.root, width=SPALTEN, height=ZEILEN, wrap='none', state='disabled', font=('Courier', 10),
                            bg='#000000', fg='#c8c8c8', relief='flat', borderwidth=4, cursor='arrow')
        self.text.tag_configure('hell', foreground='#ffffff')        # PRINT: heller als der uebrige Text (#c8c8c8)
        self.text.pack()
        self.root.update_idletasks()         # Fenstergroesse ist jetzt bekannt
        bc_fensterlage.anwenden(self.root, self.root.winfo_reqwidth())      # letzte Position (0.97-007); ohne gemerkte Lage entscheidet der Fenstermanager
        self.merker = bc_fensterlage.Merker(self.root, time.monotonic)
        self.q = queue.Queue()
        self.zeilen = collections.deque(maxlen=ZEILEN)
        self._id = 0
        self._lock = threading.Lock()
        self.abbruch = None
        self.ablauf = None
        self.fertig = False

    def zeile(self, text, hell=False):
        with self._lock:
            self._id += 1
            ident = self._id
        self.q.put(('z', ident, text, hell))
        return ident

    def ersetze(self, ident, text):
        self.q.put(('r', ident, text, False))

    def fehler(self, text):
        for z in textwrap.wrap('FEHLER: ' + text, SPALTEN, subsequent_indent='  ', replace_whitespace=False) or ['FEHLER']:
            self.zeile(z)
        print('FEHLER: ' + text, file=sys.stderr, flush=True)

    def ende(self, rc, nachlauf):
        self.q.put(('e', rc, nachlauf, False))

    def _pumpe(self):
        geaendert = False
        try:
            while True:
                op, a, b, c = self.q.get_nowait()
                if op == 'z':
                    self.zeilen.append([a, b, c])
                    geaendert = True
                elif op == 'r':
                    for z in self.zeilen:
                        if z[0] == a:
                            z[1] = b
                            geaendert = True
                elif op == 'e':
                    self.fertig = True
                    self.root.title('Bedien-Commander - beendet, Rückkehrcode %s' % a)
                    if a != 0 and not self.abbruch.is_set():
                        self.root.title('Bedien-Commander - FEHLER, Rückkehrcode %s (Fenster bleibt offen)' % a)   # Fehlerfall: das Fenster schliesst nicht selbst, nur der Bediener
                    elif b and b > 0 and not self.abbruch.is_set():
                        self.root.bind('<Key>', lambda e: self._schliessen())
                        self.root.after(int(b * 1000), self._schliessen)
                    else:
                        self.root.after(50, self._schliessen)
        except queue.Empty:
            pass
        if geaendert:
            self.text.config(state='normal')
            self.text.delete('1.0', 'end')
            for i, z in enumerate(self.zeilen):
                if i:
                    self.text.insert('end', '\n')
                self.text.insert('end', z[1], ('hell',) if z[2] else ())
            self.text.config(state='disabled')
        self.merker.takt()                   # Lage merken, sobald das Fenster verschoben wurde und ruhig liegt (0.97-007)
        if self.root is not None:
            self.root.after(40, self._pumpe)

    def _schliessen(self):
        self.merker.beenden()                # letzte Lage sofort merken, solange das Fenster noch da ist (0.97-007)
        try:
            self.root.destroy()
        except self.tk.TclError:
            pass

    def schleife(self, abbruch):
        """Hauptthread: Schliessen des Fensters bricht das Script ab (GRAFIK laeuft weiter)."""
        self.abbruch = abbruch

        def beim_schliessen():
            if not self.fertig:
                abbruch.set()
            self._schliessen()
        self.root.protocol('WM_DELETE_WINDOW', beim_schliessen)
        self.root.report_callback_exception = lambda *a: (abbruch.set(), self._schliessen())
        self.root.after(40, self._pumpe)
        try:
            self.root.mainloop()
        except KeyboardInterrupt:
            abbruch.set()
            self.merker.beenden()            # Strg+C: Fenster ist noch da (0.97-007)


class TerminalTaste:
    """Wartet auf einen Tastendruck im Terminal (0.97-005, PAUSE). Linux: Standardeingabe im Zeichenmodus (ohne Echo, Strg+C bleibt wirksam),
    Windows: msvcrt. Ist die Standardeingabe kein Terminal (Pipe, Datei), zaehlt das naechste gelesene Zeichen; ihr Ende ist ein Fehler."""

    def __init__(self):
        self.fd = None
        self.alt = None

    def beginnen(self):
        """Vorher getippte Tasten verwerfen, dann auf die Taste einrichten."""
        if os.name == 'nt':
            import msvcrt
            while msvcrt.kbhit():
                msvcrt.getwch()
            return
        try:
            self.fd = sys.stdin.fileno()
        except (ValueError, OSError, AttributeError):
            raise Fehler('PAUSE: keine Standardeingabe, es ist keine Taste im Terminal möglich')
        if os.isatty(self.fd):
            import termios
            import tty
            self.alt = termios.tcgetattr(self.fd)
            tty.setcbreak(self.fd)                       # TCSAFLUSH: verwirft dabei auch die vorher getippten Zeichen

    def gedrueckt(self, sek):
        """Wartet hoechstens sek Sekunden; True, wenn eine Taste gedrueckt wurde."""
        if os.name == 'nt':
            import msvcrt
            ende = time.monotonic() + sek
            while True:
                if msvcrt.kbhit():
                    msvcrt.getwch()
                    while msvcrt.kbhit():                # Rest einer Sondertaste (Pfeil, F-Taste) verwerfen
                        msvcrt.getwch()
                    return True
                if time.monotonic() >= ende:
                    return False
                time.sleep(0.01)
        bereit, _, _ = select.select([self.fd], [], [], sek)
        if not bereit:
            return False
        if os.read(self.fd, 1) == b'':
            raise Fehler('PAUSE: Standardeingabe ist zu Ende, es ist keine Taste im Terminal möglich')
        if self.alt is not None:
            import termios
            termios.tcflush(self.fd, termios.TCIFLUSH)   # Rest einer Sondertaste (Pfeil, F-Taste) verwerfen
        return True

    def beenden(self):
        if self.alt is not None:
            import termios
            try:
                termios.tcsetattr(self.fd, termios.TCSADRAIN, self.alt)
            except (termios.error, OSError):
                pass
            self.alt = None


# ---------------------------------------------------------------- Ablauf
class Ablauf:
    def __init__(self, args, anzeige):
        self.args = args
        self.anzeige = anzeige
        self.pult = Pult(args.port)
        self.verbunden = False
        self.abbruch = threading.Event()
        self.vars = {}
        self.grafik = None                   # Popen des von diesem Script gestarteten GRAFIK
        self.letzte_bedienung = None
        self.fertig = False
        self.log_f = None                    # offene Logdatei (LOG:<Datei>) oder None
        self.log_pfad = None                 # zuletzt festgelegte Logdatei (absolut), auch bei NOLOG
        self.log_an = False                  # Log eingeschaltet (LOG) oder unterbrochen (NOLOG)
        self.log_benutzt = set()             # in diesem Lauf schon angelegte Logdateien (weiter mit Anhaengen statt neu anlegen)

    # ---- Anzeige (das Fenster bekommt immer alles; das Log spiegelt nur und beeinflusst die Anzeige nie)
    def zeig(self, text, ergebnis='', hell=False):
        zeile = formatiere(text, ergebnis)
        ident = self.anzeige.zeile(zeile, hell) if hell else self.anzeige.zeile(zeile)
        self.log_zeile(zeile)
        return ident

    def ersetze(self, ident, text):
        self.anzeige.ersetze(ident, text)
        self.log_zeile('         ' + text.split(' ', 1)[-1])      # wie in der Konsole: Fortsetzungszeile ohne Uhrzeit

    def melde_fehler(self, text):
        self.anzeige.fehler(text)
        for z in textwrap.wrap('FEHLER: ' + text, SPALTEN, subsequent_indent='  ', replace_whitespace=False) or ['FEHLER']:
            self.log_zeile(z)

    def drucke(self, text):
        """PRINT: Text hell im Fenster, bei Bedarf auf mehrere Zeilen umbrochen; PRINT: ohne Text gibt eine Leerzeile."""
        if text == '':
            self.anzeige.zeile('', True)
            self.log_zeile('')
            return
        pre = time.strftime('%H:%M:%S') + ' '
        teile = textwrap.wrap(text, SPALTEN - len(pre), replace_whitespace=False) or [text]
        for i, t in enumerate(teile):
            zeile = (pre if i == 0 else ' ' * len(pre)) + t
            self.anzeige.zeile(zeile, True)
            self.log_zeile(zeile)

    def messung_zeigen(self, d):
        """0.97-020: Ergebnis der Geschwindigkeitsmessung (Signal messung von GRAFIK) als Zeile im Fenster und im Log."""
        n, tz, wz = d.get('befehle') or 0, d.get('trommelzeit_s'), d.get('wanduhr_s') or 0.0
        zahl = lambda x, st: ('%.*f' % (st, x)).replace('.', ',')
        if tz:
            text = 'Messung ab %s: %d Befehle in %s s Trommelzeit = %s Befehle/s (Wanduhr %s s); Ende %s' % (
                d.get('ab'), n, zahl(tz, 3), zahl(n / tz, 0), zahl(wz, 1), d.get('ende'))
        else:
            text = 'Messung ab %s: %d Befehle in %s s Wanduhr = %s Befehle/s (keine Trommelzeit: --trommelzeit %s); Ende %s' % (
                d.get('ab'), n, zahl(wz, 1), zahl(n / wz, 0) if wz > 0 else '?', d.get('zeitmodell'), d.get('ende'))
        pre = time.strftime('%H:%M:%S') + ' '
        for i, t in enumerate(textwrap.wrap(text, SPALTEN - len(pre)) or [text]):       # umbrechen statt kuerzen (wie PRINT, nicht hell)
            zeile = (pre if i == 0 else ' ' * len(pre)) + t
            self.anzeige.zeile(zeile)
            self.log_zeile(zeile)

    # ---- Log
    def log_zeile(self, zeile):
        """Eine Fensterzeile ins Log schreiben (nur bei LOG). Ein Fehler im Log schaltet nur das Log ab."""
        if not self.log_an or self.log_f is None:
            return
        try:
            self.log_f.write(zeile + '\n')
            self.log_f.flush()
        except (OSError, ValueError) as e:
            self.log_an = False
            self.log_zu()
            self.anzeige.zeile(formatiere('Hinweis: Logdatei nicht beschreibbar, Log aus (%s)' % e))

    def log_zu(self):
        f, self.log_f = self.log_f, None
        if f is not None:
            try:
                f.close()
            except (OSError, ValueError):
                pass

    def log_ein(self, a):
        """LOG:<Datei> legt die Datei fest und schaltet ein, LOG schaltet nur ein."""
        if a.datei is not None:
            pfad = os.path.abspath(os.path.expanduser(a.datei))
            if pfad != self.log_pfad or self.log_f is None:
                self.log_zu()
                try:
                    self.log_f = open(pfad, 'a' if pfad in self.log_benutzt else 'w', encoding='utf-8', newline='\n')
                except OSError as e:
                    self.log_an = False
                    raise Fehler('Logdatei lässt sich nicht öffnen: %s: %s' % (pfad, e))
                self.log_pfad = pfad
                self.log_benutzt.add(pfad)
        elif self.log_f is None:
            raise Fehler('LOG ohne Dateiname, aber es wurde noch kein LOG:<Dateiname> ausgeführt')
        self.log_an = True                   # zuerst einschalten: die LOG-Zeile selbst steht als erste im Log
        self.zeig(a.orig, '-> ein')

    def log_aus(self, a):
        self.zeig(a.orig)                    # die NOLOG-Zeile steht noch im Log, danach ruht es
        self.log_an = False

    # ---- Warten
    def schlafen(self, sek):
        if self.abbruch.wait(max(0.0, sek)):
            raise Abbruch()

    def pruefe_abbruch(self):
        if self.abbruch.is_set():
            raise Abbruch()

    # ---- Pult
    def verbinden(self):
        """F2: erst beim ersten Befehl, der den Port braucht; danach nur noch Pruefung, ob die Verbindung steht."""
        if not self.verbunden:
            h = self.zeig('verbinde mit dem Pult, Port %d ...' % self.args.port)
            self.pult.verbinden(self.grafik, self.abbruch)
            self.verbunden = True
            self.ersetze(h, formatiere('verbunden mit dem Pult, Port %d' % self.args.port))
        elif self.pult.getrennt:
            raise Fehler('Verbindung zum Pult beendet (GRAFIK beendet?)')

    def bedienung(self, signal_name, **felder):
        """F8: zwischen zwei Bedienungen mindestens KLICKABSTAND_S (500 ms); WARTEN verlaengert den Abstand nur."""
        self.verbinden()
        if self.letzte_bedienung is not None:
            self.schlafen(self.letzte_bedienung + KLICKABSTAND_S - time.monotonic())
        self.pruefe_abbruch()
        self.pult.sende(signal_name, **felder)
        self.letzte_bedienung = time.monotonic()

    def sw_klick(self, a):
        """SW<x>KLICK und MSW<x>KLICK (0.97-019): Abstand zur letzten Bedienung einhalten (SW_KLICKABSTAND_S, 80 ms), den Text senden und auf die Quittung warten.
        ok false oder keine Quittung: Fehler, das Script endet. Kein Lesen vom Schreibwerk, keine Zeichenpruefung (Besprechung 066)."""
        h = self.zeig(a.orig)
        self.verbinden()
        if self.letzte_bedienung is not None:
            self.schlafen(self.letzte_bedienung + SW_KLICKABSTAND_S - time.monotonic())
        self.pruefe_abbruch()
        t0 = time.monotonic()
        q = self.pult.sw_tippen(a.sw, a.text, SW_QUITTUNG_MAX_S, self.abbruch)
        self.letzte_bedienung = time.monotonic()
        if not q.get('ok'):
            grund = q.get('grund')
            self.ersetze(h, formatiere(a.orig, '-> nicht getippt (%s)' % grund))
            raise Fehler({'kein_sw': 'GRAFIK kennt das Schreibwerk SW%d nicht (zurzeit gibt es nur SW1)' % a.sw,
                          'nicht_k0_sw': 'der Rechner liest die Tastatur des Schreibwerks nur bei K0 und Wippe SW (K0 und SW waehlen, nicht K1 bis K3)',
                          'angehalten': 'der Rechner steht im Halt ohne Eingabebefehl (Taste H): der Text kann nicht ankommen',
                          'kanal_gewechselt': 'der Kanal wurde waehrend des Tippens gewechselt, der Rest des Textes ging verloren'}.get(
                grund, 'der Text kam nicht an (Grund: %s)' % grund))
        self.ersetze(h, formatiere(a.orig, '-> getippt nach %d ms' % ((self.letzte_bedienung - t0) * 1000.0)))

    def lies(self, key):
        """Wert einer Abfrage. HWCHECK wird beim Pult erfragt (mit dem Klickabstand nach der letzten Bedienung), alles andere ist gespiegelt."""
        self.verbinden()
        if key[0] != 'HWCHECK':
            return self.pult.wert(key)
        if self.letzte_bedienung is not None:
            self.schlafen(self.letzte_bedienung + KLICKABSTAND_S - time.monotonic())
        self.pruefe_abbruch()
        return self.pult.frage_hwcheck().get(key[1].lower()) or 'UNBEKANNT'

    # ---- Shell
    def ausfuehren(self, a):
        cmd = a.cmd
        if GRAFIK_KENNUNG in cmd.lower():
            pids = grafik_laeuft()
            if pids:
                raise Fehler('GRAFIK läuft bereits (PID %s), Script beendet' % ', '.join(pids))
            if pids is None:
                self.zeig('Hinweis: ob GRAFIK läuft, ist nicht prüfbar')
            if self.verbunden or self.pult.getrennt:      # zweiter GRAFIK-Start im selben Script: neue Verbindung (die alte gehoerte zum beendeten GRAFIK)
                self.pult.schliessen()
                hw = self.pult.hw_gewuenscht
                self.pult = Pult(self.args.port)
                self.pult.hw_gewuenscht = hw
                self.verbunden = False
            self.starte_grafik(a.cmd_sys)
            self.zeig(a.orig, '-> gestartet')
            return
        h = self.zeig(a.orig)
        rc, ausgabe = self.shell_warten(a.cmd_sys)
        if rc != 0:
            letzte = [z for z in ausgabe.splitlines() if z.strip()][-3:]
            raise Fehler('Kommando endete mit Rückkehrcode %s: %s%s' % (rc, kuerze(cmd, 150), ''.join('\n  ' + z for z in letzte)))

    def starte_grafik(self, cmd):
        """F1: abgeloest starten (eigene Sitzung bzw. Prozessgruppe, laeuft nach dem Ende des Commanders weiter), ohne Warten."""
        try:
            f = open(AUSGABEDATEI, 'wb')
        except OSError as e:
            raise Fehler('grafik_ausgabe.txt lässt sich nicht öffnen: %s' % e)
        kw = dict(shell=True, stdin=subprocess.DEVNULL, stdout=f, stderr=subprocess.STDOUT, close_fds=True,
                  env=dict(os.environ, PYTHONUNBUFFERED='1'))
        if os.name == 'nt':
            kw['creationflags'] = getattr(subprocess, 'DETACHED_PROCESS', 0x8) | getattr(subprocess, 'CREATE_NEW_PROCESS_GROUP', 0x200)
        else:
            kw['start_new_session'] = True
        try:
            self.grafik = subprocess.Popen(cmd, **kw)
        except OSError as e:
            raise Fehler('GRAFIK lässt sich nicht starten: %s' % e)
        finally:
            f.close()

    def shell_warten(self, cmd, cwd=None):
        kw = dict(shell=True, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, cwd=cwd)
        if os.name != 'nt':
            kw['start_new_session'] = True
        try:
            p = subprocess.Popen(cmd, **kw)
        except OSError as e:
            raise Fehler('Kommando lässt sich nicht starten: %s' % e)
        while True:
            try:
                ausg, _ = p.communicate(timeout=0.05)
                return p.returncode, ausg.decode('utf-8', 'replace')
            except subprocess.TimeoutExpired:
                if self.abbruch.is_set():
                    try:
                        if os.name == 'nt':
                            p.kill()
                        else:
                            os.killpg(p.pid, signal.SIGTERM)
                    except OSError:
                        pass
                    p.communicate()
                    raise Abbruch()

    # ---- Stanzer-Datei (STANZER:VERWERFEN, STANZER:KORB): reine Dateioperation, kein Port
    def stanzer(self, a):
        """VERWERFEN loescht <ordner>/stanzer.ls (fehlt sie: still, wie rm -f); KORB legt sie nach <ordner>/STANZERKORB (Name Zeitstempel oder
        vorgegeben, ein vorgegebener Name ueberschreibt; fehlt die Datei: Hinweis in der Zeile, kein Abbruch). GRAFIK haelt die Datei nicht
        offen (es haengt bei jedem Zeichen neu an): das naechste Zeichen beginnt eine neue Datei. Ein Fehler der Dateioperation bricht ab."""
        ordner = os.path.abspath(os.path.expanduser(a.ordner))
        pfad = os.path.join(ordner, STANZER_DATEI)
        da = os.path.isfile(pfad)
        if a.was == 'VERWERFEN':
            if not da:
                self.zeig(a.orig)
                return
            try:
                os.remove(pfad)
            except OSError as e:
                raise Fehler('STANZER:VERWERFEN: %s lässt sich nicht löschen: %s' % (pfad, e))
            self.zeig(a.orig, '-> verworfen')
            return
        if not da:
            self.zeig(a.orig, '-> keine Stanzer-Datei')
            return
        korb = os.path.join(ordner, STANZERKORB)
        try:
            os.makedirs(korb, exist_ok=True)
            if a.name is not None:
                name = a.name                                   # vorgegebener Name: ueberschreiben (wie beim LOCHSTREIFENKORB)
            else:
                stempel = time.strftime('%Y%m%d_%H%M%S')
                name, n = stempel + '.ls', 0
                while os.path.exists(os.path.join(korb, name)):  # gleicher Zeitstempel: Ziffer anhaengen
                    n += 1
                    name = '%s_%d.ls' % (stempel, n)
            os.replace(pfad, os.path.join(korb, name))
        except OSError as e:
            raise Fehler('STANZER:KORB: %s lässt sich nicht nach %s legen: %s' % (pfad, korb, e))
        self.zeig(a.orig, '-> %s/%s' % (STANZERKORB, name))

    # ---- Lochstreifen des Lesers (LESER:KORB) und das selbsttaetige Raeumen der Geraete: reine Dateioperationen, kein Port
    def leser(self, a):
        """Legt alle Lochstreifen aus dem Leserordner nach <ordner>/LOCHSTREIFENKORB (Regel des Lesers: gleichnamige Datei im Korb wird ueberschrieben).
        Fehlt der Ordner oder darin jeder Streifen: Hinweis in der Zeile, kein Abbruch, kein Korb. Ein Fehler der Dateioperation bricht ab."""
        try:
            namen = leser_in_den_korb(a.ordner)
        except OSError as e:
            raise Fehler('LESER:KORB: %s lässt sich nicht nach %s legen: %s' % (a.ordner, LESERKORB, e))
        if not namen:
            self.zeig(a.orig, '-> kein Lochstreifen')
            return
        self.zeig(a.orig, '-> %s in %s' % ('1 Lochstreifen' if len(namen) == 1 else '%d Lochstreifen' % len(namen), LESERKORB))

    def raeume_geraete(self, defs, scriptstart):
        """Beschreibung 3.6: Scriptstart: jeden benutzten Leser leeren (Lochstreifen in den LOCHSTREIFENKORB) und jeden benutzten Stanzer in den STANZERKORB;
        Scriptende: nur die Stanzer. Benutzt = Parameter <LESER1>, <LESER2>, <STANZER>, <STANZER1> im Script. Still, wenn nichts zu tun ist. Das Schreibwerk
        wird nie selbsttaetig geraeumt (PAPIER:KORB nur nach Aufgabenstellung)."""
        wann = 'Scriptstart' if scriptstart else 'Scriptende'
        if scriptstart:
            for n in GERAETE_LESER:
                if n in defs:
                    o = os.path.abspath(os.path.expanduser(defs[n]))
                    if os.path.isdir(o) and any(not x.startswith('.') and x != LESERKORB and os.path.isfile(os.path.join(o, x)) for x in os.listdir(o)):
                        self.leser(Anw(0, '%s: LESER:KORB %s' % (wann, defs[n]), 'LESER', ordner=defs[n]))
        for n in GERAETE_STANZER:
            if n in defs and os.path.isfile(os.path.join(os.path.abspath(os.path.expanduser(defs[n])), STANZER_DATEI)):
                self.stanzer(Anw(0, '%s: STANZER:KORB %s' % (wann, defs[n]), 'STANZER', was='KORB', ordner=defs[n], name=None))

    # ---- Papierdateien des Schreibwerks (PAPIER:KORB): reine Dateioperation, kein Port
    def papier(self, a):
        """Legt alle Papierdateien SW<n>-ENDLOSPAPIER_*.txt aus <ordner> nach <ordner>/PAPIERKORB (Name bleibt; gibt es ihn dort schon, wird _2, _3 ...
        vor .txt angehaengt, nie ueberschrieben). <ordner> ist der Ordner des Schreibwerks (SW1, SW2 ...): der Korb haengt am Schreibwerk. Fehlt
        der Ordner oder darin jede Papierdatei: Hinweis in der Zeile, kein Abbruch, kein Korb. Ein Fehler der Dateioperation bricht ab."""
        ordner = os.path.abspath(os.path.expanduser(a.ordner))
        try:
            namen = sorted(n for n in os.listdir(ordner)
                           if fnmatch.fnmatchcase(n, PAPIER_MUSTER) and os.path.isfile(os.path.join(ordner, n)))
        except FileNotFoundError:
            namen = []
        except OSError as e:
            raise Fehler('PAPIER:KORB: %s lässt sich nicht lesen: %s' % (ordner, e))
        if not namen:
            self.zeig(a.orig, '-> keine Papierdatei')
            return
        korb = os.path.join(ordner, PAPIERKORB)
        aktuell = korb
        try:
            os.makedirs(korb, exist_ok=True)
            for n in namen:
                aktuell = n
                stamm, endung = os.path.splitext(n)
                ziel, k = n, 1
                while os.path.exists(os.path.join(korb, ziel)):
                    k += 1
                    ziel = '%s_%d%s' % (stamm, k, endung)
                os.replace(os.path.join(ordner, n), os.path.join(korb, ziel))
        except OSError as e:
            raise Fehler('PAPIER:KORB: %s lässt sich nicht nach %s legen: %s' % (aktuell, korb, e))
        self.zeig(a.orig, '-> %s in %s' % ('1 Datei' if len(namen) == 1 else '%d Dateien' % len(namen), PAPIERKORB))

    # ---- WARTENBIS
    def wartenbis(self, a):
        self.verbinden()
        text = 'wartet auf ' + a.orig.split(':', 1)[1].strip()
        h = self.zeig(text)
        pult, t0 = self.pult, time.monotonic()
        while True:
            self.pruefe_abbruch()
            with pult.cv:
                if pult.getrennt:
                    raise Fehler('Verbindung zum Pult beendet (GRAFIK beendet?)')
                ok = pult.werte.get(a.key, 'UNBEKANNT') == a.soll
                if ok and a.weile:
                    seit = pult.seit.get(a.key)
                    ok = seit is not None and (pult.jetzt_pult() - seit) * 1000.0 >= a.weile
                if not ok:
                    pult.cv.wait(ABFRAGETAKT_S)          # Abfragetakt 5 ms; der Commander sendet dabei nichts
            ms = (time.monotonic() - t0) * 1000.0
            if ok:
                erg = '-> erfüllt nach %d ms' % ms
                break
            if a.max is not None and ms >= a.max:
                erg = '-> Zeit abgelaufen nach %d ms' % ms
                break
        self.ersetze(h, formatiere(text.replace('wartet auf ', '', 1), erg))

    def pause(self, a):
        """PAUSE: Text (falls vorhanden) hell wie PRINT, dann warten, bis im Terminal eine Taste gedrueckt wird (0.97-005)."""
        if a.text:
            self.drucke(a.text)
        text = 'PAUSE: weiter mit einer Taste im Terminal'
        h = self.zeig(text)
        t0 = time.monotonic()
        taste = TerminalTaste()
        try:
            taste.beginnen()
            while not taste.gedrueckt(0.05):             # alle 50 ms nachsehen, ob abgebrochen wurde (Strg+C, Fenster geschlossen)
                self.pruefe_abbruch()
        finally:
            taste.beenden()
        self.ersetze(h, formatiere('PAUSE', '-> Taste nach %d ms' % ((time.monotonic() - t0) * 1000.0)))

    # ---- Anweisungen
    def anw(self, a):
        k = a.art
        if k == 'WARTEN':
            self.zeig(a.orig)
            self.schlafen(a.ms / 1000.0)
        elif k == 'AUSF':
            self.ausfuehren(a)
        elif k == 'ZUW':
            self.vars[a.var] = w = self.lies(a.key)
            self.zeig(a.orig, '-> ' + w)
        elif k == 'DATEI':
            bc_datei.fuehre_aus(self, a, Fehler)
        elif k == 'TROMMEL':                 # 0.97-014: Zellen der Trommeldatei setzen oder pruefen (bc_trommel)
            bc_trommel.fuehre_aus(self, a, Fehler)
        elif k == 'IF':
            if self.vars.get(a.var) == a.soll:
                self.anw(a.inner)
            else:
                self.zeig(a.orig, '-> übersprungen')
        elif k == 'WARTENBIS':
            self.wartenbis(a)
        elif k == 'KLICK':
            self.zeig(a.orig)
            self.bedienung('klicken', element=a.element)
        elif k == 'MKLICK':                  # jedes Zeichen ein Klick; bedienung() haelt den Klickabstand ein (9.11, F8)
            self.zeig(a.orig)
            if a.zeichen.startswith('1') and a.zeichen.endswith('.'):     # 0.97-020: Sofortbefehl, vielleicht ein Programmstart: Messung scharf
                self.verbinden()
                self.pult.bei_messung = self.messung_zeigen
                self.pult.sende('messung_scharf')
            for e in a.elemente:
                self.bedienung('klicken', element=e)
        elif k == 'MESSUNG':                 # 0.97-021: ausdruecklich scharf, ohne Frist
            self.zeig(a.orig)
            self.verbinden()
            self.pult.bei_messung = self.messung_zeigen
            self.pult.sende('messung_scharf', ohne_frist=True)
        elif k == 'SWKLICK':                 # 0.97-019: SW<x>KLICK und MSW<x>KLICK
            self.sw_klick(a)
        elif k == 'DRUECKEN':
            self.zeig(a.orig)
            self.bedienung('druecken', element='M')
        elif k == 'LOSLASSEN':
            self.zeig(a.orig)
            self.bedienung('loslassen', element='M')
        elif k == 'NETZ':
            self.zeig(a.orig)
            self.bedienung('netz_schalten', ein=a.ein)
        elif k == 'ABBRUCH':                 # = IF:$<var>=<zustand> PRINT:ABBRUCH: <text> und IF:$<var>=<zustand> EXIT:16
            if self.vars.get(a.var) == a.soll:
                self.zeig(a.orig)
                self.drucke('ABBRUCH: ' + a.text)
                raise Ende(RC_FEHLER)
            self.zeig(a.orig, '-> kein Abbruch')
        elif k == 'STANZER':
            self.stanzer(a)
        elif k == 'LESER':
            self.leser(a)
        elif k == 'PAPIER':
            self.papier(a)
        elif k == 'BAND':                    # 0.97-013: Lochstreifen bauen (bc_werkzeug)
            bc_werkzeug.fuehre_aus(self, a, Fehler)
        elif k == 'PRINT':
            self.drucke(a.text)
        elif k == 'PAUSE':
            self.pause(a)
        elif k == 'LOG':
            self.log_ein(a)
        elif k == 'NOLOG':
            self.log_aus(a)
        elif k == 'EXIT':
            self.zeig(a.orig)
            raise Ende(a.rc)

    def starte(self):
        rc = RC_FEHLER
        defs = None
        try:
            try:
                with open(self.args.script, 'rb') as f:
                    text = f.read().decode('utf-8')
            except (OSError, UnicodeDecodeError) as e:
                raise Fehler('Script nicht lesbar: %s: %s' % (self.args.script, e))
            basis = os.path.dirname(os.path.abspath(self.args.script))
            prog, fehler = vorab(text, basis)
            if fehler:
                for nr, t in fehler[:40]:
                    self.melde_fehler('Zeile %d: %s' % (nr, t))
                raise Fehler('Vorabprüfung: %d Fehler, nichts ausgeführt' % len(fehler))
            self.zeig('Script %s, %d Anweisungen' % (os.path.basename(self.args.script), len(prog)))
            rc = 0
            defs = lies_definitionen(text, basis)
            self.raeume_geraete(defs, True)  # Leser leeren, alte Stanzer-Datei weg (Beschreibung 3.6)
            self.pult.hw_gewuenscht = any(a.art == 'ZUW' and a.key[0] == 'HWCHECK' for a in prog)
            for a in prog:
                self.pruefe_abbruch()
                self.anw(a)
        except Ende as e:
            rc = e.rc
            if e.text:
                self.melde_fehler(e.text)
        except Exception as e:               # Fehler im Commander selbst: nie stillschweigend
            rc = RC_FEHLER
            self.melde_fehler('Interner Fehler: %s: %s' % (type(e).__name__, e))
        if defs is not None:                 # Scriptende: der Stanzer in den Korb (Beschreibung 3.6); ein Fehler hier aendert nur den Rueckkehrcode
            try:
                self.raeume_geraete(defs, False)
            except Ende as e:
                if e.text:
                    self.melde_fehler(e.text)
                rc = rc or e.rc
        self.pult.schliessen()               # Verbinden und Trennen aendern am Pult nichts (9.1); GRAFIK laeuft weiter
        self.zeig('Ende, Rückkehrcode %d' % rc)
        self.log_zu()
        self.fertig = True
        self.anzeige.ende(rc, self.args.nachlauf)
        return rc


# ---------------------------------------------------------------- Aufruf
def lies_aufruf(argv):
    ap = argparse.ArgumentParser(prog='bedien_commander', description='C 8205 Bedien-Commander: bedient das GRAFIK-Pult ueber den Pult-Port nach einem Commander-Script.')
    ap.add_argument('script', help='Commander-Script (Endung .commander)')
    ap.add_argument('--port', type=int, default=PORT_STANDARD, metavar='NNNN', help='Pult-Port (Standard %d)' % PORT_STANDARD)
    ap.add_argument('--ohne-fenster', action='store_true', help='Anzeige in der Konsole statt im Fenster')
    ap.add_argument('--nur-pruefen', action='store_true', help='nur die Vorabpruefung des Scripts, nichts ausfuehren (Rueckgabecode 0 oder 16)')
    ap.add_argument('--nachlauf', type=float, default=5.0, metavar='SEK', help='so lange bleibt das Fenster nach einem Ende mit Rueckkehrcode 0 offen (Standard 5; 0 = sofort zu); nach einem Fehler schliesst es nie selbst')
    ap.add_argument('--system', choices=('linux', 'windows'), default=None, help='Zielsystem der AUSFUEHREN-Kommandos (Standard: das System, auf dem der Commander laeuft); die Scripte sind in Linux-Syntax, unter windows werden sie uebersetzt; mit --nur-pruefen prueft das die Uebersetzbarkeit')
    ap.add_argument('--version', action='version', version='Bedien-Commander ' + VERSION_COMMANDER)
    args = ap.parse_args(argv)
    if not 1 <= args.port <= 65535:
        ap.error('--port: 1 bis 65535 erwartet')
    return args


def main(argv=None):
    for strom in (sys.stdout, sys.stderr):
        try:
            strom.reconfigure(encoding='utf-8', errors='replace')
        except (AttributeError, ValueError):
            pass
    args = lies_aufruf(sys.argv[1:] if argv is None else argv)
    global ZIELSYSTEM
    if args.system:
        ZIELSYSTEM = args.system
    if args.nur_pruefen:
        try:
            with open(args.script, 'rb') as f:
                prog, fehler = vorab(f.read().decode('utf-8'), os.path.dirname(os.path.abspath(args.script)))
        except (OSError, UnicodeDecodeError) as e:
            print('FEHLER: Script nicht lesbar: %s' % e, file=sys.stderr)
            return RC_FEHLER
        for nr, t in fehler:
            print('FEHLER Zeile %d: %s' % (nr, t), file=sys.stderr)
        print('Vorabprüfung: %d Anweisungen, %d Fehler' % (len(prog), len(fehler)))
        return RC_FEHLER if fehler else 0
    anzeige = None
    if not args.ohne_fenster:
        try:
            anzeige = FensterAnzeige('Bedien-Commander - ' + os.path.basename(args.script))
        except Exception as e:               # kein tkinter oder kein Display: Konsole (F7)
            print('Hinweis: kein Anzeigefenster (%s), Anzeige in der Konsole' % e, file=sys.stderr)
            anzeige = None
    if anzeige is None:
        anzeige = KonsoleAnzeige()
    ablauf = Ablauf(args, anzeige)
    signal.signal(signal.SIGINT, lambda *a: ablauf.abbruch.set())
    if not anzeige.fenster:
        return ablauf.starte()
    ergebnis = []
    t = threading.Thread(target=lambda: ergebnis.append(ablauf.starte()), name='commander-script', daemon=True)
    t.start()
    anzeige.schleife(ablauf.abbruch)
    t.join(5.0)
    if not ablauf.fertig or not ergebnis:    # Fenster vor dem Ende des Scripts geschlossen
        return RC_FEHLER
    return ergebnis[0]


if __name__ == '__main__':
    sys.exit(main())
