// ca82_qliste.c - Erzeugung der Quellliste (.qlst, Option --QLISTE)
// Teil des C8205-Assemblers c82ass, Version siehe ca82_version.h
//
// Die .qlst ist wieder assemblierbarer Quelltext: alles symbolisch (Marken, Operanden wie im aufgeloesten Programm), nach Adressen
// sortiert (Vollfassung und Kurzfassung), Luecken im Adressraum mit ausdruecklichem "equ <Adresse>", Makroaufrufe als Kommentarzeile
// ";+++ <Aufruf>" vor dem ersten Wort der Aufloesung, je Zeile Adresse und Wort als Kommentar. Textzeilen (dt, dto, dtm, dz) stehen in der
// Vollfassung als Textbefehl (Rueckfall auf dw-Woerter, wenn der Text in der Adressfolge nicht sicher wiederzugeben ist), kat4 bis kat6 als dwb.
// Quelle sind die Listingzeilen lineAsmAufgeloestX (dieselben wie fuer .dmp und .test) sowie die abs- und end-Zeilen aus
// lineAsmAufgeloest, die im Listing nicht vorkommen.
#include "ca82_intern.h"

int qlisteAktiv = 0;                 // 1 = Aufruf mit --QLISTE (auch =KURZ)
int qlisteKurz = 0;                  // 1 = Aufruf mit --QLISTE=KURZ
char qlisteDateiName[1024] = "";     // <name>.qlst, von main gesetzt

// ';+++ <Aufruf>'-Zeilen, die in Pass 3 vor dem Listingindex xIdx standen
// run: Nummer des Laufs (qLaeufe) gleicher Quelltextzeile, in dem die Zeile stand (nur --QLISTE=KURZ)
typedef struct { int xIdx; char *text; int run; } QMakro;
// Lauf aufeinanderfolgender aufgeloester Zeilen mit derselben Quelltextzeile: alle Zeilen eines Makroaufrufs, auch der verschachtelten,
// tragen die Quelltextzeile des aeussersten Aufrufs (Pass 0). xIdx = Index der ersten Listingzeile des Laufs.
typedef struct { int xIdx; int srcLine; } QLauf;
static QLauf *qLaeufe = NULL;
static int qLaufAnz = 0, qLaufCap = 0;
static QMakro *qMakros = NULL;
static int qMakroAnz = 0, qMakroCap = 0;

void qlisteZuruecksetzen(void) {
    for (int i = 0; i < qMakroAnz; i++) free(qMakros[i].text);
    free(qMakros);
    qMakros = NULL; qMakroAnz = qMakroCap = 0;
    free(qLaeufe);
    qLaeufe = NULL; qLaufAnz = qLaufCap = 0;
}

void qlisteZeileMerken(int xIdx, int srcLine) {
    if (!qlisteAktiv || !qlisteKurz) return;
    if (qLaufAnz > 0 && qLaeufe[qLaufAnz - 1].srcLine == srcLine) return;
    if (qLaufAnz == qLaufCap) {
        int neu = qLaufCap ? qLaufCap * 2 : 256;
        QLauf *p = (QLauf *)realloc(qLaeufe, (size_t)neu * sizeof(QLauf));
        if (!p) return;
        qLaeufe = p; qLaufCap = neu;
    }
    qLaeufe[qLaufAnz].xIdx = xIdx; qLaeufe[qLaufAnz].srcLine = srcLine;
    qLaufAnz++;
}

// Pass 3 ruft das fuer jede ';+++ '-Zeile auf; xIdx ist die Zahl der bis dahin angelegten Listingzeilen.
void qlisteMakroMerken(int xIdx, const char *text) {
    if (!qlisteAktiv) return;
    if (qMakroAnz == qMakroCap) {
        int neu = qMakroCap ? qMakroCap * 2 : 64;
        QMakro *p = (QMakro *)realloc(qMakros, (size_t)neu * sizeof(QMakro));
        if (!p) return;
        qMakros = p; qMakroCap = neu;
    }
    const char *t = text;
    while (*t == ' ' || *t == '\t') t++;
    size_t n = strlen(t);
    while (n > 0 && (t[n - 1] == ' ' || t[n - 1] == '\t')) n--;
    char *k = (char *)malloc(n + 1);
    if (!k) return;
    memcpy(k, t, n); k[n] = '\0';
    qMakros[qMakroAnz].xIdx = xIdx;
    qMakros[qMakroAnz].text = k;
    qMakros[qMakroAnz].run = qLaufAnz - 1;   // der Lauf der eben gemerkten Zeile (-1: ohne --QLISTE=KURZ)
    qMakroAnz++;
}

enum { Q_WORT = 0, Q_MARKE = 1, Q_DB = 2, Q_TEXT = 3, Q_UNBEKANNT = 4 };

typedef struct {
    int adr;          // Adresse (Wort, Text, db: Anfang; Marke: Zaehlerstand)
    int ende;         // db: erste Adresse hinter dem Bereich; sonst adr + 1 (Marke: adr)
    int art;
    int idx;          // Index in lineAsmAufgeloestX (stabile Reihenfolge bei gleicher Adresse)
    int mErst, mAnz;  // zugeordnete Makrokommentare (Index in qMakros)
    int grp;          // --QLISTE=KURZ: Nummer des Laufs eines Makroaufrufs (qLaeufe), -1 = keine Makrozelle
    long ord;         // Reihenfolge des Originals (ab 1.03-019): Listingzeile i hat 4*i+2; eine Marke ohne Listingzeile steht davor (4*i+1) oder dahinter (4*i+3)
    int seq;          // Nummer beim Anlegen (stabile Reihenfolge bei gleichem ord)
    char wert[16];    // Wortwert, 11 Oktalziffern (Wort, Text)
    const char *name; // Marke aus der Symboltabelle (Marke ohne Zeile im Listing, zum Beispiel auf begin); sonst NULL
} QEintrag;

static int qVergleich(const void *a, const void *b) {
    const QEintrag *x = (const QEintrag *)a, *y = (const QEintrag *)b;
    if (x->adr != y->adr) return x->adr < y->adr ? -1 : 1;
    if (x->idx != y->idx) return x->idx < y->idx ? -1 : 1;
    return 0;
}

// Reihenfolge des Originals (ord/seq): seit 13.11.2026 nicht mehr fuer die Ausgabe benutzt (die .qlst steht nach Adressen sortiert); die
// Funktion bleibt fuer die Zuordnung der Marken ohne Listingzeile (ordFuerAdresse) und fuer spaetere Zwecke.
__attribute__((unused)) static int qVergleichOriginal(const void *a, const void *b) {
    const QEintrag *x = (const QEintrag *)a, *y = (const QEintrag *)b;
    if (x->ord != y->ord) return x->ord < y->ord ? -1 : 1;
    if (x->seq != y->seq) return x->seq < y->seq ? -1 : 1;
    return 0;
}

// Stelle einer Marke ohne Listingzeile (Symboltabelle, Hilfsmarke): unmittelbar vor der ersten Zelle dieser Adresse, sonst hinter der letzten
// Adressmarke dieser Adresse, sonst am Ende (vor der end-Zeile).
#define Q_ORD_ENDE 0x3fffffffL
static long ordFuerAdresse(const QEintrag *e, int anzListing, int adr) {
    for (int k = 0; k < anzListing; k++)
        if (e[k].adr == adr && e[k].art != Q_MARKE) return e[k].ord - 1;
    long best = -1;
    for (int k = 0; k < anzListing; k++)
        if (e[k].adr == adr && e[k].art == Q_MARKE) best = e[k].ord + 1;
    return best >= 0 ? best : Q_ORD_ENDE;
}

// Textbefehle, deren Worte der Assembler mit Kennzeichen 00 und Zeichencode schreibt ("00 CCCC 030"): ein dw gleichen Werts waere in der .obj
// anders codiert. Diese Zeilen schreibt die .qlst als Textbefehl wieder aus (ab 1.03-019); kat4 bis kat6 bleiben dwb.
static int istTextBefehl(const char *o) {
    char b[8]; size_t n = strlen(o);
    if (n < 2 || n > 3) return 0;
    for (size_t i = 0; i <= n; i++) b[i] = (char)((o[i] >= 'A' && o[i] <= 'Z') ? o[i] + 32 : o[i]);
    return strcmp(b, "dt") == 0 || strcmp(b, "dto") == 0 || strcmp(b, "dtm") == 0 || strcmp(b, "dz") == 0;
}

// Operand eines Textbefehls, den die .qlst unveraendert wieder ausschreiben darf: nicht leer, nicht zu lang, ohne Strichpunkt und Tabulator
// (die Trennung von Operand und Kommentar waere sonst nicht sicher), ohne Leerzeichen am Rand.
static int textOperandSicher(const char *p) {
    size_t n = strlen(p);
    if (n == 0 || n > 150) return 0;
    if (p[0] == ' ' || p[n - 1] == ' ') return 0;
    for (size_t i = 0; i < n; i++) if (p[i] == ';' || p[i] == '\t' || p[i] == '\r' || p[i] == '\n') return 0;
    return 1;
}

static int istOktal(const char *s, int n) {
    if (n <= 0) return 0;
    for (int i = 0; i < n; i++) if (s[i] < '0' || s[i] > '7') return 0;
    return 1;
}

// Wert aus den Ziffern ab p (alle Ziffern einsammeln, links mit 0 auf 11 Stellen, wie erzeugeTestDatei)
static int ziffernWert(const char *p, char *wert) {
    char z[64]; int n = 0;
    for (; *p; p++) if (*p >= '0' && *p <= '9' && n < 63) z[n++] = *p;
    if (n > 11) return 0;
    int pad = 11 - n;
    for (int i = 0; i < pad; i++) wert[i] = '0';
    memcpy(wert + pad, z, (size_t)n);
    wert[11] = '\0';
    return 1;
}

// Eine Listingzeile einordnen. Rueckgabe 0: Zeile traegt keine Adresse (Makrozeile, leer).
static int einordnen(const lineElementsX *z, QEintrag *e) {
    const char *s = z->sp0;
    e->mErst = 0; e->mAnz = 0; e->grp = -1; e->wert[0] = '\0';
    if (z->adrValid) {                                 // Textzeichen: "      00 CCCC 030"
        e->art = Q_TEXT; e->adr = z->adr; e->ende = z->adr + 1;
        const char *p = s;
        while (*p == ' ') p++;
        while (*p && *p != ' ') p++;                    // K1 ("00") ueberspringen
        if (!ziffernWert(p, e->wert)) e->art = Q_UNBEKANNT;
        return 1;
    }
    int n = 0;
    while (s[n] >= '0' && s[n] <= '7') n++;
    if (n == 4 && s[4] == ':') {                         // "AAAA: <K1> ..."
        e->adr = (int)strtol(s, NULL, 8);
        const char *p = s + 5;
        while (*p == ' ') p++;
        char k1[16]; int kn = 0;
        while (*p && *p != ' ' && kn < 15) k1[kn++] = *p++;
        k1[kn] = '\0';
        e->ende = e->adr + 1;
        if (strcmp(k1, "0") == 0) { strcpy(e->wert, "00000000000"); e->art = Q_WORT; return 1; }
        if (strcmp(k1, "00") == 0 || strcmp(k1, "01") == 0) {
            e->art = Q_WORT;
            if (!ziffernWert(p, e->wert)) e->art = Q_UNBEKANNT;
            return 1;
        }
        if (strcmp(k1, "20") == 0) {                     // db: "AAAA: 20 EEEE"
            while (*p == ' ') p++;
            int m = 0;
            while (p[m] >= '0' && p[m] <= '7') m++;
            if (istOktal(p, m)) { e->art = Q_DB; e->ende = (int)strtol(p, NULL, 8); return 1; }
        }
        e->art = Q_UNBEKANNT;
        return 1;
    }
    if (s[0] == ' ') {                                   // Marke ohne Zelle: "      20 0000 AAAA" (equ, spa)
        const char *p = s;
        while (*p == ' ') p++;
        // Leitbefehl "      21 0000 AAAA" (start mit Operand, AAAA = Startadresse): weder Marke noch Zelle (vor start ist keine Marke zulaessig);
        // die Startadresse schreibt schreibeQListe aus startAdresse (ab 1.03-018; vorher las diese Funktion die Zeile als Marke)
        if (p[0] == '2' && p[1] == '1' && p[2] == ' ') return 0;
        if ((p[0] == '2') && p[1] == '0' && p[2] == ' ') {
            const char *q = strrchr(s, ' ');
            if (q && istOktal(q + 1, (int)strlen(q + 1))) {
                e->art = Q_MARKE; e->adr = (int)strtol(q + 1, NULL, 8); e->ende = e->adr;
                return 1;
            }
        }
    }
    return 0;
}

static void feldKopie(char *ziel, size_t gr, const char *quelle) {
    while (*quelle == ' ' || *quelle == '\t') quelle++;
    snprintf(ziel, gr, "%s", quelle);
    size_t n = strlen(ziel);
    while (n > 0 && (ziel[n - 1] == ' ' || ziel[n - 1] == '\t' || ziel[n - 1] == '\r' || ziel[n - 1] == '\n')) ziel[--n] = '\0';
}

static int hatMarke(const char *l) { return l[0] != '\0' && l[0] != ';' && l[0] != '#' && l[0] != '$' && l[0] != '*' && l[0] != '&'; }

// Marke mit Doppelpunkt, wenn im Quelltext keiner steht (die Listingzeilen tragen ihn schon: "wert:"), auf 16 Stellen aufgefuellt
static void markeFeld(char *out, size_t gr, const char *marke) {
    if (!hatMarke(marke)) { snprintf(out, gr, "%-16s", ""); return; }
    size_t n = strlen(marke);
    if (marke[n - 1] == ':') snprintf(out, gr, "%-16s", marke);
    else { char b[300]; snprintf(b, sizeof(b), "%s:", marke); snprintf(out, gr, "%-16s", b); }
}

static void schreibeMarke(FILE *f, const char *marke) {
    char b[400];
    markeFeld(b, sizeof(b), marke);
    fputs(b, f);
}

// Eine Zeile der .qlst schreiben, hoechstens Q_ZEILE_MAX Bytes (c82ass lehnt Quellzeilen ueber 255 Zeichen ab; die .qlst-Zeile ist laenger als
// die Quellzeile, weil Adresse und Wort davorstehen). Gekappt wird der Kommentar am Zeilenende, nie mitten in einem UTF-8-Zeichen (ab 1.03-018).
#define Q_ZEILE_MAX 250
static void schreibeKappe(FILE *f, const char *s) {
    size_t n = strlen(s);
    if (n > Q_ZEILE_MAX) {
        n = Q_ZEILE_MAX;
        while (n > 0 && ((unsigned char)s[n] & 0xC0) == 0x80) n--;
    }
    fwrite(s, 1, n, f);
    fputc('\n', f);
}

// Vorsatz x§ der Zeile, die schreibeFelder gerade schreibt (0 = keiner; ab 1.04-014, Doku 3.3.22): er steht in Spalte 1 vor der Marke, damit die
// .qlst das Kennzeichen 0x der Zeile zeigt (c82ass liest ihn wieder als Vorsatz). Die zwei Zeichen des Vorsatzes ersetzen zwei Fuellzeichen des
// Markenfelds, die Spalte der Operation bleibt gleich.
static int qLeitKz = 0;

static void schreibeFelder(FILE *f, const char *l, const char *op, const char *opd, const char *kom1, const char *kom2) {
    char mf[400], b[4096], vs[8] = "";
    markeFeld(mf, sizeof(mf), l);
    if (qLeitKz >= 1 && qLeitKz <= 9) {
        snprintf(vs, sizeof(vs), "%d\xC2\xA7", qLeitKz);
        size_t mn = strlen(mf);
        for (int t = 0; t < 2 && mn > 0 && mf[mn - 1] == ' '; t++) mf[--mn] = '\0';
    }
    int n = snprintf(b, sizeof(b), "%s%s %-7s %-14s ; %s", vs, mf, op, opd, kom1);
    if (kom2[0] && n >= 0 && (size_t)n < sizeof(b)) snprintf(b + n, sizeof(b) - (size_t)n, " ; %s", kom2);
    schreibeKappe(f, b);
}

// Marke der end-Zeile: Name und Zaehlerstand bei end (aus der Symboltabelle); qEndAdr = -1, wenn die end-Zeile keine Marke traegt
static char qEndName[300] = "";
static int qEndAdr = -1;
static void endMarkeSuchen(void) {
    qEndName[0] = '\0'; qEndAdr = -1;
    for (int i = 0; i < lineCountAsmAufgeloest; i++) {
        char o[300], l[300];
        feldKopie(o, sizeof(o), lineAsmAufgeloest[i].sp2);
        if (strcmp(o, "end") != 0) continue;
        feldKopie(l, sizeof(l), lineAsmAufgeloest[i].sp1);
        size_t n = strlen(l);
        if (n > 0 && l[n - 1] == ':') l[--n] = '\0';
        if (!hatMarke(l)) return;
        for (int s = 0; s < symbolCount; s++)
            if (strcmp(symbolTable[s].symbol, l) == 0 && symbolTable[s].address >= 0) { snprintf(qEndName, sizeof(qEndName), "%s", l); qEndAdr = symbolTable[s].address; break; }
        return;
    }
}


// Marke zu einer Adresse suchen (fuer da-Operanden, die Pass 2 als Zahl eingesetzt hat, weil die Marke ein spaetes Symbol ist).
// Rueckgabe 1: out = "marke" (genau auf adr) oder "marke+0delta" (naechste Marke davor); 0: keine Marke gefunden.
// eigene: Marke der da-Zeile selbst. c82ass lehnt "da <eigene Marke>+Zahl" ab, deshalb wird sie nur als genaue Marke benutzt, nicht als
// "naechste Marke davor" (ab 1.03-018). Die Marke der end-Zeile gilt, wenn sie genau auf adr liegt.
static int markeZuAdresse(const QEintrag *e, int anz, int adr, const char *eigene, char *out, size_t gr) {
    if (qEndAdr == adr && qEndName[0]) { snprintf(out, gr, "%s", qEndName); return 1; }
    int best = -1, bestAdr = -1;
    for (int k = 0; k < anz; k++) {
        if (e[k].adr > adr || e[k].adr < bestAdr) continue;
        char l[300];
        feldKopie(l, sizeof(l), e[k].name ? e[k].name : (e[k].idx >= 0 ? lineAsmAufgeloestX[e[k].idx].sp1 : ""));
        size_t n = strlen(l);
        if (n > 0 && l[n - 1] == ':') l[--n] = '\0';
        if (!hatMarke(l)) continue;
        if (e[k].art != Q_WORT && e[k].art != Q_TEXT && e[k].art != Q_DB && e[k].art != Q_MARKE) continue;
        if (e[k].adr != adr && eigene[0] && strcmp(l, eigene) == 0) continue;
        if (e[k].adr > bestAdr) { bestAdr = e[k].adr; best = k; }
        if (e[k].adr == adr) break;
    }
    if (best < 0) return 0;
    char l[300];
    feldKopie(l, sizeof(l), e[best].name ? e[best].name : lineAsmAufgeloestX[e[best].idx].sp1);
    size_t n = strlen(l);
    if (n > 0 && l[n - 1] == ':') l[--n] = '\0';
    if (bestAdr == adr) snprintf(out, gr, "%s", l);
    else snprintf(out, gr, "%s+0%o", l, (unsigned)(adr - bestAdr));
    return 1;
}

void schreibeQListe(void) {
    if (!qlisteAktiv || qlisteDateiName[0] == '\0') return;
    FILE *f = fopen(qlisteDateiName, "w");
    if (!f) { PRINT_FEHLER("Quellliste %s konnte nicht angelegt werden.", qlisteDateiName); return; }

    int anz = 0;
    endMarkeSuchen();
    // Platz: Listingzeilen, Marken aus der Symboltabelle und Hilfsmarken fuer da-Operanden (hoechstens eine je Listingzeile)
    QEintrag *e = (QEintrag *)calloc((size_t)lineCountAsmAufgeloestX * 2 + (size_t)symbolCount + 1, sizeof(QEintrag));
    if (!e) { fclose(f); return; }
    int unbekannt = 0;
    int lauf = 0;
    char *laufMakro = (char *)calloc((size_t)qLaufAnz + 1, 1);   // 1 = in diesem Lauf stand ein Makroaufruf-Kommentar
    if (!laufMakro) { free(e); fclose(f); return; }
    for (int j = 0; j < qMakroAnz; j++) if (qMakros[j].run >= 0 && qMakros[j].run < qLaufAnz && strncmp(qMakros[j].text, ";+++ Makrodefinition", 20) != 0) laufMakro[qMakros[j].run] = 1;
    for (int i = 0; i < lineCountAsmAufgeloestX; i++) {
        QEintrag t;
        memset(&t, 0, sizeof(t));
        if (!einordnen(&lineAsmAufgeloestX[i], &t)) continue;
        t.idx = i;
        t.ord = (long)i * 4 + 2; t.seq = anz;
        if (qlisteKurz) {   // Lauf der Zeile i suchen: letzter Lauf mit xIdx <= i; Makrozelle, wenn in diesem Lauf ein Aufruf-Kommentar stand
            while (lauf + 1 < qLaufAnz && qLaeufe[lauf + 1].xIdx <= i) lauf++;
            if (lauf < qLaufAnz && laufMakro[lauf]) t.grp = lauf;
        }
        if (t.art == Q_UNBEKANNT) unbekannt++;
        e[anz++] = t;
    }
    // Marken, die im Listing nirgends als Marke einer Zeile stehen (begin/bend, Marken ohne Listingzeile), aus der Symboltabelle:
    // als "name: equ *" an ihrer Adresse (vor dem Wort dieser Adresse).
    int anzListing = anz;
    for (int s = 0; s < symbolCount; s++) {
        const char *sn = symbolTable[s].symbol;
        if (sn[0] == '\0' || symbolTable[s].address < 0) continue;
        int gefunden = 0;
        for (int k = 0; k < anzListing && !gefunden; k++) {
            char l[300];
            feldKopie(l, sizeof(l), lineAsmAufgeloestX[e[k].idx].sp1);
            size_t n = strlen(l);
            if (n > 0 && l[n - 1] == ':') l[n - 1] = '\0';
            if (strcmp(l, sn) == 0) gefunden = 1;
        }
        for (int i = 0; i < lineCountAsmAufgeloest && !gefunden; i++) {
            char o[300], l[300];
            feldKopie(o, sizeof(o), lineAsmAufgeloest[i].sp2);
            if (strcmp(o, "abs") != 0 && strcmp(o, "end") != 0) continue;   // beide schreibt schreibeQListe selbst mit ihrer Marke
            feldKopie(l, sizeof(l), lineAsmAufgeloest[i].sp1);
            size_t n = strlen(l);
            if (n > 0 && l[n - 1] == ':') l[n - 1] = '\0';
            if (strcmp(l, sn) == 0) gefunden = 1;
        }
        if (gefunden) continue;
        QEintrag t;
        memset(&t, 0, sizeof(t));
        t.art = Q_MARKE; t.adr = symbolTable[s].address; t.ende = t.adr; t.idx = -1; t.name = sn;
        t.ord = ordFuerAdresse(e, anzListing, t.adr); t.seq = anz;
        e[anz++] = t;
    }
    // da-Operanden, fuer die keine brauchbare Marke da ist (davor steht nur die Marke der da-Zeile selbst): Hilfsmarke "QL_ZIEL_<adr>: equ *"
    // an der Zieladresse (ab 1.03-018; nicht bei --QLISTE=KURZ, dort ist die Datei nicht wieder assemblierbar)
    char (*zielNamen)[40] = NULL;
    int zielAnz = 0;
    if (!qlisteKurz) {
        zielNamen = (char (*)[40])calloc((size_t)anzListing + 1, 40);
        for (int k = 0; zielNamen && k < anzListing; k++) {
            if (e[k].art != Q_WORT || e[k].idx < 0) continue;
            const lineElementsX *z = &lineAsmAufgeloestX[e[k].idx];
            char o[300], p[300], l[300], dap[320];
            feldKopie(o, sizeof(o), z->sp2);
            if (strcmp(o, "da") != 0) continue;
            feldKopie(p, sizeof(p), z->sp3);
            if (!istOktal(p, (int)strlen(p))) continue;
            feldKopie(l, sizeof(l), z->sp1);
            size_t ln = strlen(l);
            if (ln > 0 && l[ln - 1] == ':') l[--ln] = '\0';
            int ziel = (int)strtol(p, NULL, 8);
            if (markeZuAdresse(e, anz, ziel, l, dap, sizeof(dap))) continue;
            char nm[40];
            snprintf(nm, sizeof(nm), "QL_ZIEL_%04o", (unsigned)ziel);
            for (int versuch = 0; versuch < 8; versuch++) {   // Name schon als Symbol vergeben? dann Unterstrich anhaengen
                int belegt = 0;
                for (int s = 0; s < symbolCount && !belegt; s++) if (strcmp(symbolTable[s].symbol, nm) == 0) belegt = 1;
                if (!belegt) break;
                size_t nl = strlen(nm);
                if (nl < 32) { nm[nl] = '_'; nm[nl + 1] = '\0'; }
            }
            snprintf(zielNamen[zielAnz], 40, "%s", nm);
            QEintrag t;
            memset(&t, 0, sizeof(t));
            t.art = Q_MARKE; t.adr = ziel; t.ende = ziel; t.idx = -1; t.name = zielNamen[zielAnz];
            t.ord = ordFuerAdresse(e, anzListing, ziel); t.seq = anz;
            e[anz++] = t;
            zielAnz++;
        }
    }
    // Makrokommentare dem ersten Eintrag mit idx >= xIdx zuordnen (in Indexreihenfolge); der Rest steht vor 'end'
    int m = 0;
    for (int k = 0; k < anzListing && m < qMakroAnz; k++) {
        while (m < qMakroAnz && qMakros[m].xIdx <= e[k].idx) {
            if (e[k].mAnz == 0) e[k].mErst = m;
            e[k].mAnz++;
            m++;
        }
    }
    int restErst = m;
    // Vollfassung und Kurzfassung: nach Adressen sortiert (Festlegung des Inhabers 13.11.2026; die Reihenfolge des Originals ist verworfen)
    qsort(e, (size_t)anz, sizeof(QEintrag), qVergleich);
    // Textbefehle (dt, dto, dtm, dz) haengen vom Umschaltzustand der Textzaehlung ab, und der folgt der Reihenfolge des Quelltexts. Steht ein Textbefehl
    // in der Adressfolge nicht mehr in derselben Reihenfolge wie im Original (zum Beispiel bei verschobenen Bloecken), wuerden die Worte anders
    // codiert: dann schreibt die .qlst alle Textzeilen als dw-Woerter (nur Vollfassung; ab 1.03-019, Adressfolge seit 13.11.2026).
    int textReihenfolgeOk = 1;
    {
        long letzte = -1;
        for (int k = 0; k < anz; k++) {
            if (e[k].art != Q_TEXT || e[k].idx < 0 || lineAsmAufgeloestX[e[k].idx].sp2[0] == '\0') continue;
            if (e[k].ord < letzte) { textReihenfolgeOk = 0; break; }
            letzte = e[k].ord;
        }
    }

    {   // nur der Dateiname, nicht der ganze Pfad: eine Zeile darf hoechstens 255 Zeichen haben
        const char *bn = inputFileName, *sl = strrchr(inputFileName, '/'), *bs = strrchr(inputFileName, '\\');
        if (sl) bn = sl + 1;
        if (bs && bs + 1 > bn) bn = bs + 1;
        fprintf(f, "; Quellliste (--QLISTE) von %.120s, c82ass %s: %s\n", bn, ASM_VERSION,
                qlisteKurz ? "nach Adressen sortiert, Textzeilen als dw-Woerter" : "nach Adressen sortiert, Textzeilen als dt/dto/dtm/dz (Rueckfall dw)");
    }
    if (qlisteKurz) fprintf(f, "; Kurzfassung (--QLISTE=KURZ): je Makroaufruf eine Zeile mit Adressbereich und Zellenzahl; nicht wieder assemblierbar\n");
    else fprintf(f, "; Wieder assemblierbar mit --no-opt (Speicherbild gleich dem des Originals; die .obj hat die Wortfolge nach Adressen)\n");
    // Pragma LEITADRESSE (muss vor start stehen): ohne es traegt die neu assemblierte .qlst ein anderes Kennzeichen (ab 1.03-018)
    if (leitadressePragmaGesetzt) fprintf(f, ";#; LEITADRESSE %02d\n", leitadresseKennzeichen);
    // Befehlsworte des Lochstreifens (;#PRECOMMAND= und ;#POSTCOMMAND=): sonst fehlen sie in der .obj der neu assemblierten .qlst (ab 1.03-019)
    schreibeObjBefehlPragmas(f);
    // Operationsnamen (.NAME): die Namensdatei ist beim erneuten Assemblieren nicht dabei, deshalb jeden benutzten Namen mit seinem Code
    // als "NAME: opsym <code>" festlegen (Code = die letzten drei Oktalziffern des Befehlswortes; gilt ab dieser Zeile, auch fuer Standardnamen)
    {
        enum { OPS_MAX = 128 };
        static char gesehen[OPS_MAX][64];
        int anzGesehen = 0;
        for (int k = 0; k < anz; k++) {
            if (e[k].art != Q_WORT || e[k].idx < 0) continue;
            char o[300];
            feldKopie(o, sizeof(o), lineAsmAufgeloestX[e[k].idx].sp2);
            if (o[0] != '.' || o[1] == '\0' || strlen(o) >= sizeof(gesehen[0])) continue;
            int schon = 0;
            for (int j = 0; j < anzGesehen && !schon; j++) if (strcmp(gesehen[j], o + 1) == 0) schon = 1;
            if (schon || anzGesehen >= OPS_MAX) continue;
            strcpy(gesehen[anzGesehen++], o + 1);
            char nm[300], cd[16];
            snprintf(nm, sizeof(nm), "%s:", o + 1);
            snprintf(cd, sizeof(cd), "%s", e[k].wert + 8);
            fprintf(f, "%-16s %-7s %-14s ; Name %s (Namensdatei beim erneuten Assemblieren nicht vorhanden)\n", nm, "opsym", cd, o);
        }
    }
    // abs-Zeilen vorn (kein Zaehler, nicht im Listing)
    for (int i = 0; i < lineCountAsmAufgeloest; i++) {
        char l[300], o[300], p[300], c[300];
        feldKopie(l, sizeof(l), lineAsmAufgeloest[i].sp1);
        if (!hatMarke(l)) continue;
        feldKopie(o, sizeof(o), lineAsmAufgeloest[i].sp2);
        if (strcmp(o, "abs") != 0) continue;
        feldKopie(p, sizeof(p), lineAsmAufgeloest[i].sp3);
        feldKopie(c, sizeof(c), lineAsmAufgeloest[i].sp4);
        { const char *kc = (c[0] == ';') ? c + 1 : c; while (*kc == ' ') kc++; schreibeFelder(f, l, "abs", p, kc, ""); }
    }
    if (startAdresse != 0) fprintf(f, "%-16s %-7s 0%04o\n", "", "start", (unsigned)startAdresse);   // Operand von start (ab 1.03-018)
    else fprintf(f, "%-16s %-7s\n", "", "start");
    // Stelle fuer das end-Label (ab 1.03-019): Das Original schreibt vor end keine Adressmarke; ein "equ <Adresse>" vor end taete es in der .obj. Das
    // Label bekommt deshalb seinen Wert an der letzten Stelle, an der der Zaehler gleich dem Stand bei end ist (Marke allein auf der Zeile), und die
    // end-Zeile steht ohne Marke. endStelle = Index des Eintrags, vor dem die Marke steht (anz = vor der end-Zeile, -1 = nie gleich, alter Weg).
    int endStelle = -1;
    if (!qlisteKurz && qEndAdr >= 0) {
        int sim = 0;
        for (int k = 0; k < anz; k++) {
            if (sim == qEndAdr) endStelle = k;
            if (e[k].art == Q_MARKE) sim = e[k].adr;
            else if (e[k].art == Q_TEXT) sim = e[k].adr + 1;
            else if (e[k].art != Q_UNBEKANNT) sim = e[k].ende;
        }
        if (sim == qEndAdr) endStelle = anz;
    }
    int pc = 0, dbnEnde = -1;
    for (int k = 0; k < anz; k++) {
        QEintrag *x = &e[k];
        const lineElementsX *z = &lineAsmAufgeloestX[x->idx >= 0 ? x->idx : 0];
        if (qlisteKurz && x->grp >= 0) {   // KURZ: alle Zellen dieses Makroaufrufs (gleicher Lauf) zu einer Zeile zusammenfassen
            int g = x->grp, kk = k, zellen = 0, von = -1, bis = -1;
            if (x->adr != pc) {
                char opd[16];
                snprintf(opd, sizeof(opd), "0%04o", (unsigned)x->adr);
                fprintf(f, "%-16s %-7s %-14s ; %s\n", "", "equ", opd, x->adr < pc ? "Adresse zurueck" : "Luecke");
                pc = x->adr;
            }
            for (; kk < anz && e[kk].grp == g; kk++) {
                for (int j = 0; j < e[kk].mAnz; j++) if (qMakros[e[kk].mErst + j].run != g) schreibeKappe(f, qMakros[e[kk].mErst + j].text);   // z. B. Makrodefinitionen vor dem Aufruf
                int n = (e[kk].art == Q_DB) ? e[kk].ende - e[kk].adr : (e[kk].art == Q_MARKE ? 0 : 1);
                if (n <= 0) continue;
                if (von < 0 || e[kk].adr < von) von = e[kk].adr;
                if (e[kk].adr + n - 1 > bis) bis = e[kk].adr + n - 1;
                zellen += n;
            }
            for (int j = 0; j < qMakroAnz; j++) if (qMakros[j].run == g) { schreibeKappe(f, qMakros[j].text); break; }   // der aeusserste Aufruf (erster Kommentar des Laufs)
            if (zellen == 1) fprintf(f, ";   -> Zelle %04o (1 Zelle)\n", (unsigned)von);
            else if (zellen > 1) fprintf(f, ";   -> Zellen %04o bis %04o (%d Zellen)\n", (unsigned)von, (unsigned)bis, zellen);
            else fprintf(f, ";   -> keine Zelle\n");
            if (bis >= 0) pc = bis + 1;
            k = kk - 1;
            continue;
        }
        for (int j = 0; j < x->mAnz; j++) schreibeKappe(f, qMakros[x->mErst + j].text);
        if (endStelle == k && endStelle < anz) {   // end-Label (siehe oben): Der Zaehler ist hier gleich dem Stand bei end
            char endL[300]; endL[0] = '\0';
            for (int i = 0; i < lineCountAsmAufgeloest; i++) {
                char eo[300];
                feldKopie(eo, sizeof(eo), lineAsmAufgeloest[i].sp2);
                if (strcmp(eo, "end") == 0) { feldKopie(endL, sizeof(endL), lineAsmAufgeloest[i].sp1); break; }
            }
            char ek1[16]; snprintf(ek1, sizeof(ek1), "%04o", (unsigned)pc);
            if (hatMarke(endL)) schreibeFelder(f, endL, "", "", ek1, "");
        }
        int wechsel = (x->adr != pc);
        if (wechsel) {
            char opd[16];
            snprintf(opd, sizeof(opd), "0%04o", (unsigned)x->adr);
            fprintf(f, "%-16s %-7s %-14s ; %s\n", "", "equ", opd, x->adr < pc ? "Adresse zurueck" : "Luecke");
            pc = x->adr;
        }
        char l[300], o[300], p[300], c[300], k1[64];
        feldKopie(l, sizeof(l), x->name ? x->name : z->sp1);
        feldKopie(o, sizeof(o), z->sp2);
        feldKopie(p, sizeof(p), z->sp3);
        feldKopie(c, sizeof(c), z->sp4);
        const char *kom = (c[0] == ';') ? c + 1 : c;
        while (*kom == ' ') kom++;
        snprintf(k1, sizeof(k1), "%04o", (unsigned)x->adr);
        if (x->art == Q_MARKE) {
            if (x->idx < 0 && !qlisteKurz) {
                // Marke ohne Listingzeile (begin/bend, Symboltabelle, Hilfsmarke fuer da): nur die Marke auf einer eigenen Zeile. Ein "equ *" wuerde im
                // Objektcode eine Adressmarke erzeugen, die das Original nicht hat (ab 1.03-019).
                if (hatMarke(l)) schreibeFelder(f, l, "", "", k1, "");
            } else if (hatMarke(l)) schreibeFelder(f, l, "equ", "*", k1, "");
            else if (!wechsel && !qlisteKurz) {
                // Adressmarke des Originals ohne Adressaenderung (zum Beispiel "equ *" mitten im Code): sie steht im Objektcode des Originals und muss
                // auch in der .qlst stehen (ab 1.03-019; bei einer Adressaenderung hat die Zeile "equ <Adresse>" oben sie schon geschrieben)
                char opd[16];
                snprintf(opd, sizeof(opd), "0%04o", (unsigned)x->adr);
                fprintf(f, "%-16s %-7s %-14s ; Adressmarke\n", "", "equ", opd);
            }
            continue;
        }
        if (x->art == Q_TEXT && !qlisteKurz && textReihenfolgeOk && o[0] != '\0' && istTextBefehl(o) && textOperandSicher(p)) {
            // Textzeile als Textbefehl wieder ausschreiben (ab 1.03-019): die Folgeworte der Zeile (leere Operation, lueckenlose Adressen und
            // Listingzeilen, keine Marke und kein Makrokommentar dazwischen) erzeugt der Befehl selbst. Sonst Rueckfall auf dw (weiter unten).
            int mt = k + 1, idxZ = x->idx, adrZ = x->adr, zellen = 1, innen = 0;
            for (;;) {
                int j = mt, zw = 0;
                while (j < anz && e[j].idx < 0) { j++; zw++; }
                if (j < anz && e[j].art == Q_TEXT && e[j].idx == idxZ + 1 && e[j].adr == adrZ + 1 && e[j].mAnz == 0
                    && lineAsmAufgeloestX[e[j].idx].sp2[0] == '\0' && (lineAsmAufgeloestX[e[j].idx].sp1[0] == '\0' || lineAsmAufgeloestX[e[j].idx].sp1[0] == ';')) {
                    if (zw) innen = 1;
                    idxZ++; adrZ++; zellen++; mt = j + 1;
                    continue;
                }
                break;
            }
            // Liegt ein Folgewort der Zeile weiter hinten in der Adressfolge (eine Marke an der Adresse der Zeile steht dazwischen), erzeugt der Befehl
            // mehr Zellen, als hier zusammengefasst sind: dann Rueckfall auf dw.
            for (int j = mt; j < anz && !innen; j++)
                if (e[j].art == Q_TEXT && e[j].idx == idxZ + 1 && e[j].adr == adrZ + 1 && lineAsmAufgeloestX[e[j].idx].sp2[0] == '\0') innen = 1;
            if (!innen) {
                char tk[96];
                if (zellen == 1) snprintf(tk, sizeof(tk), "%s", k1);
                else snprintf(tk, sizeof(tk), "%s (%d Zellen)", k1, zellen);
                schreibeFelder(f, l, o, p, tk, kom);
                pc = x->adr + zellen;
                k = mt - 1;
                continue;
            }
        }
        if (x->art == Q_TEXT) {
            char ko[1024];
            snprintf(ko, sizeof(ko), "%s %s %s", k1, o, p);
            if (x->wert[0] >= '4') {   // Wert ab 2^32: dw verlangt eine Zahl bis 2^33-1, aber 11 Oktalziffern mit fuehrender 4..7 sind als Zahl zu gross (kat4 bis kat6): Bitmuster mit dwb
                char bits[40]; int bn = 0;
                for (int d = 0; d < 11; d++) { int v = x->wert[d] - '0'; bits[bn++] = (char)('0' + ((v >> 2) & 1)); bits[bn++] = (char)('0' + ((v >> 1) & 1)); bits[bn++] = (char)('0' + (v & 1)); }
                bits[bn] = '\0';
                schreibeFelder(f, hatMarke(l) ? l : "", "dwb", bits, ko, kom);
            } else { char dwz[24]; snprintf(dwz, sizeof(dwz), "0%s", x->wert); schreibeFelder(f, hatMarke(l) ? l : "", "dw", dwz, ko, kom); }
            pc = x->adr + 1;
            continue;
        }
        if (x->art == Q_UNBEKANNT) {
            { char ub[1400]; snprintf(ub, sizeof(ub), "; %s unbekannte Listingzeile: %s %s %s %s", k1, l, o, p, c); schreibeKappe(f, ub); }
            continue;
        }
        if (o[0] == '\0') {                      // Folgewort ohne eigene Operation (zum Beispiel dbn): als dw
            if (x->adr < dbnEnde) { pc = x->adr + 1; continue; }   // Folgeworte einer dbn-Zeile: die dbn-Zeile erzeugt sie selbst
            { char dwz[24]; snprintf(dwz, sizeof(dwz), "0%s", x->wert); schreibeFelder(f, hatMarke(l) ? l : "", "dw", dwz, k1, kom); }
        } else {
            char ko[128], dap[320];
            snprintf(ko, sizeof(ko), "%s %s", k1, x->art == Q_WORT ? x->wert : "");
            char eig[300];
            feldKopie(eig, sizeof(eig), l);
            { size_t en = strlen(eig); if (en > 0 && eig[en - 1] == ':') eig[en - 1] = '\0'; }
            qLeitKz = z->leitKz;   // Vorsatz x§ der Zeile (0 = keiner) in die .qlst uebernehmen
            if (strcmp(o, "da") == 0 && istOktal(p, (int)strlen(p)) && markeZuAdresse(e, anz, (int)strtol(p, NULL, 8), eig, dap, sizeof(dap)))
                schreibeFelder(f, l, o, dap, ko, kom);     // spaetes Symbol: Pass 2 hat die Marke durch die Zahl ersetzt, da verlangt aber eine Adresse
            else schreibeFelder(f, l, o, p, ko, kom);
            qLeitKz = 0;
            if (strcmp(o, "dbn") == 0) {          // dbn legt alle Worte selbst an: Folgeworte (leere Operation, lueckenlose Adressen) nicht noch einmal als dw schreiben
                int n = 1;
                while (k + n < anz && e[k + n].art == Q_WORT && e[k + n].adr == x->adr + n && e[k + n].idx >= 0
                       && lineAsmAufgeloestX[e[k + n].idx].sp2[0] == '\0' && (lineAsmAufgeloestX[e[k + n].idx].sp1[0] == '\0' || lineAsmAufgeloestX[e[k + n].idx].sp1[0] == ';')) n++;
                dbnEnde = x->adr + n;
            }
        }
        pc = x->ende;
    }
    for (int j = restErst; j < qMakroAnz; j++) schreibeKappe(f, qMakros[j].text);
    // end-Zeile
    for (int i = 0; i < lineCountAsmAufgeloest; i++) {
        char o[300];
        feldKopie(o, sizeof(o), lineAsmAufgeloest[i].sp2);
        if (strcmp(o, "end") != 0) continue;
        char l[300];
        feldKopie(l, sizeof(l), lineAsmAufgeloest[i].sp1);
        // Eine Marke auf der end-Zeile hat den Zaehlerstand bei end; stimmt der nicht mit dem Zaehler am Ende der sortierten Zellen ueberein
        // (equ sprang zurueck), vorher mit equ dorthin setzen (ab 1.03-018; vorher stand end immer hinter der hoechsten Adresse)
        // Seit 1.03-019 steht das Label bei endStelle < anz schon an einer Stelle mit passendem Zaehler (Marke allein auf der Zeile): dann hier keine
        // Adressmarke und keine Marke an end.
        if (!qlisteKurz && endStelle >= 0 && endStelle < anz) l[0] = '\0';
        else if (qEndAdr >= 0 && qEndAdr != pc) {
            char opd[16];
            snprintf(opd, sizeof(opd), "0%04o", (unsigned)qEndAdr);
            fprintf(f, "%-16s %-7s %-14s ; %s\n", "", "equ", opd, qEndAdr < pc ? "Adresse zurueck" : "Luecke");
            pc = qEndAdr;
        }
        schreibeMarke(f, hatMarke(l) ? l : "");
        fprintf(f, " %s\n", "end");
        break;
    }
    if (unbekannt > 0) fprintf(f, "; %d Listingzeilen konnten nicht eingeordnet werden (siehe Kommentarzeilen 'unbekannte Listingzeile')\n", unbekannt);
    free(laufMakro);
    free(zielNamen);
    free(e);
    fclose(f);
}
