"""Supporti e resistenze comprati solo sui titoli dei gruppi in testa. Gruppi ricavati da come si muovevano i titoli fino a quel giorno. Regole in REGOLE.md"""
import numpy as np, pandas as pd; from numba import njit; from scipy.cluster.hierarchy import linkage, fcluster; import rotture as r
def gruppi(d,no,A,B,quanti=1000,K=60,fin=126):
    """per ogni seduta il gruppo di ogni titolo (-1 se nessuno), deciso all'ultimo fine mese chiuso"""
    T,N=d.k.shape; ld=np.log(d.k); R=ld-r.sh(ld); G=np.full((T,N),-1,np.int32); m=np.array([x[:7] for x in d.g]); F=[t for t in range(fin+5,T-1) if m[t]!=m[t+1]]; prima=np.searchsorted(d.g,A)
    for q,t in enumerate(F):
        if (F[q+1] if q+1<len(F) else T)<prima: continue
        ok=(d.G[t]>=5)&(d.eta[t]>=130)&~no&np.isfinite(d.k[t]); z=np.flatnonzero(ok); z=z[np.argsort(-d.med[t,z])[:quanti]]
        X=np.clip(np.nan_to_num(R[t-fin+1:t+1,z]),-.25,.25); X=X-X.mean(1,keepdims=True); X=X-X.mean(0); s=X.std(0); z=z[s>1e-5]; X=X[:,s>1e-5]/s[s>1e-5]
        c=fcluster(linkage(X.T/np.sqrt(fin),'ward'),K,'maxclust'); G[t+1:(F[q+1] if q+1<len(F) else T-1)+1,z]=c
    return G
def posti(d,G,K=60):
    """posto del gruppo di ogni titolo alla chiusura della seduta (1 = in testa), e percentile di forza del titolo da solo"""
    T,N=G.shape; P=np.full((T,N),999,np.int32); a,b=np.nan_to_num(d.k/r.sh(d.k,21)-1,nan=np.nan),d.k/r.sh(d.k,63)-1; f=np.full((T,N),np.nan)
    for t in range(64,T):
        g=G[t]; z=np.flatnonzero((g>0)&np.isfinite(a[t])&np.isfinite(b[t]))
        if len(z)<100: continue
        x=pd.DataFrame(dict(g=g[z],a=a[t,z],b=b[t,z])); q=x.groupby('g').agg(a=('a','mean'),b=('b','mean'),n=('a','size')); q=q[q.n>=3]; q['v']=q.a.rank(pct=True)+q.b.rank(pct=True); q=q.sort_values(['v','a'],ascending=False); p=pd.Series(np.arange(1,len(q)+1),q.index)
        P[t,z]=p.reindex(g[z]).fillna(999).to_numpy(int); f[t,z]=(x.a.rank(pct=True)+x.b.rank(pct=True)).rank(pct=True)*100
    return P,f
@njit(cache=False,error_model='numpy')
def livelli(H,L,K,A,w=3,guarda=120,toll=.25,lontani=5):
    """resistenza e supporto noti alla chiusura di t"""
    T,N=H.shape; res=np.full((T,N),np.nan); sup=np.full((T,N),np.nan)
    ph=np.empty(T); ih=np.empty(T,np.int64); pl=np.empty(T); il=np.empty(T,np.int64)
    for z in range(N):
        nh=0; nl=0; ah=0; al=0
        for t in range(2*w,T):
            c=t-w; x=H[c,z]; y=L[c,z]
            if x==x:
                su=True; giu=True
                for i in range(c-w,c+w+1):
                    if i==c: continue
                    if not H[i,z]<=x: su=False
                    if not L[i,z]>=y: giu=False
                if su: ph[nh]=x; ih[nh]=c; nh+=1
                if giu: pl[nl]=y; il[nl]=c; nl+=1
            while ah<nh and ih[ah]<t-guarda: ah+=1
            while al<nl and il[al]<t-guarda: al+=1
            k=K[t,z]; a=A[t,z]
            if not (k==k and a==a): continue
            mg=np.nan; ms=np.nan
            for i in range(ah,nh):
                p=ph[i]
                if p<=k or p>k*(1+3*a) or (mg==mg and p>=mg): continue
                n=0; pr=ih[i]
                for j in range(ah,nh):
                    if abs(ph[j]/p-1)<=toll*a and abs(ih[j]-ih[i])>=lontani: n+=1; pr=min(pr,ih[j])
                if n<1: continue
                v=p; ok=True                                    # livello: il piu' alto dei tocchi
                for j in range(ah,nh):
                    if abs(ph[j]/p-1)<=toll*a: v=max(v,ph[j])
                for u in range(pr,t+1):
                    if K[u,z]>v: ok=False; break
                if ok and (not mg==mg or v<mg): mg=v
            for i in range(al,nl):
                p=pl[i]
                if p>=k or p<k*(1-3*a) or (ms==ms and p<=ms): continue
                n=0; pr=il[i]
                for j in range(al,nl):
                    if abs(pl[j]/p-1)<=toll*a and abs(il[j]-il[i])>=lontani: n+=1; pr=min(pr,il[j])
                if n<1: continue
                v=p; ok=True
                for j in range(al,nl):
                    if abs(pl[j]/p-1)<=toll*a: v=min(v,pl[j])
                for u in range(pr,t+1):
                    if K[u,z]<v: ok=False; break
                if ok and (not ms==ms or v>ms): ms=v
            res[t,z]=mg; sup[t,z]=ms
    return res,sup
@njit(cache=False)
def rotti(K,L,A,res,giorni=10):
    """resistenza superata in chiusura nelle ultime sedute, mai ripersa e non ancora ritoccata"""
    T,N=K.shape; o=np.full((T,N),np.nan)
    for z in range(N):
        v=np.nan; n=0
        for t in range(1,T):
            if v==v:
                n+=1
                if n>giorni or not K[t,z]>=v or L[t,z]<=v*(1+.1*A[t-1,z]): v=np.nan
            x=res[t-1,z]
            if x==x and K[t,z]>x: v=x; n=0
            o[t,z]=v
    return o
@njit(cache=False)
def esci(O,H,L,K,t,z,e,S,tipo):
    """dal giorno dopo l'ingresso. tipo 2 o 3: obiettivo in volte il rischio, 20 sedute; 0: stop seguito, 60 sedute"""
    T=len(O); u=e; h=0; ob=e+tipo*(e-S) if tipo>0 else 1e18; uno=e+(e-S); att=False
    for h in range(1,(20 if tipo>0 else 60)+1):
        if t+h>=T: break
        o,a,l,k=O[t+h,z],H[t+h,z],L[t+h,z],K[t+h,z]
        if not k==k: continue
        if o<=S: return o/e-1,h
        if l<=S: return S/e-1,h
        if a>=ob: return max(o,ob)/e-1,h
        u=k
        if tipo==0:
            if a>=uno: att=True
            if att:
                m=1e18
                for i in range(max(t+h-4,t),t+h+1):
                    if L[i,z]<m: m=L[i,z]
                if m>S: S=m
    return u/e-1,h
USC={'2 volte':2,'3 volte':3,'seguito':0}
def entrate(d,no,G,A,B):
    """tabella di tutte le entrate giornaliere, senza filtro sui temi: t, z, nome, prezzo, stop"""
    res,sup=livelli(d.h,d.l,d.k,d.A); rt=rotti(d.k,d.l,d.A,res); m50=d.m[50]; i0,i1=np.searchsorted(d.g,A),min(np.searchsorted(d.g,B,'right'),len(d.g)-1); E=[]
    with np.errstate(all='ignore'): su=(d.k>m50)&(m50>r.sh(m50,10))
    dentro=lambda t:(G[t-1]>0)&np.isfinite(d.o[t])&np.isfinite(d.k[t])&(d.G[t-1]>=5)
    for t in range(max(i0,2),i1):
        ok=dentro(t); a=d.A[t-1]; o,h,l,k=d.o[t],d.h[t],d.l[t],d.k[t]
        with np.errstate(all='ignore'):
            for nome,v,f in(('RET',rt[t-1],ok),('SUP',sup[t-1],ok&su[t-1])):
                e=np.fmin(o,v*(1+.1*a)); S=v*(1-.5*a); j=np.flatnonzero(f&(l<=v*(1+.1*a))&(1-S/e>=.3*a)); E+=[(t,z,nome,e[z],S[z],v[z]) for z in j]
            if t>=3:
                b=d.A[t-2]; ok1=dentro(t-1)&ok
                for nome,v,f in(('REC',rt[t-2],ok1),('SUC',sup[t-2],ok1&su[t-2])):
                    c=f&(d.l[t-1]<=v*(1+.1*b))&(d.k[t-1]>v)&(d.k[t-1]>=(d.h[t-1]+d.l[t-1])/2)&(o/v-1<=b); S=np.fmin(d.l[t-1],v)*.999; sd=np.clip(1-S/o,.3*b,1.5*b); j=np.flatnonzero(c&(o>S)); E+=[(t,z,nome,o[z],o[z]*(1-sd[z]),v[z]) for z in j]
    x=pd.DataFrame(E,columns='t z nome e S liv'.split()); x['colpito']=d.l[x.t,x.z]<=x.S; return x,res,sup
def simula(d,x,tipo,libero=True):
    """una operazione alla volta per titolo. x: t z e S, gia' ordinata"""
    lib={}; X=[]
    for t,z,e,S,c in zip(x.t,x.z,x.e,x.S,x.colpito):
        if libero and lib.get(z,-1)>=t: continue
        y=(S/e-1,0) if c else esci(d.o,d.h,d.l,d.k,t,z,e,S,tipo); lib[z]=t+y[1]
        X.append((d.g[t],z,t,e*d.G[t,z]/d.k[t,z],1-S/e,y[0],max(y[1],1),1.,float(r.MEZZO(d.med[t-1,z]))))
    return pd.DataFrame(X,columns='g z t e d lordo h res mezzo'.split())
def caso(d,x,P,n=4,seme=7):
    """per ogni entrata, un titolo dei primi n gruppi preso a caso un altro giorno, comprato in apertura con lo stesso stop in escursioni"""
    rg=np.random.default_rng(seme); ts=np.unique(x.t); X=[]
    for a in(((x.e-x.S)/x.e)/d.A[x.t-1,x.z]).to_numpy():
        t=int(rg.choice(ts)); z=np.flatnonzero((P[t-1]<=n)&(d.o[t]>0)&np.isfinite(d.k[t])&np.isfinite(d.A[t-1]))
        if len(z): z=int(rg.choice(z)); e=d.o[t,z]; X.append((t,z,e,e*(1-a*d.A[t-1,z])))
    x=pd.DataFrame(X,columns='t z e S'.split()).sort_values('t'); x['colpito']=d.l[x.t,x.z]<=x.S; return x
def spinta(d,P,f,A,B):
    """quanto rendono i titoli dei gruppi in testa nelle 5 e 21 sedute dopo, sopra la media di tutti"""
    i0,i1=np.searchsorted(d.g,A),np.searchsorted(d.g,B,'right')-22; o={}
    for h in(5,21):
        q={n:[] for n in('1','2','3','4','ultimi 4','forti fuori')}
        for t in range(i0,i1,h):
            y=d.k[t+h]/d.k[t]-1; b=(P[t]<999)&np.isfinite(y); u=P[t][b].max(); m=y[b].mean()
            for n,c in(('1',P[t]<=1),('2',P[t]<=2),('3',P[t]<=3),('4',P[t]<=4),('ultimi 4',P[t]>u-4),('forti fuori',(P[t]>4)&(f[t]>=80))): q[n].append(y[b&c].mean()-m)
        o[h]={n:dict(bp=round(np.nanmean(v)*1e4),t=round(float(np.nanmean(v)/np.nanstd(v)*len(v)**.5),2)) for n,v in q.items()}
    return o
def prove(d,no,A,B,meta,su,stampa=print,barre=None):
    G=gruppi(d,no,A,B); P,f=posti(d,G); stampa('gruppi',int(np.median([len(np.unique(G[t][G[t]>0])) for t in range(len(d.g)-300,len(d.g)-1,20)])),'spinta',spinta(d,P,f,A,B)); x,res,sup=entrate(d,no,G,A,B)
    if barre is not None: x=pd.concat([x,minuti5(d,G,P,f,res,sup,A,B,barre,stampa)])
    x=x.sort_values(['t','z']).reset_index(drop=True); p=P[x.t-1,x.z]; w=f[x.t-1,x.z]
    for nome in('ROT','RET','REC','SUP','SUC','R5','S5'):
        n_=(x.nome==nome).to_numpy()
        if not n_.any(): continue
        for u,tipo in USC.items():
            for n in(1,2,3,4): su(f'{nome} primi {n}, {u}',simula(d,x[n_&(p<=n)],tipo))
            nome in('ROT','R5','S5') or su(f'{nome} tutti, {u}',simula(d,x[n_&(p<999)],tipo)); su(f'{nome} forti fuori, {u}',simula(d,x[n_&(p>4)&(p<999)&(w>=80)],tipo)); su(f'{nome} a caso nei primi 4, {u}',simula(d,caso(d,x[n_&(p<=4)],P),tipo,False))
def minuti5(d,G,P,f,res,sup,A,B,barre,stampa):
    """entrate in giornata sui primi 4 gruppi e su un campione di titoli forti fuori"""
    i0,i1=np.searchsorted(d.g,A),min(np.searchsorted(d.g,B,'right'),len(d.g)-1); rg=np.random.default_rng(3); E=[]; m50=d.m[50]; n5=78; cas=0
    with np.errstate(all='ignore'): sal=(d.k>m50)&(m50>r.sh(m50,10))
    for t in range(i0,i1):
        a=d.A[t-1]
        with np.errstate(all='ignore'): cr=(d.h[t]>res[t-1])&(d.o[t]<=res[t-1]*(1+.5*a)); cs=(d.l[t]<=sup[t-1]*(1+.1*a))&sal[t-1]&(d.o[t]>sup[t-1]*(1-.5*a))
        c=(cr|cs)&(G[t-1]>0)&(d.G[t-1]>=5); z=np.flatnonzero(c&(P[t-1]<=4)); w=np.flatnonzero(c&(P[t-1]>4)&(f[t-1]>=80)); w=rg.permutation(w)[:max(len(z),8)]; z=np.r_[z,w]
        if not len(z): continue
        z=z[:100]; X=barre(d.g[t],[str(s) for s in d.s[z]]); cas+=len(z)
        for i,q in enumerate(z):
            m=X[:,:,i]*(d.k[t,q]/d.G[t,q])
            if np.isfinite(m[3]).sum()<100: continue
            Y=m[:4,:n5*5].reshape(4,n5,5)
            with np.errstate(all='ignore'):
                import warnings; warnings.simplefilter('ignore'); H,L=np.nanmax(Y[1],1),np.nanmin(Y[2],1); K=pd.DataFrame(Y[3]).ffill(axis=1).to_numpy()[:,-1]
            if abs(np.log(np.nanmean(K)/d.k[t,q]))>.35: continue
            for nome,ok,v in(('R5',cr[q],res[t-1,q]),('S5',cs[q],sup[t-1,q])):
                if not ok: continue
                if nome=='R5':                              # la rottura semplice, al minuto
                    y=np.flatnonzero(m[1]>v)
                    if len(y):
                        j=int(y[0]); e=max(float(m[0,j]),v); S=v*(1-.5*a[q])
                        if e/v-1<=.5*a[q] and j<385: E.append((t,q,'ROT',e,S,v,bool(np.nanmin(np.r_[m[2,j+1:],1e18])<=S)))
                stato=0 if nome=='R5' else 1; lo=1e18
                for b in range(1,n5-3):
                    if not K[b]==K[b]: continue
                    if stato==0:
                        if K[b]>v: stato=1
                        continue
                    if L[b]<=v*(1+.1*a[q]): stato=2
                    if stato==2:
                        lo=min(lo,L[b])
                        if K[b]<v*(1-.5*a[q]): break
                        if K[b]>H[b-1] and K[b]>v:
                            j=(b+1)*5; o=m[0,j:]; o=o[np.isfinite(o)]
                            if not len(o): break
                            e=float(o[0]); S=min(np.nanmin(L[:b+1]) if nome=='S5' else lo,e*(1-.25*a[q]))*.9995; dopo=m[2,j:]
                            E.append((t,q,nome,e,S,v,bool(np.nanmin(dopo)<=S))); break
        if t%100==0: stampa(d.g[t],len(E),cas)
    x=pd.DataFrame(E,columns='t z nome e S liv colpito'.split()); return x
