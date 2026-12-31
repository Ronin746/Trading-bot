"""Societa' in via di acquisto: compra dopo il salto, quando il titolo sta fermo, tiene fino all'uscita dal listino. Regole in REGOLE.md."""
import json, numpy as np, pandas as pd, utili as u, rotture as r
COL=u.COL
def candidati(m,attesa=5,fermo=.012,salto=.10):
    d=m.d; T,N=d.k.shape; sh=r.sh
    with np.errstate(all='ignore'):
        J=(m.rit>=salto)&(m.rit<1.5)&(m.vol>=5)&(m.A>=.015)&(sh(d.eta)>=60); w=(d.h-d.l)/d.k; med=pd.DataFrame(w).rolling(attesa,min_periods=attesa).mean().to_numpy(); hi=pd.DataFrame(d.k).rolling(attesa,min_periods=attesa).max().to_numpy(); lo=pd.DataFrame(d.k).rolling(attesa,min_periods=attesa).min().to_numpy(); k0=sh(d.k,attesa); J0=np.zeros((T,N),bool); J0[attesa:]=J[:-attesa]
        return J0&(med<=fermo)&(med>0)&(hi<=k0*1.03)&(lo>=k0*.97)&(d.G>=5)&(d.med>=5e6)
def esegui(m,S,tiene=60,stop=.05,coperto=False):
    d=m.d; T=len(d.g); R=[]; lib={}
    for t in range(m.i0,min(m.i1,T-2)):
        for z in np.flatnonzero(S[t]):
            if lib.get(z,-1)>=t: continue
            e=d.k[t,z]; ult=e; f=None; fu=0; j=t
            if not e>0: continue
            for j in range(t+1,min(t+tiene+1,T)):
                k=d.k[j,z]
                if not np.isfinite(k):
                    if j+5<T and np.isfinite(d.k[j:j+6,z]).any(): continue
                    f=ult; fu=1; break
                if fu==2: f=d.o[j,z] if np.isfinite(d.o[j,z]) else k; break
                ult=k
                if k<=e*(1-stop): fu=2
            f=ult if f is None else f; L=f/e-1
            if coperto: L-=m.ks[min(j,T-1)]/m.ks[t]-1+.0002
            R.append((d.g[t],z,t,d.G[t,z],stop,L,max(j-t,1),1.,float(r.MEZZO(d.med[t,z])),fu)); lib[z]=j
    return pd.DataFrame(R,columns=COL+['fine'])
def conto(m,y,posti=15):
    """posizioni uguali, al massimo `posti`; il resto fermo. Rendimento giornaliero dai prezzi, costo all'ingresso e all'uscita"""
    d=m.d; T=len(d.g); P=np.zeros(T); n=np.zeros(T,int); K=pd.DataFrame(d.k).ffill().to_numpy()
    for q in y.sort_values('t').itertuples():
        a,b=int(q.t),int(min(q.t+q.h,T-1))
        if n[a+1:b+1].max(initial=0)>=posti: continue
        n[a+1:b+1]+=1; v=K[a:b+1,int(q.z)]/K[a,int(q.z)]; x=np.diff(v); x[-1]+=q.netto-(v[-1]-1); P[a+1:b+1]+=x/posti
    x=P[m.i0:m.i1]; E=np.cumprod(1+x); an=len(x)/252; return dict(anno=round(100*(E[-1]**(1/an)-1),2),calo=round(100*(E/np.maximum.accumulate(E)-1).min(),2),sharpe=round(x.mean()/x.std()*252**.5,2),posti=round(n[m.i0:m.i1].mean(),1),beta=round(float(np.cov(x,np.diff(np.log(m.ks))[m.i0-1:m.i1-1])[0,1]/np.var(np.diff(np.log(m.ks))[m.i0-1:m.i1-1])),3))
def prove(d,no,J=None,da='2016-04-01',a='2021-12-31',meta='2019-01'):
    m=u.M(d,np.zeros(d.k.shape,bool),no,da,a); R=[]
    def su(n,S,**k):
        S=S&~no[None,:]; x=esegui(m,S,**k)
        if len(x)<20: R.append(dict(regola=n,n=len(x))); print(n,len(x),flush=True); return
        y=r.misura(d,x); y['fine']=x.fine.to_numpy() if len(y)==len(x) else -1; q=r.riga(y,n,mezzo=meta); q.update(anno={k_:[len(v),round(v.netto.mean()*1e4)] for k_,v in y.groupby(y.g.str[:4])},usciti=round(100*(y.fine==1).mean()),saltati=round(100*(y.fine==2).mean()),perdita_saltati=round(1e4*y.netto[y.fine==2].mean()) if (y.fine==2).any() else 0,peggiore=round(1e4*y.netto.min()),guadagno_usciti=round(1e4*y.netto[y.fine==1].mean()) if (y.fine==1).any() else 0,conto=conto(m,y),serie=u.serie(m,y,tetto=1/15) if n[:2] in('F1','F4') and ('base' in n or 'contanti' in n) else None); R.append(q); print(json.dumps({k:v for k,v in q.items() if k!='serie'}),flush=True)
    S=candidati(m); su('F1 base',S); su('F1 attesa 3',candidati(m,attesa=3)); su('F1 attesa 10',candidati(m,attesa=10)); su('F1 fermo 0,8%',candidati(m,fermo=.008)); su('F1 salto 20%',candidati(m,salto=.2)); su('F1 120 sedute',S,tiene=120); su('F1 stop 10%',S,stop=.10); su('F1 coperto',S,coperto=True); su('F1 oltre 20 milioni',S&(d.med>=2e7))
    if J is not None:
        import depositi as dp; D=dp.eventi(d,J,'fusione'); j=pd.DataFrame(((m.rit>=.10)&(m.vol>=5)).astype(float)).rolling(120,min_periods=1).max().to_numpy()>0
        with np.errstate(all='ignore'): w=pd.DataFrame((d.h-d.l)/d.k).rolling(5,min_periods=5).mean().to_numpy()
        su('F2 documenti',D&j&(w<=.012)&(w>0)&(d.G>=5)&(d.med>=5e6))
    if J is not None and any('accordo' in c for c in J):
        X={k:dp.eventi(d,J,k) for k in('accordo','fusione','scambio')}
        rec=lambda E,n:pd.DataFrame(E.astype(float)).rolling(n,min_periods=1).max().to_numpy()>0      # depositato nelle ultime n sedute; un deposito a mercato chiuso vale dalla seduta dopo
        doc=rec(X['accordo']|X['fusione'],7); az=rec(X['scambio'],7); F3=S&doc; F6=candidati(m,fermo=9.)&doc&~az
        su('F3 accordo depositato',F3); su('F4 in contanti',F3&~az); su('F5 in azioni, coperto',F3&az,coperto=True); su('F6 in contanti, senza filtro',F6); su('F7 in contanti, stop 10%',F3&~az,stop=.10); su('F8 in contanti, 120 sedute',F3&~az,tiene=120); su('F9 in contanti, oltre 20 milioni',F3&~az&(d.med>=2e7))
    g=np.random.default_rng(0); C=np.zeros_like(S)
    with np.errstate(all='ignore'): w=pd.DataFrame((d.h-d.l)/d.k).rolling(5,min_periods=5).mean().to_numpy(); j=pd.DataFrame((np.abs(m.rit)>=.10).astype(float)).rolling(60,min_periods=1).max().to_numpy()>0; V=m.U&(w<=.012)&~j
    for t in range(m.i0,m.i1):
        n=int(S[t].sum())*3
        if n: q=g.permutation(np.flatnonzero(V[t]))[:n]; C[t,q]=True
    su('a caso, titoli calmi',C); return R
