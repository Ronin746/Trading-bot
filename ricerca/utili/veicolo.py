"""Societa' veicolo sotto il valore del deposito, riconosciute dai soli prezzi. Regole in REGOLE.md, parte S"""
import json; import numpy as np, pandas as pd; import rotture as r
def prove(d,no,da='2016-04-01',a='2021-12-31',meta='2019-07'):
    T,N=d.k.shape; g=np.array([str(x) for x in d.g]); S_=set(map(str,d.s)); i0,i1=np.searchsorted(g,da),np.searchsorted(g,a,'right'); G=d.G; R=[]; ris=0
    f=d.G/d.k; oo,hh,ll=d.o*f,d.h*f,d.l*f                                              # prezzi veri
    with np.errstate(all='ignore'): esc=pd.DataFrame(hh/ll-1).rolling(20,min_periods=15).mean().to_numpy(); med=pd.DataFrame(d.V*d.k).rolling(20,min_periods=15).median().to_numpy(); vm=pd.DataFrame(d.V).rolling(20,min_periods=10).mean().shift(1).to_numpy()
    K=np.zeros((T,N),bool)
    for z in range(N):
        s=str(d.s[z]); w=np.flatnonzero(np.isfinite(G[:,z]))
        if no[z] or len(w)<41 or g[w[0]]<'2016-01-20' or (s.endswith('U') and (s[:-1].rstrip('.') in S_)) or len(s)>5: continue
        x=G[w,z]; buono=(x>=9.2)&(x<=10.8); n=int(np.argmin(buono)) if not buono.all() else len(x)
        for i in range(40,min(n,750)): K[w[i],z]=esc[w[i],z]<.01 and med[w[i],z]>=3e5
        # la prima chiusura fuori fascia serve a S7: il titolo era un veicolo la sera prima
    print('titoli visti come veicolo',int(K.any(0).sum()),'sedute',int(K.sum()),{y:int(K[[t for t in range(T) if g[t][:4]==y]].any(0).sum()) for y in sorted({x[:4] for x in g})},flush=True); R.append(dict(regola='elenco',titoli=int(K.any(0).sum())))
    def op(t,z,lato,su_,giu,tiene):
        t0=t+1
        if t0>=T-1 or not np.isfinite(oo[t0,z]): return None
        e=oo[t0,z]; u=e; j=t0; motivo='tempo'
        if lato*(e-giu)<=0 or lato*(su_-e)<=0: return None
        for j in range(t0,min(t0+tiene,T-1)):
            k=G[j,z]
            if not np.isfinite(k):
                if j+5<T and np.isfinite(G[j:j+6,z]).any(): continue
                motivo='finita'; break
            u=k
            if lato*(k-su_)>=0 or lato*(k-giu)<=0:
                n=next((q for q in range(j+1,min(j+6,T)) if np.isfinite(oo[q,z])),None); motivo='salita' if lato*(k-su_)>=0 else 'discesa'
                if n: u=oo[n,z]; j=n
                break
        return (g[t0],z,t0,e,.05,lato*(u/e-1),max(j-t0,1),1.,.0015,motivo)
    def lancia(M,**k):
        Q=[]; lib={}
        for t in range(i0,min(i1,T-2)):
            for z in np.flatnonzero(M[t]):
                if lib.get(z,-1)>=t: continue
                q=op(t,z,**k)
                if q: Q.append(q); lib[z]=q[2]+q[6]
        return pd.DataFrame(Q,columns='g z t e d lordo h res mezzo motivo'.split())
    def conto(y,lato):
        P=np.zeros(T); n=np.zeros(T,int); presi=0
        for q in y.sort_values(['t','z']).itertuples():
            x0,x1=int(q.t),int(min(q.t+q.h,T-1))
            if n[x0:x1+1].max()>=20: continue
            presi+=1; n[x0:x1+1]+=1; k=pd.Series(np.r_[q.e,G[x0:x1+1,int(q.z)]]).ffill().to_numpy(); v=lato*(k/k[0]-1); x=np.diff(v); x[-1]+=q.netto-v[-1]; P[x0:x1+1]+=.05*x
        x=pd.Series(P[i0:i1],pd.to_datetime(g[i0:i1])); E=(1+x).cumprod(); M_=x.groupby(x.index.strftime('%Y-%m')).sum(); return dict(presi=presi,anno=round(float((E.iloc[-1]**(252/len(x))-1)*100),2),calo=round(float((E/E.cummax()-1).min()*100),2),t=round(float(M_.mean()/M_.std()*len(M_)**.5),2),per_anno={str(k):round(float(v.sum()*100),2) for k,v in x.groupby(x.index.year)},aperte=round(float(n[i0:i1].mean()),1))
    def su(n,M,lato=1,pres=0.,**k):
        x=lancia(M,lato=lato,**k)
        if len(x)<20: R.append(dict(regola=n,n=len(x))); print(n,len(x),flush=True); return
        y=r.misura(d,x.drop(columns='motivo'),prestito=pres,rischio=.0025,tetto=.05); y['motivo']=x.motivo; b=y.netto*1e4
        w=dict(regola=n,n=len(y),vinte=round(float((b>0).mean()*100)),bp=round(float(b.mean())),mediana=round(float(b.median())),lordo=round(float(y.lordo.mean()*1e4)),A=round(float(b[y.g<meta].mean()),0) if (y.g<meta).any() else None,B=round(float(b[y.g>=meta].mean()),0),peggiore=round(float(b.min())),senza_10=round(float(b.sort_values()[:-10].mean())),giorni=round(float(y.h.mean())),motivi={k:[int(len(v)),round(float(v.netto.mean()*1e4))] for k,v in y.groupby('motivo')},conto=conto(y,lato)); R.append(w); print(json.dumps(w),flush=True)
    sh=r.sh; c=lambda q,dv=3e5: K&(G<=q)&(med>=dv)
    with np.errstate(all='ignore'): pop=sh(K.astype(float))==1; pop=pop&(G>10.3)&(d.V>=3*vm)
    b=dict(su_=10.3,giu=9.5,tiene=250)
    su('S1 sotto 9,90',c(9.9),**b); su('S2 sotto 9,75',c(9.75),**b); su('S3 sotto 10, esce a 10,50',c(10.),**{**b,'su_':10.5}); su('S4 60 sedute',c(9.9),**{**b,'tiene':60}); su('S5 scambi oltre un milione',c(9.9,1e6),**b); su('S6 esce a 11',c(9.9),**{**b,'su_':11.}); su('S7 dopo la notizia, 10 sedute',pop,su_=99.,giu=10.,tiene=10); su('S8 dopo la notizia, 20 sedute',pop,su_=99.,giu=10.,tiene=20); su('S9 dopo la notizia, corto',pop,-1,.2,su_=5.,giu=11.5,tiene=20); return R
