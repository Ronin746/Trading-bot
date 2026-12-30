"""Bandiera dopo un raddoppio, comprata al minuto in cui supera la cima; stop stretto seguito minuto per minuto. Coi titoli usciti dal listino."""
import numpy as np, pandas as pd; import rotture as r, riprese as rp
def prove(d,no,A,B,barre,stampa=print):
    AS=rp.asta(d.h,d.l,d.k,35,40); T=len(d.g); i0,i1=np.searchsorted(d.g,A),min(np.searchsorted(d.g,B,'right'),T-1); rg=np.random.default_rng(11)
    with np.errstate(all='ignore'): S=(AS[1]>=1.7)&(AS[0]>=10)&(AS[0]<=25)&(AS[2]<=.25)&(d.med>=2e6)&(d.G>=1)&~no&(d.eta>=60)
    C=[]                                   # giorno, titolo, livello, asta, caso
    for t in range(i0,i1):
        for z in np.flatnonzero(S[t-1]):
            v=AS[3][t-1,z]
            if d.h[t,z]>v and d.o[t,z]<=v*1.02: C.append((t,z,v,AS[1][t-1,z],0)); q=t+int(rg.integers(30,120)); C.append((q,z,np.nan,AS[1][t-1,z],1)) if q<i1 and d.o[q,z]>0 else None
    C=pd.DataFrame(C,columns='t z v asta caso'.split()); stampa('giorni da scaricare',C.t.nunique(),'casi',len(C)); X={}
    def entra(nome,t,z,e,i,m,stop,media,kR=None):
        if not e>0: return
        P=e*(1-stop); lo=np.nanmin(m[2,i+1:]) if i+1<m.shape[1] and np.isfinite(m[2,i+1:]).any() else np.inf
        if lo<=P: y=(-stop,0,1.)
        elif kR: y=r.portaR(d.o,d.h,d.l,d.k,d.m[media],t,z,e,P,kR,1/3,250)
        else: y=r.porta(d.o,d.h,d.l,d.k,d.m[media],t,z,e,P,1,4,0.,False,1,250,True)[:3]
        X.setdefault(nome,[]).append((d.g[t],z,t,e*d.G[t,z]/d.k[t,z],stop,y[0],max(y[1],1),y[2],float(r.MEZZO(d.med[t-1,z]))))
    for t,g in C.groupby('t'):
        t=int(t); sim=sorted({str(d.s[z]) for z in g.z}); M=barre(d.g[t],sim)
        for w in g.itertuples():
            z=int(w.z); m=M[:,:,sim.index(str(d.s[z]))]*(d.k[t,z]/d.G[t,z]); ok=np.isfinite(m[1])
            if ok.sum()<30: continue
            if w.caso:
                i=np.flatnonzero(ok&(np.arange(m.shape[1])>=30))
                if len(i) and w.asta>=1.9: entra('a caso, alle 10',t,z,m[0,i[0]],int(i[0]),m,.05,20)
                continue
            for da in(0,5):
                i=np.flatnonzero(ok&(m[1]>w.v)&(np.arange(m.shape[1])>=da))
                if not len(i): continue
                i=int(i[0]); e=max(m[0,i],w.v)
                if e/w.v>1.02: continue
                if w.asta>=1.9:
                    if da: entra('dopo i primi 5 minuti',t,z,e,i,m,.05,20)
                    else:
                        for n,a in {'base':(.05,20),'stop 8%':(.08,20),'uscita sulla 10':(.05,10),'un terzo a 2 volte':(.05,20,2.)}.items(): entra(n,t,z,e,i,m,*a)
                if not da: entra('asta 70%',t,z,e,i,m,.05,20)
    col='g z t e d lordo h res mezzo'.split(); O={}
    for n,v in X.items():                  # una operazione alla volta per titolo
        x=pd.DataFrame(v,columns=col).sort_values('t'); lib={}; tieni=[]
        for z,t,h in zip(x.z,x.t,x.h): k=t>lib.get(z,-1) or 'caso' in n; tieni.append(k); lib[z]=t+h if k else lib[z]
        O[n]=x[tieni]
    return O
