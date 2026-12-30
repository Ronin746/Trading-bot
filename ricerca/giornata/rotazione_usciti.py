"""Rotazione settimanale su 10-15 azioni tra le 500 piu' scambiate, 2017-21, anche i titoli usciti dal listino. Le classifiche migliori gia' provate sui soli sopravvissuti: reazione alle notizie, salita graduale, forza a 12 mesi. Costo 0,10% a lato, in cassa se SPY e' sotto la media a 200."""
import json, numpy as np, pandas as pd, rotture as r
def prove(d,no,da='2017-01-03',a='2021-12-31'):
    T,N=d.k.shape; i0,i1=np.searchsorted(d.g,da),min(np.searchsorted(d.g,a,'right'),T-2); K=pd.DataFrame(d.k).ffill(limit=5).to_numpy(); rk=pd.DataFrame(np.where((d.G>=1)&~no&(d.eta>=252),-d.med,np.nan)).rank(axis=1).to_numpy(); L=rk<=500; j=list(d.s).index('SPY'); sp=pd.Series(d.k[:,j]); su=(sp>sp.rolling(200).mean()).to_numpy(); rr=K/r.sh(K)-1; rr=np.where(np.abs(rr)<.8,rr,np.nan); rs=sp.pct_change().to_numpy()
    with np.errstate(all='ignore'): rv=d.V/r.sh(d.vm); m200=r.sh(d.m[100])*0+pd.DataFrame(d.k).rolling(200,min_periods=160).mean().to_numpy()
    def notizie(t): x=np.nan_to_num(rr[t-62:t+1]); e=np.where(rv[t-62:t+1]>2,x-rs[t-62:t+1,None],0.); v=e[np.abs(e).argmax(0),np.arange(N)]; return np.where((v!=0)&(K[t]>m200[t]),v,np.nan)
    def forza(t): return np.where(K[t]>m200[t],K[t-21]/K[t-252]-1,np.nan)
    def graduali(t): f=np.where(L[t],K[t-21]/K[t-252]-1,np.nan); o=np.argsort(-np.nan_to_num(f,nan=-9))[:100]; v=np.full(N,np.nan); v[o]=np.sign(np.nan_to_num(rr[t-251:t-20,o])).mean(0); return v
    def gira(voto,n,cassa=True,sp0=0,rg=None):
        w=np.zeros(N); E=1.; C=[]; att=None; nomi=set(); giri=0.
        for t in range(i0,i1):
            q=np.where(np.isfinite(rr[t]),rr[t],0.); g=(w*q).sum(); morti=(w>0)&~np.isfinite(d.k[t:t+6]).any(0); w=w*(1+q)/(1+g) if g>-1 else w*0; c=0.
            if morti.any(): w[morti]=0.
            if att is not None: c=np.abs(att-w).sum()*.001; giri+=np.abs(att-w).sum(); w=att; att=None
            E*=(1+g)*(1-c); C.append(E)
            if (t-sp0)%5: continue
            if cassa and not su[t]: att=np.zeros(N); continue
            v=voto(t) if rg is None else rg.random(N); v=np.where(L[t]&np.isfinite(d.k[t]),v,np.nan); o=np.argsort(-np.nan_to_num(v,nan=-1e9)); o=o[np.isfinite(v[o])]; b=set(o[:3*n]) if rg is None else set(np.flatnonzero(L[t])); x=np.where([z in b for z in range(N)],np.minimum(w,2/n),0.); lib=1-x.sum()
            for z in o:
                if (x>0).sum()>=n or lib<1e-6: break
                if x[z]==0: x[z]=max(min(1/n,lib),0.); lib-=x[z]; nomi.add(d.s[z])
            att=x
        return pd.Series(C,d.g[i0:i1]),len(nomi),giri
    def lista(cassa):
        E=1.; C=[]; p=None
        for t in range(i0,i1): 
            q=np.nanmean(np.where(L[t-1],np.nan_to_num(rr[t]),np.nan)); E*=1+(q if not cassa or su[t-2] else 0.); C.append(E)
        return pd.Series(C,d.g[i0:i1])
    st=lambda C:(lambda x:dict(anno=round((C.iloc[-1]**(252/len(C))-1)*100,1),calo=round(float((C/C.cummax()-1).min()*100),1),sharpe=round(float(x.mean()/x.std()*15.87),2),anni={y:round(float(v.iloc[-1]/v0-1)*100,1) for y,v,v0 in((y,C[C.index.str[:4]==y],(lambda b:b.iloc[-1] if len(b) else 1.)(C[C.index.str[:4]<y])) for y in sorted(set(C.index.str[:4])))}))(C.pct_change().dropna())
    R=[]; X={c:lista(c) for c in(False,True)}; S=pd.Series(d.k[i0:i1,j]/d.k[i0-1,j],d.g[i0:i1])
    def su_(n,C,k=0,g=0.):
        x,y=C.pct_change().dropna(),X[True].pct_change().dropna(); z=(x*y.std()/x.std()-y); q=dict(regola=n,**st(C),nomi=k,giri_anno=round(g/len(C)*252,1),t_contro_lista=round(float(z.mean()/z.std()*len(z)**.5),2) if z.std()>0 else 0); R.append(q); print(json.dumps(q),flush=True)
    su_('SPY',S); su_('le 500 a pesi uguali',X[False]); su_('le 500 a pesi uguali, cassa',X[True])
    for nome,v in(('reazione alle notizie',notizie),('salita graduale',graduali),('forza a 12 mesi',forza)):
        for n in(10,15): su_(f'{nome}, {n} azioni',*gira(v,n))
    for s in range(1,5): su_(f'reazione alle notizie, 15 azioni, giorno {s+1}',*gira(notizie,15,sp0=s))
    su_('reazione alle notizie, 15 azioni, senza cassa',*gira(notizie,15,cassa=False)); [su_(f'a caso {i}, 15 azioni',*gira(None,15,rg=np.random.default_rng(i))) for i in range(1,6)]; return R
