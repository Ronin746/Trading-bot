"""Rotture dopo una base, gap su notizia e parabole: segnali sulle barre di un giorno, uscite, costi del broker. Regole e prove in ROTTURE.md"""
import numpy as np, pandas as pd
from numba import njit
def sh(X,k=1): Y=np.full(X.shape,np.nan); Y[k:]=X[:-k]; return Y
@njit(cache=False,error_model='numpy')
def basi(H,L,K):
    """alla chiusura di t: giorni dal massimo delle ultime 63 sedute, mossa prima, minimo della base, minimo e massimo degli ultimi 5, escursione ultimi 5 e prima meta'"""
    T,N=H.shape; o=np.full((9,T,N),np.nan)
    for j in range(N):
        for t in range(70,T):
            if not K[t,j]==K[t,j]: continue
            p=-1; m=-1.
            for i in range(t-62,t+1):
                if H[i,j]>m: m=H[i,j]; p=i
            n=t-p; o[0,t,j]=n
            if n<5 or n>62: continue
            lo=1e18
            for i in range(max(0,p-63),p+1):
                if L[i,j]<lo: lo=L[i,j]
            b1=1e18; b2=1e18; h5=-1.; r5=0.; c5=0; r1=0.; c1=0
            for i in range(p+1,t+1):
                x=L[i,j]
                if not x>0: continue
                e=H[i,j]/x-1
                if i>t-5: b2=min(b2,x); h5=max(h5,H[i,j]); r5+=e; c5+=1
                else: b1=min(b1,x)
                if i-p<=max(5,n//2) : r1+=e; c1+=1
            if c5<4 or c1<3: continue
            o[1,t,j]=m/lo; o[2,t,j]=min(b1,b2); o[3,t,j]=b2; o[4,t,j]=h5; o[5,t,j]=r5/c5; o[6,t,j]=r1/c1; o[7,t,j]=m; o[8,t,j]=b1
    return o
class D: pass
def prepara(O,H,L,K,G,V,fil):
    """O,H,L,K corretti (frazionamenti), G prezzo vero, V nella scala di K; fil = simbolo del filtro di mercato"""
    d=D(); d.g=np.array([str(x)[:10] for x in O.index]); d.s=np.array(O.columns); d.o,d.h,d.l,d.k,d.G,d.V=[x.to_numpy(float) for x in(O,H,L,K,G,V)]; R=lambda X,n,q,m=.8:getattr(pd.DataFrame(X).rolling(n,min_periods=max(2,int(n*m))),q)().to_numpy()
    d.dv=d.k*d.V; d.med=R(d.dv,20,'median'); d.vm=R(d.V,20,'mean'); d.A=R(d.h/d.l-1,20,'mean'); d.m={n:R(d.k,n,'mean') for n in(10,20,50,100)}; d.e={n:pd.DataFrame(d.k).ewm(span=n,min_periods=n).mean().to_numpy() for n in(10,20)}
    c=np.isfinite(d.k); n=np.zeros(c.shape[1]); d.eta=np.zeros(c.shape); buco=np.full(c.shape[1],99); ult=np.full(c.shape[1],np.nan)
    for t in range(len(c)):
        with np.errstate(all='ignore'): salto=c[t]&(np.abs(np.log(d.k[t]/ult))>np.log(4))
        n=np.where(c[t],np.where(buco>3,1,n+1),n); buco=np.where(c[t],0,buco+1); ult=np.where(c[t],d.k[t],ult); d.eta[t]=np.where(buco>3,0,n)
    d.fondo=(d.med>=2e6)&(d.G>=1)&c&(d.eta>=42); d.ret={n:np.where(d.eta>n,d.k/sh(d.k,n)-1,np.nan) for n in(21,63,126,252)}
    d.pct={n:pd.DataFrame(np.where(d.fondo,x,np.nan)).rank(axis=1,pct=True).to_numpy() for n,x in d.ret.items()}; j=int(np.flatnonzero(d.s==fil)[0]); a,b=d.m[10][:,j],d.m[20][:,j]
    d.verde=(a>b)&(a>np.r_[np.nan,a[:-1]])&(b>np.r_[np.nan,b[:-1]]); d.mk=d.k[:,j]; d.b=basi(d.h,d.l,d.k); return d
def leader(d,q=.98,ult=20,per=(21,63,126)):
    x=np.zeros(d.k.shape,bool)
    for n in per: x|=np.nan_to_num(d.pct[n])>=q
    return pd.DataFrame(x.astype(float)).rolling(ult,min_periods=1).max().to_numpy()>0
def rottura(d,q=.98,adr=.04,dv=2e6,mossa=1.3,nmin=10,nmax=42,tiene=.5,cresce=True,stringe=True,medie=True,liv='5'):
    """segnale alla chiusura di t, livello da superare dal giorno dopo"""
    n,mo,mb,m5,h5,r5,r1,mx,m1=d.b; lo=mx/mo
    with np.errstate(all='ignore'):
        s=leader(d,q)&(d.A>=adr)&(d.med>=dv)&(d.G>=1)&(n>=nmin)&(n<=nmax)&(mo>=mossa)&(mb>=mx-tiene*(mx-lo))
        if cresce: s&=m5>m1
        if stringe: s&=r5<r1
        if medie: s&=(d.m[20]>sh(d.m[20],5))&(d.m[10]>=.98*d.m[20])&((np.abs(d.k/d.m[10]-1)<=d.A)|(np.abs(d.k/d.m[20]-1)<=d.A))
    return s,(h5 if liv=='5' else mx)
def larga(d,top=100,su=.3,vic=1.,vic2=2.,adr=.03,nh=20,per=(21,63,126,252),dv=2e6,no=None):
    """rottura larga: tra i primi `top` per forza su uno dei periodi e su di almeno `su`, chiusura vicina alle medie a 10 e 20 in escursioni; livello = massimo di nh giorni. Rende segnale, livello, posto migliore, universo dei forti"""
    f=d.fondo if no is None else d.fondo&~no; posto=np.full(d.k.shape,99999)
    for n in per:
        x=np.where(f&np.isfinite(d.ret[n]),d.ret[n],-9.); rk=(-x).argsort(1,kind='stable').argsort(1,kind='stable'); posto=np.where((x>=su)&(rk<posto),rk,posto)
    h=pd.DataFrame(d.h).rolling(nh,min_periods=int(nh*.75)).max().to_numpy(); t=posto<top
    with np.errstate(all='ignore'): base=t&(d.A>=adr)&(d.med>=dv)&(d.G>=1); s=base&(np.abs(d.k/d.m[10]-1)<=vic*d.A)&(np.abs(d.k/d.m[20]-1)<=vic2*d.A)&(d.m[10]>d.m[20]*.98)&(d.k<h)
    return s,h,posto,base
@njit(cache=False,error_model='numpy')
def contrazioni(H,L,K,A,mass):
    """a fine giorno, dentro la base che parte dal massimo degli ultimi `mass` giorni: numero di contrazioni via via piu' strette, ampiezza della prima e dell'ultima, perno (ultimo massimo), minimo dell'ultima, lunghezza"""
    T,N=H.shape; o=np.full((6,T,N),np.nan)
    for j in range(N):
        for t in range(mass+5,T):
            if not K[t,j]==K[t,j] or not A[t,j]>0: continue
            p=-1; m=-1.
            for i in range(t-mass,t+1):
                if H[i,j]>m: m=H[i,j]; p=i
            n=t-p
            if n<10: continue
            so=1.5*A[t,j]; su=False; hi=m; lo=L[p+1,j]; prec=9.; c=0; prima=np.nan; ult=np.nan; pern=m; ml=lo; buono=True
            for i in range(p+1,t+1):          # andirivieni: giu' da hi a lo, poi su
                h,l=H[i,j],L[i,j]
                if not h==h: continue
                if not su:
                    if l<lo: lo=l
                    if h>=lo*(1+so):           # finita una discesa
                        dep=1-lo/hi
                        if c==0: prima=dep; c=1
                        elif dep<=.75*prec: c+=1
                        else: c=1; prima=dep
                        prec=dep; ult=dep; ml=lo; pern=hi; su=True; hi=h
                else:
                    if h>hi: hi=h
                    if l<=hi*(1-so): su=False; lo=l
            if not su:                         # discesa in corso: conta come ultima contrazione, perno = suo massimo
                dep=1-lo/hi
                if c==0: prima=dep; c=1
                elif dep<=.75*prec: c+=1
                else: c=1
                ult=dep; ml=lo; pern=hi
            else: pern=hi; ml=lo
            o[0,t,j]=c; o[1,t,j]=prima; o[2,t,j]=ult; o[3,t,j]=pern; o[4,t,j]=ml; o[5,t,j]=n
    return o
@njit(cache=False,error_model='numpy')
def portaR(O,H,L,K,M,t,z,e,S,kR,q,fine):
    """vende q a kR volte il rischio e porta lo stop in pari; resto alla prima chiusura sotto la media"""
    T=len(O); ris=0.; res=1.; ob=e+kR*(e-S); u=e; h=0
    for h in range(1,fine+1):
        if t+h>=T: break
        o,a,l,k=O[t+h,z],H[t+h,z],L[t+h,z],K[t+h,z]
        if not k==k: continue
        if o<=S: u=o; break
        if l<=S: u=S; break
        if res==1. and a>=ob: p=max(o,ob); ris=q*(p/e-1); res=1-q; S=max(S,e)
        u=k
        if k<M[t+h,z]: break
    return ris+res*(u/e-1),h,res
def tendenza(d,no=None):
    """titolo sopra le medie a 50, 150 e 200 in ordine, 200 in salita da un mese, +30% dal minimo e entro il 25% dal massimo dell'anno; forza sul mercato da 0 a 1"""
    R=lambda X,n,q:getattr(pd.DataFrame(X).rolling(n,min_periods=int(n*.8)),q)().to_numpy(); m50,m150,m200=[R(d.k,n,'mean') for n in(50,150,200)]; f=d.fondo if no is None else d.fondo&~no
    with np.errstate(all='ignore'):
        rs=pd.DataFrame(np.where(f&(d.eta>252),2*d.k/sh(d.k,63)+d.k/sh(d.k,126)+d.k/sh(d.k,189)+d.k/sh(d.k,252),np.nan)).rank(axis=1,pct=True).to_numpy(); return f&(d.k>m50)&(m50>m150)&(m150>m200)&(m200>sh(m200,21))&(d.k>=1.3*R(d.l,252,'min'))&(d.k>=.75*R(d.h,252,'max'))&(rs>=.7)&(d.med>=2e6)&(d.G>=5),rs,R(d.V,5,'mean')/R(d.V,50,'mean'),R(d.V,50,'mean')
def gap(d,g=.10,fermo=True,dv=1e6):
    """decisione all'apertura di t: usa di t solo l'apertura"""
    with np.errstate(all='ignore'):
        s=(d.o/sh(d.k)-1>=g)&(d.o/sh(d.k)-1<5)&(sh(d.med)>=dv)&(sh(d.G)>=1)&(sh(d.eta)>=42)
        if fermo: r=np.where(np.isfinite(d.ret[63]),d.ret[63],d.ret[21]); s&=sh(r)<=.30       # i tre mesi prima; un titolo appena quotato, l'ultimo mese
    return s
def parabola(d,tipo='grande',su=None,fila=3):
    """alla chiusura di t"""
    with np.errstate(all='ignore'):
        v0=sh(d.med,10); lo=pd.DataFrame(d.l).rolling(10,min_periods=8).min().to_numpy(); r=d.k/lo-1; u=(d.k>sh(d.k)).astype(float); f=pd.DataFrame(u).rolling(fila).sum().to_numpy()>=fila
        a,b=(5e7,1e15) if tipo=='grande' else (1e6,5e7); su=su or (.5 if tipo=='grande' else 3.); return (v0>=a)&(v0<b)&(r>=su)&f&(d.G>=1)&(d.eta>=60)
@njit(cache=False,error_model='numpy')
def porta(O,H,L,K,M,t,z,e,S,lato,np_,q,pari,m_da,fine,chius):
    """dal giorno dopo l'ingresso (t) in poi. e ingresso, S stop. A np_ sedute vende q alla chiusura se in guadagno e porta lo stop a pari; poi prima chiusura oltre la media M.
    m_da: seduta da cui conta la media. Rende (guadagno lordo in frazione dell'ingresso, sedute, venduto prima, prezzo parziale, prezzo finale)"""
    T=len(O); ris=0.; res=1.; pp=np.nan; u=e; h=0; vuoti=0
    for h in range(1,fine+1):
        if t+h>=T: break
        o,a,l,k=O[t+h,z],H[t+h,z],L[t+h,z],K[t+h,z]
        if not k==k:
            vuoti+=1
            if vuoti>5: break
            continue
        vuoti=0
        if (o-S)*lato<=0: u=o; break
        if (lato>0 and l<=S) or (lato<0 and a>=S): u=S; break
        u=k
        if h==np_ and q>0 and (k-e)*lato>0: ris+=q*(k/e-1)*lato; res-=q; pp=k; S=max(S,e) if (pari and lato>0) else (min(S,e) if pari else S)
        if h>=m_da and M[t+h,z]==M[t+h,z] and (k-M[t+h,z])*lato<0: break
    return ris+res*(u/e-1)*lato,h,res,pp,u
@njit(cache=False,error_model='numpy')
def porta_corto(O,H,L,K,M1,M2,t,z,e,S,fatta,fine,lato):
    """verso le medie: meta' alla M1 (poi stop a pari), resto alla M2, valori della sera prima. lato -1 corto dopo una parabola, +1 lungo dopo un crollo. fatta: guadagno gia' preso sulla prima meta', nan se no"""
    T=len(O); res=1.; ris=0.; u=e; h=0
    if fatta==fatta: ris=.5*fatta; res=.5; S=max(S,e) if lato>0 else min(S,e)
    for h in range(1,fine+1):
        if t+h>=T: break
        o,a,l,k=O[t+h,z],H[t+h,z],L[t+h,z],K[t+h,z]
        if not k==k: continue
        if (o-S)*lato<=0: u=o; break
        if (lato<0 and a>=S) or (lato>0 and l<=S): u=S; break
        u=k; b=a if lato>0 else l; m1,m2=M1[t+h-1,z],M2[t+h-1,z]
        if res==1. and (b-m1)*lato>=0: p=max(o,m1) if lato>0 else min(o,m1); ris+=.5*(p/e-1)*lato; res=.5; S=max(S,e) if lato>0 else min(S,e)
        if res==.5 and (b-m2)*lato>=0: u=max(o,m2) if lato>0 else min(o,m2); break
    return ris+res*(u/e-1)*lato,h,res
MEZZO=lambda dv:np.select([dv>=1e8,dv>=2e7,dv>=5e6],[.0003,.0008,.0015],.0030)     # mezzo differenziale e scivolata per ordine, da sostituire con quello misurato
def broker(usd,prezzo,piano='fisso',vende=False):
    """commissione in dollari di un ordine azionario, prezzo vero"""
    n=np.maximum(usd,1e-9)/prezzo
    if piano=='fisso': return np.minimum(np.maximum(1.,.005*n),.01*usd)
    c=np.minimum(np.maximum(.35,.0035*n),.01*usd); return c+n*(.0002+.003*.5)+(usd*.0000206 if vende else 0)       # .003 per meta' degli ordini che prendono liquidita'
def misura(d,x,conto=1e5,rischio=.005,tetto=.2,mult=1.,piano='fisso',prestito=0.):
    """x: tabella con g,z,t,e(ingresso vero),d(stop in frazione),lordo,h,res. Aggiunge posizione, costi, netto in R e in punti base"""
    x=x.copy(); x['usd']=np.minimum(tetto,rischio/x.d)*conto; n=np.where(x.res<1,3,2); c=broker(x.usd,x.e,piano)+broker(x.usd*x.res*(1+x.lordo.clip(-.9)),x.e*(1+x.lordo.clip(-.9)),piano,True)+np.where(x.res<1,broker(x.usd*(1-x.res),x.e,piano,True),0)
    x['comm']=c/x.usd; x['sciv']=2*x.mezzo; x['netto']=x.lordo-mult*(x.comm+x.sciv)-prestito*x.h/252; x['R']=x.netto/x.d; return x
def riga(x,nome,mezzo='2012-07-01'):
    if len(x)<20: return dict(regola=nome,n=len(x))
    w=x.groupby(x.g.str[:7]).R.sum(); w=w.reindex(sorted(set(w.index)|set(pd.period_range(w.index[0],w.index[-1],freq='M').astype(str))),fill_value=0); y=x.R.sort_values(ascending=False); k=max(1,len(x)//100); a=x.g<mezzo; tr=x.R[~a]; te=x.R[a]
    return dict(regola=nome,n=len(x),mese=round(len(x)/len(w),1),vinte=round((x.R>0).mean()*100,1),R=round(x.R.mean(),3),R_1=round(te.mean(),3),R_2=round(tr.mean(),3),bp=round(x.netto.mean()*1e4),lordo_bp=round(x.lordo.mean()*1e4),comm_bp=round(x.comm.mean()*1e4,1),sciv_bp=round(x.sciv.mean()*1e4,1),doppi=round(((x.netto-x.comm-x.sciv)/x.d).mean(),3),senza1pc=round(y.iloc[k:].mean(),3),somma=round(y.sum(),1),dieci=round(y.iloc[:10].sum(),1),giorni=round(x.h.mean(),1),t=round(w.mean()/w.std()*len(w)**.5,2))
def giornaliero(d,S,lev,da,a,ingresso='livello',stop='adr',k_stop=1.,media=10,semp=False,np_=4,q=.5,pari=True,m_da=5,fine=250,verde=True,lato=1,salta=1.,pess=True,pausa=0):
    """segnale a t-1, ingresso a t. 'livello': ordine al livello (o all'apertura se gia' sopra); 'dopo': apertura del giorno DOPO la rottura; 'apertura': apertura di t (gap).
    pess: se il minimo del giorno tocca lo stop si conta fermata lo stesso giorno, anche se forse era prima dell'ingresso"""
    M=(d.e if semp else d.m)[media]; R=[]; T=len(d.g); i0,i1=np.searchsorted(d.g,da),np.searchsorted(d.g,a,'right'); lib=np.full(len(d.s),-1)
    for t in range(max(i0,1),min(i1,T-1)):
        if verde and not d.verde[t-1]: continue
        for z in np.flatnonzero(S[t-1] if ingresso!='apertura' else S[t]):
            if lib[z]>=t: continue
            A=d.A[t-1,z]; o,h,l=d.o[t,z],d.h[t,z],d.l[t,z]
            if not np.isfinite(o): continue
            if ingresso=='apertura': e=o; tt=t
            else:
                v=lev[t-1,z]
                if not h>v: continue
                e=max(o,v)
                if e/d.k[t-1,z]-1>salta*A: continue
                tt=t
                if ingresso=='dopo': tt=t+1; e=d.o[tt,z]; o,h,l=e,d.h[tt,z],d.l[tt,z]
                if not np.isfinite(e): continue
            sd=k_stop*A
            if stop=='minimo' and ingresso=='livello': sd=min(max(1-l/e,.25*A),k_stop*A)
            if stop=='minimo' and ingresso=='dopo': sd=min(max(1-min(d.l[t,z],e)/e,.25*A),k_stop*A)
            P=e*(1-sd)
            if l<=P and pess and not (stop=='minimo' and ingresso=='livello' and sd<k_stop*A): x=(-sd,0,1.,np.nan,P)
            else: x=porta(d.o,d.h,d.l,d.k,M,tt,z,e,P,lato,np_,q,pari,m_da,fine,True)
            lib[z]=tt+x[1]+pausa; R.append((d.g[tt],z,tt,e*d.G[tt,z]/d.k[tt,z] if np.isfinite(d.G[tt,z]) else e,sd,x[0],max(x[1],1),x[2],float(MEZZO(d.med[t-1,z]))))
    return pd.DataFrame(R,columns='g z t e d lordo h res mezzo'.split())
@njit(cache=False,error_model='numpy')
def portaK(O,H,L,K,M10,M50,t,z,e,S,fissa,fine):
    T=len(O); u=e; h=0; sotto=False
    for h in range(1,fine+1):
        if t+h>=T: break
        o,l,k=O[t+h,z],L[t+h,z],K[t+h,z]
        if not k==k: continue
        if o<=S: u=o; break
        if l<=S: u=S; break
        u=k
        if fissa==20:
            if k<M10[t+h,z]: break
            continue
        if k<M50[t+h,z]: break
        if k<M10[t+h,z]:
            if h>=35 and not sotto: break
            sotto=True
    return u/e-1,h
def accumulo(d,forza=.8,vicino=.02,no=None):
    """alla chiusura di t: giorno in salita con volume sopra il piu' alto dei volumi in calo delle 10 sedute prima, sopra la media a 10 dopo averla toccata o vicino, sopra 50 e 200, forte"""
    T,rs,_,_=tendenza(d,no); m50,m200=[pd.DataFrame(d.k).rolling(n,min_periods=int(n*.8)).mean().to_numpy() for n in(50,200)]; f=d.fondo if no is None else d.fondo&~no
    with np.errstate(all='ignore'): ch=d.k/sh(d.k)-1; mV=sh(pd.DataFrame(np.where(ch<0,d.V,0.)).rolling(10,min_periods=8).max().to_numpy()); return f&(ch>0)&(d.V>mV)&(d.k>d.m[10])&((d.l<=d.m[10])|(d.k/d.m[10]-1<=vicino))&(d.k>m50)&(d.k>m200)&(rs>=forza)&(d.med>=2e6)&(d.G>=5),m50
def prova_accumulo(d,S,m50,da,a,modo='chiusura',stop=.07,seme=4,minimo=.3):
    """modo: 'chiusura' lo stesso giorno, 'dopo' all'apertura dopo, 'caso' stesso titolo 30-120 sedute dopo"""
    X=[]; lib=np.full(len(d.s),-1); rg=np.random.default_rng(seme); i0,i1=np.searchsorted(d.g,da),min(np.searchsorted(d.g,a,'right'),len(d.g)-1); Mx=d.m[10]
    for t in range(i0,i1):
        for z in np.flatnonzero(S[t]):
            if lib[z]>=t: continue
            e=d.k[t,z]; tt=t; sd=min(max(1-d.l[t,z]*.999/e,minimo*d.A[t,z]),stop)
            if modo!='chiusura':
                tt=t+1 if modo=='dopo' else t+int(rg.integers(30,120))
                if tt>=i1 or not d.o[tt,z]>0: continue
                e=d.o[tt,z]; P=e*(1-sd); y=(-sd,0) if d.l[tt,z]<=P else portaK(d.o,d.h,d.l,d.k,Mx,m50,tt,z,e,P,0,250)
            else: y=portaK(d.o,d.h,d.l,d.k,Mx,m50,tt,z,e,e*(1-sd),0,250)
            if modo!='caso': lib[z]=tt+y[1]
            X.append((d.g[tt],z,tt,e*d.G[tt,z]/d.k[tt,z],sd,y[0],max(y[1],1),1.,float(MEZZO(d.med[t,z]))))
    return pd.DataFrame(X,columns='g z t e d lordo h res mezzo'.split())
def prova_contrazioni(d,TT,rs,asc,CO,da,a,forza=.7,kR=3.,q=.5,stop=.08,modo='livello',seme=3):
    """barre di un giorno: ordine al perno; 'caso' = stesso titolo 30-120 sedute dopo; 'dopo' = apertura del giorno dopo"""
    c,pr,ul,pe,ml,n=CO; X=[]; lib=np.full(len(d.s),-1); rg=np.random.default_rng(seme); i0,i1=np.searchsorted(d.g,da),min(np.searchsorted(d.g,a,'right'),len(d.g)-1)
    with np.errstate(all='ignore'): S0=TT&(rs>=forza)&(c>=2)&(ul<=.10)&(pr<=.35)&(n>=15)&(asc<=.8)&(d.k<pe)
    for t in range(max(i0,1),i1):
        for z in np.flatnonzero(S0[t-1]):
            v=pe[t-1,z]
            if lib[z]>=t or not d.h[t,z]>v: continue
            e=max(d.o[t,z],v); tt=t
            if e/v>1.05: continue
            sd=min(max(1-ml[t-1,z]/e,.01),stop)
            if modo!='livello':
                tt=t+1 if modo=='dopo' else t+int(rg.integers(30,120))
                if tt>=i1 or not d.o[tt,z]>0: continue
                e=d.o[tt,z]
            S=e*(1-sd); y=(-sd,0,1.) if d.l[tt,z]<=S else portaR(d.o,d.h,d.l,d.k,d.m[50],tt,z,e,S,kR,q,250)
            if modo!='caso': lib[z]=tt+y[1]
            X.append((d.g[tt],z,tt,e*d.G[tt,z]/d.k[tt,z],sd,y[0],max(y[1],1),y[2],float(MEZZO(d.med[t-1,z]))))
    return pd.DataFrame(X,columns='g z t e d lordo h res mezzo'.split())
def conto(d,x,da,a,rischio=.005,tetto=.10,mp=15,leva=1.5,semi=7,verde=None):
    """un conto: massimo mp posizioni, scelta a caso tra i segnali dello stesso giorno, guadagno contato all'uscita. Mediana dei semi: anno, calo, operazioni al mese"""
    import heapq
    i0,i1=np.searchsorted(d.g,da),np.searchsorted(d.g,a,'right')-1; out=[]
    if verde is not None: x=x[verde[np.maximum(x.t.to_numpy()-1,0)]]
    for s in range(semi):
        w=x.assign(k=np.random.default_rng(s).random(len(x))).sort_values(['t','k']); tt,dd,hh,cc=[w[c].to_numpy() for c in('t','d','h','netto')]; eq=1.; esp=0.; ap=[]; j=0; pr=0; C=np.empty(i1-i0+1)
        for t in range(i0,i1+1):
            while ap and ap[0][0]<=t: _,g,q=heapq.heappop(ap); eq+=g; esp-=q
            while j<len(tt) and tt[j]<=t:
                q=min(tetto,rischio/dd[j])*eq
                if tt[j]==t and len(ap)<mp and esp+q<=leva*eq: heapq.heappush(ap,(t+max(int(hh[j]),1),q*cc[j],q)); esp+=q; pr+=1
                j+=1
            C[t-i0]=eq
        out.append(((C[-1]**(252/len(C))-1)*100,(C/np.maximum.accumulate(C)-1).min()*100,pr/len(C)*21))
    return [round(float(v),1) for v in np.median(out,0)]
