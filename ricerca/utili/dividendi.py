"""Corsa al dividendo: compra prima dello stacco previsto, vende prima dello stacco vero; al contrario dopo. Regole in REGOLE.md."""
import json, numpy as np, pandas as pd, utili as u, rotture as r
COL=u.COL
def stacchi(d):
    with np.errstate(all='ignore'): f=d.G/d.k; f=pd.DataFrame(f).ffill().to_numpy(); q=np.ones_like(f); q[1:]=f[1:]/f[:-1]
    y=np.where((q<.9992)&(q>.93),1-q,0.); y[:, :]=np.nan_to_num(y); return y
def date(d,y):
    """per ogni titolo: (seduta prevista, seduta vera o -1, dividendo di un anno prima)"""
    T,N=y.shape; O=[]
    for z in range(N):
        e=np.flatnonzero(y[:,z]>0)
        for i,x in enumerate(e):
            p=x+252
            if p>=T: break
            pr=e[(e<=p-21)&(e>p-21-270)]              # quello che si sa 21 sedute prima
            if len(pr) not in(4,5): continue
            v=e[np.abs(e-p)<=15]; v=int(v[np.argmin(np.abs(v-p))]) if len(v) else -1; O.append((z,p,v,y[pr[-1],z]))
    return O
def op(m,O,modo,gg=10,minimo=.005,dv=2e7,coperto=True,sposta=0):
    d=m.d; T=len(d.g); R=[]
    for z,p,v,q in O:
        if q<minimo: continue
        if modo=='prima':
            a=p-gg+sposta; fine=(v-1 if 0<=v<=p+5 else p+5)+sposta; lato=1
        else:
            if v<0: continue
            a=v+sposta; fine=v+gg+sposta; lato=-1
        if a<m.i0 or fine>=min(m.i1,T) or fine<=a: continue
        A=d.A[a,z]; e=d.k[a,z]
        if not(np.isfinite(e) and d.G[a,z]>=5 and d.med[a,z]>=dv and A>0): continue
        ds=3*A; st=e*(1-lato*ds); f=None; ult=e
        for j in range(a+1,fine+1):
            k=d.k[j,z]
            if not np.isfinite(k): break
            o=d.o[j,z]
            if lato*(o-st)<=0: f=o; break
            if lato*((d.l[j,z] if lato>0 else d.h[j,z])-st)<=0: f=st; break
            ult=k
        f=ult if f is None else f; L=lato*(f/e-1)-(lato*(m.ks[j]/m.ks[a]-1)+.0002 if coperto else 0); R.append((d.g[a],z,a,d.G[a,z],ds,L,max(j-a,1),1.,float(r.MEZZO(d.med[a,z]))))
    return pd.DataFrame(R,columns=COL)
def prove(d,no,da='2016-04-01',a='2021-12-31',meta='2019-01'):
    m=u.M(d,np.zeros(d.k.shape,bool),no,da,a); O=[x for x in date(d,stacchi(d)) if not no[x[0]]]; print('stacchi previsti',len(O),'arrivati',sum(x[2]>=0 for x in O),flush=True); R=[]
    def su(n,modo,**k):
        x=op(m,O,modo,**k)
        if len(x)<20: R.append(dict(regola=n,n=len(x))); return
        y=r.misura(d,x,prestito=.005 if modo=='dopo' else 0.); q=r.riga(y,n,mezzo=meta); g=y.groupby(y.g.str[:7]).netto.mean(); q['t_mesi']=round(g.mean()/g.std()*len(g)**.5,2); q['anno']={k_:[len(v),round(v.netto.mean()*1e4)] for k_,v in y.groupby(y.g.str[:4])}; R.append(q); print(json.dumps(q),flush=True)
    for modo,V in(('prima','V1 prima dello stacco'),('dopo','V2 dopo lo stacco')):
        su(V+', coperto',modo); su(V,modo,coperto=False); su(V[:2]+' 5 sedute',modo,gg=5); su(V[:2]+' 20 sedute',modo,gg=20); su(V[:2]+' dividendo oltre 1%',modo,minimo=.01); su(V[:2]+' oltre 100 milioni',modo,dv=1e8); su(V[:2]+' a caso (30 sedute dopo)',modo,sposta=30)
    return R
