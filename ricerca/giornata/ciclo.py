import json, os, sys; from pathlib import Path; import numpy as np, pandas as pd
sys.path[:0]=['ricerca/alpaca','ricerca/giornata']; import scarica_alpaca as s
def prepara(O,H,L,K,G,V):
    ro=lambda a,n,q:getattr(a.rolling(n,min_periods=int(n*.8)),q)(); em=lambda n:K.ewm(span=n,adjust=False,min_periods=n).mean(); d=type('D',(),{})(); eta=s.eta(K); med=(K*V).rolling(20,min_periods=15).median(); pezzi=(K*V/G).rolling(20,min_periods=15).median(); A=ro(H/L-1,20,'mean'); vm=V.rolling(50,min_periods=30).mean().shift(1); c1=K.shift(1)
    d.liq=((med.rank(axis=1,ascending=False)<=1500)&(G>10)&(pezzi>=1e6)&(A>=.03)&(eta>=130)&K.notna()).to_numpy(); fz=(K/K.shift(63)-1).where((med.rank(axis=1,ascending=False)<=1500)&(eta>=65)).rank(axis=1,pct=True); d.fz=fz.to_numpy(); d.forte=(fz>.7).to_numpy(); d.sbuffo=(((V>3*vm)&(K>c1)).rolling(60,min_periods=1).max()>0).to_numpy()
    d.o,d.h,d.l,d.k,d.A,d.e10,d.e20=[x.to_numpy() for x in(O,H,L,K,A,em(10),em(20))]; q=K['QQQ']; d.mercato=(q>q.ewm(span=20,adjust=False,min_periods=20).mean()).to_numpy(); d.spy=K['SPY'].pct_change().fillna(0).to_numpy() if 'SPY' in K else np.zeros(len(K)); d.vol=(V>=1.5*vm).to_numpy(); d.stretta=((ro(H,5,'max')/ro(L,5,'min')-1)<=3*A).to_numpy(); d.g=np.array([str(x)[:10] for x in K.index]); d.N=K.shape[1]; return d
def ciclo(d,strette=True):
    """Una riga di stato per titolo, aggiornata a ogni chiusura. Rende i segnali in sequenza (P,X,B) e gli stessi ingressi fuori sequenza (p,x,b), gli stop e la seconda estensione"""
    T,N=d.k.shape; F=lambda:np.zeros((T,N),bool); R={c:F() for c in 'PXBpxb'}; due,due_f=F(),F(); inf=9999; crollo=np.full(N,inf); sotto=np.zeros(N,int); fine=np.zeros(N,int)
    dentro=np.zeros(N,bool); eta=np.zeros(N,int); alte=np.zeros(N,int); toccata=np.zeros(N,bool); mx=np.full(N,np.nan); mxq=np.zeros(N,int); mn=np.full(N,np.nan); est=np.zeros(N,int); pronta=np.ones(N,bool); seq=np.zeros(N,bool)
    for t in range(25,T):
        o,h,l,k,A,a,b=d.o[t],d.h[t],d.l[t],d.k[t],d.A[t],d.e10[t],d.e20[t]; v=np.isfinite(k)&np.isfinite(b)&np.isfinite(A); crollo=np.where(v&(l<=a*(1-2*A))&d.vol[t],0,crollo+1); sopra=v&(k>a)&(k>b); perde=v&(k<b)
        nuovo=~dentro&sopra; buono=nuovo&(sotto>=5)&(np.abs(a/b-1)<=.5*A)&(d.stretta[t]|(not strette)); R['p'][t]=buono; R['P'][t]=buono&(crollo<=40)
        # ritorno e pausa: solo per chi e' gia' dentro da prima
        era=dentro&~perde&v; tocca=era&(l<=a)&(k>b); primo=tocca&~toccata&(alte>=2)&(eta<20); R['X'][t]=primo&seq; R['x'][t]=era&(l<=a)&(k>b)&(a>b)&(d.l[t-1]>d.e10[t-1])
        rompe=era&(k>mx)&(t-mxq>=8)&((mx-mn)/mx<=4*A); R['B'][t]=rompe&seq; R['b'][t]=rompe
        lontano=era&(h>=a*(1+2.5*A))&pronta; est=np.where(lontano,est+1,est); pronta=np.where(lontano,False,np.where(era&(l<=a*(1+.5*A)),True,pronta)); due[t]=lontano&(est==2); tardi=est>=2
        for c in 'XBxb': R[c][t]&=~tardi
        toccata|=tocca&(alte>=2); alte=np.where(era&(l>a),alte+1,alte); nm=era&(h>=mx); mx=np.where(nm,h,mx); mxq=np.where(nm,t,mxq); mn=np.where(nm,l,np.where(era,np.fmin(mn,l),mn)); eta=np.where(era,eta+1,eta)
        # chi entra oggi nel ciclo, chi ne esce
        seq=np.where(nuovo,R['P'][t],seq&~perde); eta=np.where(nuovo,0,eta); alte=np.where(nuovo,0,alte); toccata=np.where(nuovo,False,toccata); mx=np.where(nuovo,h,mx); mxq=np.where(nuovo,t,mxq); mn=np.where(nuovo,l,mn); est=np.where(nuovo,0,est); pronta=np.where(nuovo,True,pronta); dentro=(dentro&~perde)|nuovo; sotto=np.where(v,np.where(k<b,sotto+1,np.where(dentro,0,sotto)),sotto)
    bassa=np.fmin(d.e20,d.l)*(1-.1*d.A); st=dict(P=d.l*.999,X=bassa,B=d.e20*(1-.1*d.A)); return R,st,due
def conto(d,seg,stop,due,vende=True,costo=.001,rischio=.0075,tetto=.15,mp=10,da='2004-01-01',prio=None,fine=120):
    T=len(d.g); pos={}; cassa=1.; E=np.ones(T); ops=[]; prio=d.fz if prio is None else prio
    def esce(i,p,px,t): nonlocal cassa; cassa+=p['q']*px*(1-costo); g=(p['inc']+p['q']*px*(1-costo))/(p['q0']*p['e']*(1+costo))-1; ops.append((p['t'],t,i,g/p['r'],g*1e4)); del pos[i]
    for t in range(1,T):
        if d.g[t]<da: continue
        val=cassa+sum(p['q']*p['u'] for p in pos.values())
        for i in list(pos):                                   # prima cio' che era deciso ieri sera, all'apertura
            p=pos[i]; o=d.o[t,i]
            if not np.isfinite(o):
                p['m']+=1
                if p['m']>=5: esce(i,p,p['u'],t)
                continue
            p['m']=0
            if p['fuori'] or o<=p['s']: esce(i,p,o,t)
            elif p['mezza']: q=p['q']/2; p['inc']+=q*o*(1-costo); cassa+=q*o*(1-costo); p['q']-=q; p['mezza']=False
        j=np.flatnonzero(seg[t-1])
        if len(j):
            j=j[np.argsort(-np.nan_to_num(prio[t-1,j]))]
            for i in j:
                if len(pos)>=mp: break
                o=d.o[t,i]; a=d.A[t-1,i]
                if i in pos or not np.isfinite(o): continue
                r=1-stop[t-1,i]/o
                if not .0<r<=2*a: continue
                r=max(r,.3*a); w=min(rischio/r,tetto,cassa/val-.002)
                if w<.02: continue
                q=w*val/o; cassa-=q*o*(1+costo); pos[i]=dict(q=q,q0=q,e=o,r=r,s=o*(1-r),t=t,u=o,inc=0.,fuori=False,mezza=False,fatta=False,m=0)
        for i in list(pos):
            p=pos[i]; k=d.k[t,i]
            if not np.isfinite(k): continue
            if d.l[t,i]<=p['s']: esce(i,p,p['s'],t); continue
            p['u']=k
            if k<d.e20[t,i] or t-p['t']>=fine: p['fuori']=True
            elif vende and due[t,i] and not p['fatta']: p['mezza']=p['fatta']=True
        E[t]=cassa+sum(p['q']*p['u'] for p in pos.values())
    return E,np.array(ops).reshape(-1,5)
def riga(d,nome,E,ops,da,taglio):
    m=d.g>=da; r=np.r_[0,E[1:]/E[:-1]-1][m]; b=d.spy[m]; g=d.g[m]; w=np.cumprod(1+r); o=dict(regola=nome,n=len(ops))
    if len(ops)<20: return o
    def t_(r,b):
        X=np.column_stack([np.ones(len(r)),b]); q=np.linalg.lstsq(X,r,rcond=None)[0]; e=r-X@q; Z=X*e[:,None]; S=Z.T@Z
        for l in range(1,8): G=Z[l:].T@Z[:-l]; S=S+(1-l/8)*(G+G.T)
        i=np.linalg.inv(X.T@X); return q[0]/np.sqrt((i@S@i)[0,0]),q[1]
    q=d.g[ops[:,0].astype(int)]<taglio; h=g<taglio; o|=dict(vinti=round(float((ops[:,4]>0).mean()*100),1),R=round(float(ops[:,3].mean()),3),R_1=round(float(ops[q,3].mean()),3),R_2=round(float(ops[~q,3].mean()),3),bp=round(float(ops[:,4].mean())),sedute=round(float((ops[:,1]-ops[:,0]).mean()),1),anno=round(float((w[-1]**(252/len(w))-1)*100),1),calo=round(float((w/np.maximum.accumulate(w)-1).min()*100),1),beta=round(float(t_(r,b)[1]),2),t=round(float(t_(r,b)[0]),2),t_1=round(float(t_(r[h],b[h])[0]),2),t_2=round(float(t_(r[~h],b[~h])[0]),2)); return o
def tutto(d,da,taglio,quali='tutte'):
    R,st,due=ciclo(d); filtro=d.liq&d.forte&d.sbuffo&d.mercato[:,None]; out=[]
    def unisci(R,c): x=np.zeros_like(R['P']); z=np.full(d.k.shape,np.nan); [(np.putmask(z,R[q]&~x,st[q.upper()]),np.logical_or(x,R[q],out=x)) for q in c]; return x,z
    def fai(nome,c,f=filtro,R=R,**k):
        x,z=unisci(R,c); x&=f; a=riga(d,nome,*conto(d,x,z,due,da=da,**k),da,taglio); a['costi_doppi']=riga(d,nome,*conto(d,x,z,due,da=da,costo=.002,**k),da,taglio).get('anno'); out.append(a); return x,z
    for n,c in(('in sequenza: ripresa','P'),('in sequenza: primo ritorno','X'),('in sequenza: rottura','B'),('in sequenza: tutte','PXB')): x,z=fai(n,c)
    sr=[]; lib=d.liq&d.mercato[:,None]; dist=np.nanmedian((1-z/d.k)[x]/d.A[x])
    for e in range(5): u=np.random.default_rng(e).random(d.k.shape); u[~lib]=9; y=(np.argsort(np.argsort(u,1),1)<x.sum(1)[:,None])&lib; sr.append(riga(d,'a caso',*conto(d,y,d.k*(1-dist*d.A),due,da=da,prio=-u),da,taglio))
    for n,c in(('fuori sequenza: ripresa','p'),('fuori sequenza: ritorno','x'),('fuori sequenza: rottura','b'),('fuori sequenza: tutte','pxb')): fai(n,c)
    if quali=='tutte':
        fai('senza mercato','PXB',d.liq&d.forte&d.sbuffo); fai('senza forza','PXB',d.liq&d.sbuffo&d.mercato[:,None]); fai('senza volume triplo','PXB',d.liq&d.forte&d.mercato[:,None]); fai('senza vendita alla seconda','PXB',vende=False); R2,_,_=ciclo(d,strette=False); fai('senza zona stretta','PXB',R=R2)
    c=pd.DataFrame(sr); out.append(dict(regola='a caso, mediana di 5')|{k:round(float(c[k].median()),3) for k in c.columns if k!='regola'}); base=c.t.max(); 
    for a in out: a['passa']=bool(a['n']>=200 and min(a.get('R_1',-1),a.get('R_2',-1),a.get('costi_doppi') or -1)>0 and a.get('t',0)>=3.4 and a['t']>base) if 'caso' not in a['regola'] else None; print(json.dumps(a),flush=True)
    return out
if __name__=='__main__':
    import basi_lunghe as bl; D=Path(sys.argv[1]); s.giornaliere(D,'aperti'); d=prepara(*bl.carica(D)); r=tutto(d,'2016-08-01','2019-04-01','principali'); os.makedirs(D/'risultati',exist_ok=True); json.dump(dict(fonte='Alpaca; solo statistiche',risultati=r),open(D/'risultati/ciclo.json','w'),indent=1)
