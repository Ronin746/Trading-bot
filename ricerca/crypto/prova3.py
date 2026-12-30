"""I metodi degli indici e delle azioni portati sulle crypto, monete tolte dal listino comprese: chiusure sui minimi (1 ora, 4 ore, giorno), contrazioni, ritracciamenti, svolta su barre di un'ora. Regole in ricerca/COLPI_VARIANTI.md. Fonte: Binance Vision."""
import json, os, sys, numpy as np, pandas as pd; sys.path[:0]=['ricerca/crypto','ricerca/giornata','ricerca/alpaca','bot']; import prova_crypto as p, rotture as r, uscite as us, minimi as mi
def pannello(ore):
    T=p.T//ore*ore; f=lambda X,g:getattr(pd.DataFrame(X[:T]).groupby(np.arange(T)//ore),g)(); g=p.ore[:T][::ore].strftime('%Y-%m-%d %H'); n=p.nomi; F=lambda x:pd.DataFrame(x.to_numpy(),g,n)
    O,H,L,K,V=F(f(p.O,'first')),F(f(p.H,'max')),F(f(p.L,'min')),F(f(p.C,'last')),F(f(p.V,'sum')); 
    for z in(O,H,L,K,V): z['QQQ']=z['SPY']=z['BTCUSDT']
    return O,H,L,K,V/K
def misura(d,x,c1=.001,c2=.002):
    x=x.copy()
    if not len(x): return x
    c=np.where(p_rk[x.t.to_numpy(int),x.z.to_numpy(int)]<=10,c1,c2); x['comm']=2*c; x['sciv']=0.; x['netto']=x.lordo-2*c; x['R']=x.netto/x.d; return x
if __name__=='__main__':
    p.prepara(sys.argv[1]); R=[]
    def su(n,y,m='2020-01'):
        q=r.riga(y,n,mezzo=m) if len(y) else dict(regola=n,n=0)
        if len(y)>=20: q['anno']=y.groupby(y.g.str[:4]).R.agg(['size','mean']).round(2).T.to_dict()
        R.append(q); print(json.dumps(q),flush=True)
    D={}
    for ore,nome in((24,'giorno'),(4,'4 ore'),(1,'ora')):
        O,H,L,K,V=pannello(ore); K_,H_,L_=[z.to_numpy(float) for z in(K,H,L)]; n=24//ore
        for s in('BTCUSDT','ETHUSDT'):
            j=list(K.columns).index(s); k,h,l=K_[:,j],H_[:,j],L_[:,j]; A=pd.Series((h-l)/k).rolling(20*n,min_periods=15*n).mean().to_numpy(); ib=(k-l)/(h-l+1e-12); e=(ib<.1)&np.isfinite(A)
            for v,kk in {'':{},', limite 30':dict(mx=30),', prima in salita':dict(prima=True)}.items():
                for caso in(0,1):
                    ee=e
                    if caso: w=np.flatnonzero(np.isfinite(A)); ee=np.zeros_like(e); ee[np.random.default_rng(2).choice(w[:-1],int(e.sum()),replace=False)]=True
                    o=mi.giro(k,h,l,A,ee,cst=.0005,**kk); y=pd.DataFrame(dict(g=K.index[o.a],d=3*A[o.a],lordo=o.g+.001,h=o.b-o.a,comm=.001,sciv=0.,netto=o.g,R=o.R)); su(f'minimi {s[:3]} {nome}{v}'+(' a caso' if caso else ''),y)
        if ore==24: D=dict(Q=(O,H,L,K,V))
    O,H,L,K,V=D['Q']; d=r.prepara(O,H,L,K,K*0+30,V,'QQQ'); stab=[x for x in d.s if x[:-4] in('USDC','TUSD','PAX','BUSD','DAI','USDS','EUR','GBP','AUD','SUSD','UST','USDP') or x.endswith(('UPUSDT','DOWNUSDT','BULLUSDT','BEARUSDT'))]; no=np.isin(d.s,['QQQ','SPY']+stab)
    p_rk=pd.DataFrame(np.where(d.fondo&~no,-d.med,np.nan)).rank(axis=1).fillna(999).to_numpy(); d.fondo&=(d.A>=.02)&(d.med>=5e6); da,a='2018-01-01','2021-12-31'; print('monete',d.k.shape,'ammesse al giorno',np.median(d.fondo.sum(1)[-700:]))
    for c,f,kw in(('C',us.entra_C,dict(forza=.7)),('P',us.entra_P,dict(quota=.8,mercato=False,top=100))):
        E=f(d,no,da,a,**kw)
        for n,k in {'oggi':{},'niente prima':dict(q=0.),'media 20':dict(m=20),'al massimo 20':dict(fine=20),'scia 3':dict(scia=3.)}.items(): su(f'{c} crypto {n}',misura(d,us.applica(d,E,us.BASE[c]|k)))
        for q in(1,2): su(f'{c} crypto a caso {q}',misura(d,us.applica(d,f(d,no,da,a,caso=q,**kw),us.BASE[c])))
    # S: contrazione vicino ai massimi, svolta delle medie a 6 e 20 ore
    rr=lambda X,n,q:getattr(pd.DataFrame(X).rolling(n,min_periods=int(n*.8)),q)().to_numpy(); sh=r.sh; T=len(d.g); n24=lambda X:X[:T*24].reshape(T,24,-1); C1=pd.DataFrame(p.C).ffill(limit=24); m6,m20=[C1.ewm(span=n,adjust=False,min_periods=20).mean().to_numpy() for n in(6,20)]; su_=m6>m20; cr=su_&~np.vstack([np.ones((1,p.N),bool),su_[:-1]]); tp=(p.H+p.L+p.C)/3
    with np.errstate(all='ignore'):
        e20,e5,k1=sh(rr(d.h/d.l-1,20,'mean')),sh(rr(d.h/d.l-1,5,'mean')),sh(d.k); fz=pd.DataFrame(np.where(sh(d.fondo.astype(float))>0,k1/sh(d.k,64)-1,np.nan)).rank(axis=1,pct=True).to_numpy(); m50=sh(rr(d.k,50,'mean')); S=(sh(d.fondo.astype(float))>0)&~no&(sh(d.eta)>=100)&(k1>m50)&(k1/sh(rr(d.h,120,'max'))>.80)&(e5<.75*e20)&((k1/m50-1)/e20<4)
        caso=np.zeros_like(S); g_=np.random.default_rng(4); ok=(sh(d.fondo.astype(float))>0)&~no
        for t in range(T): w=np.flatnonzero(ok[t]); caso[t,g_.permutation(w)[:int((S[t]&(fz[t]>.6)).sum())]]=True
    V1=n24(np.nan_to_num(p.V)); VW=np.cumsum(n24(np.nan_to_num(tp))*V1,1)/np.maximum(np.cumsum(V1,1),1); Hh,Lh,Oh,Ch,Cr=n24(p.H),n24(p.L),n24(p.O),n24(p.C),n24(cr.astype(float))
    for nome,Z in(('S crypto',S&(fz>.6)),('S crypto a caso',caso)):
        X=[]
        for t in range(np.searchsorted(d.g,'2018-01-01'),T-1):
            for z in np.flatnonzero(Z[t,:p.N]):
                w=[i for i in range(1,22) if Cr[t,i,z]>0 and Ch[t,i,z]>VW[t,i,z]]
                if not w: continue
                i=w[0]; e=Oh[t,i+1,z]
                if not e>0: continue
                sd=float(np.clip(1-np.nanmin(Lh[t,:i+1,z])/e,.3*e20[t,z],e20[t,z])); lo=np.nanmin(Lh[t,i+1:,z]); X.append((t,z,e,sd,bool(lo<=e*(1-sd)),-sd,np.nanmax(Hh[t,i+1:,z])))
        E=pd.DataFrame(X,columns=us.COL)
        for n,k in ({'oggi':{},'niente prima, media 50, 60 giorni':dict(q=0.,m=50,fine=60)} if 'caso' not in nome else {'':{}}).items(): su(f'{nome} {n}',misura(d,us.applica(d,E,us.BASE['S']|k)))
    os.makedirs(sys.argv[1]+'/risultati',exist_ok=True); json.dump(dict(fonte='Binance Vision, CC BY-NC-SA 4.0; solo statistiche',risultati=R),open(sys.argv[1]+'/risultati/metodi.json','w'),indent=1)
