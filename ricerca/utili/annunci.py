"""Operazioni attorno alla data attesa dei risultati. Regole in REGOLE.md, parte C"""
import gzip, json, os; import numpy as np, pandas as pd; import utili as u, rotture as r
def attese(E,T):
    """per ogni titolo: (seduta attesa, reazione vera o T, indici dei risultati gia' visti)"""
    o={}
    for z in np.flatnonzero(E.sum(0)>=4):
        P=np.flatnonzero(E[:,z]); L=[]
        for i in range(3,len(P)):
            a=P[i-3]+252
            if 40<=a-P[i]<=85 and 160<=P[i]-P[i-3]<=215: L.append((a,P[i+1] if i+1<len(P) else T+99,P[max(0,i-7):i+1]))
        if L: o[z]=L
    return o
def stagione(d,J,E):
    """posto medio (0-1) dell'utile del trimestre atteso tra i quattro dell'anno, dagli utili gia' pubblicati: {(z,seduta dell'ultimo risultato): posto}"""
    B=json.load(gzip.open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'bilanci.json.gz'))); ix={s:i for i,s in enumerate(d.s)}; g=np.array(d.g); o={}
    for c in J:
        q=B.get(str(c['cik']),{}).get('q',{}); fi=sorted(q); D=[pd.Timestamp(x) for x in fi]
        if len(fi)<12: continue
        for s in c['simboli']:
            z=ix.get(s)
            if z is None: continue
            for p in np.flatnonzero(E[:,z]):
                h=pd.Timestamp(str(g[p])); n=sum((h-x).days>=10 for x in D)          # trimestri gia' pubblicati quel giorno
                if n<12 or (h-D[n-1]).days>100: continue
                v=[]
                for a in range(5):                                              # anni completi all'indietro; il trimestre atteso e' quello dopo l'ultimo, cioe' il primo di ogni gruppo di quattro
                    w=[q[fi[k]] for k in range(n-4-4*a,n-4*a) if k>=0]
                    if len(w)==4: v.append((np.argsort(np.argsort(w))[0])/3)
                if len(v)>=3: o[z,p]=float(np.mean(v))
    return o
def prove(d,E,J,no,da='2016-04-01',a='2021-12-31',meta='2019-07'):
    m=u.M(d,E,no,da,a); T,N=d.k.shape; R=[]; AT=attese(E,T); ST=stagione(d,J,E); print('titoli con data attesa',len(AT),'attese',sum(map(len,AT.values())),'stagioni',len(ST),flush=True)
    sc=[b-a_ for L in AT.values() for a_,b,_ in L if b<T]; print('vera meno attesa: decili',np.percentile(sc,[5,10,25,50,75,90,95]).tolist(),flush=True)
    base=(np.nan_to_num(m.dv)>=5e6)&m.U
    with np.errstate(all='ignore'): vv=d.V/r.sh(d.vm)
    def op(z,t0,fine,lato,t):
        """entra all'apertura di t0, esce alla chiusura di `fine`"""
        if t0>=T-1 or fine<t0: return None
        e=d.o[t0,z]; A=m.A[t,z]
        if not np.isfinite(e) or not A>0: return None
        ds=3*A; st=e*(1-lato*ds); ult=e; f=None
        for j in range(t0,min(fine,T-1)+1):
            o,h,l,k=d.o[j,z],d.h[j,z],d.l[j,z],d.k[j,z]
            if not np.isfinite(k): continue
            if j>t0 and lato*(o-st)<=0: f=o; break
            if lato*((l if lato>0 else h)-st)<=0: f=st; break
            ult=k
        f=ult if f is None else f; return (d.g[t0],z,t0,d.G[t0,z],ds,lato*(f/e-1)-lato*(m.ks[j]/m.os[t0]-1)-.0002,max(j-t0,1),1.,float(r.MEZZO(m.dv[t,z])),lato)
    def su(n,Q,lato):
        x=pd.DataFrame([q for q in Q if q],columns=u.COL+['lato'])
        if len(x)<20: R.append(dict(regola=n,n=len(x))); print(n,len(x),flush=True); return
        y=r.misura(d,x,prestito=.05 if lato<0 else 0.); w=r.riga(y,n,mezzo=meta); w['anno']={k:[len(v),round(v.R.mean(),2)] for k,v in y.groupby(y.g.str[:4])}; w['sedute']=int(y.g.nunique()); R.append(w if (w.get('t') or 0)<2.5 else {**w,'serie':u.serie(m,y,lato,True)}); print(json.dumps(w),flush=True)
    C=[(z,a_,b,P) for z,L in AT.items() for a_,b,P in L if m.i0<=a_-4<m.i1]; e=lambda c,k: c[1]+k-1        # sera prima della seduta attesa+k
    pre=[c for c in C if c[1]-3<c[2] and e(c,-3)<T and base[e(c,-3),c[0]]]; fa=lambda S,l=1,vig=0: [op(z,a_-3,min(b-vig,a_+7),l,a_-4) for z,a_,b,P in S]
    su('C1 prima dei risultati',fa(pre),1); su('C2 venduto la sera prima',fa(pre,1,1),1)
    vol=lambda c: np.nanmean(vv[c[3],c[0]]); G={}
    for c in pre: G.setdefault(c[1],[]).append(c)
    su('C3 i 5 col volume piu alto',fa([c for g in G.values() for c in sorted(g,key=lambda c:-np.nan_to_num(vol(c)))[:5]]),1)
    su('C4 reazioni passate buone',fa([c for c in pre if np.nanmean(m.ecc[c[3][-4:],c[0]])>.5]),1); su('C5 oltre 50 milioni',fa([c for c in pre if m.dv[e(c,-3),c[0]]>=5e7]),1)
    rit=lambda k,dv=5e6: [(z,a_,b,P) for z,a_,b,P in C if b>a_+k and a_+k+1<min(T-1,m.i1) and base[a_+k,z] and m.dv[a_+k,z]>=dv]; fr=lambda S,k: [op(z,a_+k+1,min(b,a_+k+21),-1,a_+k) for z,a_,b,P in S]
    su('C6 in ritardo di 5, corto',fr(rit(5),5),-1); su('C7 in ritardo di 10, corto',fr(rit(10),10),-1); su('C8 in ritardo, oltre 50 milioni, corto',fr(rit(5,5e7),5),-1)
    V=[(ST[c[0],c[3][-1]],c) for c in pre if (c[0],c[3][-1]) in ST]
    if len(V)>100:
        x=[v for v,_ in V]; hi,lo=np.percentile(x,[80,20]); su('C9 stagione migliore',fa([c for v,c in V if v>=hi]),1); su('C10 stagione peggiore, corto',fa([c for v,c in V if v<=lo],-1),-1)
    g=np.random.default_rng(3); no_=lambda t: g.permutation(np.flatnonzero(base[t]&~E[max(0,t-5):t+15].any(0)))
    def caso(S,k,l,n):
        Q=[]; H={}
        for z,a_,b,P in S: H.setdefault(a_+k,[]).append(min(b,a_+n)-a_)
        for t,h in H.items():
            w=no_(t-1)
            Q+=[op(z,t,t-k+x,l,t-1) for z,x in zip(w,h)]
        return Q
    su('C1 a caso (confronto)',caso(pre,-3,1,7),1); su('C6 a caso, corto (confronto)',caso(rit(5),6,-1,26),-1)
    def asta(S,chiusura=False):
        Q=[]
        for t,z in S:
            e,A=d.k[t-1,z],m.A[t-1,z]; f=d.k[t,z] if chiusura else d.o[t,z]
            if np.isfinite(e) and np.isfinite(f) and A>0: Q.append((d.g[t],z,t,d.G[t-1,z],3*A,f/e-1-((m.ks[t] if chiusura else m.os[t])/m.ks[t-1]-1)-.0002,1,1.,.0001,1))
        return Q
    X=[(t,z) for t,z in zip(*np.nonzero(E)) if m.i0<=t<m.i1 and base[t-1,z] and E[:t,z].sum()>=4]; su('C11 vigilia-apertura',asta(X),1); su('C12 vigilia-chiusura',asta(X,True),1); su('C13 vigilia-apertura, oltre 50 milioni',asta([(t,z) for t,z in X if m.dv[t-1,z]>=5e7]),1)
    G={}
    for t,z in X: G.setdefault(t,[]).append((-np.nan_to_num(np.nanmean(vv[np.flatnonzero(E[:t,z])[-8:],z])),z))
    su('C14 le 10 col volume piu alto',asta([(t,z) for t,v in G.items() for _,z in sorted(v)[:10]]),1); su('C15 scesi nelle 20 sedute prima',asta([(t,z) for t,z in X if d.k[t-1,z]/d.k[t-21,z]-1<m.ks[t-1]/m.ks[t-21]-1]),1)
    su('C11 a caso (confronto)',asta([(t,z) for t,v in G.items() for z in no_(t-1)[:len(v)]]),1); return R
