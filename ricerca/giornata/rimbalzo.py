"""Rimbalzo delle azioni grandi quando la paura e' alta: regole in ricerca/COLPI_VARIANTI.md, punto 2. d preparato da rotture.py, vix allineato a d.g."""
import json, numpy as np, pandas as pd, rotture as r
def paura(g):
    import yfinance as yf
    x=yf.Ticker('^VIX').history(start='2015-12-01',end='2022-01-05',auto_adjust=False)['Close']; x.index=[str(i)[:10] for i in x.index]; return x.reindex(list(g)).ffill().to_numpy(float)
def prove(d,no,vix,da,a,dire=print):
    K=pd.DataFrame(d.k).ffill(limit=60).to_numpy(); vivo=np.isfinite(d.k); T=len(d.g); i0,i1=np.searchsorted(d.g,da),np.searchsorted(d.g,a,'right'); rk=pd.DataFrame(np.where(d.fondo&~no&(d.G>=5),-d.med,np.nan)).rank(axis=1).to_numpy(); sp=K[:,list(d.s).index('SPY')]; R=[]
    def prova(nome,k=3,h=5,th=30.,n=200,meta=0,recupero=False,stop=0.,sotto=False,caso=0,quanti=10):
        X=[]; preso={}; rg=np.random.default_rng(caso)
        for t in range(max(i0,25),min(i1,T-21)):
            if not np.isfinite(vix[t]) or (vix[t]>=20 if sotto else vix[t]<=th): continue
            U=np.flatnonzero(rk[t]<=n); x=K[t,U]/K[t-k,U]-1; ok=np.isfinite(x)&(np.abs(x)<.6)&(d.A[t,U]>0); U,x=U[ok],x[ok]; z=(x-x.mean())/(d.A[t,U]*k**.5); sc=U[np.argsort(z)[:quanti]] if not caso else rg.choice(U,quanti,replace=False)
            for i in sc:
                if preso.get(i,-1)>t: continue
                e=K[t,i]; P=K[t+1:t+21,i]/e-1; fuori=h
                if recupero: q=np.flatnonzero(P[:10]>=.5*-(K[t,i]/K[t-k,i]-1)); fuori=int(q[0])+1 if len(q) else 10
                if stop: q=np.flatnonzero(P[:fuori]<-stop*d.A[t,i]); fuori=int(q[0])+1 if len(q) else fuori
                f=lambda j:(K[t+j,i]/e-1); mk=lambda j:np.nanmean(K[t+j,U]/K[t,U]-1); g=f(fuori) if not meta else (f(fuori)+f(meta))/2; m=mk(fuori) if not meta else (mk(fuori)+mk(meta))/2
                preso[i]=t+max(fuori,meta); X.append((d.g[t],t,d.s[i],g,m,fuori,2*(2*float(r.MEZZO(d.med[t,i]))+.0001),not vivo[min(t+fuori,T-1),i]))
        x=pd.DataFrame(X,columns='g t s lordo mk gg costo uscito'.split())
        if len(x)<20: R.append(dict(regola=nome,n=len(x))); return
        u=np.unique(x.t); ep=np.cumsum(np.r_[True,np.diff(u)>20]); x['ep']=ep[np.searchsorted(u,x.t)]; x['netto']=x.lordo-x.costo; x['ecc']=x.lordo-x.mk-x.costo-.0002
        G=x.groupby('ep').agg(da=('g','first'),n=('g','size'),netto=('netto','mean'),ecc=('ecc','mean')); tt=lambda z:round(float(z.mean()/z.std()*len(z)**.5),2) if len(z)>2 else None; pb=lambda z:round(float(z.mean()*1e4),1)
        q=dict(regola=nome,n=len(x),giorni_segnale=len(u),episodi=len(G),usciti=int(x.uscito.sum()),solo_compra_bp=pb(x.netto),contro_media_bp=pb(x.ecc),vinte=round(float((x.netto>0).mean()*100)),tenuta=round(float(x.gg.mean()),1),t_episodi_compra=tt(G.netto),t_episodi_contro=tt(G.ecc),episodi_su=int((G.ecc>0).sum()),media_episodi_contro=pb(G.ecc),media_episodi_compra=pb(G.netto),primo_episodio_quota=round(float((x.groupby('ep').ecc.sum()).abs().max()/max(x.ecc.abs().sum(),1e-9)),2),elenco=[[v.da,int(v.n),round(v.netto*1e4,1),round(v.ecc*1e4,1)] for v in G.itertuples()]); R.append(q); dire(json.dumps({k:v for k,v in q.items() if k!='elenco'}),flush=True)
    prova('base: 3 giu, 5 sedute, VIX oltre 30')
    for n,k in {'giu in 1':dict(k=1),'giu in 5':dict(k=5),'tenuta 1':dict(h=1),'tenuta 3':dict(h=3),'tenuta 10':dict(h=10),'tenuta 20':dict(h=20),'VIX oltre 25':dict(th=25.),'VIX oltre 35':dict(th=35.),'prime 500':dict(n=500),'meta a 3 e meta a 10':dict(h=3,meta=10),'esce al recupero di meta':dict(recupero=True),'stop 3 escursioni':dict(stop=3.),'VIX sotto 20':dict(sotto=True),'a caso 1':dict(caso=1),'a caso 2':dict(caso=2)}.items(): prova(n,**k)
    return R
