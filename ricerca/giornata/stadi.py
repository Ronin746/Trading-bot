"""Rottura di una base lunga letta a settimane, ritorno al prezzo medio ancorato, bandiera dopo un raddoppio con stop stretto. Barre di un giorno."""
import numpy as np, pandas as pd; from numba import njit; import rotture as r, riprese as rp
C_='g z t e d lordo h res mezzo'.split(); R_=lambda X,n,q,m=.8:getattr(pd.DataFrame(X).rolling(n,min_periods=max(1,int(n*m))),q)().to_numpy()
def tab(d,X): return pd.DataFrame(X,columns=C_)
def voce(d,t,z,e,sd,y,t0): return (d.g[t],z,t,e*d.G[t,z]/d.k[t,z] if d.G[t,z]>0 else e,sd,y[0],max(y[1],1),y[2] if len(y)>2 else 1.,float(r.MEZZO(d.med[t0,z])))
@njit(cache=False,error_model='numpy')
def portaS(O,H,L,K,fine_s,M,L8,t,z,e,S,scade,fine):
    """stop alzato a fine settimana sotto il piu' basso tra minimo di 8 settimane e media; esce alla chiusura settimanale sotto la media. scade>0: esce alla chiusura di quella seduta"""
    u=e; h=0
    if scade==t: return K[t,z]/e-1,0
    for h in range(1,fine+1):
        i=t+h
        if i>=len(O): break
        o,l,k=O[i,z],L[i,z],K[i,z]
        if not k==k: continue
        if o<=S: u=o; break
        if l<=S: u=S; break
        u=k
        if i==scade: break
        if fine_s[i]:
            if k<M[i,z]: break
            v=min(L8[i,z],M[i,z])*.999
            if v>S: S=v
    return u/e-1,h
def settimane(d,no,A,B):
    G=pd.to_datetime(d.g); w=G.isocalendar(); w=(w.year*100+w.week).to_numpy(); T=len(G); fs=np.r_[w[1:]!=w[:-1],False]; F=np.flatnonzero(fs); nw=np.cumsum(np.r_[0,fs[:-1]]); W=lambda X,f:getattr(pd.DataFrame(X).groupby(nw),f)().to_numpy()[:len(F)]
    K=pd.DataFrame(d.k).ffill(limit=4).to_numpy()[F]; H=W(d.h,'max'); L=W(d.l,'min'); V=W(np.nan_to_num(d.V),'sum'); M=R_(K,30,'mean'); M10=R_(K,10,'mean'); j=list(d.s).index('SPY'); f=(d.fondo&~no&(d.G>=5)&(d.eta>250))[F]
    with np.errstate(all='ignore'):
        res=r.sh(R_(H,30,'max')); rec=r.sh(R_(H,7,'max')); fz=K/K[:,[j]]; fz=fz>R_(fz,52,'mean'); mer=(K[:,j]>=M[:,j])[:,None]; base=f&fz&mer&(M>=.99*r.sh(M,5))&(np.abs(M/r.sh(M,15)-1)<=.10)&(K>=M); vecchia=rec<res; vol=V>=2*r.sh(R_(V,4,'mean',1.)); alto=res>=.95*r.sh(R_(H,104,'max',.5))
        rec1,res1=R_(H,7,'max'),R_(H,30,'max'); pronto=base&(rec1<res1)&(K<res1)&(K>=.85*res1); B0=base&vecchia&(K>res)&(r.sh(K)<=res)
    L4=R_(L,4,'min'); L8=R_(L,8,'min'); su=lambda X:np.repeat(np.vstack([np.full((1,X.shape[1]),np.nan),X]),np.bincount(nw,minlength=len(F)+1),axis=0)      # valore dell'ultima settimana chiusa, visto durante la settimana
    def al(X): Y=np.full(d.k.shape,np.nan); Y[F]=X; return Y
    MD,MD10,LD=al(M),al(M10),al(L8); stop=lambda e,l:min(max(1-l*.999/e,.04),.15); i0,i1=np.searchsorted(d.g,A),min(np.searchsorted(d.g,B,'right'),T-1)
    def pr(modo='B',volume=True,libero=False,veloce=False,spost=0):
        X=[]; lib=np.full(len(d.s),-1); rg=np.random.default_rng(spost+3); m=MD10 if veloce else MD; S=B0&vol if volume else B0; S=S&alto if libero else S
        for q in range(1,len(F)):
            t0=F[q]
            if not i0<=t0<i1: continue
            if modo=='A':
                for z in np.flatnonzero(pronto[q-1]):
                    v=res1[q-1,z]
                    for t in range(F[q-1]+1,t0+1):
                        if lib[z]>=t: break
                        if d.h[t,z]>v and d.o[t,z]>0:
                            e=max(d.o[t,z],v)
                            if e/v>1.05: break
                            sd=stop(e,L4[q-1,z]); P=e*(1-sd); y=(-sd,0) if d.l[t,z]<=P else portaS(d.o,d.h,d.l,d.k,fs,m,LD,t,z,e,P,-1 if vol[q,z] else t0,500); lib[z]=t+y[1]; X.append(voce(d,t,z,e,sd,y,F[q-1])); break
                continue
            for z in np.flatnonzero(S[q]):
                if lib[z]>=t0: continue
                t,e=t0,d.k[t0,z]
                if modo=='C':
                    v=res[q,z]*1.02; t=-1
                    for i in range(t0+1,min(t0+41,i1)):
                        if d.l[i,z]<v and d.o[i,z]>0: t=i; e=min(d.o[i,z],v); break
                    if t<0: continue
                elif spost:
                    t=t0+int(rg.integers(30,120))
                    if t>=i1 or not d.k[t,z]>0: continue
                    e=d.k[t,z]
                if not e>0: continue
                sd=stop(e,L4[q,z]) if not spost else stop(1.,L4[q,z]/d.k[t0,z]); P=e*(1-sd); y=(-sd,0) if modo=='C' and d.l[t,z]<=P else portaS(d.o,d.h,d.l,d.k,fs,m,LD,t,z,e,P,-1,500)
                if not spost: lib[z]=t+y[1]
                X.append(voce(d,t,z,e,sd,y,t0))
        return tab(d,X)
    return pr
def ancorati(d,no,A,B):
    """prezzo medio pesato dal giorno dell'ancora"""
    tp=(d.h+d.l+d.k)/3; T,N=d.k.shape; V=np.nan_to_num(d.V); PV=np.cumsum(np.nan_to_num(tp*d.V),0); VV=np.cumsum(V,0); m5,m50=R_(d.k,5,'mean'),d.m[50]; vm=r.sh(R_(d.V,50,'mean')); riga=np.arange(T)[:,None]*np.ones((1,N),int); col=np.arange(N)[None,:]*np.ones((T,1),int)
    def media(a):
        ok=a>=1; b=np.where(ok,a,1).astype(int)
        with np.errstate(all='ignore'): return np.where(ok,(PV-PV[b-1,col])/(VV-VV[b-1,col]),np.nan)
    def estremo(X,n,q):
        Y=np.where(np.isfinite(X),X,-np.inf); o=np.full((T,N),-1.)
        for t in range(n,T): o[t]=t-np.argmax(Y[t-n+1:t+1][::-1],0)
        return np.where(riga-o>=q,o,-1)
    with np.errstate(all='ignore'):
        ev=(d.o/r.sh(d.k)-1>=.04)&(d.V>=2*vm)&(d.k>r.sh(d.k)); u=pd.DataFrame(np.where(ev,riga,np.nan)).ffill().to_numpy(); aN=np.where((riga-u>=10)&(riga-u<=60),u,-1); AV=dict(N=media(aN),H=media(estremo(d.h,60,5)),L=media(estremo(-d.l,60,10)))
        base=d.fondo&~no&(d.G>=5)&(d.med>=5e6)&(d.k>m50)&(m50>r.sh(m50,10))&(m5>r.sh(m5)); S={k:base&(R_(np.where(np.isfinite(a),d.l/a-1,np.nan),5,'min')<=.01)&(d.k>a)&(R_(d.k/a,5,'min')>.97) for k,a in AV.items()}; S['tutti']=(S['N']|S['H']|S['L'])&(d.k>np.fmax(np.fmax(AV['H'],AV['L']),AV['N'])); L3=R_(d.l,3,'min')
    i0,i1=np.searchsorted(d.g,A),min(np.searchsorted(d.g,B,'right'),T-1)
    def pr(c='N',media_=10,terzo=1/3,spost=0,ott=False):
        """ott: conta fermata il giorno dell'ingresso solo se chiude sotto lo stop; il vero sta tra i due casi"""
        X=[]; lib=np.full(N,-1); rg=np.random.default_rng(spost+6)
        for t in range(max(i0,1),i1):
            for z in np.flatnonzero(S[c][t-1]):
                v=max(d.h[t-1,z],m5[t-1,z]); a=d.A[t-1,z]
                if lib[z]>=t or not d.h[t,z]>v: continue
                e=max(d.o[t,z],v); tt=t
                if e/v-1>.5*a: continue
                sd=min(max(1-L3[t-1,z]*.999/e,.3*a),1.5*a)
                if spost:
                    tt=t+int(rg.integers(30,120))
                    if tt>=i1 or not d.o[tt,z]>0: continue
                    e=d.o[tt,z]
                P=e*(1-sd); y=(-sd,0,1.) if (d.k if ott else d.l)[tt,z]<=P else r.portaR(d.o,d.h,d.l,d.k,d.m[media_],tt,z,e,P,1. if terzo else 1e9,terzo,120)
                if not spost: lib[z]=tt+y[1]
                X.append(voce(d,tt,z,e,sd,y,t-1))
        return tab(d,X)
    return pr
