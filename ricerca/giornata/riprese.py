"""Riprese delle medie, pause e aste comprate il giorno stesso, barre di un giorno. Serve anche coi titoli usciti dal listino."""
import numpy as np, pandas as pd; from numba import njit; import rotture as r
R_=lambda X,n,q:getattr(pd.DataFrame(X).rolling(n,min_periods=max(2,int(n*.8))),q)().to_numpy()
@njit(cache=False)
def pausa(H,L,K,E,nmin,nmax):
    T,N=H.shape; o=np.full((2,T,N),np.nan)
    for z in range(N):
        for t in range(nmax+5,T):
            if not K[t,z]>E[t,z]: continue
            i=t; m=-1.; p=t; lo=1e18
            while i>t-nmax-1 and K[i,z]>=E[i,z]:
                if H[i,z]>m: m=H[i,z]; p=i
                i-=1
            if t-p<nmin or t-p>nmax: continue
            for i in range(p+1,t+1):
                if L[i,z]<lo: lo=L[i,z]
            o[0,t,z]=m; o[1,t,z]=lo
    return o
@njit(cache=False)
def porte(O,H,L,K,M,E,A,t,z,e,S,mezza,fine):
    T=len(O); ris=0.; res=1.; u=e; h=0
    for h in range(1,fine+1):
        if t+h>=T: break
        o,a,l,k=O[t+h,z],H[t+h,z],L[t+h,z],K[t+h,z]
        if not k==k: continue
        if o<=S: u=o; break
        if l<=S: u=S; break
        if mezza and res==1.:
            ob=E[t+h-1,z]*(1+2.5*A[t+h-1,z])
            if a>=ob and ob>e: ris=.5*(max(o,ob)/e-1); res=.5
        u=k
        if k<M[t+h,z]: break
    return ris+res*(u/e-1),h,res
@njit(cache=False,error_model='numpy')
def asta(H,L,K,nb,na):
    T,N=H.shape; o=np.full((4,T,N),np.nan)
    for j in range(N):
        for t in range(nb+na+2,T):
            if not K[t,j]>0: continue
            m=-1.; p=t
            for i in range(t-nb,t+1):
                if H[i,j]>m: m=H[i,j]; p=i
            lo=1e18
            for i in range(max(0,p-na),p+1):
                if L[i,j]<lo: lo=L[i,j]
            b=1e18; h5=-1.
            for i in range(p+1,t+1):
                if L[i,j]<b: b=L[i,j]
                if i>t-5 and H[i,j]>h5: h5=H[i,j]
            o[0,t,j]=t-p; o[1,t,j]=m/lo; o[2,t,j]=1-b/m; o[3,t,j]=m
    return o
def riprese(d,no,A,B):
    """rende una funzione: tipo P perno dopo lo scivolo, X ripresa della 10, B rottura di una pausa sopra la 20"""
    e10,e20,A_=d.e[10],d.e[20],d.A; j=list(d.s).index('QQQ')
    with np.errstate(all='ignore'):
        liqk=(d.G>10)&(d.med>=2e7)&(A_>=.03)&~no&(d.eta>=130); f63=pd.DataFrame(np.where(d.med>=2e7,d.ret[63],np.nan)).rank(axis=1,pct=True).to_numpy(); forte=f63>.7; q20=d.k[:,j]>pd.Series(d.k[:,j]).ewm(span=20).mean().to_numpy(); vm=r.sh(R_(d.V,50,'mean')); sb=pd.DataFrame(((d.V>3*vm)&(d.k>r.sh(d.k))).astype(float)).rolling(60,min_periods=1).max().to_numpy()>0
        sotto=R_((d.k<e20).astype(float),5,'sum')>=5; P=sotto&(np.abs(e10/e20-1)<=.5*A_)&(R_(d.h,5,'max')/R_(d.l,5,'min')-1<=3*A_); lP=np.maximum(e10,e20); sP=R_(d.l,3,'min')
        st=(d.l>e10).astype(float); stacc=r.sh(R_(st,10,'sum'),2)>=2; X_=(e10>e20)&((d.l<=e10)|(r.sh(d.l)<=r.sh(e10)))&stacc&(d.k>e20); lX=d.h; sX=R_(d.l,2,'min')
    mB,loB=pausa(d.h,d.l,d.k,e20,5,40)
    with np.errstate(all='ignore'): B_=np.isfinite(mB)&((mB-loB)/mB<=4*A_); sB=e20*(1-.1*A_)
    def pk(c,mezza=False,veloce=False,sbuffo=False,mer=True,spost=0,capA=1.5):
        S0,lv,sl={'P':(P,lP,sP),'X':(X_,lX,sX),'B':(B_,mB,sB)}[c]; F_=liqk&forte&S0; F_=F_&sb if sbuffo else F_; M=e10 if veloce else e20; Q=[]; lib=np.full(len(d.s),-1); rg=np.random.default_rng(spost+5); i0,i1=np.searchsorted(d.g,A),min(np.searchsorted(d.g,B,"right"),len(d.g)-1)
        for t in range(i0,i1):
            if mer and not q20[t-1]: continue
            for z in np.flatnonzero(F_[t-1]):
                v=lv[t-1,z]
                if lib[z]>=t or not d.h[t,z]>v: continue
                a_=A_[t-1,z]; e=max(d.o[t,z],v); tt=t
                if e/v-1>.5*a_ : continue
                sd=min(max(1-sl[t-1,z]*.999/e,.3*a_),capA*a_)
                if spost:
                    tt=t+int(rg.integers(30,120))
                    if tt>=i1 or not d.o[tt,z]>0: continue
                    e=d.o[tt,z]
                St=e*(1-sd); y=(-sd,0,1.) if d.l[tt,z]<=St else porte(d.o,d.h,d.l,d.k,M,e10,A_,tt,z,e,St,mezza,250)
                if not spost: lib[z]=tt+y[1]
                Q.append((d.g[tt],z,tt,e*d.G[tt,z]/d.k[tt,z],sd,y[0],max(y[1],1),y[2],float(r.MEZZO(d.med[t-1,z]))))
        x=pd.DataFrame(Q,columns='g z t e d lordo h res mezzo'.split()); return x
    return pk
def ripresa(d,no,A,B):
    """solo il perno dopo lo scivolo dopo un giorno di volume alto, con ogni numero libero"""
    e10,e20,A_=d.e[10],d.e[20],d.A; j=list(d.s).index('QQQ'); q20=d.k[:,j]>pd.Series(d.k[:,j]).ewm(span=20).mean().to_numpy(); vm=r.sh(R_(d.V,50,'mean')); lv=np.maximum(e10,e20); sl=R_(d.l,3,'min'); T=len(d.g)
    def pk(forza=.7,dv=2e7,fin=60,volte=3.,giu=5,largo=3.,capA=1.5,uscita=20,mezza=False,mer=True,ott=False,spost=0):
        with np.errstate(all='ignore'):
            f63=pd.DataFrame(np.where(d.med>=dv,d.ret[63],np.nan)).rank(axis=1,pct=True).to_numpy(); sb=pd.DataFrame(((d.V>volte*vm)&(d.k>r.sh(d.k))).astype(float)).rolling(fin,min_periods=1).max().to_numpy()>0
            S=(d.G>10)&(d.med>=dv)&(A_>=.03)&~no&(d.eta>=130)&(f63>forza)&sb&(R_((d.k<e20).astype(float),giu,'sum')>=giu)&(np.abs(e10/e20-1)<=.5*A_)&(R_(d.h,5,'max')/R_(d.l,5,'min')-1<=largo*A_)
        M={10:e10,20:e20,50:d.m[50]}[uscita]; Q=[]; lib=np.full(len(d.s),-1); rg=np.random.default_rng(spost+5); i0,i1=np.searchsorted(d.g,A),min(np.searchsorted(d.g,B,'right'),T-1)
        for t in range(i0,i1):
            if mer and not q20[t-1]: continue
            for z in np.flatnonzero(S[t-1]):
                v=lv[t-1,z]
                if lib[z]>=t or not d.h[t,z]>v: continue
                a_=A_[t-1,z]; e=max(d.o[t,z],v); tt=t
                if e/v-1>.5*a_: continue
                sd=min(max(1-sl[t-1,z]*.999/e,.3*a_),capA*a_)
                if spost:
                    tt=t+int(rg.integers(30,120))
                    if tt>=i1 or not d.o[tt,z]>0: continue
                    e=d.o[tt,z]
                St=e*(1-sd); y=(-sd,0,1.) if (d.k if ott else d.l)[tt,z]<=St else porte(d.o,d.h,d.l,d.k,M,e10,A_,tt,z,e,St,mezza,250)
                if not spost: lib[z]=tt+y[1]
                Q.append((d.g[tt],z,tt,e*d.G[tt,z]/d.k[tt,z],sd,y[0],max(y[1],1),y[2],float(r.MEZZO(d.med[t-1,z]))))
        return pd.DataFrame(Q,columns='g z t e d lordo h res mezzo'.split())
    return pk
def aste(d,no,A,B):
    AS=asta(d.h,d.l,d.k,35,40); h5=pd.DataFrame(d.h).rolling(5,min_periods=3).max().to_numpy()
    def ph(su=1.9,n0=10,n1=25,giu=.25,liv="cima",stop=.08,media=20,spost=0,dv=2e6,insegue=.05,verde=False,ott=False):
        with np.errstate(all='ignore'): S=(AS[1]>=su)&(AS[0]>=n0)&(AS[0]<=n1)&(AS[2]<=giu)&(d.med>=dv)&(d.G>=1)&~no&(d.eta>=60)
        lv=AS[3] if liv=='cima' else h5; X=[]; lib=np.full(len(d.s),-1); rg=np.random.default_rng(spost+2); i0,i1=np.searchsorted(d.g,A),min(np.searchsorted(d.g,B,"right"),len(d.g)-1); M=d.m[media]
        for t in range(i0,i1):
            for z in np.flatnonzero(S[t-1]):
                v=lv[t-1,z]
                if lib[z]>=t or not d.h[t,z]>v: continue
                e=max(d.o[t,z],v); tt=t
                if e/v>1+insegue or (verde and not d.verde[t-1]): continue
                if spost:
                    tt=t+int(rg.integers(30,120))
                    if tt>=i1 or not d.o[tt,z]>0: continue
                    e=d.o[tt,z]
                P=e*(1-stop); y=(-stop,0,1.) if (d.k if ott else d.l)[tt,z]<=P else r.porta(d.o,d.h,d.l,d.k,M,tt,z,e,P,1,4,0.,False,1,250,True)
                if not spost: lib[z]=tt+y[1]
                X.append((d.g[tt],z,tt,e*d.G[tt,z]/d.k[tt,z],stop,y[0],max(y[1],1),1.,float(r.MEZZO(d.med[t-1,z]))))
        x=pd.DataFrame(X,columns='g z t e d lordo h res mezzo'.split()); return x
    return ph
