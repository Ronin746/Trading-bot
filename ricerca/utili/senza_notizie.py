"""Movimenti di 5 sedute con e senza depositi alla SEC. Regole in REGOLE.md, 'Movimenti senza notizie'."""
import gzip, json, os; import numpy as np, pandas as pd; import utili as u, rotture as r
from depositi import buoni
def notizie(d,J):
    """seduta x titolo: 1 se c'e' un deposito, 0 se no; nan se la societa' non si conosce"""
    N_=json.load(gzip.open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'date_notizie.json.gz'))); T,N=d.k.shape; g=np.array(d.g); ix={s:i for i,s in enumerate(d.s)}; Z=np.full((T,N),np.nan)
    for c in J:
        if str(c['cik']) not in N_: continue
        w=[ix[s] for s in c['simboli'] if s in ix]
        for z in w: Z[:,z]=0
        for x in N_[str(c['cik'])]:
            t=np.searchsorted(g,x[:10])
            if t<T and g[t]==x[:10] and x[11:]>='16:00': t+=1
            if t<T: Z[t,w]=1
    return Z
def vicini(d,U,q=20,n=126,passo=21):
    """ritorno di 5 sedute meno la mediana dei q titoli piu' simili nelle n sedute prima di quelle 5; elenco rifatto ogni `passo` sedute"""
    T,N=d.k.shape; k=d.k
    with np.errstate(all='ignore'): x=np.vstack([np.full((1,N),np.nan),np.log(k[1:]/k[:-1])]); r5=np.vstack([np.full((5,N),np.nan),k[5:]/k[:-5]-1])
    o=np.full((T,N),np.nan)
    for t in range(n+6,T,passo):
        w=np.flatnonzero(U[t-1]&(np.isfinite(x[t-n-5:t-5]).sum(0)>=n*.95))
        if len(w)<200: continue
        y=np.nan_to_num(x[t-n-5:t-5][:,w]); y=y-y.mean(1,keepdims=True); y=(y-y.mean(0))/(y.std(0)+1e-12); C=(y.T@y/n).astype(np.float32); np.fill_diagonal(C,-9); V=np.argpartition(-C,q,axis=1)[:,:q]
        for j in range(t,min(t+passo,T)): a=r5[j,w]; o[j,w]=a-np.nanmedian(a[V],axis=1)
    return o
def prove(d,E0,J,no,da='2016-04-01',a='2021-12-31',meta='2019-01'):
    m=u.M(d,E0,no,da,a); U=m.U; T,N=d.k.shape; R=[]
    def su(n,x,pres):
        if len(x)<20: R.append(dict(regola=n,n=len(x))); print(n,len(x),flush=True); return
        y=r.misura(d,x,prestito=pres); q=r.riga(y,n,mezzo=meta); q['anno']={k:[len(v),round(v.R.mean(),2)] for k,v in y.groupby(y.g.str[:4])}; q['sedute']=int(y.g.nunique()); R.append(q if (q.get('t') or 0)<2.5 else {**q,'serie':u.serie(m,y,int(x.lato.iloc[0]),'copert' in n)}); print(json.dumps(q),flush=True)
    L=lambda n,S,lato,tiene=5,cop=True,**k: su(n+(', coperto' if cop else ''),m.lancia(S,lato=lato,tiene=tiene,dopo=True,coperto=cop,**k),.05 if lato<0 else 0.)
    Z=notizie(d,buoni(d,J,E0)); c=np.cumsum(np.nan_to_num(Z),0); c6=c.copy(); c6[6:]=c[6:]-c[:-6]; noto=np.isfinite(Z)&U; senza=noto&(c6==0); con=noto&(c6>0)
    with np.errstate(all='ignore'): x=m.r5-np.r_[np.full(5,np.nan),m.ks[5:]/m.ks[:-5]-1][:,None]; e=x/r.sh(d.A,5)
    print('sedute-titolo note',int(noto.sum()),'senza depositi',int(senza.sum()),'su tutte',int(U.sum()),flush=True); v=vicini(d,U)/r.sh(d.A,5)
    for nome,s in(('N1 compra',1),('N2 corto',-1)):
        X=lambda q=2.5,y=e:np.nan_to_num(-s*y)>=q; S=X()&senza; L(nome,S,s); L(nome,S,s,cop=False)
        for q in(2,3.5): L(f'{nome}, soglia {q}',X(q)&senza,s)
        for h in(3,10,20): L(f'{nome}, {h} sedute',S,s,h)
        L(nome+', oltre 50 milioni',S&(m.dv>=5e7),s); L(nome+', contro i titoli simili',X(2.5,v)&senza,s); L(nome+', senza stop',S,s,senza=True)
        L(nome+', con depositi (confronto)',X()&con,s); L(nome+', a caso (confronto)',m.caso(S,s+5),s); L('N3 continuazione, '+('giu' if s>0 else 'su'),X()&con,-s,20)
    return R
