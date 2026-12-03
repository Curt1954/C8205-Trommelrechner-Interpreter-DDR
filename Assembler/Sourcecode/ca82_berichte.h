// ca82_berichte.h - Version 1.04-010 (siehe ca82_version.h)
// Aufrufhilfe, Versionszeile und Berichte nach dem Lauf: -WARN=SYM (unbenutzte Symbole), --xref (Querverweisliste).
#ifndef CA82_BERICHTE_H
#define CA82_BERICHTE_H

extern int warnSym;     // 1 = Aufruf mit -WARN=SYM
extern int warnNoSlit;  // 1 = Aufruf mit -WARN=NOSLIT (Warnung bei Symbol-Literal im Ausdruck aus, ab 1.03-006)
extern int warnNoArb;   // 1 = Aufruf mit -WARN=NOARB (Warnung "Arbeitsbereich ab 07600" in Pass 3 aus, ab 1.04-010)
extern int xrefAktiv;   // 1 = Aufruf mit --xref
extern int makrolisteAktiv;   // 1 = Aufruf mit --makros (Makroliste und Herkunft je Aufruf im Listing)

void printUsage(const char *programName);
void greetings(void);
void verarbeiteWarnOptionen(int argc, char *argv[]);
void pruefeUnbenutzteSymbole(void);   // nach fehlerfreiem Pass 3
void erzeugeQuerverweisliste(void);   // nach fehlerfreiem Pass 3
void xrefMerkeMakroOperand(int quellzeile, const char *operand);   // Pass 0: Operand einer Makroexpansion (nur mit --xref)

#endif
