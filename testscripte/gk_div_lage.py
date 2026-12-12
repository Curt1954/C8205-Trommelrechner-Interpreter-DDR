#!/usr/bin/env python3
"""gk_div_lage.py - Lagesuche fuer die Divisionsschleife von GK_MATH (Hilfsmakro GK_MATH_DIV in c82ass.makros).
Zeitmodell (geeicht an Messungen mit testscripte/grafik_messen_gk_div.sh): Sektor n liegt bei Takt 5n mod 32; Einzelbefehl: Operand ab Holzeit+2,
naechstes Holen 2 nach dem Operandzugriff; Vergleich 330: Operand ab +1, naechstes Holen 3 nach dem Operandzugriff; genommener Sprung: Holen +4;
nicht genommenes 150: +3. Suche: Annealing ueber Blockanfaenge, Fuellspruenge, Konstantenzellen (2^28, 1) und abs-Sektoren von gkm_mb, gkm_r, gkm_y.
Aufruf: python3 testscripte/gk_div_lage.py <keim> [<fenster=64> [<sekunden=20>]]   Ausgabe: Kosten (Mittel), (Takte ohne Abziehen, mit Abziehen), Zustand, Zellenliste.
Die Zellenliste mit equ $CALCO(adr(gkm_dvw)+<Versatz>) steht im Makro GK_MATH_DIV (Zellen oktal, Versatz zum Fensteranfang)."""
import random, sys, math, time
K330=3
def nxt(t, sec):
    """kleinster Zeitpunkt >= t auf Sektor sec (Sektor n bei Takt 5n mod 32)"""
    p = (5*sec) % 32
    return t + ((p - t) % 32)
def step(f, op, opsec, nextaddr, taken=None):
    """liefert Holzeit des naechsten Befehls. f = Holzeit dieses Befehls"""
    ns = nextaddr & 31
    if op in ('330',):
        t = nxt(f+1, opsec); return nxt(t+K330, ns)
    if op in ('211','240','215','220','210','200','241','212'):
        t = nxt(f+2, opsec); return nxt(t+2, ns)
    if op in ('000','040','170') or (op=='150' and taken):
        return nxt(f+4, ns)
    if op=='150':
        return nxt(f+3, ns)
    raise ValueError(op)
def run(prog, start, maxn=60):
    """prog: addr -> (op, operandsektor oder Zieladresse); Weg ergibt sich aus Sprung: fuer 150 gilt prog[a]=(op,target,taken)"""
    pass
def pass_time(seq):
    """seq: Liste (addr, op, opsec_or_None, taken, nextaddr) in Ausfuehrungsreihenfolge, letzter Eintrag springt zum Anfang"""
    f = (5*(seq[0][0]&31)) % 32
    f0 = f
    for (a, op, osec, taken, na) in seq:
        f = step(f, op, osec, na, taken)
    return f - f0
# Befehlsfolge der Schleife (Name, Op, Operand-Name)
H=[('330','mb'),('150','ge')]
N=[('240','r'),('215','y'),('240','y'),('330','c28'),('150','fin'),('215','r'),('000','L')]
G=[('220','mb'),('240','r'),('215','y'),('210','one'),('240','y'),('330','c28'),('150','fin'),('215','r'),('000','L')]
ABS=[17,18,19,20,21,22,23,24,25,26,27,28,29,31]   # erlaubte Sektoren der abs-Zellen (7621..7635, 7637)
W=int(sys.argv[2]) if len(sys.argv)>2 and sys.argv[0].endswith("gk_div_lage.py") else 64
def build(st):
    """st: dict mit bh (Bruch H->N), bn (Menge Bruchstellen in N nach Index), bg, starts{'H','N0'..}, c28, one, sec{'mb','r','y'}
    liefert (cells, seqN, seqG) oder None bei Kollision"""
    cells={}
    def put(a,v):
        if a in cells or a<0 or a>=W: return False
        cells[a]=v; return True
    def segs(chain,brk):
        out=[];cur=[]
        for i,it in enumerate(chain):
            cur.append(it)
            if i in brk and i<len(chain)-1: out.append(cur);cur=[]
        out.append(cur);return out
    S=st
    # Adressen je Segment
    addr={}
    # H
    hseg=[H]; 
    a=S['H']
    for k,it in enumerate(H):
        if not put(a+k,('H',k)): return None
    L0=S['H']
    nsegs=segs(N,S['bn']); gsegs=segs(G,S['bg'])
    nstart=[];gstart=[]
    # H->N: sequentiell oder Fuellsprung
    seqinfo={}
    def place(chain,segl,starts,tag):
        res=[]  # Liste (addr,op,operand,nextaddr-> wird spaeter gesetzt)
        idx=0
        for si,seg in enumerate(segl):
            a0=starts[si]
            for k,it in enumerate(seg):
                if not put(a0+k,(tag,idx)): return None
                res.append([a0+k,it[0],it[1]]); idx+=1
            if si<len(segl)-1:
                if not put(a0+len(seg),(tag,'fj',si)): return None
                res.append([a0+len(seg),'000','FJ'])
        return res
    if S['bh']:
        hfj=L0+2
        if not put(hfj,('H','fj')): return None
    Nl=place('N',nsegs,S['nst'],'N'); 
    if Nl is None: return None
    Gl=place('G',gsegs,S['gst'],'G')
    if Gl is None: return None
    for k in ('c28','one'):
        if not put(S[k],(k,)): return None
    return cells,Nl,Gl
def secof(st,name):
    if name in ('mb','r','y'): return st['sec'][name]
    if name in ('c28','one'): return st[name]&31
def evalst(st,p=0.5):
    if not st['bh']: st['nst'][0]=st['H']+2
    b=build(st)
    if b is None: return 1e9,None
    cells,Nl,Gl=b
    L0=st['H']
    def run(path_first, taken_ge):
        # Weg: H0 H1 [fj] N... bzw. G...
        seq=[]
        seq.append((L0,'330',secof(st,'mb'),False,L0+1))
        if taken_ge:
            seq.append((L0+1,'150',None,True,st['gst'][0]))
            chain=Gl
        else:
            nx = L0+2 if not st['bh'] else L0+2
            seq.append((L0+1,'150',None,False,L0+2))
            if st['bh']:
                seq.append((L0+2,'000',None,True,st['nst'][0]))
            chain=Nl
        for i,(a,op,opd) in enumerate(chain):
            if opd=='FJ':
                nextstart=None
                # naechstes Segment: Sprungziel = Start des naechsten Segments
                # finde naechsten Eintrag, der nicht unmittelbar a+1 ist
                # Segmentstarts: Eintrag i+1 gehoert zu naechstem Segment
                nxta=chain[i+1][0]
                seq.append((a,'000',None,True,nxta)); continue
            if i+1<len(chain): nxta=chain[i+1][0] if chain[i+1][2]!='FJ' or True else None
            else: nxta=L0
            if op=='000': seq.append((a,'000',None,True,L0)); continue
            if op=='150':
                # fin nicht genommen
                seq.append((a,'150',None,False,a+1)); continue
            # naechster Befehl: wenn naechster Eintrag nicht a+1 (nach FJ-Position) -> er steht auf a+1 (FJ) 
            seq.append((a,op,secof(st,opd),False,a+1))
        return seq
    def tm(seq):
        f=nxt(0,seq[0][0]&31); f0=f
        for (a,op,osec,tk,na) in seq:
            # 150 nicht genommen: naechster ist a+1 (muss existieren)
            f=step(f,op,osec,na,tk)
        return f-f0
    try:
        sn=run(None,False); sg=run(None,True)
        dn=tm(sn); dg=tm(sg)
    except Exception as e:
        return 1e9,None
    return (1-p)*dn+p*dg,(dn,dg)
def rand_state(rng):
    bh=rng.random()<0.5
    bn=set(i for i in range(len(N)-1) if rng.random()<0.35)
    bg=set(i for i in range(len(G)-1) if rng.random()<0.35)
    return dict(bh=bh,bn=bn,bg=bg,H=rng.randrange(W),
      nst=[rng.randrange(W) for _ in range(len(N)+1)],gst=[rng.randrange(W) for _ in range(len(G)+1)],
      c28=rng.randrange(W),one=rng.randrange(W),sec={k:v for k,v in zip(('mb','r','y'),rng.sample(ABS,3))})
def mutate(st,rng):
    import copy
    s=copy.deepcopy(st)
    r=rng.random()
    if r<0.12: s['bh']=not s['bh']
    elif r<0.22:
        i=rng.randrange(len(N)-1); s['bn']^={i}
    elif r<0.32:
        i=rng.randrange(len(G)-1); s['bg']^={i}
    elif r<0.42: s['H']=rng.randrange(W)
    elif r<0.58:
        i=rng.randrange(len(s['nst'])); s['nst'][i]=rng.randrange(W) if rng.random()<0.5 else (s['nst'][i]+rng.choice((-1,1,2,-2)))%W
    elif r<0.74:
        i=rng.randrange(len(s['gst'])); s['gst'][i]=rng.randrange(W) if rng.random()<0.5 else (s['gst'][i]+rng.choice((-1,1,2,-2)))%W
    elif r<0.82: s['c28']=rng.randrange(W)
    elif r<0.90: s['one']=rng.randrange(W)
    else:
        k=rng.choice(('mb','r','y')); c=rng.choice(ABS)
        if c not in s['sec'].values(): s['sec'][k]=c
    return s
def load(fn):
    t=open(fn).read().split('\n'); return eval(t[1])
def emit(st):
    if not st['bh']: st['nst'][0]=st['H']+2
    c,dd=evalst(st); assert dd, 'ungueltig'
    cells,Nl,Gl=build(st)
    L0=st['H']
    name={}  # addr -> Marke
    name[L0]='gkm_dv_l'; name[Gl[0][0]]='gkm_dv_ge'; name[Nl[0][0]]='gkm_dv_n'
    # Zielmarken fuer Fuellspruenge (Eintrag nach FJ)
    for lst,tag in ((Nl,'n'),(Gl,'g')):
        for i,e in enumerate(lst):
            if e[2]=='FJ': name.setdefault(lst[i+1][0],f'gkm_dv_{tag}{i+1}')
    opn={'mb':'gkm_mb','r':'gkm_r','y':'gkm_y','c28':'gkm_dv_c28','one':'gkm_dv_one'}
    out={}
    out[L0]=('330',opn['mb'],'Rest mit Mb vergleichen')
    out[L0+1]=('150','gkm_dv_ge','Rest >= Mb: abziehen')
    if st['bh']: out[L0+2]=('000','gkm_dv_n','Fuellsprung zum Zweig ohne Abziehen')
    for lst in (Nl,Gl):
        for i,(a,op,opd) in enumerate(lst):
            if opd=='FJ': out[a]=('000',name[lst[i+1][0]],'Fuellsprung (Lage)')
            elif op=='000': out[a]=('000','gkm_dv_l','naechster Durchlauf')
            elif op=='150': out[a]=('150','gkm_dv_fin','y >= 2^28: 28 Stellen fertig')
            else: out[a]=(op,opn[opd],'')
    out[st['c28']]=('dw','02000000000','2^28 (Endekennung)'); out[st['one']]=('dw','1','Konstante 1')
    name[st['c28']]='gkm_dv_c28'; name[st['one']]='gkm_dv_one'
    return out,name,dd

if __name__=='__main__':
    seed=int(sys.argv[1]); rng=random.Random(seed)
    dauer=float(sys.argv[3]) if len(sys.argv)>3 else 20
    best=None;bc=1e9;t0=time.time()
    while time.time()-t0<dauer:
        s=rand_state(rng); c,_=evalst(s); T=40.0
        for it in range(6000):
            s2=mutate(s,rng); c2,_=evalst(s2)
            if c2<=c or rng.random()<math.exp((c-c2)/T): s,c=s2,c2
            T=max(0.3,T*0.9992)
            if c<bc: bc=c;best=s
    out,name,dd=emit(best)
    print(bc,dd);print(best)
    for a in sorted(out): print('%04o'%a,name.get(a,''),out[a])
