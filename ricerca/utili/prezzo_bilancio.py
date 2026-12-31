"""Prezzo contro bilancio, ogni mese. Regole in REGOLE.md, parte V. Numeri: tabelle XBRL della SEC (dominio pubblico) in conti.json.gz"""
import gzip, json, os; import numpy as np, pandas as pd; import utili as u, rotture as r
from depositi import buoni
from bilanci import leggi
def conti(d,J):
    B=json.load(gzip.open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'conti.json.gz'))); T,N=d.k.shape; g=np.array(d.g); ix={s:i for i,s in enumerate(d.s)}; O={k:np.full((T,N),np.nan) for k in('pn','ml','co','at','cr')}
    for c in J:
        b=B.get(str(c['cik']))
        w=[ix[s] for s in c['simboli'] if s in ix]
        if not b or not w: continue
        for k,L in b.items():
            y={}
            for fine,v in L:
                f=pd.Timestamp(fine); t=np.searchsorted(g,str((f+pd.Timedelta(days=75 if k=='pn' else 120)).date())); t1=min(T,t+(130 if k=='pn' else 290))        # un numero vale finche' non e' vecchio
                if t<T: O[k][t:t1,w]=v
                if k=='at':
                    p=[q for x,q in y.items() if 350<=(f-x).days<=380]
                    if p and p[0]>0 and t<T: O['cr'][t:t1,w]=v/p[0]-1
                    y[f]=v
    return O
def prove(d,E0,J,no,da='2016-04-01',a='2021-12-31',meta='2019-01'):
    m=u.M(d,E0,no,da,a); T,N=d.k.shape; R=[]; J=buoni(d,J,E0); _,AZ=leggi(d,J); O=conti(d,J); sh=r.sh
    with np.errstate(all='ignore'):
        cap=AZ*d.k; U=m.U&(m.dv>=1e7)&(cap>=3e8); va=AZ/sh(AZ,252)-1; va=np.where((va>-.7)&(va<4),va,np.nan); fo=np.where(U,sh(d.k,21)/sh(d.k,252)-1,np.nan)
        I=dict(bm=np.where(O['pn']>0,O['pn']/cap,np.nan),cp=O['co']/cap,ml=O['ml']/O['at'],cr=-O['cr'],em=-va)
    ms=np.array([x[:7] for x in d.g]); F=[t for t in range(m.i0,min(m.i1,T-2)) if ms[t]!=ms[t+1]]; rk=lambda x: pd.Series(x).rank(pct=True).to_numpy(); V={}
    for t in F:
        P={k:rk(np.where(U[t]&(np.abs(v[t])<20),v[t],np.nan)) for k,v in I.items()}; n=sum(np.isfinite(p) for p in P.values())
        md=lambda *q:np.nanmean(np.vstack([P[k] for k in q]),0)
        import warnings; warnings.simplefilter('ignore'); voto=np.where(n>=3,md(*P),np.nan); f=np.where(np.isfinite(voto),rk(fo[t]),np.nan); V[t]=dict(voto=voto,vf=voto+f,prezzo=np.where(np.isfinite(P['bm'])&np.isfinite(P['cp']),md('bm','cp'),np.nan),qual=np.where(n>=3,md('ml','cr','em'),np.nan))
    print('titoli col voto al mese',int(np.mean([np.isfinite(v['voto']).sum() for v in V.values()])),flush=True)
    def scegli(k,alto=True,n=10,piccole=False):
        X=np.zeros((T,N),bool)
        for t,v in V.items():
            x=np.where(cap[t]<2e9,v[k],np.nan) if piccole else v[k]; z=np.flatnonzero(np.isfinite(x))
            if len(z)>=5*n: X[t,z[np.argsort(-x[z] if alto else x[z])][:n]]=True
        return X
    def su(n,X,lato=1,tiene=21):
        x=m.lancia(X,lato=lato,tiene=tiene,dopo=True,coperto=True)
        if len(x)<20: R.append(dict(regola=n,n=len(x))); print(n,len(x),flush=True); return
        y=r.misura(d,x,prestito=.05 if lato<0 else 0.); w=r.riga(y,n,mezzo=meta); w['anno']={k:[len(v),round(v.R.mean(),2)] for k,v in y.groupby(y.g.str[:4])}; R.append(w if (w.get('t') or 0)<2.5 else {**w,'serie':u.serie(m,y,lato,True)}); print(json.dumps(w),flush=True)
    su('V1 voto alto',scegli('voto')); su('V2 voto basso, corto',scegli('voto',False),-1); X=scegli('vf'); su('V3 voto e forza',X); su('V4 voto e forza bassi, corto',scegli('vf',False),-1); su('V5 solo prezzo',scegli('prezzo')); su('V6 solo qualita',scegli('qual')); su('V7 voto e forza, 20 titoli',scegli('vf',n=20)); su('V8 voto e forza, 60 sedute',X,1,60); su('V9 voto e forza, sotto 2 miliardi',scegli('vf',piccole=True)); su('a caso (confronto)',m.caso(X,9)); return R
