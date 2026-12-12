#!/usr/bin/env python3
"""gk_ausgabe_test_gen.py 0.01-001 -- erzeugt gk_ausgabe_test.asm (Test-Band) aus gk_ausgabe.asm (UP-Fassung).

Die UP gk_ausgabe und gk_eingabe stehen nur in ../gk_ausgabe.asm. Dieser Generator setzt davor den Titel und den
Testvorspann (#TROMMEL, #BZ, Tastenfolge, K0-Datei, Soll) und haengt hinter die UP das Testhauptprogramm
(relativ ab 02000, liest 11 Zahlen von K0 und gibt jede aus). Ergebnis: ../gk_ausgabe_test.asm (nicht von Hand aendern).
Aufruf (von irgendwo): python3 -I Assembler/Projekt_Gleitkomma/gen/gk_ausgabe_test_gen.py ; asm_und_test.sh ruft ihn selbst auf.
Rueckgabe 0 ok, 1 wenn die Marken start/ende: in gk_ausgabe.asm fehlen.
"""
import os
import sys

ORDNER = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
QUELLE = os.path.join(ORDNER, "gk_ausgabe.asm")
ZIEL = os.path.join(ORDNER, "gk_ausgabe_test.asm")

TITEL = [
    "; gk_ausgabe_test.asm  --  Projekt_Gleitkomma: TEST-BAND zu gk_ausgabe.asm (UP gk_ausgabe und gk_eingabe plus Testhauptprogramm)",
    "; ERZEUGT von gen/gk_ausgabe_test_gen.py aus gk_ausgabe.asm: nicht von Hand aendern, die UP aendert man in gk_ausgabe.asm.",
    "; Laden: 212000. (Leitadresse 2000), dann Band gk_ausgabe_test.obj (Leser 1). Start: 104000000. (Sprung nach 4000 = Leitadresse 2000 + equ 02000).",
    "; Eingabe: Zahlen mit Punkt beenden, z. B. 56,789. ; Ausgabe: +0,56789000e+02. Das Hauptprogramm liest 11 Zahlen. Andere Leitadresse L: Start 10 (L+2000) 000 .",
    ";",
]

TESTKOPF = """;#TROMMEL=LEER
;#PROT STUFE=2
;#BZ=1777
;#TASTENFOLGE H SW=1 M+ E M- R
; Test: Befehlszaehler 1777 (#BZ), Tastenfolge H SW=1 M+ E M- R (E zaehlt 1 dazu: Start bei 02000); Schalter SW=1 noetig fuer die K0-Eingabe von e und WRZL.
; --k0 datei=Test-virtuelleGeraete/T-SW-Eingabe/gk_ausgabe.txt
; --sw-ausgabe Test-virtuelleGeraete/SW-Ausgabe/gk_ausgabe
; --pruefe-sw-ausgabe Test-Ergebnisvergleiche/gk_ausgabe-sw-ausgabe.txt
"""

START_TEST = "                start                ; Zaehlung beginnt bei 0000 (relativ): die UP ab 0000, das Testhauptprogramm ab 02000"

HAUPT = """; ===== TESTHAUPTPROGRAMM, relativ ab 02000 (Zahl lesen, mit gk_eingabe wandeln, mit gk_ausgabe drucken).
; Die UP liegen relativ ab 0000 (aus gk_ausgabe.asm), die Lage bestimmt der Lader (Leitadresse, durch 0100 teilbar).
                equ     02000        ; relative Adresse 02000
haupt:          ANWAHL  K2           ; Kanal 2 = Schreibwerk
                KB                   ; Schreibwerk auf Kleinbuchstaben (KB) schalten
                WRZL                 ; Zeilenschaltung, danach ist K0 (Eingabe) angewaehlt
lese:           211     rwe          ; Rueckkehrwort der Eingabe
                240     gk_rueck_ein ; in die Rueckkehrzelle von gk_eingabe
                000     gk_eingabe   ; Zahl einlesen, Ergebnis im AC
nache:          240     zw           ; gk-Zahl merken
                ANWAHL  K2           ; Kanal 2 = Schreibwerk
                KB                   ; Schreibwerk auf Kleinbuchstaben (KB) schalten
                211     rwa          ; Rueckkehrwort der Ausgabe
                240     gk_rueck     ; in die Rueckkehrzelle von gk_ausgabe
                211     zw           ; gk-Zahl in den AC
                000     gk_ausgabe   ; Zahl ausgeben
nacha:          WRZL                 ; Zeilenschaltung, danach ist K0 (Eingabe) angewaehlt
                211     zn           ; Zaehler
                220     #1           ; - 1
                240     zn           ; merken
                050     lese         ; noch nicht fertig: naechste Zahl
                020     0            ; Halt
rwe:            da      nache        ; Rueckkehrwort der Eingabe
rwa:            da      nacha        ; Rueckkehrwort der Ausgabe
zw:             db      1            ; gelesene gk-Zahl
zn:             dw      10           ; Zaehler: 11 Zahlen
; ===== ENDE TESTHAUPTPROGRAMM
"""


def main():
    quelle = open(QUELLE, encoding="utf-8").read().split("\n")
    try:
        i_start = next(i for i, z in enumerate(quelle) if z.split(";")[0].split()[:1] == ["start"])
        i_ende = next(i for i, z in enumerate(quelle) if z.startswith("ende:"))
    except StopIteration:
        print("FEHLER: start oder ende: fehlt in " + QUELLE)
        return 1
    kopf = quelle[:i_start]
    body = [START_TEST] + quelle[i_start + 1:i_ende]
    rest = quelle[i_ende:]
    aus = TITEL + kopf + TESTKOPF.rstrip("\n").split("\n") + body + HAUPT.rstrip("\n").split("\n") + rest
    open(ZIEL, "w", encoding="utf-8").write("\n".join(aus))
    print("gk_ausgabe_test_gen: %s geschrieben (%d Zeilen)" % (ZIEL, len(aus)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
