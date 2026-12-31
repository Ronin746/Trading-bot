"""Sorprese sugli utili dai bilanci e forza a un mese per giro d'affari. Regole in REGOLE.md, 'Sorprese lette dai bilanci'. Numeri: tabelle XBRL della SEC (dominio pubblico) in bilanci.json.gz"""
import gzip, json, os; import numpy as np, pandas as pd; import utili as u, rotture as r
from depositi import buoni
def leggi(d,J):
    """S: sorpresa nella seduta di reazione; AZ: azioni in circolazione note quel giorno (dato con almeno 45 giorni)"""
    B=json.load(gzip.open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'bilanci.json.gz'))); T,N=d.k.shape; g=np.array(d.g); ix={s:i for i,s in enumerate(d.s)}; S=np.full((T,N),np.nan); AZ=np.full((T,N),np.nan); n=0; f=pd.DataFrame(d.G/d.k).ffill().bfill().to_numpy()
    for c in J:
        b=B.get(str(c['cik']))
        if not b: continue
        w=[ix[s] for s in c['simboli'] if s in ix]; dt=sorted(c['date']); q=b.get('q',{})
        for fine,v in sorted(b.get('az',[])):
            t=np.searchsorted(g,str((pd.Timestamp(fine)+pd.Timedelta(days=45)).date()))
            e=np.searchsorted(g,fine)-1                  # azioni nella stessa base dei prezzi rettificati, col fattore del giorno a cui si riferisce il numero
            if t<T and v>0 and e>=0: AZ[t:,w]=v*np.nan_to_num(f[e,w],nan=np.nan)
        for fine,v in q.items():
            f0=pd.Timestamp(fine); a=str((f0+pd.Timedelta(days=5)).date()); z=str((f0+pd.Timedelta(days=90)).date()); e=[x for x in dt if a<=x[:10]<=z]
            pr=[y for y in q if 350<=(f0-pd.Timestamp(y)).days<=380]
            if not e or not pr: continue
            x=e[0]; t=np.searchsorted(g,x[:10])
            if t<T and g[t]==x[:10] and x[11:]>='16:00': t+=1
            if not 0<t<T: continue
            for s in w:
                p=d.k[t-1,s]*AZ[t-1,s]
                if p>5e7 and np.isfinite(d.k[t,s]): S[t,s]=(v-q[pr[0]])/p; n+=1
    print('sorprese',n,'con azioni in circolazione',int(np.isfinite(AZ[-1]).sum()),flush=True); return S,AZ
def prove(d,E0,J,no,da='2016-04-01',a='2021-12-31',meta='2019-01'):
    m=u.M(d,E0,no,da,a); U=m.U; T,N=d.k.shape; R=[]; J=buoni(d,J,E0); S,AZ=leggi(d,J); S=np.where(np.abs(S)<.5,S,np.nan)
    def su(n,x,lato,cop):
        if len(x)<20: R.append(dict(regola=n,n=len(x))); print(n,len(x),flush=True); return
        y=r.misura(d,x,prestito=.05 if lato<0 else 0.); w=r.riga(y,n+(', coperto' if cop else ''),mezzo=meta); w['anno']={k:[len(v),round(v.R.mean(),2)] for k,v in y.groupby(y.g.str[:4])}; w['sedute']=int(y.g.nunique()); R.append(w if (w.get('t') or 0)<2.5 else {**w,'serie':u.serie(m,y,lato,cop)}); print(json.dumps(w),flush=True)
    L=lambda n,X,lato=1,tiene=60,cop=True,**k: su(n,m.lancia(X,lato=lato,tiene=tiene,dopo=True,coperto=cop,**k),lato,cop)
    V={q:np.full(T,np.nan) for q in(10,20,80,90)}
    for t in range(T):
        x=S[max(0,t-63):t]; x=x[np.isfinite(x)]
        if len(x)>=200:
            for q in V: V[q][t]=np.percentile(x,q)
    with np.errstate(all='ignore'):
        alto=lambda q=90:(S>=V[q][:,None])&U; basso=lambda q=10:(S<=V[q][:,None])&U; cap=AZ*d.k; ecc=np.nan_to_num(m.ecc)
    # giro col controvalore, che non dipende dalle divisioni
    dv21=pd.DataFrame(d.V*d.k).rolling(21,min_periods=15).sum().to_numpy()
    with np.errstate(all='ignore'): giro=dv21/cap; giro=np.where((giro>.001)&(giro<20)&(cap>5e7),giro,np.nan)
    pg=pd.DataFrame(np.where(U,giro,np.nan)).rank(axis=1,pct=True).to_numpy()
    for nome,s,X,X2 in(('Q1 sorpresa alta',1,alto(),alto(80)),('Q2 sorpresa bassa, corto',-1,basso(),basso(20))):
        L(nome,X,s); L(nome,X,s,cop=False); L(nome+', 20 sedute',X,s,20); L(nome+', senza stop',X,s,senza=True); L(nome+', un quinto',X2,s)
        with np.errstate(all='ignore'): L(nome+', oltre 50 milioni',X&(m.dv>=5e7),s); L(nome+', sotto 2 miliardi',X&(cap<2e9),s); L(nome+', poco girate',X&(pg<=1/3),s)
        L(nome+', a caso (confronto)',m.caso(X,s+60),s)
    L('Q3 alta e reazione su',alto()&(ecc>=1)); L('Q3 bassa e reazione giu, corto',basso()&(ecc<=-1),-1); L('Q4 alta e reazione giu, compra',alto()&(ecc<=-1)); L('Q4 bassa e reazione su, corto',basso()&(ecc>=1),-1)
    ms=np.array([x[:7] for x in d.g]); F=[t for t in range(m.i0,min(m.i1,T-2)) if ms[t]!=ms[t+1]]
    with np.errstate(all='ignore'): r21=np.where(U&(m.dv>=2e7),d.k/r.sh(d.k,21)-1,np.nan)
    pg2=pd.DataFrame(np.where(np.isfinite(r21),giro,np.nan)).rank(axis=1,pct=True).to_numpy()
    def scegli(su_,tanto=True,quota=.2,n=10):
        X=np.zeros((T,N),bool)
        for t in F:
            with np.errstate(all='ignore'): c=np.isfinite(r21[t])&((pg2[t]>=1-quota) if tanto else (pg2[t]<=quota)) if quota<1 else np.isfinite(r21[t])
            z=np.flatnonzero(c)
            if len(z)<n*2: continue
            o=z[np.argsort(-r21[t,z] if su_ else r21[t,z])][:n]; X[t,o]=True
        return X
    for nome,s,su_ in(('M1 girati saliti, compra',1,True),('M2 girati scesi, corto',-1,False)):
        X=scegli(su_); L(nome,X,s,21); L(nome+', decimo piu girato',scegli(su_,quota=.1),s,21); L(nome+', senza filtro sul giro',scegli(su_,quota=1.),s,21); L(nome+', 20 titoli',scegli(su_,n=20),s,21); L(nome+', senza stop',X,s,21,senza=True); L(nome+', a caso (confronto)',m.caso(X,s+70),s,21)
    L('M3 poco girati scesi, compra',scegli(False,False),1,21); L('M4 poco girati saliti, corto',scegli(True,False),-1,21)
    with np.errstate(all='ignore'): va=AZ/r.sh(AZ,252)-1; va=np.where(U&(va>-.7)&(va<4)&(cap>5e7),va,np.nan)
    def scambi(segno,minimo,grandi=False,n=10):
        X=np.zeros((T,N),bool)
        for t in F:
            if ms[t][5:] not in('03','06','09','12'): continue
            with np.errstate(all='ignore'): z=np.flatnonzero((segno*va[t]>=minimo)&((cap[t]>=2e9)|(not grandi)))
            X[t,z[np.argsort(-segno*va[t,z])][:n]]=True
        return X
    L('I1 meno azioni, compra',scambi(-1,.05)); L('I2 piu azioni, corto',scambi(1,.2),-1); L('I3 meno azioni, grandi',scambi(-1,.05,True)); L('I4 piu azioni, grandi, corto',scambi(1,.2,True),-1); return R
