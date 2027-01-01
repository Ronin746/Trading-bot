"""Chi deve comprare o vendere per forza: revisione degli indici Russell, societa' appena quotate, soglie di prezzo. Regole in REGOLE.md, parte R, N, T"""
import json; import numpy as np, pandas as pd; import utili as u, rotture as r
from depositi import buoni
from bilanci import leggi
RU=[('2016-05-27','2016-06-24'),('2017-05-12','2017-06-23'),('2018-05-11','2018-06-22'),('2019-05-10','2019-06-28'),('2020-05-08','2020-06-26'),('2021-05-07','2021-06-25')]
def prove(d,E0,J,no,da='2016-04-01',a='2021-12-31',meta='2019-01'):
    m=u.M(d,E0,no,da,a); T,N=d.k.shape; g=np.array([str(x) for x in d.g]); sh=r.sh; R=[]; _,AZ=leggi(d,buoni(d,J,E0)); cap=AZ*d.k; iw=list(d.s).index('IWM'); ki=pd.Series(d.k[:,iw]).ffill().to_numpy(); oi=np.where(np.isfinite(d.o[:,iw]),d.o[:,iw],ki); dv=np.nan_to_num(d.med); A=pd.DataFrame(d.h/d.l-1).rolling(20,min_periods=5).mean().to_numpy()
    def op(t,z,lato,fine,indice=False):
        """segnale la sera t, entra all'apertura dopo, esce alla chiusura di `fine`"""
        t0=t+1
        if t0>=T-1 or fine<=t0: return None
        e,a_=d.o[t0,z],A[t,z]; K,O=(ki,oi) if indice else (m.ks,m.os)
        if not np.isfinite(e) or e<=0 or not a_>0: return None
        ds=3*a_; st=e*(1-lato*ds); ult=e; f=None; j=t0
        for j in range(t0,min(fine,T-1)+1):
            o,h,l,k=d.o[j,z],d.h[j,z],d.l[j,z],d.k[j,z]
            if not np.isfinite(k):
                if j+5<T and np.isfinite(d.k[j:j+6,z]).any(): continue
                break
            if j>t0 and lato*(o-st)<=0: f=o; break
            if lato*((l if lato>0 else h)-st)<=0: f=st; break
            ult=k
        f=ult if f is None else f; return (d.g[t0],z,t0,d.G[t0,z],ds,lato*(f/e-1)-lato*(K[j]/O[t0]-1)-.0002,max(j-t0,1),1.,float(r.MEZZO(dv[t,z])),lato)
    def su(n,Q,lato=1,pres=0.,anni=False):
        x=pd.DataFrame([q for q in Q if q],columns=u.COL+['lato'])
        if len(x)<20: R.append(dict(regola=n,n=len(x))); print(n,len(x),flush=True); return
        y=r.misura(d,x,prestito=pres); w=r.riga(y,n,mezzo=meta); w['anno']={k:[len(v),round(v.R.mean(),2)] for k,v in y.groupby(y.g.str[:4])}; w['sedute']=int(y.g.nunique())
        if anni: b=y.groupby(y.g.str[:4]).netto.mean()*1e4; w['bp_anno']=b.round().to_dict(); w['t_anni']=round(float(b.mean()/b.std()*len(b)**.5),2) if len(b)>2 else None
        R.append(w); print(json.dumps(w),flush=True)
    # R
    prima=None; G={k:[] for k in('R1','R2','R3','R4')}; Z=[]
    for c_,v_ in RU:
        t=int(np.searchsorted(g,c_)); f=int(np.searchsorted(g,v_))
        if t>=T or g[t]!=c_: continue
        c=pd.DataFrame(cap[max(0,t-5):t+1]).ffill().to_numpy()[-1]; c=np.where((d.G[t]>=1)&(c>=3e7)&~no,c,np.nan); z=np.flatnonzero(np.isfinite(c)); z=z[np.argsort(-c[z])][:3000]; cu=np.cumsum(c[z])/c[z].sum(); st=np.zeros(N,int); q=cu[min(999,len(z)-1)]
        for i,x in enumerate(z): st[x]=(1 if i<1000 else 2) if prima is None or prima[x]==0 or abs(cu[i]-q)>.025 else prima[x]
        lim=c[z[min(999,len(z)-1)]]; print('classifica',c_,'societa',len(z),'confine miliardi',round(lim/1e9,2),'ultima milioni',round(c[z[-1]]/1e6),flush=True); Z.append(dict(data=c_,societa=len(z),confine=round(lim/1e9,2)))
        if prima is not None:
            ok=(d.G[t]>=3)&(dv[t]>=2e6)
            for k,w in(('R1',(prima==0)&(st==2)),('R2',(prima==1)&(st==2)),('R3',(prima==2)&(st==1)),('R4',(prima>0)&(st==0)&np.isfinite(d.k[t]))): G[k]+=[(t,x,f,c[x]/max(dv[t,x],1) if np.isfinite(c[x]) else 0) for x in np.flatnonzero(w&ok)]
        prima=st
    R.append(dict(regola='classifiche',dati=Z)); P=lambda S,l: [op(t,x,l,f,True) for t,x,f,_ in S]
    su('R1 entra nel piccolo da fuori',P(G['R1'],1),1,0,True); su('R2 scende dal grande al piccolo',P(G['R2'],1),1,0,True); su('R3 sale al grande, corto',P(G['R3'],-1),-1,.05,True); su('R4 esce, corto',P(G['R4'],-1),-1,.05,True)
    Y={}
    for s in G['R1']: Y.setdefault(s[0],[]).append(s)
    su('R5 le 30 con piu da comprare',P([s for v in Y.values() for s in sorted(v,key=lambda s:-s[3])[:30]],1),1,0,True); D=lambda S,l: [op(f,x,l,f+21,True) for t,x,f,_ in S]
    su('R6 dopo, corto chi entra',D(G['R1'],-1),-1,.05,True); su('R7 dopo, compra chi esce',D(G['R4'],1),1,0,True)
    # N
    pr=np.array([int(w[0]) if len(w:=np.flatnonzero(np.isfinite(d.k[:,z]))) else T for z in range(N)]); nuovi=[z for z in range(N) if not no[z] and pr[z]<T-20 and g[pr[z]]>=max('2016-02-15',da)]; X={k:[] for k in('N1','N2','N4')}
    for z in nuovi:
        p=pr[z]; k=d.k[:,z]
        if p+16>=T: continue
        hi,lo=np.nanmax(d.h[p:p+15,z]),np.nanmin(d.l[p:p+15,z]); buono=lambda t: d.G[t,z]>=5 and A[t,z]>.02 and np.nanmedian((d.k*1.)[max(p,t-15):t+1,z]*d.V[max(p,t-15):t+1,z])>=5e6
        for nome,c in(('N1',lambda t:k[t]>hi),('N2',lambda t:k[t]<lo)):
            for t in range(p+15,min(p+60,T-2)):
                if c(t): X[nome].append((t,z)) if buono(t) else None; break
        if k[p+5]>k[p] and buono(p+5): X['N4'].append((p+5,z))
    F=lambda S,l,n: [op(t,z,l,t+n) for t,z in S if m.i0<=t<m.i1]; rg=np.random.default_rng(11)
    caso=lambda S,l,n: [op(t,int(z),l,t+n) for t,_ in S if m.i0<=t<m.i1 for z in [rg.choice(np.flatnonzero(m.U[t]&(A[t]>.02)))]]
    su('N1 sopra il massimo delle prime 15',F(X['N1'],1,20)); su('N2 sotto il minimo, corto',F(X['N2'],-1,20),-1,.15); su('N3 come N1, 60 sedute',F(X['N1'],1,60)); su('N4 sopra la prima chiusura alla sesta',F(X['N4'],1,20)); su('N1 a caso (confronto)',caso(X['N1'],1,20)); su('N2 a caso, corto (confronto)',caso(X['N2'],-1,20),-1,.15)
    # T: prezzo vero, non rettificato; fuori i giorni di divisione o raggruppamento
    with np.errstate(all='ignore'): f=d.k/d.G; fermo=np.abs(f/sh(f)-1)<.01; L=pd.DataFrame(d.G); mn=sh(L.rolling(120,min_periods=110).min().to_numpy()); mx=sh(L.rolling(120,min_periods=110).max().to_numpy())
    ok=fermo&~no&(dv>=3e6)&np.isfinite(d.k); s=lambda M: [(t,z) for t,z in zip(*np.nonzero(M)) if t<T-2]
    with np.errstate(all='ignore'): giu,su5,giu10=s(ok&(mn>=5)&(d.G<5)),s(ok&(mx<5)&(d.G>=5)),s(ok&(mn>=10)&(d.G<10))
    su('T1 sotto 5 dollari, corto',F(giu,-1,10),-1,.1); su('T2 sotto 5 dollari, comprata dopo',[op(t+10,z,1,t+30) for t,z in giu if m.i0<=t<m.i1-12]); su('T3 sopra 5 dollari, compra',F(su5,1,20)); su('T4 sotto 10 dollari, corto',F(giu10,-1,10),-1,.1); su('T1 a caso, corto (confronto)',caso(giu,-1,10),-1,.1); su('T3 a caso (confronto)',caso(su5,1,20)); return R
