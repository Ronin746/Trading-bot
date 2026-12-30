"""Quanto vendere, quando, con quale media e per quanto: un cambio alla volta su tre metodi a operazioni singole. Barre di un giorno per seguire, 5 minuti per l'ingresso di S."""
import numpy as np, pandas as pd; from numba import njit; import rotture as r
@njit(cache=False,error_model='numpy')
def segui(O,H,L,K,M,A,t,z,e,S,kR,q,pari,fine,scia,fatto0):
    """dal giorno dopo l'ingresso. fatto0: gia' venduta q al bersaglio il primo giorno. scia>0: stop a scia*A sotto la chiusura migliore al posto della media"""
    T=len(O); ob=e+kR*(e-S); ris=0.; res=1.; u=K[t,z]; h=0; top=max(e,u)
    if fatto0: ris=q*(ob/e-1); res=1-q; S=max(S,e) if pari else S
    if res<=1e-9: return ris,1,1.
    for h in range(1,fine+1):
        if t+h>=T: break
        o,a,l,k=O[t+h,z],H[t+h,z],L[t+h,z],K[t+h,z]
        if not k==k: continue
        if o<=S: u=o; break
        if l<=S: u=S; break
        if q>0 and res==1. and a>=ob:
            ris=q*(max(o,ob)/e-1); res=1-q
            if pari: S=max(S,e)
            if res<=1e-9: u=e; break
        u=k; top=max(top,k)
        if scia>0:
            if k<top-scia*A*e: break
        elif k<M[t+h,z]: break
    return ris+res*(u/e-1),h,res
BASE=dict(S=dict(kR=3.,q=1/3,m=20,fine=20,pari=False),C=dict(kR=3.,q=.5,m=50,fine=250,pari=True),P=dict(kR=3.,q=.33,m=50,fine=250,pari=True))
def versioni(c):
    b=BASE[c]; V={'oggi':{},'niente prima':dict(q=0.),'un terzo a 2':dict(q=1/3,kR=2.),'un terzo a 3':dict(q=1/3,kR=3.),'un terzo a 5':dict(q=1/3,kR=5.),'meta a 3':dict(q=.5,kR=3.),'tutto a 3':dict(q=1.,kR=3.),'media 10':dict(m=10),'media 20':dict(m=20),'media 50':dict(m=50),'scia 3 escursioni':dict(scia=3.)}|{f'al massimo {f}':dict(fine=f) for f in(10,20,40,60,120)}
    return {n:b|k for n,k in V.items() if n=='oggi' or any(abs(b.get(x,0)-y)>.01 for x,y in k.items())}
def applica(d,E,k):
    """E: t z e sd (frazione) morto (fermata il primo giorno) alto (massimo dopo l'ingresso, stesso giorno), in ordine di tempo; una operazione alla volta per titolo"""
    X=[]; lib={}; M=d.m[k['m']]
    for w in E.itertuples():
        t,z=int(w.t),int(w.z)
        if lib.get(z,-1)>=t: continue
        S=w.e*(1-w.sd); f0=k['q']>0 and w.alto>=w.e+k['kR']*(w.e-S); y=(w.usc0,0,1.) if w.morto else segui(d.o,d.h,d.l,d.k,M,d.A[max(t-1,0),z],t,z,w.e,S,k['kR'],k['q'],k['pari'],k['fine'],k.get('scia',0.),bool(f0)); lib[z]=t+y[1]
        X.append((d.g[t],z,t,w.e*d.G[t,z]/d.k[t,z],w.sd,y[0],max(y[1],1),y[2] if y[2]>1e-9 else 1.,float(r.MEZZO(d.med[max(t-1,0),z]))))
    return pd.DataFrame(X,columns='g z t e d lordo h res mezzo'.split())
COL='t z e sd morto usc0 alto'.split()
def entra_C(d,no,da,a,forza=.9,caso=0):
    TT,rs,asc,_=r.tendenza(d,no); c,pr,ul,pe,ml,n=r.contrazioni(d.h,d.l,d.k,d.A,150); i0,i1=np.searchsorted(d.g,da),min(np.searchsorted(d.g,a,'right'),len(d.g)-1); rg=np.random.default_rng(caso); X=[]
    with np.errstate(all='ignore'): S0=TT&(rs>=forza)&(c>=2)&(ul<=.10)&(pr<=.35)&(n>=15)&(asc<=.8)&(d.k<pe)
    for t in range(max(i0,1),i1):
        for z in np.flatnonzero(S0[t-1]):
            v=pe[t-1,z]
            if not d.h[t,z]>v: continue
            e=max(d.o[t,z],v); tt=t
            if e/v>1.05: continue
            sd=min(max(1-ml[t-1,z]/e,.01),.08)
            if caso:
                tt=t+int(rg.integers(30,120))
                if tt>=i1 or not d.o[tt,z]>0: continue
                e=d.o[tt,z]
            X.append((tt,z,e,sd,d.l[tt,z]<=e*(1-sd),-sd,0.))
    return pd.DataFrame(X,columns=COL).sort_values('t')
def entra_P(d,no,da,a,caso=0,top=1000,quota=.97,mercato=True):
    em=lambda n:pd.DataFrame(d.k).ewm(span=n,adjust=False,min_periods=n).mean().to_numpy(); e21,e50=em(21),em(50); m200=pd.DataFrame(d.k).rolling(200,min_periods=160).mean().to_numpy(); hh=pd.DataFrame(d.h).rolling(60,min_periods=48).max().to_numpy(); i0,i1=np.searchsorted(d.g,da),min(np.searchsorted(d.g,a,'right'),len(d.g)-1); rg=np.random.default_rng(caso); X=[]
    with np.errstate(all='ignore'):
        rk=pd.DataFrame(np.where(d.fondo&~no,-d.med,np.nan)).rank(axis=1).to_numpy(); liq=rk<=top; f=lambda n:pd.DataFrame(np.where(liq,d.k/r.sh(d.k,n)-1,np.nan)).rank(axis=1,pct=True).to_numpy(); forte=np.fmax(np.fmax(f(21),f(63)),f(126)); amp=((d.k>e50)&(rk<=500)).sum(1)/np.maximum((rk<=500).sum(1),1)
        S=liq&(forte>=quota)&(d.A>.02 if mercato else d.A>0)&(d.k>e50)&(e50>m200)&(e21>e50)&(d.l<=e21*(1+.3*d.A))&(d.k>e21*.98)&(e21>r.sh(e21,5))&(hh/d.k<1.25)
        if mercato: j=list(d.s).index('SPY'); S&=((amp>.5)&(d.k[:,j]>m200[:,j]))[:,None]
    for t in range(max(i0,1),i1):
        for z in np.flatnonzero(S[t-1]):
            tt=t+int(rg.integers(30,120)) if caso else t
            if tt>=i1 or not d.k[tt,z]>0: continue
            X.append((tt,z,d.k[tt,z],d.A[t-1,z],False,0.,0.))
    return pd.DataFrame(X,columns=COL).sort_values('t')
def entra_S(d,no,da,a,barre,spans=((6,20),(18,60),(36,120)),etf=False,stampa=print):
    """svolta delle medie in giornata. Rende una tabella d'ingressi per ogni coppia di medie, in barre da 5 minuti"""
    import base_stretta as bs, libro as lb
    R=lambda X,n,q:getattr(pd.DataFrame(X).rolling(n,min_periods=int(n*.8)),q)().to_numpy(); sh=r.sh
    with np.errstate(all='ignore'):
        e20,e5=sh(R(d.h/d.l-1,20,'mean')),sh(R(d.h/d.l-1,5,'mean')); k1=sh(d.k); m50,m200=sh(R(d.k,50,'mean')),sh(R(d.k,200,'mean')); med=sh(d.med); ok=(med>=5e7)&(sh(d.G)>=5)&(sh(d.eta)>=200)&(e20>=(.012 if etf else .04))&(no if etf else ~no)[None,:]
        fz=pd.DataFrame(np.where((med>=5e7)&(no if etf else ~no)[None,:],k1/sh(d.k,64)-1,np.nan)).rank(axis=1,pct=True).to_numpy(); S=ok&(fz>.8)&(k1>m50)&(k1>m200)&(k1/sh(R(d.h,252,'max'))>.85)&(e5<.75*e20)&((k1/m50-1)/e20<4)
    i0,i1=np.searchsorted(d.g,da),min(np.searchsorted(d.g,a,'right'),len(d.g)-1); O={s_:[] for s_ in spans}; ema0=bs.ema5
    for t in range(max(i0,1),i1):
        j=np.flatnonzero(S[t])
        if not len(j): continue
        X=barre(d.g[t],[str(x) for x in d.s[j]])
        if np.isfinite(X[3,-1]).mean()<.5: continue
        fa=d.k[t,j]/d.G[t,j]
        for (n1,n2) in spans:
            bs.ema5=lambda C,n,p,_a=n1,_b=n2:ema0(C,_a if n==6 else _b,p); i,sp,q=bs.ingresso(X,e20[t,j],k1[t,j]/fa,np.full(len(j),np.nan)); e,st,us,ch=lb.dentro(q,i,sp)
            for w in np.flatnonzero(np.isfinite(e)):
                alto=np.nanmax(q[1][int(i[w])+1:,w])*fa[w]; O[(n1,n2)].append((t,j[w],e[w]*fa[w],sp[w],bool(np.isfinite(us[w])),us[w]/e[w]-1 if np.isfinite(us[w]) else 0.,alto))
    bs.ema5=ema0; return {k:pd.DataFrame(v,columns=COL) for k,v in O.items()}
def tutto(d,no,su,barre=None,da='2017-01-03',a='2021-12-31',quali='CPS'):
    for c,f in(('C',entra_C),('P',entra_P)):
        if c not in quali: continue
        E=f(d,no,da,a)
        for n,k in versioni(c).items(): su(f'{c} {n}',applica(d,E,k))
        for q in(1,2,3): su(f'{c} a caso {q}',applica(d,f(d,no,da,a,caso=q),BASE[c]))
    if 'S' in quali:
        Z=entra_S(d,no,'2016-10-17',a,barre); E=Z[(6,20)]
        for n,k in versioni('S').items(): su(f'S {n}',applica(d,E,k))
        su('S svolta a 15 minuti',applica(d,Z[(18,60)],BASE['S'])); su('S svolta a 30 minuti',applica(d,Z[(36,120)],BASE['S']))
        for (x,y),E in entra_S(d,no,'2016-10-17',a,barre,spans=((6,20),),etf=True).items(): su('S sugli ETF',applica(d,E,BASE['S'])); su('S sugli ETF, niente prima, media 50, 60 sedute',applica(d,E,BASE['S']|dict(q=0.,m=50,fine=60)))
