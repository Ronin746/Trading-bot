"""Rientri: azioni molto liquide comprate in debolezza dentro una tendenza, tenute pochi giorni. Barre di un giorno."""
import numpy as np, pandas as pd; from numba import njit; import rotture as r
@njit(cache=False,error_model='numpy')
def porta5(O,H,L,K,M,t,z,e,S,lato,fine):
    T=len(O); u=e; h=0
    for h in range(1,fine+1):
        if t+h>=T: break
        o,a,l,k=O[t+h,z],H[t+h,z],L[t+h,z],K[t+h,z]
        if not k==k: continue
        if (o-S)*lato<=0: u=o; break
        if (lato>0 and l<=S) or (lato<0 and a>=S): u=S; break
        u=k
        if (k-M[t+h,z])*lato>0: break
    return (u/e-1)*lato,h
def rsi(K,n=2):
    x=np.diff(K,axis=0,prepend=np.nan); E=lambda y:pd.DataFrame(y).ewm(alpha=1/n,min_periods=n).mean().to_numpy(); a,b=E(np.where(x>0,x,np.where(x<=0,0,np.nan))),E(np.where(x<0,-x,np.where(x>=0,0,np.nan))); return 100*a/(a+b)
def segnali(d,no,top=500,soglia=5,prezzo=10,n=2):
    m200=pd.DataFrame(d.k).rolling(200,min_periods=160).mean().to_numpy(); f=d.fondo&~no&(d.G>=prezzo)
    with np.errstate(all='ignore'):
        rk=pd.DataFrame(np.where(f,-d.med,np.nan)).rank(axis=1).to_numpy(); f&=rk<=top; q=rsi(d.k,n); su=f&(d.k>m200); giu=f&(d.k<m200); r5=pd.DataFrame(np.where(f,d.k/r.sh(d.k,5)-1,np.nan)).rank(axis=1,pct=True).to_numpy()
        return dict(R1=su&(q<soglia),R2=su&((d.k-d.l)<=.1*(d.h-d.l))&(d.k/r.sh(d.k,3)-1<=-2*d.A),R4=su&(r5<=.1),R5=giu&(q>100-soglia))
def prova(d,S,da,a,modo='chiusura',lato=1,k_stop=3.,limite=.5,fine=10,seme=5,mm=5):
    M=pd.DataFrame(d.k).rolling(mm,min_periods=mm).mean().to_numpy(); X=[]; lib=np.full(len(d.s),-1); rg=np.random.default_rng(seme); i0,i1=np.searchsorted(d.g,da),min(np.searchsorted(d.g,a,'right'),len(d.g)-1)
    for t in range(i0,i1):
        for z in np.flatnonzero(S[t]):
            if lib[z]>t: continue
            A=d.A[t,z]; e=d.k[t,z]; tt=t
            if modo=='limite':
                tt=t+1; v=e*(1-lato*limite*A); o=d.o[tt,z]
                if tt>=i1 or not o>0: continue
                if not ((d.l[tt,z]<v) if lato>0 else (d.h[tt,z]>v)): continue
                e=min(o,v) if lato>0 else max(o,v)
            elif modo=='caso':
                tt=t+int(rg.integers(30,120))
                if tt>=i1 or not d.k[tt,z]>0: continue
                e=d.k[tt,z]
            P=e*(1-lato*k_stop*A)
            if modo=='limite' and ((d.l[tt,z]<=P) if lato>0 else (d.h[tt,z]>=P)): y=(-k_stop*A,0)
            else: y=porta5(d.o,d.h,d.l,d.k,M,tt,z,e,P,lato,fine)
            if modo!='caso': lib[z]=tt+y[1]
            X.append((d.g[tt],z,tt,e*d.G[tt,z]/d.k[tt,z],k_stop*A,y[0],max(y[1],1),1.,float(r.MEZZO(d.med[t,z]))))
    return pd.DataFrame(X,columns='g z t e d lordo h res mezzo'.split())
