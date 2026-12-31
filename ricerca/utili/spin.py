"""Azioni di societa' appena separate dalla casa madre. Regole in REGOLE.md."""
import json, numpy as np, pandas as pd, utili as u, rotture as r
def prove(d,E0,J,no,da='2016-04-01',a='2021-12-31',meta='2019-01'):
    import depositi as dp; m=u.M(d,E0,no,da,a); R=[]; T,N=d.k.shape; g=np.array(d.g); ix={s:i for i,s in enumerate(d.s)}; A20=pd.DataFrame((np.fmax(d.h,r.sh(d.k))-np.fmin(d.l,r.sh(d.k)))/d.k).rolling(20,min_periods=1).mean().to_numpy(); dvm=pd.DataFrame(d.k*d.V).rolling(20,min_periods=1).median().to_numpy()
    L=[]
    for c in dp.buoni(d,[c for c in J if c.get('spin') and not c.get('ipo')],E0):
        for s in c['simboli']:
            z=ix.get(s)
            if z is None or no[z]: continue
            w=np.flatnonzero(np.isfinite(d.k[:,z]))
            if len(w)<30: continue
            p=w[0]; x=c['spin'][0][:10]
            if p>5 and x<=g[p]<=str((pd.Timestamp(x)+pd.Timedelta(days=460)).date()): L.append((z,p,c['nome'])); break
    print('spin-off con prezzi',len(L),pd.Series([g[p][:4] for _,p,_ in L]).value_counts().sort_index().to_dict(),[n for _,_,n in L][:25],flush=True)
    def fai(q,tiene,lato=1,cop=False,cond=0,stop=3.,caso=None):
        X=[]; rg=np.random.default_rng(caso or 0)
        for z,p,_ in L:
            t=p+q
            if t<m.i0 or t>=min(m.i1,T-2): continue
            if caso: w=np.flatnonzero(m.U[t]); z=int(rg.choice(w)); p=max(t-q,0)
            e=d.k[t,z]; Av=A20[t,z]
            if not(np.isfinite(e) and Av>0) or d.G[t,z]<5 or (d.med[t,z] if np.isfinite(d.med[t,z]) else dvm[t,z])<5e6: continue
            if cond and np.sign(e/d.k[p,z]-1)!=cond: continue
            ds=3*Av; st=e*(1-lato*ds); f=None; ult=e; j=t
            for j in range(t+1,min(t+tiene+1,T)):
                k=d.k[j,z]
                if not np.isfinite(k):
                    if j+5<T and np.isfinite(d.k[j:j+6,z]).any(): continue
                    f=ult; break
                if stop and lato*(d.o[j,z]-st)<=0: f=d.o[j,z]; break
                if stop and lato*((d.l[j,z] if lato>0 else d.h[j,z])-st)<=0: f=st; break
                ult=k
            f=ult if f is None else f; G=lato*(f/e-1)-(lato*(m.ks[j]/m.ks[t]-1)+.0002 if cop else 0); X.append((g[t],z,t,d.G[t,z],ds,G,max(j-t,1),1.,float(r.MEZZO(d.med[t,z] if np.isfinite(d.med[t,z]) else dvm[t,z]))))
        return pd.DataFrame(X,columns=u.COL)
    def su(n,x,pres=0.):
        if len(x)<15: R.append(dict(regola=n,n=len(x))); print(n,len(x),flush=True); return
        y=r.misura(d,x,prestito=pres); q=r.riga(y,n,mezzo=meta); q['anno']={k:[len(v),round(v.R.mean(),2)] for k,v in y.groupby(y.g.str[:4])}; R.append(q); print(json.dumps(q),flush=True)
    su('S1 dalla seduta 20, 60 sedute, coperta',fai(20,60,cop=True)); su('S1 dalla seduta 20, 60 sedute',fai(20,60))
    for n,k in {'dalla 5':dict(q=5,tiene=60),'dalla 10':dict(q=10,tiene=60),'dalla 40':dict(q=40,tiene=60),'20 sedute':dict(q=20,tiene=20),'120 sedute':dict(q=20,tiene=120),'250 sedute':dict(q=20,tiene=250),'solo in perdita':dict(q=20,tiene=60,cond=-1),'solo in guadagno':dict(q=20,tiene=60,cond=1),'senza stop':dict(q=20,tiene=60,stop=0)}.items(): su('S1 '+n+', coperta',fai(cop=True,**k))
    su('S2 corto dalla 1 alla 10, coperto',fai(1,9,lato=-1,cop=True),.10); su('S1 a caso, coperta',pd.concat([fai(20,60,cop=True,caso=i) for i in range(1,6)])); return R
