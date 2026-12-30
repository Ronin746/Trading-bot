"""Motore comune: operazioni con ingresso alla barra dopo il segnale, stop, uscita; al massimo mp posizioni, rischio fisso fino allo stop."""
import numpy as np, pandas as pd
class Mercato:
    def __init__(s,O,H,L,C,ore,costo,fin,finegiorno,giorno):
        s.O,s.H,s.L,s.C=O,H,L,C; s.T,s.N=C.shape; s.ore=pd.DatetimeIndex(ore); s.costo=np.where(np.isfinite(costo),costo,np.nanmedian(costo,0)); s.fin=fin  # costo per lato (frazione, per ora), fin per barra tenuta
        s.fine=finegiorno; s.giorno=giorno; s.F=pd.DataFrame(C).ffill().to_numpy()
    def gira(s,seg,stopd,maxh=10**9,esci=None,scia=None,mult=1.,prio=None,mp=8,rischio=.0075,tetto=1.5,intraday=False):
        O,H,L,C,T=s.O,s.H,s.L,s.C,s.T; c=s.costo*mult; pos={}; ops=[]; cassa=0.; E=np.ones(T); ev={int(t):np.flatnonzero(seg[t]) for t in np.flatnonzero((seg!=0).any(1))}; vuoto=np.empty(0,int)
        for t in range(1,T):
            if pos:
                for j in list(pos):
                    p=pos[j]; k=p['s']; o=O[t,j]; px=None
                    if np.isnan(o): continue
                    if k*(o-p['st'])<=0 or p['via']: px=o
                    elif (L[t,j]<=p['st']) if k>0 else (H[t,j]>=p['st']): px=p['st']
                    else:
                        p['u']=C[t,j]; p['n']+=1
                        if p['n']>=maxh or (intraday and s.fine[t]): px=C[t,j]
                        else:
                            if esci is not None and (esci[0] if k>0 else esci[1])[t,j]: p['via']=True
                            if scia is not None and np.isfinite(scia[t,j]): p['m']=max(p['m'],H[t,j]) if k>0 else min(p['m'],L[t,j]); n=p['m']*(1-k*scia[t,j]); p['st']=max(p['st'],n) if k>0 else min(p['st'],n)
                    if px is not None: g=k*(px/p['e']-1)-p['c']-c[t,j]-s.fin*p['n']*mult; cassa+=p['q']*g; ops.append((p['t'],t,j,k,g,g/p['d'])); del pos[j]
            val=1+cassa+sum(p['q']*p['s']*(p['u']/p['e']-1) for p in pos.values())
            if val<=.05: E[t:]=.05; break
            J=ev.get(t-1,vuoto)
            if len(J):
                if prio is not None: J=J[np.argsort(-np.nan_to_num(prio[t-1,J],nan=-9e9))]
                for j in J:
                    if len(pos)>=mp: break
                    d=stopd[t-1,j]; o=O[t,j]
                    if j in pos or not np.isfinite(o) or not np.isfinite(d) or d<=0 or (intraday and s.fine[t-1]): continue
                    d=max(d,.0008); k=int(seg[t-1,j]); q=val*min(rischio/d,tetto); st=o*(1-k*d); p=dict(s=k,e=o,d=d,q=q,st=st,u=C[t,j],n=1,t=t,m=o,c=c[t,j],via=False)
                    if (L[t,j]<=st) if k>0 else (H[t,j]>=st): g=-d-2*p['c']; cassa+=q*g; ops.append((t,t,j,k,g,g/d))
                    elif maxh<=1 or (intraday and s.fine[t]): g=k*(C[t,j]/o-1)-2*p['c']; cassa+=q*g; ops.append((t,t,j,k,g,g/d))
                    else: pos[j]=p
                val=1+cassa+sum(p['q']*p['s']*(p['u']/p['e']-1) for p in pos.values())
            E[t]=val
        return E,np.array(ops).reshape(-1,6)
    def riga(s,nome,E,ops,taglio,bench=None):
        o=dict(regola=nome,n=len(ops))
        if len(ops)<30: return o
        d=pd.Series(E).groupby(s.giorno).last(); r=d.pct_change().fillna(0); x0=np.flatnonzero(r.to_numpy())[0]; r=r.iloc[x0:]; X=np.ones((len(r),1))
        if bench is not None: b=pd.Series(s.F[:,bench]).groupby(s.giorno).last().pct_change().fillna(0).iloc[x0:].to_numpy(); X=np.column_stack([X,b])
        g0=np.asarray(s.giorno)[ops[:,0].astype(int)]; o|=dict(vinti=round(100*(ops[:,4]>0).mean(),1),barre=round(float((ops[:,1]-ops[:,0]).mean()),1),al_mese=round(len(ops)/len(r)*21,1),calo=round(100*float((d/d.cummax()-1).min()),1),sharpe=round(float(r.mean()/r.std()*252**.5),2))
        for z,m,k in(('',r.index>=0,g0>=0),('_1',r.index<taglio,g0<taglio),('_2',r.index>=taglio,g0>=taglio)):
            y=r[m].to_numpy(); q=ops[k]
            if len(y)<40 or y.std()==0 or not len(q): continue
            _,t=tnw(y,X[m]); o|={'R'+z:round(float(q[:,5].mean()),3),'bp'+z:round(float(q[:,4].mean()*1e4),1),'anno'+z:round(100*float((1+y).prod()**(252/len(y))-1),1),'t'+z:round(float(t),2)}
        return o
    def acaso(s,k,seme,giorno_barre):
        g=np.random.default_rng(seme); a=k['seg']; out=np.zeros_like(a)
        for t in np.flatnonzero((a!=0).any(1)):
            t2=t+int(g.integers(-20,21))*giorno_barre
            if not 0<=t2<s.T-1: continue
            v=a[t][a[t]!=0]; U=np.flatnonzero(np.isfinite(s.C[t2])); j=g.permutation(U)[:len(v)]; out[t2,j]=v[:len(j)]*g.choice([-1,1],len(j)) if (a<0).any() else v[:len(j)]
        return k|dict(seg=out,prio=None)
    def esame(s,regole,taglio,giorno_barre,bench=None,soglia=3.4,stampa=print):
        import json; fuori=[]
        for n,k in regole.items():
            a=s.riga(n,*s.gira(**k),taglio,bench); b=s.riga(n,*s.gira(**k,mult=2.),taglio,bench); c=[s.riga(n,*s.gira(**s.acaso(k,z,giorno_barre)),taglio,bench) for z in(1,2,3)]
            a|=dict(anno_costi_doppi=b.get('anno'),anno_a_caso=float(np.median([x.get('anno',0) for x in c])),R_a_caso=float(np.median([x.get('R',0) for x in c]))); f=lambda q:a.get(q) if a.get(q) is not None else -1
            a['passa']=bool(a['n']>=200 and min(f('anno_1'),f('anno_2'),f('R_1'),f('R_2'),f('anno_costi_doppi'))>0 and f('t')>=soglia and f('anno')>a['anno_a_caso']); a={x:(v.item() if hasattr(v,'item') else v) for x,v in a.items()}; fuori.append(a); stampa(json.dumps(a,ensure_ascii=False),flush=True)
        return fuori
def tnw(y,X,k=7):
    b=np.linalg.lstsq(X,y,rcond=None)[0]; e=y-X@b; Z=X*e[:,None]; S=Z.T@Z
    for l in range(1,k+1): G=Z[l:].T@Z[:-l]; S+=(1-l/(k+1))*(G+G.T)
    A=np.linalg.inv(X.T@X); return b,b[0]/np.sqrt((A@S@A)[0,0])
