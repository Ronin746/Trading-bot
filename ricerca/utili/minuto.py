"""Depositi 8-K letti al minuto. Regole in REGOLE.md, parte F"""
import gzip, json, os; import numpy as np, pandas as pd; import utili as u, rotture as r
from depositi import buoni
def prove(d,E,J,no,minuti,da='2016-04-01',a='2021-12-31',meta='2019-01',dire=print):
    m=u.M(d,E,no,da,a); T,N=d.k.shape; g=np.array(d.g); ix={s:i for i,s in enumerate(d.s)}; Q=json.load(gzip.open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'date_notizie.json.gz'))); V={}
    for c in buoni(d,J,E):
        for x in Q.get(str(c['cik']),[]):
            if not '09:35'<=x[11:16]<='15:00': continue
            t=int(np.searchsorted(g,x[:10]))
            if not m.i0<=t<min(m.i1,T-1) or g[t]!=x[:10]: continue
            for s in c['simboli']:
                z=ix.get(s)
                if z is not None and m.U[t,z] and m.dv[t,z]>=1e7: q=int(x[11:13])*60+int(x[14:16])-570; V.setdefault(t,{}); V[t][z]=min(q,V[t].get(z,999)); break
    dire('sedute',len(V),'depositi',sum(map(len,V.values())),flush=True); X={}
    P={'F1':{},'F2 reazione 0,5':dict(re=.5),'F3 in 2 minuti':dict(n=2),'F4 in 15 minuti':dict(n=15),'F5 fuori dopo 60 minuti':dict(tiene=60),'F6 fino alla chiusura dopo':dict(notte=True),'F7 contro':dict(contro=True),'F8 solo in su':dict(su=True),'F9 oltre 50 milioni':dict(dv=5e7),'F1 altro momento (confronto)':dict(altro=True)}
    def op(t,z,q0,o,h,l,c,v,re=.25,n=5,tiene=None,notte=False,contro=False,su=False,dv=1e7,altro=False):
        A=m.A[t,z]; M=len(c)
        if m.dv[t,z]<dv: return
        def vale(q):
            if q<5 or q+n>=M-20 or not c[q-1]>0: return None
            x=c[q+n-1]/c[q-1]-1; return x if abs(x)>=re*A and v[q:q+n].sum()>=3*n*max(v[:q].mean(),1) else None
        if altro:
            k=[q for q in range(10,330) if abs(q-q0)>=30 and vale(q) is not None]
            if not k: return
            q0=k[np.random.default_rng(t*7+z).integers(len(k))]
        x=vale(q0)
        if x is None or (su and x<0): return
        s=np.sign(x)*(-1 if contro else 1); i=q0+n; e=o[i]; p=c[q0-1]; st=e*(1-s*abs(x)) if contro else p; ds=s*(e-st)/e
        if not ds>=.1*A: return
        fine=min(i+tiene,M-6) if tiene else M-6; f=None
        for j in range(i,fine+1):
            if s*((l[j] if s>0 else h[j])-st)<=0: f=min(st,o[j]) if s>0 else max(st,o[j]); f=st if j==i else f; break
        gio=1
        if f is None:
            f=c[fine]
            if notte and np.isfinite(d.k[t+1,z]):
                y=c[-1]/d.k[t,z]; o1,h1,l1,k1=[w[t+1,z]*y for w in(d.o,d.h,d.l,d.k)]; f=o1 if s*(o1-st)<=0 else st if s*((l1 if s>0 else h1)-st)<=0 else k1; gio=2
        return (g[t],z,t,e if e>0 else np.nan,ds,s*(f/e-1),gio,1.,2*float(r.MEZZO(m.dv[t,z])),s)
    for n_,t in enumerate(sorted(V)):
        z=sorted(V[t])
        try: B=minuti(g[t],[str(d.s[i]) for i in z])
        except Exception as e: dire('salta',g[t],type(e).__name__,flush=True); continue
        for w,i in enumerate(z):
            o,h,l,c,v=B[:,:,w]; c=pd.Series(c).ffill().to_numpy(); o,h,l=[np.where(np.isfinite(y),y,c) for y in(o,h,l)]; v=np.nan_to_num(v)
            if np.isnan(c).sum()>5: continue
            for k,p in P.items():
                q=op(t,i,V[t][i],o,h,l,c,v,**p)
                if q: X.setdefault(k,[]).append(q)
        if n_%200==0: dire(g[t],{k[:2]:len(y) for k,y in X.items()},flush=True)
    R=[]
    for k in P:
        x=pd.DataFrame(X.get(k,[]),columns=u.COL+['lato'])
        if len(x)<20: R.append(dict(regola=k,n=len(x))); continue
        y=r.misura(d,x); w=r.riga(y,k,mezzo=meta); w['anno']={q:[len(b),round(b.R.mean(),2)] for q,b in y.groupby(y.g.str[:4])}; w['su']=[int((y.lato>0).sum()),round(float(y.R[y.lato>0].mean()),3)]; w['distanza']=round(float(y.d.mean()*1e4)); R.append(w); dire(json.dumps(w),flush=True)
    return R
