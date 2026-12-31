"""Rientro della parte propria di un titolo, tolti i fattori comuni. Regole in REGOLE.md"""
import json, sys; import numpy as np, pandas as pd
sys.path[:0]=['ricerca/utili','ricerca/giornata','ricerca/alpaca']; import utili as u, rotture as r
ETF='IWM QQQ XLK XLF XLE XLV XLI XLP XLY XLU XLB SMH IBB VNQ'.split()
def punteggi(d,U,i0,i1,sp,nf=15,W=60,L=252):
    """s-score serale (T x N) e parte propria del giorno dopo, notte e giorno, coi coefficienti della sera prima. nf: 15 fattori, 1 = solo SPY, 0 = SPY piu' l'ETF piu' simile"""
    T,N=d.k.shape; S=np.full((T,N),np.nan); Rn=np.zeros((T,N),np.float32); Rg=Rn.copy(); k=pd.DataFrame(d.k).ffill(limit=3).to_numpy(); 
    with np.errstate(all='ignore'): q=np.zeros((T,N)); q[1:]=k[1:]/k[:-1]-1
    q=np.clip(q,-.5,.5); Pz=None; o=np.where(np.isfinite(d.o),d.o,k); qn=np.zeros((T,N)); qn[1:]=np.clip(np.nan_to_num(o[1:]/k[:-1]-1),-.5,.5); qg=np.clip(np.nan_to_num(k/o-1),-.5,.5); ie=[list(d.s).index(x) for x in ETF if x in d.s]; casa=np.full(N,ie[0])
    zs=lambda X:(X-X.mean(0))/np.where(X.std(0)>1e-9,X.std(0),np.nan)
    for t in range(max(i0,L+1),i1):
        if nf>1 and (Pz is None or (t-i0)%5==0):
            X=q[t-L+1:t+1]; ok=np.flatnonzero(np.isfinite(X).all(0)&np.isfinite(d.med[t])&(X.std(0)>1e-4)); ok=ok[np.argsort(-d.med[t,ok])][:500]
            if len(ok)<100: continue
            Y=X[:,ok]; sd=Y.std(0); Y=(Y-Y.mean(0))/sd; w,v=np.linalg.eigh(Y@Y.T); v=v[:,::-1][:,:nf]; pesi=(Y.T@v); pesi/=np.linalg.norm(pesi,axis=0); Pz=(ok,pesi/sd[:,None])
        if nf==0 and (Pz is None or (t-i0)%21==0): X=np.nan_to_num(zs(np.nan_to_num(q[t-L+1:t+1]))); casa=np.array(ie)[np.argmax(X.T@X[:,ie],axis=1)]; Pz=1
        z=np.flatnonzero(U[t]&np.isfinite(q[t-W+1:t+1]).all(0))
        if len(z)<50: continue
        Y=q[t-W+1:t+1][:,z]
        if nf:
            F=np.nan_to_num(q[t-W+1:t+1][:,Pz[0]])@Pz[1] if nf>1 else q[t-W+1:t+1][:,[sp]]; A=np.c_[np.ones(W),F]; B=np.linalg.lstsq(A,Y,rcond=None)[0]; E=Y-A@B
        else:                                           # due regressori per titolo, in blocco
            f1=q[t-W+1:t+1][:,[sp]]; f1=f1-f1.mean(0); f2=q[t-W+1:t+1][:,casa[z]]; f2=f2-f2.mean(0); y0=Y-Y.mean(0); a11=(f1*f1).sum(0); a22=(f2*f2).sum(0); a12=(f1*f2).sum(0); c1=(f1*y0).sum(0); c2=(f2*y0).sum(0); D=a11*a22-a12**2; b1=(c1*a22-c2*a12)/D; b2=(c2*a11-c1*a12)/D; E=y0-f1*b1-f2*b2
        X=E.cumsum(0); x0,x1=X[:-1],X[1:]; mx,my=x0.mean(0),x1.mean(0); vx=((x0-mx)**2).sum(0)
        with np.errstate(all='ignore'):
            b=((x0-mx)*(x1-my)).sum(0)/vx; a=my-b*mx; e=x1-a-b*x0; ve=e.var(0); m=a/(1-b); eq=np.sqrt(ve/(1-b**2)); s=(X[-1]-m)/eq; s=np.where((b>0)&(b<np.exp(-1/30)),s,np.nan)
        S[t,z]=s
        if t+1<T:
            for H,Q in((Rn,qn),(Rg,qg)): H[t+1,z]=Q[t+1,z]-((((Q[t+1,Pz[0]])@Pz[1]) if nf>1 else Q[t+1,[sp]])@B[1:] if nf else Q[t+1,sp]*b1+Q[t+1,casa[z]]*b2)
    return S,(Rn,Rg)
Rg_=lambda R,j,z,k,o: R[1][j,z]-(k/o-1)          # quanto della copertura si muove nel giorno dello stop
def operazioni(m,S,Rz,lato=1,soglia=1.25,uscita=.5,tiene=20,dv=2e7,chiusura=False,senza=False,fattori=False,al=5,X=None):
    d=m.d; T=len(d.g); R=[]; lib={}
    for t in range(m.i0,min(m.i1,T-2)):
        with np.errstate(all='ignore'): c=(np.flatnonzero(X[t]) if X is not None else np.flatnonzero((-lato*S[t]>=soglia)&(np.abs(S[t])<8)&(m.dv[t]>=dv)&m.U[t]))
        c=[z for z in c if lib.get(z,-1)<t]
        if X is None: c=sorted(c,key=lambda z:lato*S[t,z])[:al]
        for z in c:
            t0=t if chiusura else t+1; e=d.k[t0,z] if chiusura else d.o[t0,z]; A=m.A[t,z]
            if not np.isfinite(e) or not A>0: continue
            ds=3*A; st=e*(1-lato*ds); b0=m.ks[t0] if chiusura else m.os[t0]; f=None; ult=e; esci=False; rf=0.
            for j in range(t0+(1 if chiusura else 0),min(t0+tiene+1,T)):
                o,h,l,k=d.o[j,z],d.h[j,z],d.l[j,z],d.k[j,z]
                if not np.isfinite(k): 
                    if j+5<T and np.isfinite(d.k[j:j+6,z]).any(): continue
                    f=ult; break
                if esci and not chiusura: f=o; bf=m.os[j]; rf+=Rz[0][j,z]; break
                if not senza and j>t0 and lato*(o-st)<=0: f=o; bf=m.os[j]; rf+=Rz[0][j,z]; break
                if not senza and lato*((l if lato>0 else h)-st)<=0: f=st; bf=m.ks[j]; rf+=(st/o-1)+(Rg_(Rz,j,z,k,o))+(Rz[0][j,z] if j>t0 else 0.); break
                rf+=Rz[1][j,z]+(Rz[0][j,z] if j>t0 else 0.); ult=k; s=S[j,z]
                if np.isfinite(s) and lato*s>=-uscita:
                    if chiusura: f=k; bf=m.ks[j]; break
                    esci=True
            else: j=min(t0+tiene,T-1); f=ult; bf=m.ks[j]
            if f==ult and not np.isfinite(d.k[j,z]): bf=m.ks[j]
            L=lato*(f/e-1)-lato*(bf/b0-1)-.0002 if not fattori else lato*rf-.0003
            R.append((d.g[t0],z,t0,d.G[t0,z],ds,L,max(j-t0,1),1.,float(r.MEZZO(m.dv[t,z]))*(1.5 if chiusura else 1),lato)); lib[z]=j
    return pd.DataFrame(R,columns=u.COL+['lato'])
def prove(d,no,da='2004-01-02',a='2020-12-31',meta='2012-07'):
    m=u.M(d,np.zeros(d.k.shape,bool),no,da,a); U=m.U&(m.dv>=2e7); S,Rz=punteggi(d,U,m.i0-1,m.i1,m.sp); S1,R1=punteggi(d,U,m.i0-1,m.i1,m.sp,1); R=[]; print('punteggi',int(np.isfinite(S).sum()),flush=True)
    def su(n,x,lato):
        if len(x)<20: R.append(dict(regola=n,n=len(x))); return
        y=r.misura(d,x,prestito=.03 if lato<0 else 0.); w=r.riga(y,n,mezzo=meta); w['anno']={k:[len(v),round(v.R.mean(),2)] for k,v in y.groupby(y.g.str[:4])}; R.append(w if (w.get('t') or 0)<2.5 else {**w,'serie':u.serie(m,y,lato,True)}); print(json.dumps(w),flush=True)
    for nome,l in(('P1 compra',1),('P2 corto',-1)):
        g=lambda **k: operazioni(m,k.pop('S_',S),k.pop('R_',Rz),l,**k); x=g(); su(nome,x,l); su(nome+', soglia 2',g(soglia=2.),l); su(nome+', soglia 2,5',g(soglia=2.5),l); su(nome+', oltre 100 milioni',g(dv=1e8),l); su(nome+', in chiusura',g(chiusura=True),l); su(nome+', solo SPY come fattore',g(S_=S1,R_=R1),l); su(nome+', senza stop',g(senza=True),l); su(nome+', coperto coi fattori',g(fattori=True),l)
        C=np.zeros(d.k.shape,bool); C[x.t.to_numpy()-1,x.z.to_numpy()]=True; su(nome+', a caso (confronto)',g(X=m.caso(C,l+5)),l)
    return R
def prove2(d,no,da='2004-01-02',a='2020-12-31',meta='2012-07'):
    m=u.M(d,np.zeros(d.k.shape,bool),no,da,a); U=m.U&(m.dv>=2e7); S,Rz=punteggi(d,U,m.i0-1,m.i1,m.sp); Q,Rq=punteggi(d,U,m.i0-1,m.i1,m.sp,0); R=[]
    def su(n,x,lato):
        if len(x)<20: R.append(dict(regola=n,n=len(x))); return
        y=r.misura(d,x,prestito=.03 if lato<0 else 0.); w=r.riga(y,n,mezzo=meta); w['anno']={k:[len(v),round(v.R.mean(),2)] for k,v in y.groupby(y.g.str[:4])}; R.append(w); print(json.dumps(w),flush=True)
    for nome,l in(('compra',1),('corto',-1)):
        g=lambda S_,R_,**k: operazioni(m,S_,R_,l,fattori=True,**k)
        su('P '+nome+', 15 fattori, corretta',g(S,Rz),l); x=g(Q,Rq); su('E '+nome,x,l); su('E '+nome+', soglia 2',g(Q,Rq,soglia=2.),l); su('E '+nome+', in chiusura',g(Q,Rq,chiusura=True),l)
        C=np.zeros(d.k.shape,bool); C[x.t.to_numpy()-1,x.z.to_numpy()]=True; su('E '+nome+', a caso (confronto)',g(Q,Rq,X=m.caso(C,l+5)),l)
    return R
