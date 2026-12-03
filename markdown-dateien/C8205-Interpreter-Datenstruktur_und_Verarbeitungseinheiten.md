# ** Datenstrukturen **

Version: 0.95-024

Namensbereiche: Flags, Register, Felder des Befehlswortes sowie die Knoten und
   Konnektoren der Knotentabelle sind getrennte Beschreibungsbereiche. Innerhalb
   eines Bereichs muss jeder Name eindeutig sein, zwischen Bereichen dürfen gleiche
   Namen vorkommen (z.B. Flag A und Feld A, Feld B und Konnektor B) und sind
   voneinander unabhängig. Wird ein Name außerhalb seines Bereichs benutzt,
   wird er qualifiziert: "Flag A", "Feld A".
   <> gelten an Stelle einer Qualifizierung, da sie nur bei Registern und Speicherinhalten vorkommen.


Zahlensysteme: Original-Zahlen in Befehlen, Registern und im Speicher sind oktal (außer
   ausdrücklich als dual oder dezimal gekennzeichnet). Element-Referenznummern
   dieses Dokuments sind immer dezimal.

Übersicht der Zahlendarstellungen: **Alle Zahlen- und Datenformate des Projekts sind nur in diesem Dokument beschrieben**, im Vergleich
nebeneinander. Andere Dokumente (BIS, Assembler, Standardmakros, Handbuch) beschreiben sie nicht noch einmal, sondern verweisen auf
diesen Abschnitt. Der Rechner selbst kennt nur die Dualzahl (Addition und Subtraktion sind verdrahtet); alle übrigen Darstellungen
sind Konventionen von Programmen. Das BIS ist auf keine Darstellung beschränkt: es verarbeitet Maschinenwort-Festkomma,
FIPS-Festkomma, FIPS-V-Festkomma, Gleitkomma und Text.

| Darstellung | Aufbau im 33-Bit-Wort | Wort und Wert | Beispiel (Wort oktal) | Verwendung | Assembler | Beschrieben in |
|---|---|---|---|---|---|---|
| **Maschinenwort-Festkomma** (ganze Zahl), alle 33 Stellen: Komma hinter z₃₂ | z₀ Vorzeichen, z₁–z₃₂ Ziffern | Wort = Wert | 302 = `00000000456`, −14 = `77777777762` | Rechner-Konvention (Programmieranleitung 6.2); vom BIS verarbeitet | `dw 302` | Abschnitt „Ganze Zahl im Maschinenwort“ |
| **FIPS-Festkomma** (ganze Zahl), z₃₂ frei: Komma hinter z₃₁ (Quellbezeichnung im BIS: „Festkommazahl, Komma hinten“, K. h.) | z₀ Vorzeichen, z₁–z₃₁ Ziffern, z₃₂ frei | Wort = 2 · Wert (negativ: Zweierkomplement über z₀ bis z₃₁) | 302 = `00000001134`, −14 = `77777777744` | System FIPS 1; BIS (Ein- und Ausgabe); Makro `FK_MATH` | `dwf 302` (schreibt das Wort 2 · Wert); `dw 604` (das Wort unmittelbar) | Abschnitt „FIPS-Festkommazahl“ |
| **FIPS-V-Festkomma** (variables Festkommaformat), Normalwort | z₀ Vorzeichen, z₁–z₃₂ Betrag (Betragsdarstellung, kein Zweierkomplement) | z = ± Betrag | +302 = `00000000456`, −14 = `40000000016` | System FIPS V; BIS | `dw 040000000016` | Abschnitt „FIPS-V-Festkommazahl“ |
| **FIPS-V-Festkomma**, Miniwort und Füllwort | z₀ Vorzeichen (nur für das Miniwort), z₁–z₁₂ Füllwort (nur positiv, ohne Vorzeichen), z₁₃–z₃₂ Miniwort (Betrag) | Miniwort ± m, Füllwort f | M = +1000 = `00000001750`; F = 100, M = −5 = `40620000005` | System FIPS V; BIS | – | Abschnitt „FIPS-V-Festkommazahl“ |
| **FIPS-V-Festkomma**, Doppelwort | zwei aufeinanderfolgende Zellen: Normalwort (Zelle a, Vorzeichen in z₀) und Füllwort der Zelle a + 1, mit 2³² bewertet; 44 Bit Betrag | z = ± (f · 2³² + n) | +10¹¹ = `11035564000` + `00134000000` | System FIPS V; BIS | – | Abschnitt „FIPS-V-Festkommazahl“ |
| Gleitkomma, intern (Basis 2) | z₀ Vorzeichen, z₁–z₆ Exponent e′ = e + 32, z₇–z₃₂ Mantisse | z = ± m · 2ᵉ | −16 = `62600000000` | Programmkonvention; das BIS übernimmt sie | `dwg -16` | Abschnitt „Gleitkommazahlen, interne Darstellung“ |
| Gleitkomma, extern (Basis 10) | Dezimalschreibweise oder ± m · 10ᴱ, höchstens 8 Mantissenziffern | Text der Ein- und Ausgabe | – | BIS (Ein- und Ausgabe) | – | Abschnitt „Gleitkommazahlen, externe Darstellung“ |
| Tetraden | 8 Tetraden linksbündig z₀–z₃₁, z₃₂ frei | 8 Dezimalziffern ohne Vorzeichen | 28136905 = `12011551012` | BIS (nur Ein- und Ausgabe, keine Rechnung) | `dw 012011551012` | Abschnitt „Tetradendarstellung“ |
| **Text, FIPS** (5 Zeichen je Wort, Schlüsselnummern) | z₀–z₂ (t₁₀) beliebig, meist 0; z₃–z₃₂: fünf Schlüsselnummern zu je 6 Bit (2 Oktalziffern), das erste Zeichen links; z₃₂ gehört zum 5. Zeichen | kein Zahlenwert; Schlüsselnummer 77 = Ende des Textes | GB D KB 4 a = `03724570421` | System FIPS (Aufruf mit Systembefehl und Anfangsadresse, Ausgabeprogramm) | – (`katf` (Doku 3.3.21, ab c82ass 1.04-006); von Hand als Oktalzahl, `dw 003724570421`) | Abschnitt „Textdarstellung (FIPS)“ |
| Text, Zeichen (Ausgabezeichen, Assembler) | Zeichenkodes: `C8205-Interpreter-Kodetabellen.md`; mehrere Zeichen je Wort (4 oder 5) | – | – | Schreibwerk, BIS | `dt`, `dto`, `dtm`, `dz`, `kat4`, `kat5`, `kat6` | Assemblerdokumentation 3.3.9 bis 3.3.10, 3.3.18 bis 3.3.20 |

Das Maschinenwort ist eine ganze Zahl (Komma hinter z₃₂); Addition und Subtraktion sind verdrahtete Befehle. Die FIPS-Festkommazahl ist ebenfalls eine ganze Zahl (Komma hinter z₃₁). Einen Unterschied im Wortaufbau gibt es zwischen Maschinenwort (33 Stellen) und FIPS (z₃₂ frei).

Welche Formate die Eingabekennzeichen K₁ des BIS einlesen, zeigt die Tabelle in `C8205-Interpreter-BIS.md`.

Die Abbildungen Z1 bis Z9 zeigen die Formate auf den 33 Bit des Maschinenworts (Stelle z₀ links, z₃₂ rechts); die Einzelabbildungen stehen bei der Beschreibung des jeweiligen Formats. Farben: Vorzeichen orange, Ziffern und Wertstellen blau, Exponent grün, nicht benutzte Stellen grau schraffiert, das gedachte Komma ein schwarzer Strich; im Beispielwort ist eine 1 ein ausgefülltes Feld, darunter stehen die Oktalziffern. Gezeichnet mit `PDF/pdf-layout-scripte/zeichne_zahlenformate.py` (PNG und SVG in `abbildungen/`).

![Zahlenformate auf den 33 Bit](abbildungen/C8205-Abb-Format_Uebersicht.png)

*Abbildung Z1: Die Zahlen- und Datenformate im Vergleich auf den 33 Bit des Maschinenworts.*

Dualzahlen (Maschinenwort; Abbildung Z2 im folgenden Abschnitt)

- Bei der Ausführung der verdrahteten Rechenbefehle (Addition,
  Subtraktion) wird das interne Wort vom Rechner als **Dualzahl in
  Festkommadarstellung** interpretiert.
- **z₀** enthält das **Vorzeichen**.
- **z₃₂** ist das **niederwertigste Bit** (z₁ demnach das höchstwertige
  Betragsbit, unmittelbar nach dem Vorzeichenbit), bei vorzeichenlosen Zahlen ist z₀ das höchstwertige Bit.
- Negative Zahlen werden als **Zweierkomplement** dargestellt:
  dabei werden alle Bits vor dem niedrigstwertigen mit 1
  besetzten Bit negiert (siehe Original-Abb. 7, hier nicht enthalten).


## Ganze Zahl im Maschinenwort

*(Programmieranleitung 6.2; Komma hinter z₃₂; nicht die FIPS-Festkommazahl)*

![Maschinenwort-Festkomma](abbildungen/C8205-Abb-Format_MW_Festkomma.png)

*Abbildung Z2: Maschinenwort-Festkomma, ganze Zahl (Komma hinter z₃₂); Beispiele 302 und −14.*

- Das Komma steht hinter z₃₂: das 33-Bit-Wort (11 Oktalziffern) wird als **ganze Zahl** interpretiert. Addition und Subtraktion sind
  verdrahtete Befehle.
- Positive Zahlen: z = Σ (i=1 bis 32) zᵢ · 2^(32−i), z₀ = 0. Negative Zahlen: Zweierkomplement z̃ = 2³³ − z, z₀ = 1.
  Die Null gilt als positiv.
- Zahlenbereich: −2³² ≤ z ≤ 2³² − 1. Die kleinste positive Zahl ist die Eins (Wort `00000000001`).
  Das ist der Bereich des Maschinenwortes; die Eingabe unter BIS ist enger (`C8205-Interpreter-BIS.md`).
- Multiplikation und Division (anders als Addition und Subtraktion) sind nicht verdrahtet, sondern werden durch
  Programme mit Gruppenbefehlen gebildet; die Stellung des Kommas legt dort die Programmierung fest
  (Programmieranleitung 6.2). Testaufträge: `Tests/bsp_6_2_*.txt`.

## FIPS-Festkommazahl

*(System FIPS 1 und BIS; Komma hinter z₃₁, z₃₂ frei; Quelle: FIPS-1-Dokumentation, Abschnitt 1.2 „Zahlendarstellung“, und BIS-Dokumentation, Abbildung „Fk-Zahl, K. h.“)*

![FIPS-Festkomma, ganze Zahl](abbildungen/C8205-Abb-Format_FIPS_Festkomma_ganz.png)

*Abbildung Z3: FIPS-Festkomma, ganze Zahl (Komma hinter z₃₁, z₃₂ frei, Wort = 2 · Wert); Beispiele 302 und −14.*

- **Zwei Darstellungen sind zu unterscheiden:** Das Maschinenwort (33 Dualstellen z₀ bis z₃₂, als Binär- oder Oktalzahl, Abschnitte „Dualzahlen“ und „Ganze Zahl im Maschinenwort“) belegt alle 33 Stellen.
  Die FIPS-Festkommazahl ist eine eigene, anders definierte Zahlendarstellung: „1“ in FIPS 1 bedeutet einfache Genauigkeit, ein Maschinenwort je Zahl. **Die Dualstelle z₃₂ wird zur Darstellung einer Festkommazahl nicht benutzt und bleibt frei**, eine FIPS-Festkommazahl hat nur 32 Stellen (z₀ bis z₃₁). Die Stelle z₃₂ ist in der Abbildung mit „\*“ bezeichnet: Sie ist die Kommastelle, die beim Dividieren mit FIPS-Festkommazahlen gebraucht wird. Beim Rechnen wird z₃₂ einfach mitgenommen und erst bei der Ausgabe zum Runden benutzt (das Makro `FK_MATH` rechnet so: Multiplikation und Division liefern das Ergebnis bis z₃₂, abgeschnitten, bei der Division ist z₃₂ die erste Kommastelle des Quotienten; Standardmakros-Dokumentation Abschnitt 9).
- Ganze Zahlen: Das Komma steht **zwischen z₃₁ und z₃₂** (Komma hinten, K. h.). Ein Komma wird nicht wirklich gesetzt, der Programmierer verfolgt eine gedachte Kommastellung.
- Positive ganze Zahlen: Z = Σ (i = 1 bis 31) zᵢ · 2^(31−i), z₀ = 0. Stellenwerte der Abbildung: z₁ = 2³⁰ (größte Stelle), …, z₃₁ = 2⁰ (kleinste Stelle), z₃₂ = „\*“ (kein Stellenwert der Zahl; Kommastelle bei der Division).
- Negative Zahlen: Zweierkomplement unter Berücksichtigung der Wortlänge von 32 Bit (z₀ bis z₃₁), z₀ = 1.
- Zahlenbereich: |Z| ≤ 2³¹ − 1 = 2 147 483 647. Die intern noch darstellbare Zahl Z = −2³¹ (nur z₀ besetzt) führt bei Dezimalverschiebung, dezimaler Konjunktion, Dezimalausgaben, Multiplikation und Division von Dezimalzahlen zum Überlauf (Fußnote der Quelle).
- Beispiele der Abbildung (Wort in 33 Dualstellen, z₃₂ = 0): 302 ist z₂₃, z₂₆, z₂₈, z₂₉, z₃₀ = 1, oktal `00000001134`; −14 ist oktal `77777777744`.
  **Das Maschinenwort ist also das Doppelte des FIPS-Zahlenwertes** (Wort = 2 · Wert, weil z₃₂ hinter der kleinsten Stelle frei bleibt). Dasselbe Wort `00000001134` ist als ganze Zahl im Maschinenwort 604.
- Für Zahlen, die vom BIS oder von FIPS-1-Programmen erzeugt oder gelesen werden (Ein- und Ausgabe, Fk-Ausgabe), gilt die FIPS-Festkommazahl; das passt zur Grenze 2³¹ − 1 der BIS-Eingabe (`C8205-Interpreter-BIS.md`) und zur Tetradendarstellung (t₀ endet bei z₃₁).
  Die verdrahtete Addition und Subtraktion arbeitet bei beiden Darstellungen gleich.
- **Assembler:** `dwf Z` schreibt das Wort 2 · Z (Assemblerdokumentation 3.3.6; z₃₂ = 0, Z dezimal, |Z| ≤ 2³¹ − 1, ohne `+`, Punkt und Exponent), `dw` das Wort unmittelbar (`dw 604` ergibt dasselbe Wort wie `dwf 302`). Die Festkomma-Unterprogramme `FK_MATH` rechnen mit diesem Wort (Standardmakros-Dokumentation Abschnitt 9).

## FIPS-V-Festkommazahl

*(System „FIPS v“ und BIS; Quelle: Dokumentation des Eingabeprogramms, Abschnitt „Dezimalzahlen“ und Abb. 2; dem BIS-Abschnitt 5 „FIPS-V“ zugeordnet)*

![FIPS-V, Normalwort](abbildungen/C8205-Abb-Format_FIPSV_Normalwort.png)

*Abbildung Z4: FIPS-V, Normalwort: Vorzeichen in z₀, Betrag in z₁ bis z₃₂ (Betragsdarstellung); Beispiele +302 und −14.*

![FIPS-V, Miniwort und Füllwort](abbildungen/C8205-Abb-Format_FIPSV_Miniwort.png)

*Abbildung Z5: FIPS-V, Miniwort (z₁₃ bis z₃₂) und Füllwort (z₁ bis z₁₂) in einer Zelle; Beispiele M = +1000 sowie F = 100 mit M = −5.*

![FIPS-V, Doppelwort](abbildungen/C8205-Abb-Format_FIPSV_Doppelwort.png)

*Abbildung Z6: FIPS-V, Doppelwort aus zwei aufeinanderfolgenden Zellen (Normalwort und Füllwort · 2³²), 44 Bit Betrag; Beispiele +10¹¹ und −10¹².*

- Das Eingabeprogramm wandelt die externe Dezimaldarstellung in die interne Dualdarstellung. Nach „Eingabe Dezimalwort“ steht der Betrag der
  Dualzahl in den Zellen 7610 (32 Bit) und 7612 (höherwertige Bit), ein negatives Vorzeichen in z₀ der Zelle 7607. Die Zellen 7607, 7610 und 7612 bilden
  zusammen den Pseudoakkumulator AC; von ihm werden Dezimalzahlen in das Rechenregister R (Zellen 7611 und 7613, Vorzeichen in z₀ von 7611) und in den Hauptspeicher transportiert.
- **Normalwort** (eine Zelle): Betrag in z₁ bis z₃₂ (2³¹ … 2⁰), Vorzeichen in z₀ (0 = +, 1 = −). Wertebereich |z| ≤ 2³² − 1.
- **Miniwort** (eine Zelle): Betrag in z₁₃ bis z₃₂ (2¹⁹ … 2⁰, |m| ≤ 2²⁰ − 1), Vorzeichen in z₀. Im Hauptspeicher kann in derselben Zelle zusätzlich ein
  **Füllwort** stehen: z₁ bis z₁₂ (2¹¹ … 2⁰, 0 ≤ f ≤ 4095). Das Füllwort ist nur positiv und hat kein Vorzeichen.
- **Doppelwort**: ein Normalwort und das Füllwort der darauffolgenden Zelle, letzteres mit dem Faktor 2³² bewertet (2⁴³ … 2³²); Betrag also 44 Bit, |z| ≤ 2⁴⁴ − 1.
  Die freien Stellen der Zelle a + 1 können durch ein zusätzliches Miniwort belegt werden (Abb. 2 der Quelle).
- **Betragsdarstellung:** Die interne Darstellung von Dezimalworten im System „FIPS v“ unterscheidet sich auch beim Normalwort durch die Betragsdarstellung von der Interpretation
  durch Maschinenbefehle; eine Addition oder Subtraktion von Normalworten durch die entsprechenden Maschinenbefehle ist nicht möglich, wenn negative Werte auftreten
  (−14 ist hier `40000000016`, im Maschinenwort-Festkomma `77777777762`).
- Ein Komma wird bei der Eingabe nicht ausgewertet und nicht abgespeichert; der Programmierer muss die Kommastellung kennen und bei der Programmierung berücksichtigen. Nur Zahlen mit gleicher
  Kommastellung können ohne vorherige Verschiebung addiert oder subtrahiert werden; bei Multiplikation und Division ist der gewünschte Kommawert des Ergebnisses durch eine Verschiebung des Produkts
  bzw. des Dividenden vor der Division zu realisieren. Bei der Ausgabe ist die Kommastellung im Druckregister anzugeben. Die Bausteine B 2.4 („mit Kommainformation“, UP 7564, 7572) gehören dazu.
- **Vorzeichen:** Normalwort und Miniwort haben das Vorzeichen in z₀; das Füllwort hat keines (nur positiv). Beim Doppelwort steht das Vorzeichen in z₀ der Zelle a; z₀ der Zelle a + 1 gehört zu einem dort zusätzlich stehenden Miniwort.

## Gleitkommazahlen, interne Darstellung

*(Programmieranleitung 6.3, Abb. 28; Definitionen des*
Bausteininterpretiersystems BIS; die externe Darstellung steht im Abschnitt „Gleitkommazahlen, externe Darstellung“)

![Gleitkomma, intern](abbildungen/C8205-Abb-Format_Gleitkomma_intern.png)

*Abbildung Z7: Gleitkomma, intern: Vorzeichen, Exponent e′ = e + 32 und normalisierte Mantisse; Beispiele +16 und −16.*

- **Allgemeine halblogarithmische Schreibweise:** Jede Zahl lässt sich als Produkt aus Mantisse m und Basispotenz mit dem
  Exponenten e darstellen: z = ± m · Bᵉ (B = Basis des Zahlensystems). Damit die Darstellung eindeutig wird, gilt die
  Normalisierungsvorschrift B⁻¹ ≤ m < 1 (für z ≠ 0). Die Mantisse m bestimmt die Ziffernfolge von z, der Exponent e legt fest,
  an welcher Stelle der Mantisse das Komma steht.
- **Intern** (Basis B = 2, Definition des BIS): z = ± m · 2ᵉ mit der **normalisierten Mantisse** 0,5 ≤ |m| < 1 für z ≠ 0
  (dezimal betrachtet). Exponent, Betrag der Mantisse und Vorzeichen werden getrennt gespeichert. Die Gleitkommadarstellung ist
  reine Programmkonvention: Der Rechner kennt keine Gleitkommabefehle, das Programm interpretiert das Maschinenwort.
  Die externe Darstellung (Ein- und Ausgabe) und die Tetradendarstellung stehen in den folgenden Abschnitten.
- Aufteilung des Maschinenwortes:

| Bits | Inhalt | Breite |
|------|--------|--------|
| z₀ | Vorzeichen der Mantisse (0 = +, 1 = −), Vorzeichen-Betrags-Darstellung | 1 Bit |
| z₁ – z₆ | Maschinenexponent e′ = e + 32 = Σ (i=0 bis 5) eᵢ · 2ⁱ, höchstwertiges Bit e₅ = z₁, niederwertigstes e₀ = z₆ | 6 Bit |
| z₇ – z₃₂ | Mantissenbetrag m₁ m₂ … m₂₆ (m₁ = z₇, m₂₆ = z₃₂) | 26 Bit |

  Stellenwerte (Abbildung der BIS-Dokumentation): z₁ … z₆ tragen die Gewichte 2⁵, 2⁴, 2³, 2², 2¹, 2⁰ (Exponent e′); z₇ … z₃₂ tragen
  die Gewichte 2⁻¹, 2⁻², 2⁻³, …, 2⁻²⁴, 2⁻²⁵, 2⁻²⁶ (Mantisse m); z₀ ist das Vorzeichen (Vz).

- Vorzeichenstelle: für z ≥ 0 ist z₀ = 0, für z < 0 ist z₀ = 1.
- Um Vorzeichenrechnungen im Exponenten zu vermeiden, wird der tatsächliche Exponent intern um 2⁵ = 32 erhöht angegeben:
  e′ = e + 32.
- Die Mantisse ist **nicht** im Zweierkomplement abgelegt, sondern als Betrag mit getrenntem Vorzeichen z₀.
  Wegen der Normalisierung ist m₁ = 1: Bei allen Gleitkommazahlen außer der Gleitkommanull ist das Bit z₇ stets mit Eins besetzt.
- Exponentenbereich 0 ≤ e′ ≤ 63, also −32 ≤ e ≤ 31. Mantissenbereich 0,5 ≤ |m| ≤ 1 − 2⁻²⁶.
  Zahlenbereich: 2⁻³³ = 0,5 · 2⁻³² ≤ |z| ≤ (1 − 2⁻²⁶) · 2³¹ = 2³¹ − 2⁵, sowie z = 0.
  Die kleinste darstellbare positive Zahl ≠ 0 ist z = 0,5 · 2⁻³² = 2⁻³³.
- **Null:** Die Gleitkommanull entspricht der dualen Null, d. h. alle Dualstellen sind mit Null besetzt. Eindeutig mit
  mᵢ = 0 (i = 1 … 26) und e = −32, d. h. e′ = 0. Das ist das Wort `00000000000`
  (positive Null, z₀ = 0). Die Bitkombination „negative Null" (z₀ = 1, Rest 0) ist keine gültige Darstellung.
- Beispiel: z = −16 = −0,5 · 2⁵ ist `1 100101 10000000000000000000000000` (Vorzeichen, Exponent e′ = 37, Mantissenbetrag),
  oktal `62600000000`. Zum Vergleich z = +16 ist `22600000000`.
- Der Assembler schreibt Gleitkommawörter mit `dwg` (Assemblerdokumentation 3.3.7; z. B. `dwg -16` ergibt `62600000000`); ein Gleitkommawort lässt sich auch als
  Oktalzahl mit führender 0 mit `dw` angeben (−16: `dw 062600000000`).
- Folgerungen aus dem Aufbau (genutzt in den Beispielprogrammen 6.3.1 bis 6.3.3):
  - **Betrag:** Linksverschiebung (V¹) wirft z₀ heraus, anschließende Rechtsverschiebung setzt z₀ = 0 ein: |x|.
  - **Vorzeichenumkehr:** Addition der Konstante `40000000000` (nur z₀ gesetzt) kehrt z₀ um. Bei x < 0 entsteht dabei
    ein Überlauf (der Übertrag verlässt die Zahl), der durch einen nachfolgenden Überlaufsprung gelöscht werden muss,
    sonst hält der Rechner an. Die Null darf nicht umgekehrt werden (sonst „negative Null"); sie wird vorher mit dem
    Vergleichersprung 3 abgefangen.
  - **Betragsvergleich:** Weil der Exponent vor der Mantisse steht und beide bei normalisierten Zahlen mit z₀ = 0
    positiv geordnet sind, ordnen die Betragswörter (z₀ = 0) wie die ganzen Zahlen: |a| < |b| genau dann, wenn
    das Wort von |a| als ganze Zahl kleiner ist. Der markierte Einzelbefehl (Vergleicher setzen) genügt.
  - Testaufträge: `Tests/bsp_6_3_1_*.txt` (Betrag), `bsp_6_3_2_*.txt` (Vorzeichenumkehr), `bsp_6_3_3_*.txt` (Ordnen).

## Gleitkommazahlen, externe Darstellung

*(Konvention des BIS; Quelle: BIS-Dokumentation)*
- Die Quelle beschreibt das Programmsystem BIS, nicht die Rechner-Hardware. Die externe Darstellung und der Eingabezahlenbereich
  gelten daher für die Ein- und Ausgabe unter BIS.
- Die **externe** Darstellung einer Gleitkommazahl (Ein- und Ausgabe) kennt zwei Formen: die übliche Dezimalschreibweise
  oder die Gleitkommadarstellung, die sich für Mantisse und Exponent auf das Dezimalsystem bezieht: z = ± m · 10ᴱ.
- Normalisierungsvorschrift: 0,1 ≤ m < 1 (für z ≠ 0). Der Exponent E wird **nicht** erhöht (anders als intern e′ = e + 32);
  er besteht aus Vorzeichen und Betrag: E = ± |E|.
- **Form der externen Gleitkommazahl:** Vorzeichen der Mantisse, höchstens acht dezimale Mantissenziffern m₁ m₂ … m₈,
  Exponentenvorzeichen und Exponent E; Schreibweise z = (±) m₁m₂m₃m₄m₅m₆m₇m₈ (±) E (die Vorzeichen in Klammern sind optional).
- **Eingabezahlenbereich:** Da E bei der Eingabe nicht größer als 8 sein darf, gilt |z| ≤ (1 − 10⁻⁸) · 10⁸. Die kleinste
  eingebbare positive Zahl ≠ 0 ist z = 0,1 · 10⁻⁸ = 10⁻⁹. Die Grenzen je Eingabekennzeichen K₁ stehen in `C8205-Interpreter-BIS.md`.
- **Dezimalschreibweise:** z = (±) a,b. Der Eingabezahlenbereich ist derselbe: |z| ≤ (1 − 10⁻⁸) · 10⁸. Die größte eingebbare
  Zahl ist 99 999 999, die kleinste ≠ 0 ist 0,000000001.
- **Genauigkeit (handschriftlicher Randvermerk der Quelle):** m = 26 Dual = 7 Dezimalstellen; nur 7 Dezimalziffern lassen sich
  genau verarbeiten. Die achte Mantissenziffer der externen Form ist daher nicht mehr exakt darstellbar.
- Die externe Darstellung ist wie die interne reine Konvention des Programmsystems (BIS) bzw. des Programms; der Rechner selbst kennt
  weder Gleitkomma noch Dezimalumwandlung.

## Tetradendarstellung

*(Konvention des BIS; Quelle: BIS-Dokumentation)*

![Tetradendarstellung](abbildungen/C8205-Abb-Format_Tetraden.png)

*Abbildung Z8: Tetradendarstellung: acht Dezimalziffern linksbündig; Beispiel 28136905.*

- **Idee:** Bei der Tetradendarstellung von Dezimalzahlen wird jede Dezimalziffer als vierstellige Dualzahl (Tetrade) geschrieben.
  Sie unterscheidet sich von der reinen Dezimaldarstellung nur dadurch, dass für eine Ziffer nicht ein, sondern vier Zeichen
  verwendet werden. Handschriftlicher Randvermerk der Quelle (am Rand abgeschnitten, sinngemäß): nur für Ein- und Ausgabe.
- **Intern:** In den 33 Dualstellen des Maschinenwortes lassen sich 8 Tetraden unterbringen. Zuordnung (höchstwertige Ziffer links):

| Wortstellen | z₀–z₃ | z₄–z₇ | z₈–z₁₁ | z₁₂–z₁₅ | z₁₆–z₁₉ | z₂₀–z₂₃ | z₂₄–z₂₇ | z₂₈–z₃₁ | z₃₂ |
|---|---|---|---|---|---|---|---|---|---|
| Tetrade | t₇ | t₆ | t₅ | t₄ | t₃ | t₂ | t₁ | t₀ | – |

- Ein Maschinenwort fasst höchstens 8 Tetraden (8 · 4 = 32 Bit); das 33. Bit, **z₃₂, bleibt frei**. Die Tetraden stehen damit **linksbündig** im Wort: t₇ beginnt bei z₀, die
  niederwertigste Tetrade t₀ endet bei z₃₁, nicht bei z₃₂. Beim Auswerten eines Tetradenworts bleibt z₃₂ unberücksichtigt.
- Die Tetraden t₇ … t₀ sind nicht mit den Oktal-Triaden des Maschinenwortes (t₁₀ … t₀, 3 Bit) zu verwechseln; die Bezeichnung t
  hat hier eine andere Bedeutung. Tetraden und Triaden liegen im Wort nicht deckungsgleich.
- **Extern:** Die Zahl besteht aus höchstens acht Dezimalziffern **ohne Vorzeichen**. Zahlenbereich: z ≤ 10⁸ − 1 = 99 999 999
  (Ziffern 0 bis 9, handschriftlicher Zusatz „Dezimal 0–9").
- **Beispiel der Quelle:** externes Wort 2 8 1 3 6 9 0 5 ergibt das interne Wort `0010 1000 0001 0011 0110 1001 0000 0101 0`
  (33 Bit, letzte Stelle z₃₂ = 0), oktal `12011551012` (nachgerechnet).
- **Rechnen:** Im Bausteininterpretiersystem gibt es nur Programme für die Ein- und Ausgabe von Tetraden. Rechenoperationen mit
  Zahlen in Tetradendarstellung können nicht durchgeführt werden. Der Rechner selbst hat dafür keine Befehle; die Darstellung
  ist wie die Gleitkommadarstellung reine Programmkonvention.
- Anmerkung: Der Assembler `c82ass` kennt kein Tetraden-Literal; ein Tetradenwort wird wie jedes andere Wort als Oktalzahl mit
  führender 0 angegeben (obiges Beispiel: `dw 012011551012`).

## Textdarstellung

*(System FIPS; Quelle: FIPS-Dokumentation, Abschnitt „Textdarstellung“, und eine zweite Quellseite mit Abbildung 3 und Beispiel)*

![Text, FIPS](abbildungen/C8205-Abb-Format_Text_FIPS.png)

*Abbildung Z9: Text, FIPS: fünf Schlüsselnummern zu je 6 Bit; Beispiel D4a (Wort 03724570421).*

- **Idee:** Zur Speicherung von alphanumerischem Text werden **5 Zeichen in einem Oktalwort** (33 Bit, 11 Oktalziffern) codiert. Jedem Zeichen ist eine
  zweistellige **Schlüsselnummer** zugeordnet, intern 6 Bit (zwei Oktalziffern, zwei Triaden). Die Schlüsselnummer ist der Eingabecode der Kodetabellen
  (`C8205-Interpreter-Kodetabellen.md`: Tabelle 1, Spalte „Eingabe Adresse“, und Tabelle 2, Spalte „Eingabeverschl.“, jeweils ohne die beiden führenden Nullen);
  die Quelle nennt ihre „Tab. 2“, das Beispiel der Quelle stimmt mit diesen Spalten überein.
- **Intern:** Die fünf Schlüsselnummern werden **von links nach rechts** aneinandergefügt und füllen die Oktalstellen t₉ … t₀ (Triaden des Maschinenwortes, nicht
  Tetraden). Die 11. Oktalstelle t₁₀ (z₀–z₂) kann bei Bedarf beliebig belegt werden und ist im Allgemeinen 0:

| Wortstellen | z₀–z₂ | z₃–z₈ | z₉–z₁₄ | z₁₅–z₂₀ | z₂₁–z₂₆ | z₂₇–z₃₂ |
|---|---|---|---|---|---|---|
| Triaden | t₁₀ | t₉ t₈ | t₇ t₆ | t₅ t₄ | t₃ t₂ | t₁ t₀ |
| Belegung | beliebig (meist 0) | 1. Zeichen | 2. Zeichen | 3. Zeichen | 4. Zeichen | 5. Zeichen |

- Anders als bei den Tetraden und beim FIPS-Festkomma wird **z₃₂ benutzt**: es ist das letzte Bit des 5. Zeichens.
- **Ende des Textes:** Die Schlüsselnummer **77** markiert das Ende des Textes; sie ist kein Schreibzeichen (Kodetabellen: Tabelle 1 „Transport (Relikt)“, Tabelle 2 ohne
  Zeichen). Hat das letzte Wort weniger als 5 Schlüsselnummern, werden die übrigen Stellen durch beliebige Ziffern ergänzt. Die Quelle regelt nicht, ob auf ein
  voll belegtes letztes Wort ein weiteres Wort mit 77 folgt.
- **Zeichenlage:** Das Umschalten zwischen Großbuchstaben und Kleinbuchstaben ist selbst ein Zeichen: 37 = Umschaltung auf Großbuchstaben (GB), 57 = Umschaltung auf
  Kleinbuchstaben (KB) (Kodetabellen, Tabelle 1, Nr. 26 und 25). Dieselbe Schlüsselnummer ergibt je nach Lage ein anderes Zeichen, zum Beispiel 21 = a in KB und A in GB,
  04 = 4 in KB und `[` in GB.
- **Beispiel der Quelle (Abbildung 3):**

| | 1. Zeichen | 2. Zeichen | 3. Zeichen | 4. Zeichen | 5. Zeichen |
|---|---|---|---|---|---|
| Triaden | t₉ t₈ | t₇ t₆ | t₅ t₄ | t₃ t₂ | t₁ t₀ |
| Bits | 011 111 | 010 100 | 101 111 | 000 100 | 010 001 |
| Schlüsselnummer | 37 | 24 | 57 | 04 | 21 |
| Zeichen | GB | D | KB | 4 | a |

- Das Wort lautet mit t₁₀ = 0 oktal `03724570421`; der Text ist „D4a“ (D in Großbuchstabenlage, nach der Umschaltung auf KB die Zeichen 4 und a). Die Stelle t₁₀ ist in der
  Quelle mit „bel.“ bezeichnet.
- **Aufruf und Entschlüsselung:** Ein so verschlüsselter Text wird nach der Eingabe in den Speicher durch einen entsprechenden Systembefehl mit Angabe der Anfangsadresse
  aufgerufen. Die Entschlüsselung geschieht durch ein spezielles Ausgabeprogramm; sein Aufruf kann auch durch einen Externbefehl erfolgen. Eine alphanumerische Eingabe
  ist im Standardsystem der Quelle nicht enthalten, sie kann über ein Zusatzprogramm verwirklicht werden. Eine maschinelle Verschlüsselung (Zeichen → Schlüsselnummern)
  ist über ein gesondertes Programm möglich.
- **Abgrenzung:** Das Assembler-Textformat `kat6` (Assemblerdokumentation 3.3.20) benutzt dieselben 6-Bit-Codes und ebenfalls z₃–z₃₂, ordnet sie aber anders (das erste Zeichen
  steht rechts in z₂₇–z₃₂) und kennzeichnet das Wortende durch ein Stoppbit statt durch 77. Es ist keine FIPS-Textdarstellung. `kat4` und `kat5` haben eigene Kodes
  (Assemblerdokumentation 3.3.18 und 3.3.19).
- Anmerkung: Für die FIPS-Textdarstellung gibt es die Assembleranweisung `katf` (Assemblerdokumentation 3.3.21, ab c82ass 1.04-006); sie erzeugt aus lesbarem Text die Wörter mit Schlüsselnummern und dem Ende 77 (Beispiel D4a: `katf $ingbd$inkb4a` ergibt `03724570421` und `07700000000`). Von Hand schreibt man ein Textwort wie jedes andere Wort als Oktalzahl mit führender 0 (`dw 003724570421`).

Zahlen treten auf
   in Flags ( 1 dual-bit)
   in Registern ( oktal oder dual )
   im Trommelspeicher ( oktal oder dual )

Der Rechner selbst ist Hardware. Er wird vom Menschen bedient und arbeitet Befehle sukzessive ab
(das Programm). 1968 gab es dafür keine Bildschirme mit anklickbaren Schaltflächen; man benutzte Schalter,
die räumlich konzentriert am sogenannten Bedienpult angeordnet waren. Im Bedienpult befinden sich Lampen,
die den aktuellen Zustand aller Flags anzeigen, sowie Schalter, mit denen ein Mensch diese Flags setzen
oder löschen kann. Der Rechner reagiert als elektronische Hardware auf den Zustand der Flags; ein Mensch
kann den Rechner also über die Schalter beeinflussen. Beispiel: Wird der Schalter SP gesetzt, kann der
Rechner das auswerten, wenn ein entsprechender Befehl es abtestet. Dass SP gesetzt ist, wird im Flag SP
gespeichert und in der Lampe SP angezeigt. Schalter und Flag desselben Namens (z.B. SP) sind also keine
zwei verschiedenen Dinge, sondern zwei Seiten derselben Sache: der Schalter ist die Handlung, das Flag
der gespeicherte Zustand, die Lampe seine Anzeige. Ausnahme ist BS: Der Schalter BS ist nur die Bedingung
des Befehls "Bedingter Stopp"; das Flag BS wird erst gesetzt, wenn dieser Befehl bei eingerastetem Schalter
tatsächlich stoppt (s. Flag-Tabelle).

Ein Flag ist ein elektronischer Speicher für den Wert 0 oder 1. Ein Flag setzt seinen Wert nicht selbst,
sondern wird vom Rechenwerk (RW) oder vom Menschen mittels Schalter mit 0 oder 1 belegt; wer zuletzt
setzt, bestimmt den Zustand. Den meisten Flags ist im Bedienpult eine Lampe zugeordnet, damit Menschen
sie erkennen können. Befehle reagieren bei ihrer Abarbeitung im RW auf den Wert bestimmter Flags
oder setzen bestimmte Flags neu.

Flags sind:
| Flag-Name | Beschreibung |
|----|---------------------|
| E  | =1, wenn ein Eingabebefehl aufgestellt ist. Zur Eingabe ist zusätzlich die Anwahl eines Eingabegerätes erforderlich. E erlischt nach der Eingabe eines Zeichens mit der Umstellung des Eingabebefehls; E erlischt nicht, wenn der Eingabebefehl nicht ausgeführt wird (z. B. fehlende Anwahl), und leuchtet bei erneutem Eingabebefehl sofort wieder (Bedienungsanleitung 2.3.2) |
| A  | =1, wenn ein Ausgabebefehl aufgestellt ist. Zur Ausgabe ist zusätzlich die Anwahl eines Ausgabegerätes erforderlich. A erlischt mit der Umstellung des Ausgabebefehls (nach der Übergabe des Zeichens an den 1-Zeichen-Puffer, nicht erst nach Abschluss der Geräteausgabe) und leuchtet bei erneutem Ausgabebefehl sofort wieder. Fehlt die benötigte Anwahl oder ist die programmierte Anwahl nicht existent, stoppt der Rechner mit gesetztem Flag A (Lampe A) (Bedienungsanleitung 2.3.2, Originaldokumentation 4.3.2.5) |
| T  | Subflag, ist =1 für "Tastatur aktiv" im Kanal K0; T und SW sind ALTERNATIV |
| SW | Subflag, ist =1 für "Schreibwerk (SW) aktiv" im Kanal K0; T und SW sind ALTERNATIV |
| K1 | =1, wenn Kanal 1 angewählt ist |
| K2 | =1, wenn Kanal 2 angewählt ist |
| K3 | =1, wenn Kanal 3 angewählt ist |
| FE | =1, wenn "Fehler bei Eingabe" ; Fehler bei Eingabe tritt ein, wenn im 8-Kanal-Kode ein Zeichen mit einer geraden Zahl von Lochungen eingelesen werden soll (Paritätskontrolle); ausgenommen sind "Irrung Zeichen" und das Transportloch im Vorspann, die bei der Lochbandeingabe übersprungen werden (Originaldokumentation 4.3.2.2, Abb. 16) |
| FÜ | =1, wenn ein Überlauf auftritt. Ein Halt wegen Überlauf setzt weder US noch BS; angezeigt wird nur FÜ (Lampe FÜ). |
| BS | =1, wenn ein programmierter "bedingter Stopp" wirksam wird, d. h. wenn der Befehl abgearbeitet wird und der Auswahlschalter BS (Selektor, gleichnamig, s. Bedienpult-Dokument) eingerastet ist. Ist der Schalter nicht eingerastet, bleibt BS=0 und der Befehl hat keine Wirkung. |
| US | =1, wenn der Rechner einen "unbedingten Stopp" Befehl ausführt (immer, sobald der Befehl abgearbeitet wird; der Adreßteil des Befehls kann dem Adreßregister entnommen werden). |
| V1 | Vergleicher 1, =1, wenn gesetzt |
| V2 | Vergleicher 2, =1, wenn gesetzt, V1+V2 sind die 2 Bit des (Pseudo)Vergleichers V3, V3 true ist Sprachgebrauch für V1==1 und V2==1 |
| H  | =1, wenn Schalter H-R auf Stellung "H" (Halt) steht; =0 bei Stellung "R" (Rechnen) |
| SP | =1, wenn Selektor-Schalter "SP" gesetzt ist; Bedingung für "Bedingter Sprung mit Rückkehrabsicht" |

Anzeige des Arbeitszustands (Bedienungsanleitung 2.3.2 bis 2.3.5): Die Lampen H, R, US, BS, FÜ, FE, E und A zeigen das Rechnen
oder den Grund für die Unterbrechung des Befehlsablaufs an. Ein Anhalten erfolgt grundsätzlich nach der Phase III. Bei gesetztem
Schalter H leuchtet die Lampe H; im Zustand "Rechnen" darf von diesen Lampen nur R leuchten. US leuchtet beim Befehl "Unbedingter
Stopp" (der Adreßteil kann dem Adreßregister entnommen werden), BS beim programmierten "Bedingten Stopp" bei gesetztem Schalter BS,
FÜ bei Überlauf (Unterbrechung nur bei Einzelbefehlen ohne Verschiebung, wenn der nachfolgende Befehl kein Überlaufsprung ist),
FE bei einem durch die Paritätskontrolle ermittelten Eingabefehler im 8-Kanal-Kode. Die Lampen K0 ("T-SW"), K1, K2, K3 zeigen den
angewählten Kanal, bei K0 unterscheiden T und SW zwischen Tastatur und Schreibwerk. Die Lampen V(1-2) zeigen den Vergleicherstand
zur Zeit des Setzens: Lampe 1 = Vergleicher 1, Lampe 2 = Vergleicher 2, beide = Vergleicher 3. Die untere Lampenreihe zeigt das
Befehlsregister in Triaden: vier Triaden Adreßteil (Gewichte 1000, 100, 10, 1 oktal), drei Triaden Operationsteil (B, A, Z).
Die Lampe B ist die Betriebsanzeige, die Lampe N zeigt an, dass die Netzstromversorgung anliegt (Lampenfeld: Abb. 6 der
Bedienungsanleitung, Abbildung in `C8205-Interpreter-Bedienpult_mit_Schaltern.md`).

Register sind:                     (dezimal)
  AC       Akkumulator               33 Bit
  V1 / V2  Vergleicher                1 Bit ; dieselben Elemente wie die Flags V1 und V2 (Vergleicher sind Register und Flags zugleich)
  OR       Operationsregister         9 Bit ; OR ist identisch mit BAZ
  BZ       Befehlszähler             12 Bit
  AR       Adreßregister             12 Bit
  BR       Befehlsregister           21 Bit ; BR:=a||OR  (a verkettet mit OR)

Weitere Begriffe bei der Beschreibung des Befehlsablaufes sind:
                                   (dezimal)
  a        Adresse                   12 Bit ; Adresse im Adreßteil eines Befehlswortes
  a[1-4]   Adreß-Oktal-Ziffer         3 Bit ; a:=a1 a2 a3 a4
           Spur                       7 Bit ; Bitbreite von Spur-Nr passt exakt zur Trommelgeometrie: 7 Bit → 128 Spuren
           Sektor (auch Zelle)        5 Bit ; Bitbreite von Sektor-Nr passt exakt zur Trommelgeometrie: 5 Bit → 32 Sektoren
           Speicherwort              33 Bit
           Maschinenwort             33 Bit
           Speicher-Trommel        4096 Maschinenworte


Maschinenwort

- Das interne Maschinenwort besteht aus **33 Bit**.
- Es kann gleichermaßen zur Darstellung von **Zahlen, Befehlen oder
  Alpha-Zeichen** dienen; die Art der Interpretation wird durch das
  Programm bestimmt. Verschiedenartige Interpretationen innerhalb eines
  Wortes sind möglich.
- Die 33 Bits werden von links nach rechts als **z₀, z₁, …, z₃₂**
  bezeichnet. Jedes Bit kann mit 0 oder 1 besetzt sein (2³³ mögliche
  Wörter). In jeder Speicherzelle kann ein Wort untergebracht werden.

Die 33 Bit des Maschinenwortes lassen sich in **11 Dreiergruppen
(Triaden)** t₁₀ bis t₀ aufteilen (33 = 11 × 3 Bit, ohne Rest). Jede
Triade entspricht genau einer Oktalziffer.


Das 33-Bit-Maschinenwort enthält in den Bit z₁₂ – z₃₂ das Befehlswort.
Es gliedert sich (in dieser Interpretation) wie folgt:

| Feld | Bits (z-Index) | Breite |
|------|------------------|--------|
| "beliebig" (Original-Bezeichnung) | z₀ – z₁₁ | 12 Bit |
| Maschinenbefehl, davon: | z₁₂ – z₃₂ | 21 Bit |
| Adresse, davon: | z₁₂ – z₂₃ | 12 Bit |
| — Spur-Nr (= Bahn, Synonym) | z₁₂ – z₁₈ | 7 Bit |
| — Sektor-Nr | z₁₉ – z₂₃ | 5 Bit |
| Operation, davon: | z₂₄ – z₃₂ | 9 Bit |
| — B (Befehlstyp) | z₂₄ – z₂₆ | 3 Bit |
| — A (Operationsart) | z₂₇ – z₂₉ | 3 Bit |
| — Z (Operationszusatz), davon: | z₃₀ – z₃₂ | 3 Bit |
| —— R (Resultatbehandlung) ; ACHTUNG: Nicht mit dem R-Befehl verwechseln | z₃₀ – z₃₁ | 2 Bit |
| —— L (Löschbit) | z₃₂ | 1 Bit |

**Adresseinheit (1°):** Die Originaldokumentation schreibt 1° für eine Adresseinheit, also die nächste Speicherzelle (z. B. ⟨BZ⟩ + 1° beim Sprungbefehl). In Registern, die nur Adressen enthalten (BZ, AR) und bei Rechnungen mit Adressen ist 1° = 1. Steht eine Adresse im Maschinenwort, so liegt sie in z₁₂–z₂₃ und es folgen die 9 Bit der Operation; in Oktalschreibweise (11 Oktalstellen) lautet das Wort `0000 a₁a₂a₃a₄ BAZ`. Eine im Speicher abgelegte Adresseinheit ist daher im ganzen Maschinenwort nicht 1, sondern 1° = `00000001000` (oktal, kurz `01000`, wie `adreinheit dw 01000` in der Assemblerdokumentation). Der Interpreter rechnet intern mit der Adresse allein (12 Bit), dort ist 1° = 1.

Das Feld "Operation" (z₂₄ – z₃₂) bezeichnet die Bits des Maschinenbefehls, die festlegen, welche
konkrete Durchführung (welcher bestimmte Befehl) gemeint ist. "Operation" im Sinne einer elektronischen
Reaktion ist dagegen die Durchführung dieses Befehls in der Elektronik des Rechners: die Ausführung
eines Maschinenbefehls (kurz: Befehl, auch Befehlswort genannt).
Ein Maschinenbefehl (aus dem Speicher kommend) steht während seiner Ausführung im BR.
Er besteht aus der Adresse ADR (auch a genannt) und dem Operationsteil BAZ (auch OP genannt).
Das Operationsregister OR ist eine elektronische Baueinheit des Rechners; im OR steht der Operationsteil.
Der Maschinenbefehl wird in der Regel aus dem Trommelspeicher geholt. Dort liegt er als Teil (21 Bit)
eines Maschinenwortes (33 Bit) auf einer Befehlsadresse BADR. ADR ist dabei jede beliebige Adresse,
BADR die Adresse eines Befehls; im Sprachgebrauch wird das oft nicht unterschieden.


Die spitzen Klammern <> angewendet bei Registern und Speicheradressen haben die
Bedeutung "Inhalt von". Bei Registern ist das auch die einzige Lesart, beim
Speicher aber macht es den Unterschied; <1000> und 1000, das sind
der Inhalt der Adresse 1000 und die Adresse 1000 selbst.
