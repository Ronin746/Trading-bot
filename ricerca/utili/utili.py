"""Azioni attorno agli utili, 2016-21, anche uscite dal listino. Regole in REGOLE.md. Date dei risultati: SEC, moduli 8-K voce 2.02 (dominio pubblico), in date_utili.json.gz. Escono solo statistiche."""
import gzip, json, os, sys; from pathlib import Path; import numpy as np, pandas as pd
sys.path[:0]=['ricerca/alpaca','ricerca/giornata']; import rotture as r
QUI=Path(__file__).parent; COL='g z t e d lordo h res mezzo'.split()
def abbina(d,J,soglia=1.25):
    """matrice sedute x titoli: vero nella seduta di reazione ai risultati. Il simbolo vale se il volume in quelle sedute e' almeno `soglia` volte il solito"""
    T,N=d.k.shape; ix={s:i for i,s in enumerate(d.s)}; g=np.array(d.g); rap=np.full((T,N),np.nan)
    with np.errstate(all='ignore'): rap[1:]=d.V[1:]/d.vm[:-1]
    E=np.zeros((T,N),bool); ok=0; soc=0
    for c in J:
        P=[]
        for x in c['date']:                              # 'AAAA-MM-GG HH:MM' ora di New York
            q=x[:10]; t=np.searchsorted(g,q)
            if t<T and g[t]==q and x[11:]>='16:00': t+=1
            if t<T: P.append(t)
        P=np.unique(P); u=0
        if not len(P): continue
        soc+=1
        for s in c['simboli']:
            z=ix.get(s)
            if z is None: continue
            v=rap[P,z]; f=np.isfinite(v)
            if f.sum()>=3 and np.median(v[f])>=soglia: E[P[f],z]=True; u=1
        ok+=u
    print('societa con date',soc,'abbinate',ok,'eventi',int(E.sum()),flush=True); return E
class M:
    def __init__(s,d,E,no,da,a):
        s.d,s.E=d,E; T,N=d.k.shape; s.i0,s.i1=np.searchsorted(d.g,da),np.searchsorted(d.g,a,'right'); sh=r.sh; s.sp=list(d.s).index('SPY'); s.ks=pd.Series(d.k[:,s.sp]).ffill().to_numpy(); s.os=np.where(np.isfinite(d.o[:,s.sp]),d.o[:,s.sp],s.ks); rs=s.ks/np.r_[np.nan,s.ks[:-1]]-1
        with np.errstate(all='ignore'):
            s.rit=d.k/sh(d.k)-1; s.ecc=(s.rit-rs[:,None])/sh(d.A); s.vol=d.V/sh(d.vm); s.pos=(d.k-d.l)/(d.h-d.l+1e-12); s.U=(sh(d.G)>=5)&(sh(d.med)>=5e6)&(sh(d.eta)>=60)&~no&np.isfinite(d.k)&(np.abs(s.rit)<1.5); s.dv=sh(d.med); s.A=sh(d.A); x=np.where(s.U,sh(d.k)/sh(d.k,64)-1,np.nan); s.forza=pd.DataFrame(x).rank(axis=1,pct=True).to_numpy(); s.r5=np.where(s.U,d.k/sh(d.k,5)-1,np.nan); s.r5r=pd.DataFrame(s.r5).rank(axis=1,pct=True).to_numpy()
        s.m20=d.m[20]
    def op(s,t,z,lato=1,tiene=20,stop=None,dopo=False,meta=False,coperto=False,smin=.5,smax=2.,senza=False,caro=1.5):
        """una operazione; stop: prezzo (o None = 3 escursioni). Torna la riga nel formato di rotture.misura"""
        d=s.d; T=len(d.g); A=s.A[t,z]; t0=t+1 if dopo else t
        if t0+1>=T or not A>0: return None
        e=d.o[t0,z] if dopo else d.k[t0,z]
        if not np.isfinite(e) or e<=0: return None
        ds=3*A if stop is None else float(np.clip(lato*(e-stop)/e,smin*A,smax*A)); st=e*(1-lato*ds); res=1.; g=0.; ult=e; f=None; b0=s.os[t0] if dopo else s.ks[t0]
        for j in range(t0 if dopo else t0+1,min(t0+tiene+1,T)):
            o,h,l,k=d.o[j,z],d.h[j,z],d.l[j,z],d.k[j,z]
            if not np.isfinite(k):
                if j+5<T and np.isfinite(d.k[j:j+6,z]).any(): continue
                f=ult*(1-.05*lato*0); break
            if not senza and lato*(o-st)<=0 and j>t0: f=o; break
            if not senza and lato*((l if lato>0 else h)-st)<=0: f=st; break
            if meta and res==1. and lato*((h if lato>0 else l)/e-1)>=3*ds: g+=.5*3*ds; res=.5
            ult=k
            if meta and res<1. and lato*(k-s.m20[j,z])<0: f=k; break
        else: j=min(t0+tiene,T-1)
        f=ult if f is None else f; L=g+res*lato*(f/e-1)
        if coperto: L-=lato*(s.ks[j]/b0-1)+.0002
        return (d.g[t0],z,t0,d.G[t0,z],ds,L,max(j-t0,1),res if meta else 1.,float(r.MEZZO(s.dv[t,z]))*(1 if dopo else caro),lato)
    def lancia(s,S,stopf=None,**k):
        R=[]; lib={}
        for t in range(s.i0,min(s.i1,len(s.d.g)-2)):
            for z in np.flatnonzero(S[t]):
                if lib.get(z,-1)>=t: continue
                q=s.op(t,z,stop=stopf(t,z) if stopf else None,**k)
                if q: R.append(q); lib[z]=q[2]+q[6]
        return pd.DataFrame(R,columns=COL+['lato'])
    def caso(s,S,seme):
        """stesse sedute, altri titoli dell'universo senza risultati quel giorno"""
        g=np.random.default_rng(seme); C=np.zeros_like(S)
        for t in range(s.i0,s.i1):
            n=int(S[t].sum())
            if n: w=np.flatnonzero(s.U[t]&~s.E[t]); C[t,g.permutation(w)[:n]]=True
        return C
def serie(m,y,lato=1,coperto=False,rischio=.005,tetto=.10,mp=15):
    """rendimento giornaliero di un conto con posizioni a pari rischio, segnato ai prezzi di chiusura; il netto vero dell'operazione torna nell'ultimo giorno"""
    d=m.d; T=len(d.g); P=np.zeros(T); n=np.zeros(T,int); esp=np.zeros(T)
    for q in y.sort_values('t',kind='stable').itertuples():
        a,b=int(q.t),int(min(q.t+q.h,T-1)); w=min(tetto,rischio/q.d)
        if b<=a or n[a+1:b+1].max()>=mp or esp[a+1:b+1].max()+w>1.5: continue
        n[a+1:b+1]+=1; esp[a+1:b+1]+=w; k=pd.Series(d.k[a:b+1,int(q.z)]).ffill().to_numpy(); v=lato*(k/k[0]-1)-(lato*(m.ks[a:b+1]/m.ks[a]-1) if coperto else 0); x=np.diff(v); x[-1]+=q.netto-v[-1]; P[a+1:b+1]+=w*x
    x=P[m.i0:m.i1]; E=np.cumprod(1+x); rs=np.diff(m.ks)[m.i0-1:m.i1-1]/m.ks[m.i0-1:m.i1-1]
    return dict(anno=round(100*(E[-1]**(252/len(x))-1),2),calo=round(100*(E/np.maximum.accumulate(E)-1).min(),2),sharpe=round(float(x.mean()/x.std()*252**.5),2) if x.std()>0 else 0,posti=round(float(n[m.i0:m.i1].mean()),1),beta=round(float(np.cov(x,rs)[0,1]/rs.var()),3),da=str(d.g[m.i0]),punti=[round(float(v)*1e4,1) for v in x])
def prove(d,E,no,da='2016-04-01',a='2021-12-31',meta='2019-01'):
    m=M(d,E,no,da,a); R=[]
    def su(n,x,pres=0.):
        if len(x)<20: R.append(dict(regola=n,n=len(x))); return
        y=r.misura(d,x,prestito=pres); q=r.riga(y,n,mezzo=meta); q['anno']={k:[len(v),round(v.R.mean(),2)] for k,v in y.groupby(y.g.str[:4])}; q['sedute']=int(y.g.nunique()); R.append(q if (q.get('t') or 0)<2.5 else {**q,'serie':serie(m,y,int(x.lato.iloc[0]) if 'lato' in x else 1,'copert' in n or 'D' in n[:1])}); print(json.dumps(q),flush=True)
    U,ecc,vol,pos,dv=m.U,m.ecc,m.vol,m.pos,m.dv; print('eventi nell universo',int((E&U)[m.i0:m.i1].sum()),flush=True)
    b=lambda x=1.5,v=2.,p=.5: E&U&(ecc>=x)&(vol>=v)&(pos>=p); giu=lambda t,z:d.l[t,z]; S=b(); k=dict(stopf=giu)
    su('U1 base',m.lancia(S,**k))
    for h in(5,10,40,60): su(f'U1 tenuta {h}',m.lancia(S,tiene=h,**k))
    su('U1 apertura dopo',m.lancia(S,dopo=True,**k)); su('U1 eccesso 1',m.lancia(b(1.),**k)); su('U1 eccesso 2,5',m.lancia(b(2.5),**k)); su('U1 volume 4',m.lancia(b(v=4.),**k)); su('U1 grandi',m.lancia(S&(dv>=5e7),**k)); su('U1 sotto 50 milioni',m.lancia(S&(dv<5e7),**k)); su('U1 meta a 3 rischi',m.lancia(S,meta=True,tiene=60,**k)); su('U1 senza stop',m.lancia(S,senza=True,**k)); su('U1 trascurati',m.lancia(S&(m.forza<.5),**k)); su('U1 gia forti',m.lancia(S&(m.forza>=.5),**k)); su('U1 coperto',m.lancia(S,coperto=True,**k)); su('U1 coperto senza stop',m.lancia(S,coperto=True,senza=True,**k)); su('U1 coperto senza stop 60',m.lancia(S,coperto=True,senza=True,tiene=60,**k))
    for i in(1,2): su(f'U1 a caso {i}',m.lancia(m.caso(S,i),stopf=lambda t,z:d.k[t,z]*(1-1.2*m.A[t,z])))
    G=E&U&(ecc<=-1.5)&(vol>=2)&(pos<=.5)&(dv>=2e7); su_=lambda t,z:d.h[t,z]; su('U2 corto',m.lancia(G,su_,lato=-1),.01); su('U2 corto coperto senza stop',m.lancia(G,su_,lato=-1,coperto=True,senza=True),.01); x=pd.concat([m.lancia(S&(dv>=2e7),giu,coperto=True,senza=True),m.lancia(G,su_,lato=-1,coperto=True,senza=True)]).sort_values('g'); su('U1 e U2 insieme, coperti',x,.005)
    # U3: rottura del massimo della seduta di reazione
    B=np.zeros_like(S); mn={}
    for t,z in zip(*np.nonzero(S)):
        sotto=0
        for j in range(t+1,min(t+16,len(d.g))):
            kk=d.k[j,z]
            if not np.isfinite(kk) or kk<d.l[t,z]: break
            if kk>d.h[t,z]:
                if sotto>=3: B[j,z]=True
                break
            sotto+=1
    l3=lambda t,z:np.nanmin(d.l[max(t-2,0):t+1,z]); su('U3 rottura dopo gli utili',m.lancia(B,l3,caro=1.)); su('U3 coperta',m.lancia(B,l3,caro=1.,coperto=True)); su('U3 a caso',m.lancia(m.caso(B,3),stopf=lambda t,z:d.k[t,z]*(1-1.2*m.A[t,z]),caro=1.))
    # U4, U5: data prevista = un anno prima piu' 252 sedute
    T=len(d.g); X=np.zeros_like(S); X[252:]=E[:-252]; gia=pd.DataFrame(E.astype(float)).rolling(25,min_periods=1).max().to_numpy()>0; e3=np.full(E.shape,np.nan); e3[1:-1]=np.where(E[1:-1],(d.k[2:]/r.sh(d.k,1)[1:-1]-1)-(m.ks[2:]/np.r_[np.nan,m.ks[:-1]][1:-1]-1)[:,None],np.nan); buoni=np.zeros_like(S)
    for z in np.flatnonzero(X.any(0)):
        w=np.flatnonzero(np.isfinite(e3[:,z]))
        for t in np.flatnonzero(X[:,z]): q=w[w<t-5][-4:]; buoni[t,z]=len(q)==4 and (e3[q,z]>0).sum()>=3
    av=lambda Z,n:np.vstack([Z[n:],np.zeros((n,Z.shape[1]),bool)]); P=av(X,5)&U&~gia; su('U4 prima degli utili, coperto',m.lancia(P,tiene=4,coperto=True,caro=1.)); su('U4 non coperto',m.lancia(P,tiene=4,caro=1.)); su('U4 fino alla seduta dopo, coperto',m.lancia(P,tiene=6,coperto=True,caro=1.)); su('U4 chi di solito sorprende, coperto',m.lancia(av(X&buoni,5)&U&~gia,tiene=4,coperto=True,caro=1.)); su('U4 a caso, coperto',m.lancia(m.caso(P,4),tiene=4,coperto=True,caro=1.))
    V=(av(X,1)|av(X,2)|av(X,3))&U&~gia; su('U5 scesi prima degli utili, coperto',m.lancia(V&(m.r5r<=.1),tiene=5,coperto=True,caro=1.)); su('U5 saliti prima degli utili, corto coperto',m.lancia(V&(m.r5r>=.9)&(dv>=2e7),tiene=5,lato=-1,coperto=True,caro=1.),.01); su('U5 a caso, coperto',m.lancia(m.caso(V&(m.r5r<=.1),5),tiene=5,coperto=True,caro=1.)); return R
def carica_date(): return json.load(gzip.open(QUI/'date_utili.json.gz','rt'))
