#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
c8205_grafik.py - Treiber des Modus GRAFIK: Stufe 1 "Kern und Trommel", Stufe 2 "Pult-Fenster" und Stufe 3 "SW-Fenster" (ohne Ton des Schreibwerks).

Aufgaben (GRAFIK_Beschreibung §11 (alt: Dok. 04 Abschnitt 6), Stufe 1):
  * Rechner: Knotenautomat des C 8205 fuer den Dauerbetrieb am Pult. exec_node (ab G4-017 mit Plantabelle wie in lauf()) und run_e sind KOPIEN der verschachtelten
    Funktionen aus lauf() in c8205_interp.py (Entscheidung Punkt 18: erst kopieren, nach bestandenen Tests herausloesen);
    jede Aenderung am Knotenablauf ist in beiden Fassungen nachzuziehen. Die Pult-Tastenlogik (H, G, M, E, R, ST, Ue, SW, BS, SP,
    K0..K3) ist die Logik von tastenfolge(), aber mit dauerhaftem Zustand und je Taste einzeln aufrufbar.
    E ist getrennt in Niederdruecken (Token 'E+': Phase IV und I, Halt vor Phase II = Knoten 8) und Loslassen (Token 'E-': Phase II
    und III, Halt vor Knoten 19), wie im Handbuch (G2-012). Das Token 'E' ist der kurze Anschlag (E+ und sofort E-, wie 'M' = M+ und M-)
    und gleich dem bisherigen Einzelschritt; der Knotenablauf ist dabei unveraendert, nur an Knoten 8 geteilt (run_e_nieder/run_e_los).
  * Trommel: grafik_trommel.GrafikTrommel (C-Modul, echte Wartezeiten). Die rechnerische Wartezeitschleife der Knoten 040/041
    bleibt bestehen (GRAFIK_Beschreibung §11 (alt: Dok. 04, Punkt 13)); die echte Trommel liefert die Daten und die Echtzeit.
  * K0-Eingabe: grafik_k0.K0Warteschlange (T vom Pult, SW vom SW-Fenster).
  * Schreibwerk-Ausgabe: SwSenke (die Fenster der spaeteren Stufen haengen sich dort an; kein Terminal, kein Echo).
  * Gleichwertigkeit mit TEST (GRAFIK_Beschreibung §1 (alt: Dok. 00, Abschnitt 3.6)): gleiche Ergebnisse bei gleichem Programm; ausgenommen die Zeiten.
    Prueffweg: testscripte/grafik_gleichwertigkeit.py.

GRAFIK-Standardannahmen dieser Stufe (vom Projektinhaber am 21.10.2026 bestaetigt, GRAFIK_Beschreibung §10.5, OP-13: "alle ja"):
  (1) Nach einem Halt (m.halted) bleibt der Rechner stehen; die Tasten H und R heben diesen Zustand auf (GRAFIK_Beschreibung §3.6 (alt: Dok. 01 Abschnitt 1.8 Nr. 23)).
  (2) H waehrend des Laufs wirkt an der Befehlsgrenze (Knoten 2), im Eingabe-Halt sofort; R setzt danach den Befehl fort.
  (3) Kanal-/Schalterwechsel waehrend des Laufs wirken an der Befehlsgrenze bzw. im Eingabe-Halt (Wiederaufsetzen des Eingabebefehls).
"""
import argparse
import os
import sys
import threading
import time

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'grafik-interpreter-module'))     # die grafik_*-Module
import c8205_interp as I

# G4-014: Endlosschleifen-Schutz in GRAFIK als Rechenzeit statt fester Knotenzahl. Annahme: 1000 Knoten = 1 ms (Wert von Claude bestimmt,
# Auftrag des Inhabers), Grenze 18 000 000 ms (5 Stunden) je lauf(); das sind 18 000 000 000 Knoten. Der Schalter --max-knoten gilt nur in TEST.
KNOTEN_JE_MS = 1000
MAX_ZEIT_MS = 18_000_000   # 5 Stunden
MAX_KNOTEN_GRAFIK = KNOTEN_JE_MS * MAX_ZEIT_MS
from c8205_interp import (AusgabeHaltOhneGeraet, MASK12, MASK33, KonfigFehler, LaufFehler, Stub, octs, sektor, eintritt_br, FUNCS, Machine)
from grafik_trommel import GrafikTrommel, GrafikAbbruch
from grafik_k0 import K0Warteschlange
from grafik_geraete import GrafikLeser, GrafikStanzer, pruefe_verschieden
from grafik_debuglog import log
from grafik_papier import SwPapier
from grafik_haltzeit import HaltZeit, FEHLER, EA, SCHRITT, SCHRITT_ENDE

VERSION_GRAFIK = 'G4-039'      # G4-039 (12.12.2026): unter Windows mit winmm bleibt die Anzeige im SW-Fenster um C8205_SW_ANZEIGE_MS (Standard 80 ms) hinter der Ausgabe, damit Zeichen und Klang zusammenfallen (Befund des Inhabers: Toene nicht synchron zur SW-Ausgabe); Knotenablauf unveraendert. G4-038 (08.12.2026, Aufgabe 066): Text am Schreibwerk SW1 vom Bedien-Commander (Signal sw_tippen, Quittung sw_getippt, grafik_pultport.py PP-005): mit Fenster ueber die SwEingabe des SW-Fensters (sw_fenster.takt_haken), mit --VIRTUELLPULT ueber eine SwEingabe ohne Fenster (Echo und Ruecktaste in die Papierdatei); Knotenablauf unveraendert. G4-037 (08.12.2026, Aufgabe 025): (A) Papierdatei SW1-ENDLOSPAPIER_<JJJJMMTT>-<HHMMSS>.txt im Papierkorb virtuelle_Geraete/SW1/PAPIERKORB in jedem Lauf, auch ohne Fenster (grafik_papier.py GP-001; mit Fenster legt das Oeffnen des SW-Fensters sie an); (B) Schalter --VIRTUELLPULT[=NNNN]: GRAFIK ohne Tk mit Pult-Logik und Pult-Port, Pruefungen mit Rueckgabecode 16, Treiber virtuell_betrieb (grafik_virtuellpult.py VP-001); ohne --VIRTUELLPULT bleibt der Lauf bis auf die Papierdatei wie G4-036, Knotenablauf unveraendert. G4-036 (08.12.2026): nur Kommentar bei --PULTPORT (Verweis auf die Commander-Beschreibung 11.6). G4-035 (07.12.2026): Befehlsprotokoll meldet PULTTASTE auch im Betrieb mit Pult-Fenster und --PULTPORT (pult_taste im thread_modus lief am Haken vorbei); Knotenablauf unveraendert. G4-034 (07.12.2026): Befehlsprotokoll mit Ereigniszeilen (grafik_befehlslog.py BL-002): Pult-Tasten, K0 annehmen/uebernommen, Stanzer als '#'-Zeilen zwischen den Befehlen (Fehlersuche mt-0001); nur mit --befehlsprotokoll, Knotenablauf unveraendert. G4-033 (07.12.2026): Befehlsprotokoll, Schalter --befehlsprotokoll [DATEI] und --befehle-max (grafik_befehlslog.py BL-001): je abgearbeitetem Befehl eine Zeile 'BZ: Maschinenwort' (11 Oktalziffern in 4 + 4 + 3 wie im HW-Check); haengt nur an exec_node (Anweisung 005), Knotenablauf unveraendert. G4-032 (04.12.2026): Pult-Port wird erst nach dem Start des Mischers geoeffnet (Netz-Ein per Port hatte stummen Hochlauf, weil ton.mischer noch None war); Knotenablauf unveraendert. G4-031 (04.12.2026): Signalschnittstelle fuer den Bedien-Commander, Schalter --PULTPORT[=NNNN] (Standard 8205; grafik_pultport.py PP-001; Haken lauf_beginnt, lauf_endet, ea_halt, ea_weiter, schritt_ende im Rechner nur an Uebergaengen; ohne Schalter unveraendert, Knotenablauf unveraendert). G4-030 (24.11.2026): Schalter --NETZ-EIN klickt im Pult-Fenster automatisch auf den Netzschalter (Schluesselschalter), danach laeuft alles grafisch normal (nur c8205_grafik.py, pult_betrieb). G4-029 (18.11.2026): Netz-Aus schiebt alle Lochstreifen, die noch in den Lesern sind, in den LOCHSTREIFENKORB (leser_in_den_korb). G4-028 (18.11.2026): HW-Check zeigt den AC bei BR=Ladebefehl (211) richtig (Stand NACH dem Befehl): ac_vorschau/hw_stand/hw_befehlsgrenze (HW-009, HW-010) stehen jetzt in DIESER Datei (c8205_grafik.py im Projektstamm; vorher nur in einer Kopie unter grafik-interpreter-module/, die der Start nie lud, Titel 'c8205_grafik.py zu alt'); Knotenablauf unveraendert; G4-027 (Stand davor); G4-026 (08.11.2026): ohne Pult-Fenster (--ohne-fenster, --entwickler-tasten, --entwickler-k0) Netz-Ein automatisch am Anfang, Netz-Aus automatisch nach 15 s ohne Befehlsgrenze (NetzAutoAus; kein neuer Schalter; Rueckgabecode dann 0 statt 8); G4-025 (08.11.2026): abschaltbare Taktmitschrift --taktprotokoll DATEI [--takt-max N] (grafik_takt.py TP-001, grafik_trommel.py G5-002; nur --trommelzeit echt/schnell; ohne Schalter Verhalten unveraendert; Knotenablauf unveraendert, daher kein Nachziehen in c8205_interp.py); G4-024 (07.11.2026): Leserton je Lesertyp (--LS-LESER-TYP=FS751 spielt ton/sw_toene/ls_fs751_*.wav, grafik_geraeteton.py G4-007); G4-023 (30.10.2026): Tasten im Halt (H) ohne aktiven 011: nur Klang, nichts gepuffert, vorgepufferte verfallen (grafik_sw.py G4-011); G4-022 (30.10.2026): Schalter --LS-LESER-TYP=303|FS751 (Lesetempo 130 bzw. 750 Zeichen/s, beide Leser; Ton ab G4-024 je Typ; grafik_geraeteton.py G4-006); G4-021 (29.10.2026): Vorzustand des SW nach dem Einschalten ist KB (grafik_sw.py G4-010, Festlegung des Projektinhabers); G4-020 (28.10.2026): Hilfetext --C8205Z: Anwahl 5d00 030 waehlt ZT d (0..3); G4-019 (27.10.2026): G stellt den Kanal der eingerasteten Kanaltaste ein (nicht immer K0; Rechner.kanaltaste); G4-018 (27.10.2026): Tastengeraeusche des Pults (grafik_pultton.py G4-001, ton/pult_toene/, Gruppe Pult von --TON), kein Loslass-Ton; G4-017 (27.10.2026): Tempo, Knotengraph beim Start in eine Tabelle uebersetzt (Rechner._baue_plan; exec_node fuer Normalknoten ohne Neuaufloesung, Sonderfaelle in exec_node_lang, Ausgabe-Halt in _ausgabe_halt), Verhalten unveraendert; G4-016 (26.10.2026): R nach H im Eingabe-Halt und anschliessenden E-Schritten setzt nicht mehr im alten Eingabeknoten fort, sondern beim aufgestellten BR (lauf(): wiederaufnahme nur ohne aufgestellten BR); G4-015 (26.10.2026): Grenze 18 000 000 ms = 5 Stunden = 18 000 000 000 Knoten (Auftrag: GRAFIK muss 5 Stunden am Stueck laufen); G4-014 (26.10.2026): Knotenlimit zeitbezogen (KNOTEN_JE_MS = 1000 Knoten je ms, Grenze MAX_ZEIT_MS = 1 000 000 ms = 1 000 000 000 Knoten je lauf()); G4-013 (25.10.2026): Schalter --C8205Z (Zusatztrommeln des C 8205Z ueber das C-Modul zt_modul, grafik_zt.py); G4-012 (23.10.2026): nur Hilfetext von --trommelzeit (kein 'Entwurf' mehr; Inhalt wie G4-011); G4-011 (22.10.2026): Selektor SW laesst die Schreibwerkzeit still weiterlaufen (Schreibwerk G4-004); G4-010 (22.10.2026): Schreibwerk laeuft asynchron (G4-003), Warten auf das beschaeftigte Schreibwerk = E/A-Halt; G4-009 (22.10.2026): virtuelle Trommelzeit (--trommelzeit); G4-008 G4-008 (22.10.2026): Leserton nach dem Benutzen des Lesers (LeserTon G4-005: Einzelton, Dauerton, Aus nach LS_AUS_S); G4-007 (21.10.2026): nur Kopfkommentar, Standardannahmen (1) bis (3) als bestaetigt vermerkt (OP-13), kein Verhalten geaendert; G4-006 (21.10.2026): OP-20 (E nach Abbruch des E-Schritts im Eingabe-Halt wieder wirksam); G4-005: OP-10, OP-11 (AR-Lampen bei E+, G bei gehaltenem E); G4-004: Haltzeit im Einzelschritt (HZ-004)
SPUR_STANDARD = 'c8205_pult_klickspur.txt'
RC_OK, RC_ABBRUCH, RC_START = 0, 8, 16


_K_KON, _K_KON63, _K_PHA, _K_PHA4, _K_ANW, _K_TST = range(6)     # Arten der Knoten im Plan (Rechner._baue_plan)


class Wiederaufsetzen(Exception):
    """Ein Pult-Ereignis hat waehrend eines Eingabe-Halts den Kanal oder Schalter geaendert: der Befehl wird neu ausgefuehrt."""


class HUnterbrechung(Exception):
    """Die Taste H wurde im Eingabe-Halt gedrueckt: der Lauf endet, der Befehl wird nach R neu ausgefuehrt."""


class PultTaste(str):
    """Taste, die vom Pult-Fenster kommt: vor der Ausfuehrung wird (wie am Anfang von tastenfolge()) entschieden, ob eine neue Tastenfolge beginnt."""


_OHNE_NEUE_FOLGE = ('M-', 'E-', 'SW=0', 'SW=1', 'SP+', 'SP-', 'BS+', 'BS-')

# OP-11: Halt wegen Ueberlauf (ANWEISUNG-046) -> der davor liegende Pruefknoten (ANWEISUNG-020) laut Knotengraph
_UEBERLAUF_HALT = {30: 28, 46: 44, 58: 55, 66: 65, 81: 80}


def _selektor_mit_zeit():
    import grafik_schreibwerk
    return grafik_schreibwerk.SELEKTOR_MIT_ZEIT


class SwSenke:
    """Ziel der Schreibwerk-Ausgabe (K2). Ersetzt m.sw_datei: a017 -> sw_schreibe() -> senke.schreibe(s) und kehrt zurueck, es
    gibt also weder Terminal- noch Dateiausgabe. Das SW-Fenster (Stufe 3) meldet sich mit hoere() an.
    unterdruecken (Selektor SW, GRAFIK_Beschreibung §3.6 (alt: Dok. 01 Abschnitt 1.8 Nr. 17)): neuer Text wird nicht ausgegeben und nicht nachgeholt; es gibt
    dann weder Klang noch Schreibwerkzeit (Stufe 4, S4-07, O4-10). Der Selektor SW wirkt nur auf die Ausgabe.
    schreibwerk (Stufe 4, grafik_schreibwerk.Schreibwerk): Klang und Schreibwerkzeit je ausgegebenem Zeichen (S4-17); der Text
    erscheint zu Beginn der Schreibwerkzeit; seit G4-003 kehrt der Aufruf sofort zurueck, erst der naechste Ausgabebefehl wartet bei Bedarf (E/A-Halt). None = wie bisher (Pruefungen, TEST)."""

    def __init__(self, schreibwerk=None):
        self.text = []
        self.unterdruecken = False
        self.hoerer = []
        self.schreibwerk = schreibwerk
        self.bei_halt = None         # G4-010: E/A-Halt, wenn der Rechner auf das noch beschaeftigte Schreibwerk wartet (vom Rechner gesetzt)
        self.bei_weiter = None

    def schreibe(self, s):
        if self.unterdruecken:
            # G4-011: kein Text, kein Klang, aber das Schreibwerk laeuft still durch (Schreibwerkzeit), damit die Ausgabe beim Loesen des Selektors wieder
            # beginnt und nicht der ganze Rest eines Textes in Millisekunden verbraucht ist
            sw = self.schreibwerk
            if sw is not None and hasattr(sw, 'warte_bis_frei') and _selektor_mit_zeit():
                if hasattr(sw, 'bei_halt'):
                    sw.bei_halt, sw.bei_weiter = self.bei_halt, self.bei_weiter
                sw.ausgabe(s, stumm=True)
            return
        self.text.append(s)
        for h in list(self.hoerer):
            h(s)
        if self.schreibwerk is not None:
            if hasattr(self.schreibwerk, 'bei_halt'):
                self.schreibwerk.bei_halt, self.schreibwerk.bei_weiter = self.bei_halt, self.bei_weiter
            self.schreibwerk.ausgabe(s)

    def hoere(self, funktion):
        self.hoerer.append(funktion)

    def alles(self):
        return ''.join(self.text)


class HaltMaschine(Machine):
    """Machine mit Halt-Melder (HZ-001): jedes Setzen von halted von False auf True (Stopp, Ueberlauf, Eingabefehler, Fehler im Ablauf) meldet
    der HaltZeit einen Halt. Sonst unveraendert (c8205_interp.py bleibt unberuehrt). halt_art: vor dem Setzen von halted 'Fehler' eintragen,
    wenn der Halt kein Befehl des Programms ist (Geraete- oder Ablauffehler); sonst bestimmt HaltZeit die Art aus halt_grund."""

    @property
    def halted(self):
        return self.__dict__.get('_halted', False)

    @halted.setter
    def halted(self, wert):
        alt = self.__dict__.get('_halted', False)
        self.__dict__['_halted'] = bool(wert)
        if wert and not alt:
            art = self.__dict__.pop('halt_art', None)
            uhr = self.__dict__.get('haltuhr')
            if uhr is not None:
                uhr.halt(art)
        elif not wert:
            self.__dict__.pop('halt_art', None)


class Rechner:
    """Knotenautomat mit Pult-Tastenlogik. Zwei Betriebsweisen:
       pult_modus=True  : GRAFIK (Standardannahmen 1 bis 3 oben).
       pult_modus=False : Verhalten wie lauf()/tastenfolge() in TEST (fuer den Gleichwertigkeitstest)."""

    def __init__(self, graph, trommel, pult_modus=True, knotentest=False, max_knoten=MAX_KNOTEN_GRAFIK, k0=None):
        self.graph = graph
        self._plan = self._baue_plan(graph)   # Tempo (G4-017): Graph einmal in eine Tabelle uebersetzt, siehe exec_node
        self.trommel = trommel
        self._tick = getattr(trommel, 'tick', None)
        self.pult_modus = pult_modus
        self.knotentest = knotentest
        self.max_knoten = max_knoten
        self.m = HaltMaschine(trommel)
        self.haltuhr = HaltZeit()             # HZ-001: Zeit Start -> Halt und Halt -> Halt (Zeile Haltzeit im HW-Check-Fenster)
        self.haltuhr.grund_fn = lambda: self.m.halt_grund
        self.m.haltuhr = self.haltuhr
        self.zeilen = []                      # Knotenprotokoll (wie in TEST); im Dauerbetrieb nur mit knotentest gefuellt
        self.m.log = lambda s: self.zeilen.append(s)
        self.sw = SwSenke()
        self.m.sw_datei = self.sw
        I.SW_FENSTER = None                   # kein Echo der Eingaben (Entwurf 88), kein Terminal-Fenster
        self.m.k0 = k0 if k0 is not None else K0Warteschlange(self.m, aufruf_beim_warten=self._warte_hook)
        if hasattr(self.m.k0, 'aufruf_beim_warten') and self.m.k0.aufruf_beim_warten is None:
            self.m.k0.aufruf_beim_warten = self._warte_hook
        self.schnittstelle = None             # grafik_pultport.PultSchnittstelle (--PULTPORT) oder None: Haken nur an Uebergaengen, nie in der Knotenschleife
        self.m.k0.bei_halt, self.m.k0.bei_weiter = self._ea_halt, self._ea_weiter          # HZ-001: E/A-Halt im Eingabebefehl
        self.sw.bei_halt, self.sw.bei_weiter = self._ea_halt_aus, self._ea_weiter          # G4-010: E/A-Halt beim Warten auf das Schreibwerk
        # dauerhafter Zustand der Pult-Tastenlogik (in TEST: lokale Variablen von tastenfolge)
        self.or_basis = 0
        self.mhalt = False
        self.e_unter_m = 0
        self.e_gedrueckt = False              # Taste E ist niedergedrueckt (E+ ohne E-); bleibt ueber andere Tasten hinweg bestehen
        self.e_nieder_unter_m = False         # M war beim Niederdruecken von E gehalten (dann entfaellt Phase II, das Loslassen bleibt ohne Wirkung)
        self.e_ue_test = None                 # OP-11: Pruefknoten (28, 44, 55, 65, 80), hinter dem E+ im Halt wegen Ueberlauf stehen blieb
        self.e_aufsatz = None                 # OP-11: nach G bei gehaltenem E (Ueberlauf geloescht): Pruefknoten, bei dem E- Phase IV und I fortsetzt
        self.kanaltaste = 0                   # G4-019: Nummer (0 bis 3) der eingerasteten Kanaltaste K0 bis K3 (Start: K0); G stellt DIESEN Kanal ein, nicht immer K0; ein Anwahlbefehl im Programm aendert die Taste nicht (OP-35a)
        self.sw_gedrueckt = False             # Property: Schalterstellung SW liegt in m.sw_schalter (a028 liest sie beim Anwahlbefehl K0)
        # Ablaufsteuerung
        self.start_gewuenscht = False
        self.laeuft = False
        self.wiederaufnahme = None            # Knoten, der nach einem H im Eingabe-Halt neu auszufuehren ist
        self.letzter_grund = ''
        self._sperre = threading.RLock()
        self._ereignisse = []
        self._h_angefordert = threading.Event()
        self.thread_modus = False             # True: Tasten werden nur vorgemerkt und im Rechner-Thread ausgefuehrt (nie im Fenster-Thread)
        self._schritt = False                 # True, solange leerlauf() eine vorgemerkte Taste (E) ausfuehrt
        self.beobachter_befehl = None         # Stufe 2: Lampen (wird an der Befehlsgrenze und beim Halt aufgerufen)
        self.beobachter_halt = None
        self._hw_letzt = None                 # HW-010: letzter zusammengehoeriger Stand fuer das HW-Check-Fenster

    # ------------------------------------------------------------------------------------------------------------
    # Knotenausfuehrung (KOPIE aus lauf() in c8205_interp.py)
    # ------------------------------------------------------------------------------------------------------------
    def zustandstext(self):
        """Eine Zeile Rechnerzustand fuer das Debug-Log (--DEBUGLOG)."""
        m = self.m
        try:
            erw = m.k0.erwartet('T')
        except Exception:
            erw = '?'
        return (f'BZ={octs(m.BZ,4)} BR={octs(m.adr,4)} {octs(m.OR,3)} AR={octs(m.AR,4)} AC={octs(m.AC,11)} '
                + ' '.join(f'{k}={m.fl.get(k, 0)}' for k in ('H', 'E', 'A', 'T', 'SW', 'K1', 'K2', 'K3', 'US', 'BS', 'FE', 'FUE'))
                + f' BS-Schalter={m.bs_schalter}'
                + f' | laeuft={self.laeuft} schritt={self._schritt} start={self.start_gewuenscht} halted={m.halted} mhalt={self.mhalt}'
                + f' warteschlange={[str(t) for t in self._ereignisse]} eingabe_erwartet={erw}')

    def br_zeile(self, vor):
        m = self.m
        f = m.fl
        self.zeilen.append(f'  BR={octs(m.adr,4)} {octs(m.OR,3)}  (vor Knoten {vor:03d})  '
                           f'BZ={octs(m.BZ,4)} AC={octs(m.AC,11)} FÜ={f["FUE"]} '
                           f'V1={f["V1"]} V2={f["V2"]} V3={f["V1"] & f["V2"]}')

    def exec_node_lang(self, node):
        m, graph = self.m, self.graph
        n = graph[node]
        typ = n['typ']
        zusatz = ''
        br_nach = None
        if node == 2:
            self.br_zeile(2)
        try:
            if typ == 'Konnektor':
                bez = n['text']
                ziel, br_nach = self._plan[node][5], self._plan[node][6]     # vorab aufgeloest (gleiche Suche wie frueher je Aufruf)
                text = f'KON {bez}'
                if node == 63 and self._tick is not None:
                    self._tick()                                  # G4-009: Sprung/Organisationsbefehl (Knoten 63 -> 6): Phase I (Knoten 2) wird uebersprungen, kostet aber eine Wortzeit
                nxt = ziel
            elif typ == 'Phasenzuordnung':
                text = 'PHA ' + n['text'].replace('Beginn ', '')
                if self._tick is not None:
                    self._tick()                                  # G4-009: jede Phase kostet eine Wortzeit (virtuelle Trommelzeit)
                if 'Phase IV' in n['text']:
                    m.zaehler = 0
                    m.start_sek = sektor(m.AR)
                nxt = n['out']
            elif typ == 'Anweisung':
                f = FUNCS.get(n['anw'])
                if f is None:
                    raise Stub(f'ANWEISUNG-{n["anw"]:03d} unbekannt')
                f(m)
                text = f'ANW {n["anw"]:03d}'
                nxt = n['out']
            elif typ == 'Test':
                f = FUNCS.get(n['anw'])
                if f is None:
                    raise Stub(f'ANWEISUNG-{n["anw"]:03d} unbekannt')
                r = f(m)
                text = f'TST {n["anw"]:03d}'
                zusatz = ' -> wahr' if r else ' -> falsch'
                nxt = n['wahr'] if r else n['falsch']
            else:
                raise Stub(f'Knotentyp {typ!r} unbekannt')
        except AusgabeHaltOhneGeraet as e:
            text = 'ANW 017'
            nxt = self._ausgabe_halt(n)
        except KonfigFehler as e:
            fe = f'Geraet nicht nutzbar (Knoten {node}): {e}'
            self.zeilen.append(f'K{node:03d} {fe}')
            raise LaufFehler(fe)
        except Stub as e:
            fe = f'STUB bei Knoten {node}: {e}'
            self.zeilen.append(f'K{node:03d} {fe}')
            raise LaufFehler(fe)
        if self.knotentest:
            self.zeilen.append(f'K{node:03d} {text} BZ={octs(m.BZ,4)} AR={octs(m.AR,4)} AC={octs(m.AC,11)}{zusatz}')
        if br_nach:
            self.br_zeile(br_nach)
        if n.get('end'):
            return None
        return nxt

    def _ausgabe_halt(self, n):
        m = self.m
        # Original 4.3.2.5: Der Ausgabebefehl wartet mit gesetztem Flag A (Lampe A) auf die Anwahl eines Ausgabegeraets; kein Fehler.
        # Mit Fenster (thread_modus): wie im Eingabe-Halt warten; eine Kanaltaste (K1/K2) setzt den Befehl neu auf (Wiederaufsetzen),
        # H unterbricht. Ohne Fenster niemand, der eine Taste drueckt: Halt mit Flag A.
        if self.thread_modus:
            k0 = m.k0
            while True:
                if getattr(k0, '_abbruch', False):
                    raise GrafikAbbruch('Warten auf Anwahl abgebrochen')
                self._warte_hook()                       # wirft HUnterbrechung (H) oder Wiederaufsetzen (Kanalwechsel)
                if hasattr(k0, '_cv'):
                    with k0._cv:
                        k0._cv.wait(0.05)
                else:
                    time.sleep(0.05)
        m.halt_grund = 'Ausgabe-Halt ohne Ausgabegeraet (Flag A)'
        m.halted = True
        return n['out']

    def _baue_plan(self, graph):
        """Tempo (G4-017, 27.10.2026): Der Knotengraph wird weiter wortlautgetreu aus der .md gelesen (load_graph), hier aber einmal in eine Tabelle
        uebersetzt: je Knoten (Art, Funktion, Ausgang bzw. Wahr-Ausgang, Falsch-Ausgang, Sonderweg?, aufgeloester Konnektor-Sprung, BR-Zeile nach).
        Normalknoten laufen in exec_node ohne Neuaufloesung; Knoten 2, Konnektor mit BR-Zeile, Endknoten, Phase IV nicht noetig (eigene Art),
        Knoten ohne Funktion und alle Knoten bei knotentest gehen unveraendert ueber exec_node_lang."""
        plan = {}
        for nr, n in graph.items():
            typ = n['typ']
            f = FUNCS.get(n['anw']) if typ in ('Anweisung', 'Test') else None
            ziel = n['out']
            br_nach = None
            if typ == 'Konnektor' and ziel is None:
                for k, o in graph.items():
                    if o['typ'] == 'Konnektor' and o['text'] == n['text'] and o['out'] is not None and k != nr:
                        ziel = o['out']
                        if k == 7:
                            br_nach = 7
                        break
            sonder = (nr == 2 or br_nach is not None or bool(n.get('end'))
                      or (typ in ('Anweisung', 'Test') and f is None)
                      or typ not in ('Konnektor', 'Phasenzuordnung', 'Anweisung', 'Test'))
            if typ == 'Konnektor':
                art = _K_KON63 if nr == 63 else _K_KON
            elif typ == 'Phasenzuordnung':
                art = _K_PHA4 if 'Phase IV' in n['text'] else _K_PHA
            elif typ == 'Anweisung':
                art = _K_ANW
            elif typ == 'Test':
                art = _K_TST
            else:
                art = None
            plan[nr] = (art, f, n['wahr'] if typ == 'Test' else ziel, n['falsch'], sonder, ziel, br_nach)
        return plan

    def takt_einhaengen(self, prot):
        """G4-025: Taktmitschrift einschalten (grafik_takt.TaktProtokoll). Umhuellt exec_node NUR an dieser Instanz; ohne Aufruf bleibt alles unveraendert.
        Setzt vor jedem Knoten Knotennummer und Phase im Protokoll; die Zeilen schreibt die Trommel (tick, Zugriffe)."""
        phasen = {nr: n['text'].replace('Beginn Phase ', '') for nr, n in self.graph.items() if n['typ'] == 'Phasenzuordnung'}
        orig = self.exec_node

        def exec_node_takt(node):
            prot.knoten = node
            p = phasen.get(node)
            if p is not None:
                prot.phase = p
            return orig(node)
        prot.m = self.m
        self.trommel.takt = prot
        self.exec_node = exec_node_takt

    def befehlslog_einhaengen(self, prot):
        """G4-033: Befehlsprotokoll einschalten (grafik_befehlslog.BefehlsLog). Umhuellt exec_node NUR an dieser Instanz (wie takt_einhaengen, beides zusammen
        moeglich); ohne Aufruf bleibt alles unveraendert. Vor jeder Anweisung 005 (Befehl aus dem Speicher holen) meldet das Protokoll den Befehl davor als
        abgearbeitet und merkt sich den Inhalt der Zelle, aus der geholt wird."""
        holen = {nr for nr, n in self.graph.items() if n['typ'] == 'Anweisung' and n['anw'] == 5}
        orig = self.exec_node
        m = self.m

        def exec_node_befehle(node):
            if node in holen:
                prot.holen(m)
            return orig(node)
        self.exec_node = exec_node_befehle
        # BL-002: Ereigniszeilen. Alles nur an Instanzen (Rechner, Warteschlange), nur mit dem Schalter; Wirkung auf Lauf und Zeit: keine.
        taste_orig = self.taste

        def taste_prot(t):
            wirkung = taste_orig(t)
            prot.notiz(f'PULTTASTE {t} -> ' + ('vorgemerkt (Rechner laeuft)' if wirkung is None else (wirkung or 'ohne Wirkungszeile')))
            return wirkung
        self.taste = taste_prot
        pult_taste_orig = self.pult_taste

        def pult_taste_prot(t):                     # G4-035: mit Pult-Fenster (thread_modus) laeuft pult_taste nicht ueber taste()
            if self.thread_modus:                   # ohne Fenster ruft pult_taste selbst taste() auf (dort gemeldet, nicht doppelt)
                prot.notiz(f'PULTTASTE {t} -> vorgemerkt (Pult-Fenster)')
            return pult_taste_orig(t)
        self.pult_taste = pult_taste_prot
        k0 = m.k0
        if k0 is not None and hasattr(k0, 'annehmen'):
            annehmen_orig = k0.annehmen
            naechstes_orig = k0.naechstes

            def annehmen_prot(quelle, token, nur_offen=False):
                ok = annehmen_orig(quelle, token, nur_offen=nur_offen)
                prot.notiz(f'K0 annehmen {quelle} {token!r} -> ' + ('angenommen' if ok else 'abgelehnt (Rechner erwartet es nicht)'))
                return ok

            def naechstes_prot():
                tok = naechstes_orig()
                prot.notiz(f'K0 uebernommen {tok!r} (Quelle ' + ('SW' if m.fl.get('SW') else 'T') + ')')
                return tok
            k0.annehmen = annehmen_prot
            k0.naechstes = naechstes_prot

    def befehlslog_geraete_einhaengen(self, prot):
        """BL-002: nach richte_geraete_ein aufrufen: jedes gestanzte Zeichen als Ereigniszeile ('# STANZER <Lochbild oktal>')."""
        st = self.m.stanzer
        if st is None or not hasattr(st, 'stanze'):
            return
        stanze_orig = st.stanze

        def stanze_prot(lb, *a, **kw):
            prot.notiz(f'STANZER {lb:03o}')
            return stanze_orig(lb, *a, **kw)
        st.stanze = stanze_prot

    def exec_node(self, node):
        art, f, out, falsch, sonder, _z, _b = self._plan[node]
        if sonder or self.knotentest:
            return self.exec_node_lang(node)
        m = self.m
        try:
            if art == _K_ANW:
                f(m)
            elif art == _K_TST:
                return out if f(m) else falsch
            elif art == _K_PHA:
                if self._tick is not None:
                    self._tick()                                  # G4-009: jede Phase kostet eine Wortzeit (virtuelle Trommelzeit)
            elif art == _K_PHA4:
                if self._tick is not None:
                    self._tick()
                m.zaehler = 0
                m.start_sek = sektor(m.AR)
            elif art == _K_KON63:
                if self._tick is not None:
                    self._tick()                                  # G4-009: Sprung/Organisationsbefehl (Knoten 63 -> 6)
        except AusgabeHaltOhneGeraet:
            return self._ausgabe_halt(self.graph[node])
        except KonfigFehler as e:
            fe = f'Geraet nicht nutzbar (Knoten {node}): {e}'
            self.zeilen.append(f'K{node:03d} {fe}')
            raise LaufFehler(fe)
        except Stub as e:
            fe = f'STUB bei Knoten {node}: {e}'
            self.zeilen.append(f'K{node:03d} {fe}')
            raise LaufFehler(fe)
        return out

    def ac_vorschau(self):
        """HW-009: AC nach Phase IV des Befehls, der nach E in BR steht (Halt vor Knoten 019), nur fuer die Anzeige im HW-Check. Der Befehl wird auf einer
        Kopie der Maschine (Trommel nur lesend mit Ueberlagerung, keine Geraete) ueber Knoten 19 ... bis zum Eintritt in Phase I (Knoten 2) durchgerechnet;
        der echte Rechner bleibt unberuehrt. None, wenn nicht anwendbar (Lauf, Halt, G, E gehalten) oder nicht rechenbar (Ein-/Ausgabe, Fehler)."""
        import copy
        m = self.m
        if self.laeuft or self._schritt or m.halted or m.vor_phase2 or m.bz_g or not m.br_aufgestellt or m.vor_phase1:
            return None
        schluessel = (m.BZ, m.AR, m.OR, m.adr, m.AC, m.fl.get('FUE'), m.fl.get('V1'), m.fl.get('V2'))
        alt = getattr(self, '_vorschau_cache', None)
        if alt is not None and alt[0] == schluessel:
            return alt[1]
        wert = None
        if not self._sperre.acquire(False):
            return None
        try:
            basis = m.trommel
            lesen = getattr(basis, 'einblick', None) or (lambda a: basis.T.lesen(a) & MASK33)

            class _Ueber:
                def __init__(self):
                    self.d = {}
                def rd(self, a):
                    a &= MASK12
                    return self.d[a] if a in self.d else lesen(a) & MASK33
                def wr(self, a, v):
                    self.d[a & MASK12] = v & MASK33

            c = copy.copy(m)
            c.__dict__['haltuhr'] = None
            c.__dict__['_halted'] = False
            c.fl = dict(m.fl)
            c.trommel = _Ueber()
            c.k0 = c.sw_datei = c.stanzer = None
            c.zt = None
            c.leser = {1: None, 2: None}
            c.log = lambda t: None
            plan = self._plan
            node, schritte = 19, 0
            while node not in (1, 2, 3, 4, 5, 6, 7, 8):      # ab Phase I/II (Knoten 1 bis 8) ist Phase IV zu Ende
                schritte += 1
                if schritte > 500:
                    raise RuntimeError('Vorschau: zu viele Knoten')
                art, f, out, falsch, sonder, ziel, _b = plan[node]
                if art in (_K_KON, _K_KON63):
                    nxt = ziel
                elif art == _K_PHA:
                    nxt = out
                elif art == _K_PHA4:
                    c.zaehler = 0
                    c.start_sek = sektor(c.AR)
                    nxt = out
                elif art == _K_ANW and f is not None:
                    f(c)
                    nxt = out
                elif art == _K_TST and f is not None:
                    nxt = out if f(c) else falsch
                else:
                    raise RuntimeError('Vorschau: Knoten nicht rechenbar')
                if c.__dict__.get('_halted') or nxt is None:
                    break
                node = nxt
            wert = c.AC & MASK33
        except BaseException as e:
            if isinstance(e, (KeyboardInterrupt, SystemExit)):
                raise
            wert = None
        finally:
            self._sperre.release()
        self._vorschau_cache = (schluessel, wert)
        return wert

    def _hw_bilden(self, vorschau):
        """HW-010: ein zusammengehoeriger Satz (BZ, BR-Adressteil, OR, AR, AC) als unveraenderliches Tupel: Stand NACH der Abarbeitung eines Befehls,
        vor dem Weiterschalten. vorschau=True: AC aus ac_vorschau() (Phase IV des Befehls in BR vorausgerechnet), sonst der Registerinhalt."""
        from grafik_hwcheck import bz_anzeige
        m = self.m
        ac = self.ac_vorschau() if vorschau else None
        return (bz_anzeige(m), m.adr & MASK12, m.OR & 0o777, m.AR & MASK12, (ac if ac is not None else m.AC) & MASK33)

    def hw_befehlsgrenze(self, _r=None):
        """Beobachter an der Befehlsgrenze (Lauf mit R): Stand nach dem vorigen Befehl in den Puffer (HW-010)."""
        self._hw_letzt = self._hw_bilden(False)

    def hw_stand(self):
        """Puffer fuer das HW-Check-Fenster (HW-010, aus dem Fenster-Thread aufgerufen). Steht der Rechner still (kein Lauf, kein E-Schritt, Sperre frei),
        wird der Stand frisch gebildet, sonst gilt der zuletzt veroeffentlichte, in sich stimmige Stand: das Fenster mischt nie Werte
        verschiedener Zeitpunkte. None, solange noch nichts veroeffentlicht ist."""
        if self.laeuft or self._schritt or not self._sperre.acquire(False):
            return self._hw_letzt
        try:
            if self.laeuft or self._schritt:
                return self._hw_letzt
            if self.m.vor_phase2 and self._hw_letzt is not None:
                return self._hw_letzt                 # E gedrueckt (Phase IV und I sind gelaufen, Phase II steht noch aus): Registerstand gehoert zu keinem Befehl
            self._hw_letzt = self._hw_bilden(True)
        except Exception:
            pass
        finally:
            self._sperre.release()
        return self._hw_letzt

    def ar_lampen(self):
        """Wert der Lampenreihe AR am Pult (OP-10, entschieden 21.10.2026). E+ ohne M, solange E gehalten ist (Phase IV und I sind gelaufen,
        der Automat steht vor Phase II): die Lampen zeigen den Befehlszaehler BZ. Sonst den Adressteil des BR (m.adr); bei E+ mit gehaltenem M
        ist das das erhoehte AR (m.adr := AR beim Niederdruecken)."""
        m = self.m
        if self.e_gedrueckt and not self.e_nieder_unter_m and m.vor_phase2:
            return m.BZ & MASK12
        return m.adr & MASK12

    def _zustand_br(self):
        m = self.m
        return f'BR={octs(m.adr,4)} {octs(m.OR,3)} BZ={octs(m.BZ,4)} AR={octs(m.AR,4)} AC={octs(m.AC,11)}'

    def run_e_nieder(self, ab=None):
        """Taste E niederdruecken (Handbuch, Taste E: Phase IV und Phase I werden freigegeben; solange E gedrueckt bleibt, steht der Automat vor
        Phase II). Laeuft von der Befehlsgrenze bis unmittelbar vor Knoten 8 (Beginn Phase II). Jeder Weg zu Phase II fuehrt ueber Knoten 8, und
        Knoten 19 ist ohne Knoten 8 nicht wieder erreichbar (Graphpruefung). Rueckgabe (gestoppt, Zustandstext); gestoppt=True, wenn der Schritt
        vorher im Stopp endet (m.halt_grund). Steht der Automat schon vor Phase II (nach E unter M), gibt es nichts freizugeben.
        ab (OP-11): Pruefknoten, bei dem ein im Halt wegen Ueberlauf stehen gebliebenes Niederdruecken fortgesetzt wird (nach G bei gehaltenem E)."""
        m = self.m
        if ab is None:
            if m.vor_phase2:
                return False, self._zustand_br()
            if m.vor_phase1 and not m.br_aufgestellt:
                node = 2
            else:
                node = eintritt_br(m)
        else:
            node = ab
        m.vor_phase1 = False
        self.e_ue_test = None
        vorher = None
        schritt = 0
        while node != 8:
            schritt += 1
            if schritt > self.max_knoten:
                raise LaufFehler('Abbruch: Knotenlimit beim Niederdruecken von E erreicht')
            if node == 19 and schritt > 1:
                raise LaufFehler('Knoten 019 ohne Phase II erreicht (Knotengraph?)')
            nxt = self.exec_node(node)
            if m.halted:
                if node in _UEBERLAUF_HALT and vorher == _UEBERLAUF_HALT[node]:
                    self.e_ue_test = vorher       # OP-11: Halt wegen Ueberlauf hinter dem Pruefknoten 'vorher'
                return True, self._zustand_br()
            if nxt is None:
                raise LaufFehler(f'Knoten {node} hat keinen Ausgang')
            m.came_from = node
            vorher = node
            node = nxt
        m.vor_phase2 = True
        m.br_aufgestellt = True
        return False, self._zustand_br()

    def run_e_los(self):
        """Taste E loslassen (Handbuch: Phase II und Phase III werden durchlaufen; danach stoppt die Abarbeitung wieder). Laeuft von Knoten 8 bis
        zum Halt vor Knoten 19. Rueckgabe (gestoppt, Zustandstext) wie run_e_nieder."""
        m = self.m
        m.vor_phase2 = False
        node = 8
        schritt = 0
        while True:
            schritt += 1
            if schritt > self.max_knoten:
                raise LaufFehler('Abbruch: Knotenlimit beim Loslassen von E erreicht')
            if node == 19 and schritt > 1:
                break
            nxt = self.exec_node(node)
            if m.halted:
                return True, self._zustand_br()
            if nxt is None:
                raise LaufFehler(f'Knoten {node} hat keinen Ausgang')
            m.came_from = node
            node = nxt
        m.br_aufgestellt = True
        return False, self._zustand_br()

    def run_e(self):
        """Ganzer Einzelschritt (Phase IV, I, II, III) ohne Pause: Niederdruecken und sofort Loslassen. Wirkungstext wie bisher."""
        m = self.m
        gestoppt, z = self.run_e_nieder()
        if not gestoppt:
            gestoppt, z = self.run_e_los()
        if gestoppt:
            return f'E  : Einzelschritt endet im Stopp: {m.halt_grund}'
        return f'E  : Einzelschritt (Phase IV, I, II, III), Halt vor Knoten 019; {z}'

    def _schritt_start(self, gemessen):
        """HZ-004: Beginn der Zeitmessung eines Einzelschritts (einmal je Tastendruck, auch bei E = E+ und E- zusammen)."""
        if not gemessen:
            self.haltuhr.start(SCHRITT)
        return True

    def _e_taste(self, u, eff):
        """Taste E. 'E+' = Niederdruecken (Phase IV und I), 'E-' = Loslassen (Phase II und III), 'E' = beides sofort (kurzer Anschlag).
        Wirksam nur bei Schalter H. Unter gehaltenem M entfaellt Phase II: das Niederdruecken erhoeht BZ und AR (wie bisher), das Loslassen
        bleibt ohne Wirkung. Rueckgabe False nur bei einer unzulaessigen Folge (E+ bei gedrueckter, E- bei nicht gedrueckter Taste)."""
        m = self.m
        pre = {'E': 'E  :', 'E+': 'E+ :', 'E-': 'E- :'}[u]
        zeile = None
        gem = gest = False                     # HZ-004: Zeitmessung des Einzelschritts laeuft / Schritt endete im Stopp
        if u in ('E', 'E+'):
            if self.e_gedrueckt:
                eff.append('?? : E gedrueckt, obwohl E bereits gedrueckt ist')
                return False
            self.e_gedrueckt = True
            self.e_nieder_unter_m = self.mhalt
            if self.mhalt:
                if m.bz_g:
                    alt = m.BZ
                    m.bz_g = False
                    m.BZ = 1
                    m.AR = 1
                    m.AC = ((alt + 2) & MASK12) << 9
                else:
                    m.BZ = (m.BZ + 1) & MASK12
                    m.AR = m.BZ
                    m.AC = ((m.BZ + 1) & MASK12) << 9
                m.adr = m.AR            # die Lampenreihe AR (= Adressteil des BR, m.adr) zeigt das erhoehte AR (Handbuch: E unter M erhoeht AR); wie TEST seit 0.03-015
                m.vor_phase2 = True
                m.br_tasten_m = False
                self.e_unter_m += 1
                zeile = (f'{pre} (M gehalten) Befehlsentnahme gesperrt, BZ := {octs(m.BZ,4)}, AR := {octs(m.AR,4)}, '
                         f'AC := {octs(m.AC,11)} (BZ+1 im Adressfeld); BR-Adressteil := AR')
            elif not m.fl['H']:
                zeile = f'{pre} nur bei Schalter H wirksam, H nicht gesetzt -> keine Wirkung'
            elif m.halted:
                zeile = f'{pre} Automat steht im Stopp ({m.halt_grund}) -> keine weitere Ausfuehrung'
            else:
                if m.bz_g and m.OR == 0:
                    m.BZ = 0
                    m.bz_g = False
                if m.vor_phase2:
                    zeile = f'{pre} Automat steht schon vor Phase II -> beim Niederdruecken nichts freizugeben'
                else:
                    gem = self._schritt_start(gem)
                    gestoppt, z = self.run_e_nieder()
                    gest = gest or gestoppt
                    zeile = (f'{pre} Einzelschritt endet im Stopp: {m.halt_grund}' if gestoppt
                             else f'{pre} E niedergedrueckt: Phase IV und I, Halt vor Phase II (Knoten 008); {z}')
        if u in ('E', 'E-'):
            if u == 'E-' and not self.e_gedrueckt:
                eff.append('?? : E losgelassen, obwohl E nicht gedrueckt ist')
                return False
            unter_m = self.e_nieder_unter_m
            self.e_gedrueckt = False
            if unter_m:
                if u == 'E-':
                    zeile = f'{pre} (E unter M niedergedrueckt) Phase II entfaellt -> beim Loslassen keine Wirkung'
            elif not m.fl['H']:
                if u == 'E-':
                    zeile = f'{pre} nur bei Schalter H wirksam, H nicht gesetzt -> keine Wirkung'
            elif m.halted:
                if u == 'E-':
                    zeile = f'{pre} Automat steht im Stopp ({m.halt_grund}) -> keine weitere Ausfuehrung'
            elif self.e_aufsatz is not None:
                # OP-11: G bei gehaltenem E hat den Ueberlauf geloescht; das Loslassen setzt Phase IV und I fort und durchlaeuft dann Phase II und III
                ab, self.e_aufsatz = self.e_aufsatz, None
                gem = self._schritt_start(gem)
                gestoppt, z = self.run_e_nieder(ab=ab)
                if not gestoppt:
                    gestoppt, z = self.run_e_los()
                gest = gest or gestoppt
                zeile = (f'{pre} Einzelschritt endet im Stopp: {m.halt_grund}' if gestoppt
                         else f'{pre} E losgelassen nach G (Ueberlauf geloescht): Phase IV und I fortgesetzt, Phase II und III, Halt vor Knoten 019; {z}')
            elif m.vor_phase2:
                gem = self._schritt_start(gem)
                gestoppt, z = self.run_e_los()
                gest = gest or gestoppt
                if gestoppt:
                    zeile = f'{pre} Einzelschritt endet im Stopp: {m.halt_grund}'
                elif u == 'E':
                    zeile = f'{pre} Einzelschritt (Phase IV, I, II, III), Halt vor Knoten 019; {z}'
                else:
                    zeile = f'{pre} E losgelassen: Phase II und III, Halt vor Knoten 019; {z}'
            elif u == 'E-':
                zeile = f'{pre} kein Schritt offen (Phase II steht nicht aus) -> keine Wirkung'
        if gem and not gest:
            self.haltuhr.halt(SCHRITT_ENDE)    # HZ-004: Schritt beendet, der Rechner steht wieder (Halt vor Phase II bzw. vor Knoten 19)
        if zeile is not None:
            eff.append(zeile)
        return True

    # ------------------------------------------------------------------------------------------------------------
    # Pult-Tasten (Logik aus tastenfolge(), je Taste einzeln, Zustand dauerhaft)
    # ------------------------------------------------------------------------------------------------------------
    @property
    def sw_gedrueckt(self):
        """Schalter SW gedrueckt (dauerhafter Zustand; liegt im Rechner, damit der Anwahlbefehl K0 im Programm ihn sieht)."""
        return bool(self.m.sw_schalter)

    @sw_gedrueckt.setter
    def sw_gedrueckt(self, wert):
        self.m.sw_schalter = 1 if wert else 0

    def neue_folge(self, sw_gedrueckt=None):
        """Beginn einer neuen Tastenfolge wie bei jedem Aufruf von tastenfolge() (or_basis := OR, M nicht gehalten)."""
        self.or_basis = self.m.OR
        self.mhalt = False
        self.e_unter_m = 0
        if sw_gedrueckt is not None:
            self.sw_gedrueckt = sw_gedrueckt

    def _or_neu(self):
        self.m.OR = self.or_basis | (0o025 if self.mhalt else 0)

    def _taste(self, t, eff):
        """Verarbeitet EINE Taste; haengt die Wirkungszeile an eff an; Rueckgabe False, wenn die Taste nicht definiert/unzulaessig war."""
        m = self.m
        ok = True
        u = t.upper().replace('Ü', 'UE')
        if u == 'H':
            m.fl['H'] = 1
            if self.pult_modus:
                m.halted = False
            eff.append('H  : Schalter H-R -> "H", Flag H := 1')
        elif u == 'G' and self.e_gedrueckt:
            # OP-11 (entschieden 21.10.2026, Handbuch 4.1 Nr. 2): bei gehaltenem E loescht G NUR den Ueberlauf; BR, AR, BZ, AC, Kanal und
            # die uebrigen Flags bleiben. War E+ im Halt wegen Ueberlauf stehen geblieben, wird dieser Halt aufgehoben; E- setzt dann fort.
            hatte = bool(m.fl['FUE'])
            m.fl['FUE'] = 0
            fortsetzen = (hatte and m.halted and self.e_ue_test is not None
                          and str(m.halt_grund).startswith('Halt wegen Ueberlauf'))
            if fortsetzen:
                m.halted = False
                m.halt_grund = ''
                self.e_aufsatz, self.e_ue_test = self.e_ue_test, None
            eff.append('G  : (E gehalten) nur der Ueberlauf wird geloescht, FUE := 0; BR, AR, BZ, AC und die uebrigen Flags bleiben'
                       + ('; der Halt wegen Ueberlauf ist aufgehoben, E- setzt Phase IV und I fort' if fortsetzen else ''))
        elif u == 'G':
            self.e_aufsatz = self.e_ue_test = None
            self.wiederaufnahme = None      # ein durch H abgebrochener Eingabe-Halt wird nicht mehr fortgesetzt (G stellt BR := 0000 000)
            for k in m.fl:
                if k not in ('H', 'T', 'SP'):     # das Flag BS (Lampe) wird geloescht, der Schalter BS (m.bs_schalter) bleibt eingerastet
                    m.fl[k] = 0
            kn = self.kanaltaste                # G4-019: Kanal der eingerasteten Kanaltaste (K0 nur, wenn K0 die eingerastete ist)
            for k in (1, 2, 3):
                m.fl[f'K{k}'] = 1 if k == kn else 0
            if kn == 0:
                m.fl['T'], m.fl['SW'] = (0, 1) if self.sw_gedrueckt else (1, 0)
            else:
                m.fl['T'] = m.fl['SW'] = 0
            m.AR = 0
            m.adr = 0
            self.or_basis = 0
            self._or_neu()
            m.bz_g = True   # BZ bleibt; BZ := 0 erst bei Ausfuehrung des Sprungs nach 0000
            m.br_aufgestellt = False
            m.br_tasten_m = False
            m.vor_phase2 = False
            m.vor_phase1 = False
            m.fl['US'] = 1
            eff.append('G  : alle Flags ausser H,T,BS,SP := 0 (BS, SP: eingerastete Schalter); BR := 0000 000 (AR:=0000, OR:=000); US := 1; Kanal der eingerasteten Kanaltaste angewaehlt: '
                       + (f'K{kn}, SW gedrueckt -> SW := 1' if kn == 0 and self.sw_gedrueckt else (f'K{kn}, SW nicht gedrueckt -> T := 1' if kn == 0 else f'K{kn}'))
                       + '; BZ bleibt unveraendert (BZ := 0 erst bei Ausfuehrung des Sprungs nach 0000)')
        elif u.startswith('SW') and (u.find('DRUECK') >= 0 or u in ('SW=1', 'SW+')):
            self.sw_gedrueckt = True
            m.fl['SW'], m.fl['T'] = 1, 0
            eff.append('SW gedrueckt: Schalter SW -> Flag SW := 1, T := 0')
        elif u.startswith('SW') and ('LOS' in u or u in ('SW=0', 'SW-')):
            self.sw_gedrueckt = False
            m.fl['SW'], m.fl['T'] = 0, 1
            eff.append('SW geloest (Stellung T): Flag SW := 0, T := 1')
        elif u == 'M' or (u.startswith('M') and (any(w in u for w in ('DRUECK', 'HALT')) or u == 'M+')) \
                or (u.startswith('M') and ('LOS' in u or u == 'M-')):
            press = u == 'M' or u == 'M+' or any(w in u for w in ('DRUECK', 'HALT'))
            release = u == 'M' or not press
            if press:
                if self.mhalt:
                    eff.append('?? : M gedrueckt, obwohl M bereits gedrueckt ist')
                    return False
                self.mhalt = True
                self.e_unter_m = 0
                self.or_basis = m.OR
                self._or_neu()
                eff.append('M gedrueckt halten: OR := OR ODER 025 (BR = AR 025)' if u != 'M'
                           else 'M  : (= M gedrueckt, sofort losgelassen) OR := OR ODER 025 -> BR = AR 025')
            if release:
                if not self.mhalt:
                    eff.append('?? : M losgelassen, obwohl M nicht gedrueckt ist')
                    return False
                self.mhalt = False
                if self.e_unter_m == 0:
                    self.or_basis |= 0o025
                    m.br_aufgestellt = True
                    m.br_tasten_m = True
                    self._or_neu()
                    if u != 'M':
                        eff.append('M loslassen: kein E unter M -> BR = AR 025 bleibt aufgestellt (Ausfuehrung durch E oder R)')
                else:
                    self._or_neu()
                    eff.append('M loslassen: OR-Verknuepfung mit 025 entfaellt fuer Folgeschritte')
        elif u[:2] in ('BS', 'SP') and len(u) > 2 and (u[2:] in ('=1', '+', '=0', '-') or any(w in u for w in ('DRUECK', 'LOS'))):
            name = u[:2]
            press = u[2:] in ('=1', '+') or 'DRUECK' in u
            if name == 'BS':
                m.bs_schalter = 1 if press else 0       # nur die Schalterstellung; das Flag BS (Lampe) wird erst durch einen wirksamen bedingten Stopp 1
                eff.append('BS : Schalter BS ' + ('gedrueckt (eingerastet)' if press else 'geloest') + f' -> Schalterstellung {m.bs_schalter}, Flag BS unveraendert ({m.fl["BS"]})')
            else:
                m.fl[name] = 1 if press else 0
                eff.append(f'{name} : Schalter {name} ' + ('gedrueckt (eingerastet) -> ' if press else 'geloest -> ') + f'Flag {name} := {m.fl[name]}')
        elif u == 'ST':
            if not (m.fl['US'] or m.fl['BS']):
                eff.append('ST : elektronisch verriegelt, Rechner steht weder im bedingten noch im unbedingten Stopp -> keine Wirkung')
            else:
                self.or_basis |= 0o240
                self._or_neu()
                m.fl['US'] = 0
                m.fl['BS'] = 0
                m.br_aufgestellt = True
                eff.append(f'ST : (US oder BS) OR := OR ODER 240 -> BR = {octs(m.adr,4)} {octs(m.OR,3)}, AR unveraendert; US := 0 (aufgestellt, nicht ausgefuehrt)')
        elif u == 'UE':
            if not m.fl['H']:
                eff.append('Ue : nur bei Schalter H wirksam, H nicht gesetzt -> keine Wirkung')
            else:
                m.AR = 0o7777
                m.adr = 0o7777
                self.or_basis |= 0o240
                self._or_neu()
                m.br_aufgestellt = True
                eff.append(f'Ue : AR := 7777; OR := OR ODER 240 -> BR = 7777 {octs(m.OR,3)} (Transport, aufgestellt, nicht ausgefuehrt)')
        elif u in ('E', 'E+', 'E-'):
            ok = self._e_taste(u, eff)
        elif u in ('K0', 'K1', 'K2', 'K3'):
            kn = int(u[1])
            self.kanaltaste = kn                # G4-019: G stellt spaeter diesen Kanal ein
            for k in (1, 2, 3):
                m.fl[f'K{k}'] = 1 if k == kn else 0
            if kn == 0:
                m.fl['T'], m.fl['SW'] = (0, 1) if self.sw_gedrueckt else (1, 0)
            else:
                m.fl['T'] = m.fl['SW'] = 0
            eff.append(f'{u} : Kanaltaste (rastend): Kanal K{kn} angewaehlt'
                       + (' ' + ('(SW gedrueckt -> SW := 1)' if self.sw_gedrueckt else '(SW nicht gedrueckt -> T := 1)') if kn == 0 else '')
                       + '; ein im Programm ausgefuehrter Anwahlbefehl uebersteuert diese Einstellung')
        elif u == 'R':
            if self.mhalt:
                ok = False
                eff.append('?? : R bei noch gedruecktem M (M muss vorher losgelassen werden)')
            m.fl['H'] = 0
            m.fl['US'] = 0
            m.fl['BS'] = 0
            self.e_aufsatz = self.e_ue_test = None
            if self.pult_modus:
                m.halted = False
            if not self.mhalt:
                self.haltuhr.start()                  # HZ-001: Bezugspunkt der Haltzeit
            if m.bz_g and m.OR == 0:
                m.BZ = 0
                m.bz_g = False
            self.start_gewuenscht = True
            eff.append('R  : Schalter H-R -> "R", Flag H := 0, US := 0; Interpretation beginnt bei Konnektor B'
                       + (' bzw. bei Knoten 19 (nach M mit Sprung mit Rueckkehrabsicht bei Knoten 54), wenn BR aufgestellt ist' if m.br_aufgestellt else ''))
        else:
            ok = False
            eff.append(f'?? : Taste/Schritt {t!r} ist im Regelwerk (Abschnitt 3) nicht definiert')
        return ok

    def _wirke(self, t, eff):
        """Fuehrt eine Taste aus; vom Pult kommende Tasten (PultTaste) beginnen vorher ggf. eine neue Tastenfolge."""
        if isinstance(t, PultTaste) and t not in _OHNE_NEUE_FOLGE and not self.mhalt and t != 'M+' \
                and not (t.upper() == 'G' and self.e_gedrueckt):          # OP-11: G bei gehaltenem E beginnt keine neue Tastenfolge
            self.neue_folge()
        return self._taste(t, eff)

    def pult_taste(self, t):
        """Taste aus dem Pult-Fenster. Im Thread-Modus (GRAFIK mit Fenster) wird sie nur vorgemerkt: der Rechner-Thread fuehrt sie aus.
        Grund: E kann im Eingabe-Halt auf ein K0-Zeichen warten und darf dabei NICHT den Fenster-Thread blockieren (Checkpoint 13)."""
        t = PultTaste(t)
        log('RECHNER', f'Taste {t} vorgemerkt (thread_modus={self.thread_modus}) | ' + self.zustandstext())
        if self.thread_modus:
            with self._sperre:
                self._ereignisse.append(t)
                if t.upper() == 'H':
                    self._h_angefordert.set()
            return None
        return self.taste(t)

    def taste(self, t):
        """Eine Pult-Taste (aus dem Pult-Thread oder, im Dauerlauf, vorgemerkt fuer die naechste Befehlsgrenze).
        Rueckgabe: Wirkungszeile (str) oder None, wenn die Taste vorgemerkt wurde."""
        with self._sperre:
            if self.laeuft or self._schritt:
                self._ereignisse.append(t)
                if t.upper() == 'H':
                    self._h_angefordert.set()
                return None
            eff = []
            self._wirke(t, eff)
            return eff[-1] if eff else ''

    def leerlauf(self):
        """Im Rechner-Thread aufrufen, wenn nicht gelaufen wird: fuehrt vorgemerkte Pult-Tasten aus. Ein Einzelschritt (E) kann dabei im
        Eingabe-Halt warten; waehrenddessen werden weitere Tasten vorgemerkt und vom Warte-Haken bearbeitet (H bricht den Schritt ab)."""
        with self._sperre:
            if self.laeuft or self._schritt or not self._ereignisse:
                return
            ev, self._ereignisse = self._ereignisse, []
            self._schritt = True
        try:
            while ev:
                t = ev.pop(0)
                log('RECHNER', f'Ausfuehrung Taste {t} beginnt | ' + self.zustandstext())
                try:
                    self._wirke(t, [])
                    log('RECHNER', f'Ausfuehrung Taste {t} endet | ' + self.zustandstext())
                except (HUnterbrechung, Wiederaufsetzen) as e:
                    log('RECHNER', f'Taste {t} abgebrochen durch {type(e).__name__} | ' + self.zustandstext())
                    # Schritt abgebrochen (H bzw. Kanalwechsel im Eingabe-Halt); die Taste selbst ist schon ausgefuehrt.
                    # OP-20 (entschieden 21.10.2026, Variante a): Der Abbruch verlaesst _e_taste, ehe e_gedrueckt zurueckgesetzt wird; ohne
                    # diese Zeilen waere E danach tot. E gilt nach dem Abbruch als losgelassen; der halbe Befehl bleibt fuer R liegen.
                    if str(t).upper() in ('E', 'E+', 'E-'):
                        self.e_gedrueckt = False
                        self.e_nieder_unter_m = False
                except (LaufFehler, Stub, KonfigFehler) as e:
                    print(f'\nFEHLER bei Taste {t}: {e}', file=sys.stderr, flush=True)
                    log('FEHLER', f'bei Taste {t}: {type(e).__name__}: {e}')
                    self.m.halt_art = FEHLER
                    self.m.halted = True
        finally:
            with self._sperre:
                self._schritt = False
                self._ereignisse = ev + self._ereignisse      # nicht ausgefuehrte Tasten (nur bei GrafikAbbruch) nicht verlieren
            if self.schnittstelle is not None:
                self.schnittstelle.schritt_ende(self.m.halt_grund if self.m.halted else '')      # ZS-03: Halt nach Einzelschritt (nur bei Aenderung der Art)

    def folge(self, tokens, run_e_erlaubt=True):
        """Wie tastenfolge() in TEST: ganze Folge, danach Pruefung auf Ende mit R bzw. im Halt. Rueckgabe (ok, eff)."""
        m = self.m
        self.neue_folge(sw_gedrueckt=False if not self.pult_modus else None)
        self.e_gedrueckt = False
        self.e_aufsatz = self.e_ue_test = None
        eff = []
        ok = True
        toks = list(tokens)
        for t in toks:
            if not self._taste(t, eff):
                ok = False
        if self.mhalt:
            ok = False
            eff.append('?? : Tastenfolge endet mit gedrueckter Taste M (M muss losgelassen werden)')
        if self.e_gedrueckt:
            ok = False
            eff.append('?? : Tastenfolge endet mit gedrueckter Taste E (E muss losgelassen werden)')
        if toks[-1:] and toks[-1].upper() == 'R':
            if m.fl['H'] != 0:
                ok = False
        elif m.fl['H'] != 1:
            ok = False
            eff.append('?? : Tastenfolge endet weder mit R noch im Halt (H) - Ausgangszustand nicht definiert')
        else:
            eff.append('Ende der Tastenfolge ohne R: Rechner bleibt im Halt (H)')
        return ok, eff

    # ------------------------------------------------------------------------------------------------------------
    # Lauf
    # ------------------------------------------------------------------------------------------------------------
    def _ereignisse_abarbeiten(self, im_eingabe_halt=False):
        """Pult-Tasten, die waehrend des Laufs gedrueckt wurden; Aufruf an der Befehlsgrenze und im Eingabe-Halt."""
        with self._sperre:
            if not self._ereignisse:
                return False
            ev, self._ereignisse = self._ereignisse, []
        m = self.m
        vor = tuple(m.fl[k] for k in ('K1', 'K2', 'K3', 'T', 'SW'))
        h = False
        for t in ev:
            if t.upper() == 'H':
                h = True
            eff = []
            self._wirke(t, eff)
        self._h_angefordert.clear()
        if h:
            return 'H'
        nach = tuple(m.fl[k] for k in ('K1', 'K2', 'K3', 'T', 'SW'))
        return 'KANAL' if (im_eingabe_halt and vor != nach) else True

    def _ea_halt(self):
        """HZ-001: der Rechner wartet an einem Eingabebefehl (Zeichen oder Lochbanddatei): E/A-Halt."""
        self.haltuhr.halt(EA)
        if self.schnittstelle is not None:
            self.schnittstelle.ea_halt(eingabe=True)

    def _ea_halt_aus(self):
        """G4-010: der Rechner wartet auf das beschaeftigte Schreibwerk (Ausgabe-Halt)."""
        self.haltuhr.halt(EA)
        if self.schnittstelle is not None:
            self.schnittstelle.ea_halt(eingabe=False)

    def _ea_weiter(self):
        self.haltuhr.weiter()
        if self.schnittstelle is not None:
            self.schnittstelle.ea_weiter()

    def _warte_hook(self):
        """Aus dem Warten auf eine Eingabe (K0-Warteschlange): Pult-Ereignisse verarbeiten."""
        if self._h_angefordert.is_set() or self._ereignisse:
            log('RECHNER', 'Warte-Haken (Eingabe-Halt): Ereignisse ' + str([str(t) for t in self._ereignisse]))
            r = self._ereignisse_abarbeiten(im_eingabe_halt=True)
            if r == 'H':
                raise HUnterbrechung()
            if r == 'KANAL':
                raise Wiederaufsetzen()

    def unterbrechen(self):
        """Aus einem anderen Thread: Taste H (jederzeit, auch waehrend des Laufs)."""
        self.taste('H')

    def lauf(self, grenz_hook=None):
        """Knotenschleife ab dem aufgestellten BR bis zum Halt oder bis zur Unterbrechung durch H.
        grenz_hook(rechner) wird an jeder Befehlsgrenze (vor Knoten 2) aufgerufen (Pruefhilfe, z. B. #INTERRUPT); Rueckgabe
        None = weiter, ('neu', knoten) = dort fortfahren, ('ende', grund) = Lauf beenden, ('fehler', text) = Fehler.
        Rueckgabe: dict(ok, grund, knoten)."""
        m = self.m
        self.start_gewuenscht = False
        with self._sperre:
            self.laeuft = True
        if self.schnittstelle is not None:
            self.schnittstelle.lauf_beginnt()           # ZS-02 (Uebergang, nicht in der Knotenschleife)
        zaehl = 0
        fehler = None
        ende_grund = None
        try:
            if self.wiederaufnahme is not None and not m.br_aufgestellt:
                node = self.wiederaufnahme
                self.wiederaufnahme = None
            elif self.wiederaufnahme is not None:
                # Ein durch H im Eingabe-Halt abgebrochener Befehl wird nur fortgesetzt, solange kein neuer BR aufgestellt wurde. Nach E, M, ST oder Ue
                # (br_aufgestellt) ist der halbe Befehl verbraucht bzw. ueberholt: R beginnt beim aufgestellten BR, nicht im alten Eingabeknoten.
                self.wiederaufnahme = None
                node = eintritt_br(m)
                m.br_aufgestellt = False
            else:
                node = eintritt_br(m) if m.br_aufgestellt else 1
                m.br_aufgestellt = False
            while not m.halted:
                zaehl += 1
                if zaehl > self.max_knoten:
                    fehler = 'Abbruch: Knotenlimit erreicht (Endlosschleife?)'
                    break
                # Befehlsgrenze: Knoten 2 (Beginn Phase I nach einer Taste/Folgebefehl) UND der Weg ueber Konnektor 63->7->6
                # (naechster Befehl nach Sprung bzw. Befehlsende, ohne Knoten 2). Ohne den zweiten Fall wird H in einer
                # Endlosschleife aus Sprungbefehlen nie bemerkt.
                if node == 2 or (node == 6 and m.came_from == 63):
                    if self.beobachter_befehl is not None:
                        self.beobachter_befehl(self)
                    if self._h_angefordert.is_set() or self._ereignisse:
                        r = self._ereignisse_abarbeiten()
                        if r == 'H':
                            # Unterbrechung an der Befehlsgrenze (wie #INTERRUPT in TEST): Phase IV des vorigen Befehls ist abgelaufen
                            m.br_aufgestellt = m.br_tasten_m = m.vor_phase2 = m.bz_g = False
                            m.vor_phase1 = True
                            ende_grund = 'Halt (Schalter H): Unterbrechung durch das Pult'
                            break
                    if node == 2 and grenz_hook is not None:      # #INTERRUPT-Pruefhilfe wie in TEST nur an Knoten 2
                        a = grenz_hook(self)
                        if a:
                            if a[0] == 'neu':
                                node = a[1]
                                continue
                            if a[0] == 'ende':
                                ende_grund = a[1]
                                break
                            if a[0] == 'fehler':
                                fehler = a[1]
                                break
                try:
                    nxt = self.exec_node(node)
                except Wiederaufsetzen:
                    continue
                except HUnterbrechung:
                    self.wiederaufnahme = node
                    ende_grund = 'Halt (Schalter H): Unterbrechung im Eingabe-Halt'
                    break
                except LaufFehler as e:
                    fehler = str(e)
                    break
                if m.halted:
                    break
                if nxt is None:
                    fehler = f'Knoten {node} hat keinen Ausgang'
                    break
                m.came_from = node
                node = nxt
        except BaseException:
            if self.schnittstelle is not None:
                self.schnittstelle.lauf_endet('Fehler im Ablauf')
            raise
        finally:
            with self._sperre:
                self.laeuft = False
                rest, self._ereignisse = self._ereignisse, []
            for t in rest:                       # zwischen Befehlsgrenze und Ende gedrueckte Tasten
                self._wirke(t, [])
        grund = fehler or ende_grund or m.halt_grund
        self.letzter_grund = grund
        if self.schnittstelle is not None:
            self.schnittstelle.lauf_endet(grund)        # ZS-02, ZS-03: zuerst lauf false, dann halt
        if fehler is not None:
            self.haltuhr.halt(FEHLER)                 # HZ-001: Fehler im Knotenablauf beendet den Lauf, ohne dass halted gesetzt wird
        if self.beobachter_halt is not None:
            self.beobachter_halt(self)
        return dict(ok=fehler is None, grund=grund, knoten=zaehl)

    def lauf_wenn_gewuenscht(self, **kw):
        """Fuer den Treiber: laeuft, solange R (neu) gedrueckt wurde; Rueckgabe das Ergebnis des letzten Laufs oder None."""
        r = None
        while self.start_gewuenscht:
            log('RECHNER', 'Lauf beginnt (R) | ' + self.zustandstext())
            r = self.lauf(**kw)
            log('RECHNER', f'Lauf endet: {r.get("grund") if r else None} | ' + self.zustandstext())
        return r

    def abbrechen(self):
        """Aus einem anderen Thread (X im Fenster, Netz-Aus, Strg+C-Ersatz): beendet jedes Warten."""
        k0 = self.m.k0
        if hasattr(k0, 'abbrechen'):
            k0.abbrechen()
        if hasattr(self.trommel, 'abbrechen'):
            self.trommel.abbrechen()
        zt = getattr(self.m, 'zt', None)             # --C8205Z: laufender Befehl 601/661 der Zusatztrommeln
        if zt is not None and hasattr(zt, 'abbrechen'):
            zt.abbrechen()


# ------------------------------------------------------------------------------------------------------------------
# Aufbau und Treiber
# ------------------------------------------------------------------------------------------------------------------
def lade_graph(mdverz):
    graph_pfad = os.path.join(mdverz, 'C8205-Interpreter-Eingänge_der_Knoten.md')
    t2_pfad = os.path.join(mdverz, 'C8205-Interpreter-Beschreibung_der_Knoten.md')
    for p in (graph_pfad, t2_pfad):
        if not os.path.isfile(p):
            raise KonfigFehler(f'Knotendokumentation nicht gefunden: {p}')
    graph = I.load_graph(graph_pfad)
    I.load_t2(t2_pfad)
    return graph


def richte_geraete_ein(r, leser1=None, leser2=None, stanzer1=None):
    """Lochbandleser (Ordner, Korb, aktives Warten) und -stanzer (stanzer.ls) an den Rechner haengen (grafik_geraete.py).
    Die Leser rufen beim Warten denselben Haken auf wie die K0-Warteschlange (H, Kanalwechsel, Abbruch)."""
    pruefe_verschieden(leser1, leser2)
    for k, pfad in ((1, leser1), (2, leser2)):
        if pfad:
            r.m.leser[k] = GrafikLeser(pfad, nr=k, aufruf_beim_warten=r._warte_hook)
            r.m.leser[k].bei_halt, r.m.leser[k].bei_weiter = r._ea_halt, r._ea_weiter
    if stanzer1:
        r.m.stanzer = GrafikStanzer(stanzer1)


def leser_in_den_korb(r, ausgabe=None):
    """G4-029 (Netz-Aus): Nach dem Ausschalten wandern alle Lochstreifen, die noch in einem Leser sind (teilgelesene und wartende
    Dateien), in den LOCHSTREIFENKORB des jeweiligen Leserordners (GrafikLeser.alle_in_den_korb). Fehler brechen das Ausschalten nicht ab,
    sie werden als WARNUNG gemeldet. Nicht bei X am Fenster und nicht bei Strg+C (Abbruch). Rueckgabe: Zahl der verschobenen Dateien."""
    ausgabe = ausgabe or (lambda z: print(z, file=sys.stderr, flush=True))
    gesamt = 0
    for k in sorted(getattr(r.m, 'leser', {})):
        le = r.m.leser[k]
        if le is None or not hasattr(le, 'alle_in_den_korb'):
            continue
        verschoben, fehler = le.alle_in_den_korb()
        gesamt += len(verschoben)
        if verschoben:
            ausgabe(f'Netz aus: Leser {k}: {len(verschoben)} Lochstreifen in den LOCHSTREIFENKORB verschoben ({", ".join(verschoben)})')
        for f in fehler:
            ausgabe(f'WARNUNG: Leser {k}: Lochstreifen nicht in den LOCHSTREIFENKORB verschoben: {f}')
    return gesamt


def rechner_schleife(r, stop):
    """Rumpf des Rechner-Threads im Fenster-Betrieb: Tasten (auch E) werden NUR hier ausgefuehrt; eine Ausnahme beendet den Thread nicht
    (sonst waere das Pult tot)."""
    while not stop.is_set():
        try:
            r.leerlauf()
            r.lauf_wenn_gewuenscht()
        except GrafikAbbruch:
            break
        except Exception as e:
            print(f'\nFEHLER im Rechner-Thread: {type(e).__name__}: {e}', file=sys.stderr, flush=True)
            import traceback
            log('FEHLER', 'Rechner-Thread: ' + traceback.format_exc())
            r.start_gewuenscht = False
            r.m.halt_art = FEHLER
            r.m.halted = True
        time.sleep(0.005)


def _wache(r, st, fenster, stop):
    """Debug: jede Sekunde eine Statuszeile; steht der Fenster-Takt oder haengt ein Einzelschritt, werden die Stacks aller Threads ausgegeben."""
    schritte = 0
    letzter_dump = 0.0
    while not stop.wait(1.0):
        alter = time.monotonic() - fenster.letzter_takt
        rt = [t for t in threading.enumerate() if t.name == 'rechner']
        schritte = schritte + 1 if r._schritt else 0
        log('STATUS', f'takt_alter={alter:.2f}s rechner_thread={"lebt" if rt else "FEHLT/ENDE"} netz={st.netz} rastet={sorted(st.rastet)} '
                      f'halter={sorted(st.halter)} maus_gehalten={sorted(st.maus_gehalten)} | ' + r.zustandstext())
        jetzt = time.monotonic()
        if (alter > 1.5 or schritte >= 3) and jetzt - letzter_dump > 10:
            letzter_dump = jetzt
            from grafik_debuglog import threads_ausgeben
            threads_ausgeben(f'Fenster-Takt steht seit {alter:.1f}s' if alter > 1.5 else f'Einzelschritt haengt seit {schritte}s')


def papier_anlegen(here, r, nr=1):
    """Aufgabe 025 Teil A: Papierdatei SW<nr>-ENDLOSPAPIER_... im Papierkorb des Schreibwerks (fester Ordner, kein Schalter) anlegen und an die Senke
    haengen (Ausgabe des Rechners; Echo und Ruecktaste kommen nur mit dem SW-Fenster, dort haengt SwFenster sie ein). Fehler: Warnung, kein Abbruch."""
    papier = SwPapier(here, nr)
    if papier.offen:
        r.sw.hoere(papier.schreibe)
    return papier


def virtuell_betrieb(r, args, here):
    """Aufgabe 025 Teil B: --VIRTUELLPULT. Pult-Logik (PultSteuerung), Pult-Port und Rechner wie im Fensterbetrieb, aber ohne Pult-Fenster und ohne
    SW-Fenster: der 40-ms-Takt des Fensters ist ein fensterloser Takt, tkinter wird nie importiert. --STUMM ist Pflicht (geprueft in hauptprogramm).
    Das Schreibwerk laeuft in der Schreibwerkzeit wie sonst, ohne Ton; sein Papier geht in die Papierdatei (SW1-ENDLOSPAPIER), ohne Eingabe."""
    from grafik_pult import PultSteuerung, HOCHLAUF_S, AUSLAUF_S, ENDE
    from grafik_pultport import PultSchnittstelle, HOST
    import grafik_virtuellpult as VP
    from grafik_schreibwerk import Schreibwerk
    from grafik_geraeteton import LeserTon, StanzerTon, LESETEMPO_JE_TYP
    import signal
    stop = threading.Event()
    abbruch = []
    ls_tempo = LESETEMPO_JE_TYP[getattr(args, 'ls_leser_typ', '303')]
    pult_ordner, art, aufraeumen = VP.pult_ordner(here)
    print(f'Pult-Manifest: {art}', file=sys.stderr, flush=True)
    r.sw.schreibwerk = Schreibwerk(None, None)              # --STUMM: Schreibwerkzeit ja, Toene nein
    leser_ton = LeserTon(None, None, tempo=ls_tempo)
    stanzer_ton = StanzerTon(None, None)
    for lk, leser in r.m.leser.items():
        if leser is not None:
            leser.bei_zeichen = leser_ton.zeichen
    if r.m.stanzer is not None:
        r.m.stanzer.bei_zeichen = stanzer_ton.zeichen
    hoch, aus = (0.3, 0.3) if args.netz_schnell else (HOCHLAUF_S, AUSLAUF_S)

    def rechner_thread():
        rechner_schleife(r, stop)

    def bei_betrieb():
        r.taste('H')
        r.taste('SW=0')                                     # Startstellung: H und T (wie pult_betrieb)
        r.thread_modus = True
        threading.Thread(target=rechner_thread, name='rechner', daemon=True).start()

    def bei_ende():
        stop.set()
        r.abbrechen()

    papier = None
    schn = None
    alt = None
    try:
        st = PultSteuerung(pult_ordner, r, hochlauf_s=hoch, auslauf_s=aus, bei_betrieb=bei_betrieb, bei_ende=bei_ende,
                           bei_ls=stanzer_ton.ls_taste)
        papier = papier_anlegen(here, r)
        schn = PultSchnittstelle(st, r, int(args.VIRTUELLPULT))
        try:
            schn.oeffnen()
        except OSError as e:
            print(f'\nFEHLER: --VIRTUELLPULT: Port {args.VIRTUELLPULT} laesst sich nicht oeffnen: {e}', file=sys.stderr)
            return RC_START
        schn.einhaengen()
        from grafik_sw import SwEingabe
        # G4-038 (Aufgabe 066): SwEingabe ohne Fenster fuer den Text des Bedien-Commanders; Echo und Ruecktaste gehen in die Papierdatei (ohne Papierdatei: keine Anzeige), kein Klang
        sw_ein = SwEingabe(r.m.k0, r.m, echo=(papier.schreibe if papier.offen else None), rueck=((lambda: papier.schreibe('\b')) if papier.offen else None))
        schn.sw_anbinden(sw_ein)
        print(f'Pult-Port offen: {HOST}:{schn.port.port}', file=sys.stderr, flush=True)
        print('Hinweis: --VIRTUELLPULT ohne Fenster: Kanaltaste K0 und Text am Schreibwerk 1 (SW1KLICK, MSW1KLICK) ueber den Port, aber keine Tastatur am Schreibwerk (kein Klang, keine Ruecktaste des Benutzers).', file=sys.stderr)

        def bei_strg_c(signum, frame):
            if abbruch:
                print('\nStrg+C zweimal: sofortiges Ende', file=sys.stderr, flush=True)
                os._exit(RC_ABBRUCH)
            abbruch.append(1)

        alt = signal.signal(signal.SIGINT, bei_strg_c)
        while not abbruch:                                  # fensterloser Takt (statt root.after(40 ms) des Pult-Fensters)
            if st.tick(time.monotonic()) == ENDE:
                break
            schn.sw_takt()                                  # G4-038: Text des Bedien-Commanders Zeichen fuer Zeichen an die SwEingabe
            time.sleep(VP.TAKT_S)
        if abbruch:
            st.fenster_schliessen(time.monotonic())
    finally:
        if alt is not None:
            signal.signal(signal.SIGINT, alt)
        stop.set()
        r.abbrechen()
        leser_ton.stop()
        stanzer_ton.stop()
        if schn is not None:
            schn.schliessen()
        if papier is not None:
            papier.schliessen()
        aufraeumen()
    if abbruch:
        print('\nABBRUCH durch den Benutzer (Strg+C)', file=sys.stderr)
        return RC_ABBRUCH
    leser_in_den_korb(r)                                    # regulaeres Netz-Aus: Lochstreifen aus den Lesern in den Korb (G4-029)
    return RC_OK


def pult_betrieb(r, args, here):
    """Stufe 2: Pult-Fenster im Hauptthread, Rechner in einem eigenen Thread (laeuft erst nach dem Hochlauf, B gruen)."""
    try:
        import tkinter  # noqa: F401
        from grafik_pult import PultSteuerung, HOCHLAUF_S, AUSLAUF_S, ENDE, AUS
        from grafik_pult_fenster import PultFenster
    except ImportError as e:
        print(f'\nFEHLER: Pult-Fenster nicht moeglich (Tkinter fehlt? {e}). '
              'Linux: Paket python3-tk installieren; oder mit --ohne-fenster starten.', file=sys.stderr)
        return RC_START
    stop = threading.Event()
    durch_x = []

    def rechner_thread():
        rechner_schleife(r, stop)

    def bei_betrieb():
        r.taste('H')
        r.taste('SW=0')                             # Startstellung: H und T (GRAFIK_Beschreibung §3.6 (alt: Dok. 01 Abschnitt 1.8 Nr. 3))
        r.thread_modus = True
        threading.Thread(target=rechner_thread, name='rechner', daemon=True).start()

    def bei_ende():
        stop.set()
        r.abbrechen()

    pult_ordner = os.path.join(here, 'pult')
    # Stufe 4: Schreibwerk (Schreibwerkzeit S4-17 gilt auch bei --STUMM, die Toene nicht), Rechnertoene, Leser und Stanzer ueber den Mischer
    # (C-Modul tonmisch ueber grafik_tonmisch_c; Rueckfall: Python-Mischer grafik_tonmisch). Windows: winmm ist noch nicht getestet, dort bleiben die
    # Stufe-2-Rechnertoene (winsound).
    from grafik_schreibwerk import Schreibwerk
    from grafik_geraeteton import LeserTon, StanzerTon, lade_leserklaenge, lade_stanzerklaenge, LESETEMPO_JE_TYP
    ls_tempo = LESETEMPO_JE_TYP[getattr(args, 'ls_leser_typ', '303')]           # G4-022: Lesetempo des gewaehlten Lochbandlesers (303: 130, FS751: 750 Zeichen/s)
    from grafik_pultton import PultTastenTon, lade_pultklaenge
    import grafik_tonmisch as TM
    f_pult, f_sw, f_ll, f_ls = TM.ton_faktoren(getattr(args, 'TON', None) or TM.parse_ton(TM.TON_STANDARD))         # --TON: Pult SW LL LS (G4-004)
    mischer, spieler, ton_ausfall = None, None, []
    winmm, winmm_grund = False, ''                          # Windows: Mischer des C-Moduls mit der Senke winmm (statt winsound)
    if os.name == 'nt' and not args.STUMM:
        import grafik_tonmisch_c as TC
        winmm, winmm_grund = TC.winmm_pruefen()
        if winmm:
            print('Hinweis: Toene unter Windows ueber den Mischer (winmm).', file=sys.stderr)
    ton_ordner = os.path.join(here, 'ton')
    leser_ton = stanzer_ton = pult_ton = None
    if args.STUMM:
        ton = None
        r.sw.schreibwerk = Schreibwerk(None, None)
        leser_ton = LeserTon(None, None, tempo=ls_tempo)    # kein Ton, das Lesetempo (303: 130, FS751: 750 Zeichen/s) gilt
        stanzer_ton = StanzerTon(None, None)                # kein Ton, das Stanztempo (ungefaehr 50 Zeichen/s) gilt
    else:
        if os.name == 'nt' and not winmm:
            from grafik_ton import RechnerTon
            print('Hinweis: Toene unter Windows noch nicht ueber den Mischer (winmm fehlt): nur Rechnertoene (winsound) und Schreibwerkzeit.', file=sys.stderr)
            if winmm_grund:
                print(f'         Grund: {winmm_grund}', file=sys.stderr)
            ton = RechnerTon(ton_ordner, meldung=False)
            r.sw.schreibwerk = Schreibwerk(None, None)
            leser_ton = LeserTon(None, None, tempo=ls_tempo)
            stanzer_ton = StanzerTon(None, None)
        else:
            spieler = None if winmm else TM.finde_spieler()  # Windows mit winmm: kein Abspielprogramm, die Senke steckt im C-Modul
            if spieler is None and not winmm:               # S4-04 (E O4-4): Abbruch vor dem Aufblenden der Fenster
                print('\nFEHLER: Kein Abspielprogramm gefunden (paplay, pw-cat, aplay, ffplay). Ton nicht moeglich; '
                      'mit --STUMM ohne Ton starten.', file=sys.stderr)
                return RC_START
            from grafik_rechnerton import MischerRechnerTon
            try:
                ton = MischerRechnerTon(ton_ordner, faktor=f_pult)
                r.sw.schreibwerk = Schreibwerk.laden(ton_ordner, None)
                r.sw.schreibwerk.pegel = f_sw
                leser_ton = LeserTon(None, lade_leserklaenge(ton_ordner, getattr(args, 'ls_leser_typ', '303')), pegel=f_ll, tempo=ls_tempo)
                stanzer_ton = StanzerTon(None, lade_stanzerklaenge(ton_ordner), pegel=f_ls)
                pult_ton = PultTastenTon(None, lade_pultklaenge(ton_ordner), faktor=f_pult)          # G4-018: Tastengeraeusche des Pults
            except (OSError, ValueError) as e:
                print(f'\nFEHLER: Klaenge nicht ladbar: {e}', file=sys.stderr)
                return RC_START
    for lk, leser in r.m.leser.items():                     # S4-09: Ton und Lesetempo bei jedem gelieferten Zeichen
        if leser is not None and leser_ton is not None:
            leser.bei_zeichen = leser_ton.zeichen
    if stanzer_ton is not None and r.m.stanzer is not None:
        r.m.stanzer.bei_zeichen = stanzer_ton.zeichen       # S4-10
    # Hochlauf = Laenge von fade_in (B rot), Auslauf = Laenge von fade_out; --netz-schnell kuerzt nur zusammen mit --STUMM (sonst B gruen vor Ende des Tons)
    hoch, aus = HOCHLAUF_S, AUSLAUF_S
    if ton is not None:
        hoch, aus = ton.dauer_fade_in(), ton.dauer_fade_out() + 0.05
        if args.netz_schnell:
            print('Hinweis: --netz-schnell wirkt nur zusammen mit --STUMM (Hoch- und Auslauf folgen sonst dem Ton).', file=sys.stderr)
    elif args.netz_schnell:
        hoch = aus = 0.3
    st = PultSteuerung(pult_ordner, r, hochlauf_s=hoch, auslauf_s=aus,
                       bei_betrieb=bei_betrieb, bei_ende=bei_ende, ton=ton,
                       bei_ls=(stanzer_ton.ls_taste if stanzer_ton is not None else None),
                       taste_ton=(pult_ton.taste if pult_ton is not None else None))
    if args.pult_protokoll or args.DEBUGLOG:
        def klicklog(z):
            log('KLICK', z)
            if args.pult_protokoll:
                print(z, file=sys.stderr, flush=True)
        st.klick_log = klicklog
    schn = None                                     # G4-032: der Pult-Port wird erst nach dem Start des Mischers geoeffnet (siehe vor fenster.starten())
    aufz = None
    if args.aufzeichnung_pfad or args.wiedergabe_ereignisse is not None:
        import grafik_debuglog as DL
        import hashlib
        try:
            with open(args.trommel, 'rb') as f:
                tmd5 = hashlib.md5(f.read()).hexdigest()
        except OSError:
            tmd5 = '?'
        if args.aufzeichnung_pfad:
            try:
                aufz = DL.Aufzeichnung(args.aufzeichnung_pfad, kopf={'grafik': VERSION_GRAFIK, 'trommel_md5': tmd5,
                                                                     'basp': args.basp, 'aufruf': ' '.join(sys.argv)})
            except OSError as e:
                print(f'\nFEHLER: Klickspur kann nicht geschrieben werden: {e}', file=sys.stderr)
                return RC_START
            st.aufzeichnung = aufz
            print(f'Klickspur wird aufgezeichnet: {os.path.abspath(args.aufzeichnung_pfad)}', file=sys.stderr)
        if args.wiedergabe_ereignisse is not None:
            alt_md5 = args.wiedergabe_kopf.get('trommel_md5')
            if alt_md5 and tmd5 != '?' and alt_md5 != tmd5:
                z = ('WARNUNG: Die Trommeldatei ist nicht mehr die der Aufzeichnung (MD5 verschieden); die Wiedergabe kann anders verlaufen. '
                     'Mit der gesicherten Trommel starten: --trommel KOPIE.txt')
                print('\n' + z, file=sys.stderr)
                log('WIEDERGABE', z)
    try:
        fenster = PultFenster(st, pult_ordner, bei_schliessen=lambda: durch_x.append(1))
    except Exception as e:                          # kein DISPLAY o. ae.
        print(f'\nFEHLER: Pult-Fenster konnte nicht geoeffnet werden: {type(e).__name__}: {e}', file=sys.stderr)
        return RC_START
    papier = None
    try:
        from grafik_sw_fenster import SwFenster
        papier = SwPapier(here, 1)                  # Aufgabe 025 A3: mit Fenster entsteht die Datei beim Oeffnen des SW-Fensters; SwFenster haengt sie ein
        sw_fenster = SwFenster(fenster, r.sw, r.m.k0, r.m, bei_schliessen=fenster._schliessen, papier=(papier if papier.offen else None))
        if winmm:                                   # G4-039: winmm hat eine feste Ton-Latenz; die Anzeige wartet so lange, damit Zeichen und Anschlagklang zusammenfallen
            try:
                anzeige_ms = int(os.environ.get('C8205_SW_ANZEIGE_MS', '80'))
            except ValueError:
                anzeige_ms = 80
            anzeige_ms = max(0, min(anzeige_ms, 500))
            sw_fenster.anzeige_verzoegerung = anzeige_ms / 1000.0
            if anzeige_ms:
                print(f'Hinweis: SW-Anzeige um {anzeige_ms} ms verzoegert (gleicht die Ton-Latenz von winmm aus; Umgebungsvariable C8205_SW_ANZEIGE_MS stellt nach, 0 schaltet ab).', file=sys.stderr)
        fenster.sw_weiter = sw_fenster              # G4-008: Tasten, die beim Pult ankommen, gehen bei K0/SW an die SW-Eingabe
        sw_fenster.starten()
    except Exception as e:                          # das SW-Fenster gehoert zu GRAFIK (GRAFIK_Beschreibung §3.1 (alt: Dok. 01 Abschnitt 1.6)): ohne es kein Betrieb
        print(f'\nFEHLER: SW-Fenster konnte nicht geoeffnet werden: {type(e).__name__}: {e}', file=sys.stderr)
        if papier is not None:
            papier.schliessen()
        try:
            fenster.beenden()
        except Exception:
            pass
        return RC_START
    if getattr(args, 'HWCHECK', False):
        try:
            from grafik_hwcheck import HwCheckFenster
            r.m.ac_vorschau = r.ac_vorschau
            r.m.hw_stand = r.hw_stand
            _alt_beob = r.beobachter_befehl
            r.beobachter_befehl = (lambda rr, _a=_alt_beob: (_a(rr) if _a else None, r.hw_befehlsgrenze(rr))[0])
            fenster.zusatz.append(HwCheckFenster(fenster.root, r.m))
        except Exception as e:                      # das Pult bleibt bedienbar, auch wenn das Zusatzfenster nicht geht
            print(f'\nWARNUNG: HW-Check-Fenster nicht moeglich: {type(e).__name__}: {e}', file=sys.stderr)
    if args.wiedergabe_ereignisse is not None:
        import grafik_debuglog as DL
        fenster.wiedergabe_einhaengen(DL.Wiedergabe(st, args.wiedergabe_ereignisse, tipper=sw_fenster.tipp_wiedergabe))
    if args.DEBUGLOG:
        fenster.debug_einhaengen()
        threading.Thread(target=_wache, args=(r, st, fenster, stop), name='wache', daemon=True).start()
    import signal
    sigint = []

    def bei_strg_c(signum, frame):
        # Tk faengt eine KeyboardInterrupt-Ausnahme in Rueckrufen ab und macht weiter - deshalb ein Signalhandler, der nur ein Flag setzt;
        # das Fenster prueft es im 40-ms-Takt. Zweimal Strg+C: sofortiges Ende (Notausgang, falls doch etwas haengt).
        if sigint:
            print('\nStrg+C zweimal: sofortiges Ende', file=sys.stderr, flush=True)
            os._exit(RC_ABBRUCH)
        sigint.append(1)
        durch_x.append(1)
        fenster.abbruch_anfordern()

    alt = signal.signal(signal.SIGINT, bei_strg_c)
    if spieler is not None or winmm:
        def bei_ausfall(text):                      # Strom im Betrieb ausgefallen: Code 16 wie beim Start (S4-04)
            ton_ausfall.append(text)
            durch_x.append(1)
            try:
                fenster.abbruch_anfordern()
            except Exception:
                pass
        try:
            import grafik_tonmisch_c as TC
            if winmm:
                mischer, mischer_art = TC.neuer_mischer_winmm(bei_ausfall=bei_ausfall)
            else:
                mischer, mischer_art = TC.neuer_mischer(spieler, bei_ausfall=bei_ausfall)
            if mischer_art != 'C':
                print('Hinweis: C-Modul tonmisch nicht gebaut (c-module/python: python3 setup.py build_ext --inplace); es laeuft der Python-Mischer.', file=sys.stderr)
            r.sw.schreibwerk.mischer = mischer
            ton.mischer = mischer
            leser_ton._mischer_ein(mischer)
            stanzer_ton._mischer_ein(mischer)
            pult_ton._mischer_ein(mischer)
            mischer.starten()
        except TM.SenkeAusfall as e:
            ton_ausfall.append(str(e))
            durch_x.append(1)
    # G4-032: Pult-Port erst jetzt oeffnen. Vorher kam ein Netz-Ein des Bedien-Commanders (sofort nach 'Pult-Port offen') vor dem Mischer an:
    # ton.mischer war noch None, fade_in() blieb stumm, nur der Hochlauf (B rot, 11,3 s) lief. Jetzt ist der Ton bereit, wenn der Port Befehle annimmt.
    schn = None
    if args.PULTPORT is not None:                   # Signalschnittstelle (grafik_pultport.py): Port belegt oder nicht erlaubt = Start nicht moeglich
        from grafik_pultport import PultSchnittstelle, HOST
        schn = PultSchnittstelle(st, r, int(args.PULTPORT))
        try:
            schn.oeffnen()
        except OSError as e:
            print(f'\nFEHLER: --PULTPORT: Port {args.PULTPORT} laesst sich nicht oeffnen: {e}', file=sys.stderr)
            if mischer is not None:                 # G4-032: Mischer laeuft schon, vor dem Abbruch beenden
                mischer.alles_aus()
                mischer.schliessen()
            papier.schliessen()
            return RC_START
        schn.einhaengen()
        schn.sw_anbinden(sw_fenster.eingabe)        # G4-038 (Aufgabe 066): Text des Bedien-Commanders ueber die SwEingabe des SW-Fensters (Echo, Klang, Papierdatei wie beim Tippen)
        sw_fenster.takt_haken = schn.sw_takt
        print(f'Pult-Port offen: {HOST}:{schn.port.port}', file=sys.stderr)
    if getattr(args, 'netz_ein', False) and args.wiedergabe_ereignisse is None:
        # G4-030: ein echter Klick auf den Netzschalter, im Tk-Thread kurz nach dem Start der Hauptschleife (wie ein Mausklick: Klickton,
        # Aufzeichnung, Hochlauf mit B rot). Bei --WIEDERGABE entfaellt er, die Klickspur enthaelt den Netzklick selbst.
        def netz_ein_klick():
            if st.netz == AUS:                      # nur einschalten: ein Klick bei laufendem Netz wuerde ausschalten
                st.klick('NETZ', time.monotonic())
        fenster.root.after(300, netz_ein_klick)
    try:
        fenster.starten()
    except KeyboardInterrupt:
        durch_x.append(1)
    finally:
        signal.signal(signal.SIGINT, alt)
        stop.set()
        r.abbrechen()
        if ton is not None:
            ton.alles_aus()
        for gt in (leser_ton, stanzer_ton):
            if gt is not None:
                gt.stop()
        if mischer is not None:
            mischer.alles_aus()
            mischer.schliessen()
        if aufz is not None:
            aufz.schliessen()
        if schn is not None:
            schn.schliessen()
        papier.schliessen()                         # Aufgabe 025: jedes Zeichen steht schon in der Datei; hier nur noch schliessen
    if ton_ausfall:
        print(f'\nFEHLER: Tonausgabe ausgefallen: {ton_ausfall[0]}', file=sys.stderr)
        return RC_START
    if durch_x:
        print('\nABBRUCH durch den Benutzer (Fenster geschlossen oder Strg+C)', file=sys.stderr)
        return RC_ABBRUCH
    leser_in_den_korb(r)                    # G4-029: regulaeres Netz-Aus (Schluesselschalter): Lochstreifen aus den Lesern in den Korb
    return RC_OK


def TM_ton_standard():
    import grafik_tonmisch as TM
    return TM.TON_STANDARD


def _ton_arg(text):
    import grafik_tonmisch as TM
    try:
        return TM.parse_ton(text)
    except ValueError as e:
        raise argparse.ArgumentTypeError(str(e))


NETZ_AUS_NACH_S = 15.0       # G4-026: ohne Pult-Fenster schaltet GRAFIK das Netz nach so vielen Sekunden ohne Befehlsgrenze aus


class NetzAutoAus(threading.Thread):
    """G4-026: Netz-Aus-Automatik fuer --ohne-fenster/--entwickler-tasten. Beobachtet die Befehlsgrenzen des Rechners (beobachter_befehl).
    Ist der Rechner NETZ_AUS_NACH_S Sekunden lang an keiner Befehlsgrenze mehr vorbeigekommen, beendet sie jedes Warten (Rechner.abbrechen,
    Leser abbrechen; der Treiber schiebt danach alle Lochstreifen der Leser in den LOCHSTREIFENKORB, G4-029, wie bei Netz-Aus am Pult). Der Treiber meldet das dann als Netz-Aus, nicht als Strg+C."""

    def __init__(self, rechner, nach_s):
        super().__init__(name='netz-auto-aus', daemon=True)
        self.r, self.nach_s = rechner, nach_s
        self._zeit = time.monotonic()
        self._stop_ev = threading.Event()
        self.ausgeloest = False
        rechner.beobachter_befehl = lambda _r: self.lebenszeichen()

    def lebenszeichen(self):
        self._zeit = time.monotonic()

    def stop(self):
        self._stop_ev.set()
        self.r.beobachter_befehl = None

    def run(self):
        while not self._stop_ev.wait(0.25):
            if time.monotonic() - self._zeit >= self.nach_s:
                self.ausgeloest = True
                for l in getattr(self.r.m, 'leser', {}).values():
                    if l is not None and hasattr(l, 'abbrechen'):
                        l.abbrechen()
                self.r.abbrechen()
                return


def hauptprogramm(argv=None):
    here = os.path.dirname(os.path.abspath(__file__))
    ap = argparse.ArgumentParser(prog='c8205_grafik.py', description='C 8205, Modus GRAFIK, Stufe 1 (Kern und Trommel, ohne Fenster und Ton)')
    ap.add_argument('--MODUS', '--modus', dest='modus', default='GRAFIK')
    ap.add_argument('--mdverz', default=os.path.join(here, 'markdown-dateien'))
    ap.add_argument('--trommel', default=os.path.join(here, 'Trommel', 'trommel.txt'))
    ap.add_argument('--leser1')
    ap.add_argument('--leser2')
    ap.add_argument('--stanzer1')
    ap.add_argument('--STUMM', action='store_true')
    ap.add_argument('--trommelzeit', choices=('echt', 'schnell', 'alt'), default='alt', help='Zeitmodell der Trommel (G4-009): alt = Wartezeiten nach der Wanduhr im C-Modul (Standard), echt = virtuelle Zeit (Wortzeit 104 us je Phase) mit Echtzeit-Anpassung, schnell = virtuelle Zeit ohne Warten')
    ap.add_argument('--taktprotokoll', dest='takt_pfad', default=None, metavar='DATEI',
                    help='Taktmitschrift (G4-025, grafik_takt.py): schreibt die virtuelle Trommelzeit je Phase und je Trommelzugriff in DATEI (Tabulator-getrennt, Kopf siehe grafik_takt.py). '
                         'Nur mit --trommelzeit echt oder schnell; Standard: aus.')
    ap.add_argument('--takt-max', dest='takt_max', type=int, default=5_000_000, metavar='N',
                    help='Hoechstzahl der Zeilen des Taktprotokolls (Standard 5000000; 0 = unbegrenzt). Danach laeuft die Uhr weiter, nur die Mitschrift endet.')
    ap.add_argument('--befehlsprotokoll', '--BEFEHLSPROTOKOLL', dest='befehls_pfad', nargs='?', const='c8205_befehle.txt', default=None, metavar='DATEI',
                    help='Befehlsprotokoll (G4-033, grafik_befehlslog.py): schreibt je abgearbeitetem Befehl eine Zeile "BZ: Maschinenwort" (oktal, Wort 11 Ziffern in Vierergruppen 4 + 4 + 3 wie im HW-Check) '
                         'in DATEI (Standard c8205_befehle.txt; "-" = Standardausgabe). Funktioniert mit und ohne Fenster, in jeder Zeitart (--trommelzeit); Standard: aus.')
    ap.add_argument('--befehle-max', dest='befehle_max', type=int, default=5_000_000, metavar='N',
                    help='Hoechstzahl der Zeilen des Befehlsprotokolls (Standard 5000000; 0 = unbegrenzt). Danach laeuft der Rechner weiter, nur die Mitschrift endet.')
    ap.add_argument('--TON', '--ton', dest='TON', default=TM_ton_standard(), type=_ton_arg, metavar='pppp',
                    help='Lautstaerke je Gruppe, vier Ziffern 0 bis 9 in der Reihenfolge Pult SW LL LS (Rechnertoene, Schreibwerk, Lochstreifenleser, '
                         'Lochbandstanzer); 5 = Voreinstellung, 0 = stumm. Beispiel: --TON=5955. Wirkungslos mit --STUMM.')
    ap.add_argument('--LS-LESER-TYP', '--ls-leser-typ', dest='ls_leser_typ', default='303', type=I.ls_leser_typ_arg, metavar='303|FS751',
                    help='Lochbandleser-Typ (gilt fuer beide Leser): 303 = elektrisch ueber Metallbuersten, 130 Zeichen/s (Standard), FS751 = optoelektronisch, 750 Zeichen/s. '
                         'Mit FS751 klingt auch der Leser anders (ton/sw_toene/ls_fs751_*.wav, G4-024).')
    ap.add_argument('--TASTATUR', '--tastatur', dest='TASTATUR', default='de', metavar='de|en',
                    help='Tastaturbelegung des Rechners (Standard de). Wirkt beim Abspielen einer Klickspur (AltGr-Zeichen unter X11) und im Protokoll; '
                         'beim echten Tippen gilt die Belegung des Betriebssystems.')
    ap.add_argument('--HWCHECK', '--hwcheck', dest='HWCHECK', action='store_true', help='zweites Fenster mit BZ, BR, Spur/Sektor, AC und <<AR>> (oktal), bleibt aufgeblendet')
    ap.add_argument('--BASP', '--basp', dest='basp', default=None, metavar='abcdef')
    ap.add_argument('--C8205Z', '--c8205z', dest='c8205z', nargs='?', const='', default=None, metavar='VERZ',
                    help='Zusatztrommeln des C 8205Z einschalten (Standard: aus): 5k00 030 waehlt ZT d = k - 1 (k = 1..4: 5100 = ZT0 ... 5400 = ZT3), zzz0 bbbb 601 gibt die HT-Spur bbbb auf die ZT-Spur zzz0 aus, '
                         'zzz0 bbbb 661 liest sie zurueck; ein Befehl dauert rund 81 bis 86 ms (Zeitmodell, C-Modul zt_modul). Die Trommeln liegen als zt1.txt .. zt4.txt in VERZ (Standard: Trommel/ZT/)')
    # in GRAFIK wirkungslos, ohne Fehler (GRAFIK_Beschreibung §11 (alt: Dok. 04 Abschnitt 2.5), Review F-13)
    for name in ('--out', '--pruefe-stanzer1', '--pruefe-sw-ausgabe', '--k0', '--sw-ausgabe', '--zwischenablage',
                 '--lochbandleser1', '--lochbandleser2', '--lochbandstanzer1'):
        ap.add_argument(name)
    for name in ('--knotentest', '--NO-TERMOUT', '--SW-TERMINAL', '--version'):
        ap.add_argument(name, action='store_true')
    # Gerueste dieser Stufe (entfallen mit dem Pult-Fenster in Stufe 2): Tastenfolge und K0-Zeichen von der Kommandozeile
    ap.add_argument('--entwickler-tasten', metavar='"H G M+ E M- K1 R"', help='Stufe-1-Geruest: Pult-Tasten nacheinander druecken')
    ap.add_argument('--entwickler-k0', metavar='DATEI', help='Stufe-1-Geruest: K0-Zeichen (eines je Zeile) in die Warteschlange legen')
    ap.add_argument('--ohne-fenster', action='store_true', help='Stufe-1-Verhalten ohne Pult-Fenster (wird auch bei --entwickler-tasten/-k0 angenommen)')
    ap.add_argument('--pult-protokoll', action='store_true', help='Entwickler: jeden Pult-Klick mit Ergebnis und Grund auf stderr ausgeben')
    ap.add_argument('--DEBUGLOG', '--debuglog', dest='DEBUGLOG', nargs='?', const='c8205_grafik_debug.log', default=None, metavar='DATEI',
                    help='Fehlersuche: Protokoll aller Mausereignisse, Fokus, Tasten und Rechnerzustaende in DATEI (Standard c8205_grafik_debug.log im aktuellen Ordner)')
    ap.add_argument('--AUFZEICHNUNG', '--aufzeichnung', dest='AUFZEICHNUNG', nargs='?', const=SPUR_STANDARD, default=None, metavar='DATEI',
                    help=f'Klicks auf die Pult-Tasten mit Zeitabstand in DATEI aufzeichnen (Standard {SPUR_STANDARD}); mit --DEBUGLOG automatisch (DEBUGLOGNAME_klickspur.txt)')
    ap.add_argument('--WIEDERGABE', '--wiedergabe', dest='WIEDERGABE', nargs='?', const=SPUR_STANDARD, default=None, metavar='DATEI',
                    help=f'Debug: eine aufgezeichnete Klickspur (Standard {SPUR_STANDARD}) im selben Zeitabstand selbst abspielen; schaltet --DEBUGLOG ein')
    ap.add_argument('--NETZ-EIN', '--netz-ein', dest='netz_ein', action='store_true',
                    help='mit Pult-Fenster: einmal automatisch auf den Netzschalter (Schluesselschalter) klicken; danach Bedienung wie gewohnt (ohne Fenster ist das Netz ohnehin sofort ein)')
    ap.add_argument('--netz-schnell', action='store_true', help='Entwickler: Hochlauf und Auslauf auf 0,3 s verkuerzen (nur fuer Pruefungen)')
    ap.add_argument('--PULTPORT', '--pultport', dest='PULTPORT', nargs='?', const='8205', default=None, metavar='NNNN',
                    help='Signalschnittstelle fuer den Bedien-Commander: lokalen TCP-Port 127.0.0.1 oeffnen (Standard 8205); schliesst sich mit '
                         '--WIEDERGABE, --AUFZEICHNUNG, --DEBUGLOG, --ohne-fenster, --entwickler-tasten und --entwickler-k0 aus (Rueckgabecode 16)')
    ap.add_argument('--VIRTUELLPULT', '--virtuellpult', dest='VIRTUELLPULT', nargs='?', const='8205', default=None, metavar='NNNN',
                    help='GRAFIK ohne Fenster (kein Tk) mit Pult-Logik und Pult-Port (Standard 8205): komplette Bedien-Commander-Ablaeufe in der Cloud (Aufgabe 025). Oeffnet den Port selbst '
                         '(kein --PULTPORT noetig); braucht --STUMM, --netz-schnell bleibt frei waehlbar; schliesst sich mit --PULTPORT, --ohne-fenster, --entwickler-tasten, '
                         '--entwickler-k0, --WIEDERGABE, --AUFZEICHNUNG und --DEBUGLOG aus (Rueckgabecode 16). Das Papier des Schreibwerks geht in die Papierdatei (SW1-ENDLOSPAPIER).')
    ap.add_argument('tests', nargs='*')            # entfaellt in GRAFIK: ignoriert
    args = ap.parse_args(argv)
    if args.VIRTUELLPULT is not None:               # Aufgabe 025 B3: Pruefung vor allem anderen, ohne Tk-Import; Meldung, Rueckgabecode 16, kein stilles Weiterlaufen
        if not (args.VIRTUELLPULT.isascii() and args.VIRTUELLPULT.isdigit() and 1 <= int(args.VIRTUELLPULT) <= 65535):
            print(f'\nFEHLER: --VIRTUELLPULT: Portnummer 1 bis 65535 erwartet, erhalten: {args.VIRTUELLPULT!r}', file=sys.stderr)
            return RC_START
        if not args.STUMM:
            print('\nFEHLER: --VIRTUELLPULT braucht --STUMM (kein Ton ohne Fenster)', file=sys.stderr)
            return RC_START
        for flag, name in ((args.PULTPORT is not None, '--PULTPORT'), (args.ohne_fenster, '--ohne-fenster'), (args.entwickler_tasten, '--entwickler-tasten'),
                           (args.entwickler_k0, '--entwickler-k0'), (args.WIEDERGABE is not None, '--WIEDERGABE'),
                           (args.AUFZEICHNUNG is not None, '--AUFZEICHNUNG'), (args.DEBUGLOG is not None, '--DEBUGLOG')):
            if flag:
                print(f'\nFEHLER: --VIRTUELLPULT und {name} schliessen sich aus', file=sys.stderr)
                return RC_START
    if args.PULTPORT is not None:                   # Commander-Beschreibung Abschnitt 11.6: Meldung beim Start, Rueckgabecode 16, kein stilles Weiterlaufen
        if not (args.PULTPORT.isascii() and args.PULTPORT.isdigit() and 1 <= int(args.PULTPORT) <= 65535):
            print(f'\nFEHLER: --PULTPORT: Portnummer 1 bis 65535 erwartet, erhalten: {args.PULTPORT!r}', file=sys.stderr)
            return RC_START
        for flag, name in ((args.WIEDERGABE is not None, '--WIEDERGABE'), (args.AUFZEICHNUNG is not None, '--AUFZEICHNUNG'),
                           (args.DEBUGLOG is not None, '--DEBUGLOG')):
            if flag:
                print(f'\nFEHLER: --PULTPORT und {name} schliessen sich aus', file=sys.stderr)
                return RC_START
        for flag, name in ((args.ohne_fenster, '--ohne-fenster'), (args.entwickler_tasten, '--entwickler-tasten'),
                           (args.entwickler_k0, '--entwickler-k0')):
            if flag:
                print(f'\nFEHLER: --PULTPORT braucht das Pult-Fenster und laesst sich nicht mit {name} verbinden', file=sys.stderr)
                return RC_START
    if args.takt_pfad and args.trommelzeit == 'alt':
        print('\nFEHLER: --taktprotokoll braucht die virtuelle Zeit: --trommelzeit echt oder schnell (in "alt" gibt es sie nicht)', file=sys.stderr)
        return RC_START
    if args.takt_max < 0:
        print('\nFEHLER: --takt-max darf nicht negativ sein', file=sys.stderr)
        return RC_START
    if args.befehle_max < 0:
        print('\nFEHLER: --befehle-max darf nicht negativ sein', file=sys.stderr)
        return RC_START

    if args.modus.upper() != 'GRAFIK':
        print(f'FEHLER: unbekannter Modus {args.modus!r} (dieses Programm kennt nur GRAFIK)', file=sys.stderr)
        return RC_START
    import grafik_tastatur as TAST
    try:
        args.TASTATUR = TAST.setze(args.TASTATUR)
    except ValueError as e:
        print(f'FEHLER: --TASTATUR: {e}', file=sys.stderr)
        return RC_START
    if args.basp is not None and not (len(args.basp) == 6 and set(args.basp) <= {'0', '1'}):
        print(f'FEHLER: --BASP: sechs Ziffern 0/1 erwartet, erhalten: {args.basp!r}', file=sys.stderr)
        return RC_START

    for attr, ordner in (('leser1', 'Leser1'), ('leser2', 'Leser2'), ('stanzer1', 'Stanzer1')):
        if getattr(args, attr) is None:
            setattr(args, attr, os.path.join(here, 'virtuelle_Geraete', ordner))
    try:
        pruefe_verschieden(args.leser1, args.leser2)
    except KonfigFehler as e:
        print(f'\nFEHLER: {e}', file=sys.stderr)
        return RC_START

    # Klickspur: --WIEDERGABE ist Debug-Modus (schaltet --DEBUGLOG ein); --DEBUGLOG zeichnet automatisch auf, ausser waehrend einer Wiedergabe
    args.wiedergabe_ereignisse, args.wiedergabe_kopf, args.aufzeichnung_pfad = None, {}, args.AUFZEICHNUNG
    if args.WIEDERGABE:
        import grafik_debuglog as DL0
        try:
            args.wiedergabe_kopf, args.wiedergabe_ereignisse = DL0.lade_klickspur(args.WIEDERGABE)
        except ValueError as e:
            print(f'\nFEHLER: {e}', file=sys.stderr)
            return RC_START
        if args.aufzeichnung_pfad and os.path.abspath(args.aufzeichnung_pfad) == os.path.abspath(args.WIEDERGABE):
            print('\nFEHLER: --AUFZEICHNUNG und --WIEDERGABE nennen dieselbe Datei', file=sys.stderr)
            return RC_START
        if not args.DEBUGLOG:
            args.DEBUGLOG = 'c8205_grafik_debug.log'
            print('Hinweis: --WIEDERGABE ist ein Debug-Modus, --DEBUGLOG wurde eingeschaltet.', file=sys.stderr)
    elif args.DEBUGLOG and not args.aufzeichnung_pfad:
        args.aufzeichnung_pfad = os.path.splitext(args.DEBUGLOG)[0] + '_klickspur.txt'
    if args.DEBUGLOG:
        import platform
        import grafik_debuglog as DL
        DL.starten(args.DEBUGLOG)
        log('START', f'Grafik {VERSION_GRAFIK}, Debuglog {DL.VERSION_DEBUGLOG}, Python {sys.version.split()[0]}, {platform.platform()}, Tastatur {args.TASTATUR}, Aufruf: {sys.argv}')
        print(f'Debug-Log wird geschrieben: {os.path.abspath(args.DEBUGLOG)}', file=sys.stderr)
    trommel = None
    zt = None
    r = None
    takt = None
    befehle = None
    papier = None
    rc = RC_OK
    try:
        try:
            graph = lade_graph(args.mdverz)
            trommel = GrafikTrommel(args.trommel, basp=args.basp, zeitmodell=args.trommelzeit)
        except KonfigFehler as e:
            print(f'\nFEHLER: {e}', file=sys.stderr)
            return RC_START
        if args.c8205z is not None:
            from grafik_zt import GrafikZT
            zt = GrafikZT(args.c8205z or os.path.join(here, 'Trommel', 'ZT'), trommel)
            I.ZT = zt                           # Machine.__init__ uebernimmt I.ZT als m.zt (a005: 601/661, a028: 5k00 030)
        r = Rechner(graph, trommel, pult_modus=True)
        if args.takt_pfad:                      # G4-025: Taktmitschrift (nur mit virtueller Zeit, oben geprueft)
            import grafik_takt as TP
            try:
                takt = TP.TaktProtokoll(args.takt_pfad, maximum=args.takt_max, zeitmodell=args.trommelzeit, vt0=trommel.vt)
            except OSError as e:
                print(f'\nFEHLER: Taktprotokoll nicht schreibbar: {e}', file=sys.stderr)
                return RC_START
            r.takt_einhaengen(takt)
        if args.befehls_pfad:                   # G4-033: Befehlsprotokoll (BZ: Maschinenwort je abgearbeitetem Befehl)
            import grafik_befehlslog as BL
            try:
                befehle = BL.BefehlsLog(args.befehls_pfad, maximum=args.befehle_max)
            except OSError as e:
                print(f'\nFEHLER: Befehlsprotokoll nicht schreibbar: {e}', file=sys.stderr)
                return RC_START
            r.befehlslog_einhaengen(befehle)
        richte_geraete_ein(r, args.leser1, args.leser2, args.stanzer1)
        if befehle is not None:
            r.befehlslog_geraete_einhaengen(befehle)
        if args.entwickler_k0:
            for z in open(args.entwickler_k0, encoding='utf-8'):
                z = z.rstrip('\r\n')
                if z and not z.startswith('#'):
                    r.m.k0.einspeisen(z if len(z) == 1 else z.strip())
            r.m.k0.ende_wenn_leer = True
        if args.VIRTUELLPULT is not None:
            return virtuell_betrieb(r, args, here)
        if not (args.ohne_fenster or args.entwickler_tasten or args.entwickler_k0):
            return pult_betrieb(r, args, here)
        papier = papier_anlegen(here, r)        # Aufgabe 025 A6: auch ohne Fenster legt jeder Lauf die Papierdatei an (ohne Eingabe: kein Echo, keine Ruecktaste)
        if args.WIEDERGABE or args.AUFZEICHNUNG:
            print('Hinweis: --AUFZEICHNUNG/--WIEDERGABE wirken nur mit dem Pult-Fenster.', file=sys.stderr)
        if args.HWCHECK:
            print('Hinweis: --HWCHECK wirkt nur mit dem Pult-Fenster (nicht mit --ohne-fenster, --entwickler-tasten, --entwickler-k0).', file=sys.stderr)       # finally unten schliesst die Trommel
        # G4-026: Ohne Pult-Fenster schaltet GRAFIK das Netz selbst: Netz-Ein am Anfang (hier gibt es keinen Hochlauf), Netz-Aus, sobald der Rechner
        # NETZ_AUS_NACH_S Sekunden keine Befehlsgrenze mehr durchlaufen hat (z. B. wartet er im Eingabe-Halt auf einen leeren Leser). Kein Schalter.
        print('Netz ein (automatisch, ohne Pult-Fenster)', file=sys.stderr)
        netz_wache = NetzAutoAus(r, NETZ_AUS_NACH_S)
        netz_wache.start()
        try:
            if args.entwickler_tasten:
                for t in args.entwickler_tasten.split():
                    netz_wache.lebenszeichen()
                    r.taste(t)
                    res = r.lauf_wenn_gewuenscht()
                    if res is not None and not res['ok']:
                        print('LAUF NICHT ORDNUNGSGEMAESS BEENDET:', res['grund'], file=sys.stderr)
        except (KeyboardInterrupt, GrafikAbbruch):
            if not netz_wache.ausgeloest:
                raise
            print(f'Netz aus (automatisch): der Rechner hat {NETZ_AUS_NACH_S:g} s keinen Befehl mehr ausgefuehrt (Eingabe-Halt ohne Zeichen).', file=sys.stderr)
            leser_in_den_korb(r)                    # G4-029: auch beim automatischen Netz-Aus
        finally:
            netz_wache.stop()
        m = r.m
        print(f'Ende: {r.letzter_grund} | BZ={octs(m.BZ,4)} AC={octs(m.AC,11)} AR={octs(m.AR,4)} | '
              + ' '.join(f'{k}={m.fl[k]}' for k in ('FE', 'FUE', 'BS', 'US', 'E', 'A', 'V1', 'V2')))
        if r.sw.alles():
            print('SW-Ausgabe:', repr(r.sw.alles()))
        print('Trommel:', trommel.statistik())
        if takt is not None:
            takt.schliessen()
            print('Taktprotokoll:', takt.zusammenfassung())
        if befehle is not None:
            befehle.schliessen()
            print('Befehlsprotokoll:', befehle.zusammenfassung(), file=sys.stderr if args.befehls_pfad == '-' else sys.stdout)
        if zt is not None:
            print('Zusatztrommeln:', zt.statistik())
    except (KeyboardInterrupt, GrafikAbbruch):
        print('\nABBRUCH durch den Benutzer (Strg+C)', file=sys.stderr)
        rc = RC_ABBRUCH
    finally:
        if takt is not None:
            takt.schliessen()                   # idempotent; schreibt die Endzeile auch bei Abbruch oder Pult-Betrieb
        if befehle is not None:
            befehle.schliessen()                # idempotent (G4-033)
        if papier is not None:
            papier.schliessen()                 # Aufgabe 025: idempotent
        if zt is not None:
            zt.schliessen()                     # vor der Haupttrommel (der Empfaengerthread greift auf sie zu)
        I.ZT = None
        if trommel is not None:
            trommel.schliessen()
    return rc


if __name__ == '__main__':
    sys.exit(hauptprogramm())
