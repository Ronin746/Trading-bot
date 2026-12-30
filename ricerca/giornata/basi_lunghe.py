import json, os, sys; from pathlib import Path; import numpy as np, pandas as pd
sys.path[:0]=['ricerca/alpaca','ricerca/giornata']; import scarica_alpaca as s, libro as lb, base_stretta as bs
def figure(O,H,L,K,G,V):
    """K: chiusura corretta per i frazionamenti, G: chiusura vera. Tutto alla chiusura del giorno: si entra il giorno dopo"""
    ro=lambda a,n,q:getattr(a.rolling(n,min_periods=int(n*.8)),q)(); DV=(K*V); med=DV.rolling(20,min_periods=15).median(); eta=s.eta(K); esc=ro(H/L-1,20,'mean'); m50,m150=ro(K,50,'mean'),ro(K,150,'mean'); vm=V.rolling(50,min_periods=30).mean().shift(1)
    ok=(med.rank(axis=1,ascending=False)<=1500)&(G>5)&(eta>=150)&K.notna()&(esc>.01); doppio=ro(V,5,'mean')>2*vm; mx=lambda n:ro(H,n,'max').shift(1); mi=lambda n:ro(L,n,'min').shift(1)
    A=ok&doppio&((m150.shift(1)/m150.shift(100)-1).abs()<.10)&(m150>m150.shift(5))&(K>m150)&(K>mx(100))&(K.shift(1)<=mx(100).shift(1))
    B=ok&doppio&(G<15)&(mx(120)/mi(120)-1<.6)&(K>mx(120))&(K>m150); C=pd.DataFrame(False,K.index,K.columns)
    for k in range(10,26): m=H.shift(k); C|=(m>=mx(k)*(1-1e-9))&(m>=2*ro(L,40,'min').shift(k))&(mi(k)>=.75*m)&(K>m)&(K.shift(1)<=m)
    return ok,esc,dict(A=(A,m150),B=(B,m150),C=(C&ok,m50))
def porta(O,L,K,t,z,e,S,mm,fine=60):
    """da t compreso (l'ingresso e' gia' fatto a e, prezzi corretti) fino all'uscita"""
    u=e
    for h in range(0,fine):
        if t+h>=len(O): return u
        o,l,k=O[t+h,z],L[t+h,z],K[t+h,z]
        if not np.isfinite(k): 
            if not np.isfinite(K[t+h:t+h+5,z]).any(): return u
            continue
        if h and o<=S: return o
        if l<=S and h: return S
        u=k
        if h and k<mm[t+h,z]: return O[t+h+1,z] if t+h+1<len(O) and np.isfinite(O[t+h+1,z]) else k
    return u
def prova(O,H,L,K,G,V,barre=None,da='2016-08-01',a='2021-12-31'):
    ok,esc,F=figure(O,H,L,K,G,V); okn=ok.to_numpy(); es=esc.to_numpy(); o,h_,l,k,f=[x.to_numpy() for x in(O,H,L,K,K/G)]; nomi=np.array(O.columns); R=[]; ult={}; rg=np.random.default_rng(17); FF={q:(x.to_numpy(),m.to_numpy()) for q,(x,m) in F.items()}
    def apre(n,q,z,t,mm):
        e=o[t,z]; d=.08 if q=='C' else 2.5*es[t-1,z]
        if not np.isfinite(e) or not 0<d<.9: return
        S=e*(1-d)
        u=S if l[t,z]<=S else porta(o,l,k,t,z,e,S,mm); R.append((O.index[t],n,(u/e-1-.002)/d,(u/e-1-.002)*1e4))
    for t in range(1,len(O)):
        g=O.index[t]
        if not da<=g<=a: continue
        x={q:np.flatnonzero(FF[q][0][t-1]) for q in FF}; x={q:np.array([z for z in v if t-ult.get((q,z),-99)>20],int) for q,v in x.items()}
        for q,v in x.items():
            for z in v: ult[q,z]=t; apre(q+' apertura',q,z,t,FF[q][1])
            u=np.flatnonzero(okn[t-1])
            if len(v): [apre(q+' a caso',q,z,t,FF[q][1]) for _ in range(5) for z in rg.permutation(u)[:len(v)]]
        j=np.unique(np.concatenate(list(x.values()))) 
        if barre is None or not len(j): continue
        X=barre(g,list(nomi[j])); C_=pd.DataFrame(X[3]).ffill().to_numpy(); n=len(j); q_=(np.where(np.isfinite(X[0]),X[0],C_),np.fmax(X[1],C_),np.fmin(X[2],C_),C_); h30=np.fmax.reduce(q_[1][:6],0); r=np.arange(lb.B)[:,None]; m=(r>=6)&(r<72)&(C_>h30)&np.isfinite(C_); i=np.where(m.any(0),m.argmax(0),-1); mn=np.fmin.accumulate(q_[2],0)[np.maximum(i,0),np.arange(n)]; pr=C_[np.maximum(i,0),np.arange(n)]; e2=es[t-1,j]; d=np.clip(1-mn/pr,.3*e2,e2); e,st,us,ch=lb.dentro(q_,i,d)
        for q,v in x.items():
            for z in v:
                p=int(np.searchsorted(j,z)); 
                if not np.isfinite(e[p]): continue
                fa=f[t,z]; u=us[p]*fa if np.isfinite(us[p]) else porta(o,l,k,t,z,ch[p]*fa,st[p]*fa,FF[q][1]); y=u/(e[p]*fa)-1-.002; R.append((g,q+' in giornata',y/d[p],y*1e4))
    b=pd.DataFrame(R,columns='giorno regola R bp'.split()); out=[]
    for r in sorted(b.regola.unique()):
        z=b[b.regola==r]; caso=b[b.regola==r[0]+' a caso'].R.mean(); w=z.groupby([pd.Timestamp(q).strftime('%Y-%m') for q in z.giorno]).R.sum(); h=z.giorno<'2019-04'; a=dict(regola=r,n=len(z),vinti=round(float((z.bp>0).mean()*100),1),R=round(float(z.R.mean()),3),R_1=round(float(z.R[h].mean()),3),R_2=round(float(z.R[~h].mean()),3),bp=round(float(z.bp.mean()),1),bp_doppi=round(float(z.bp.mean()-20),1),mediana=round(float(z.bp.median()),1),t=round(float(w.mean()/w.std()*len(w)**.5),2)); a['passa']=bool(len(z)>=200 and min(a['R_1'],a['R_2'],a['bp_doppi'])>0 and a['t']>=3.4 and a['R']>caso); out.append(a); print(json.dumps(a),flush=True)
    return out
def carica(D):
    x=pd.concat([s.tabella(D,y)[['simbolo','d','o','h','l','c','v','c_split']] for y in range(2016,2022)]); x['dv']=x.c*x.v; grandi=x.groupby('simbolo').dv.quantile(.9); x=x[x.simbolo.isin(grandi.index[grandi>=5e6])]
    P=lambda c:x.pivot_table(index='d',columns='simbolo',values=c).astype(float); O,H,L,G,V,CS=map(P,('o','h','l','c','v','c_split')); f=CS/G; return O*f,H*f,L*f,CS,G,V/f
if __name__=='__main__':
    D=Path(sys.argv[1]); s.giornaliere(D,'aperti'); Q=carica(D); print('titoli',Q[0].shape,flush=True); r=prova(*Q,barre=lb.giorno); os.makedirs(D/'risultati',exist_ok=True); json.dump(dict(fonte='Alpaca; solo statistiche',titoli=Q[0].shape[1],risultati=r),open(D/'risultati/basi_lunghe.json','w'),indent=1)
