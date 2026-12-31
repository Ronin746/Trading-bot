"""Coppie di mercati legati, 2004-20. Regole in COPPIE_LEGATE.md"""
import sys, json; import numpy as np, pandas as pd
CP=[x.split('-') for x in 'SPY-QQQ SPY-IWM SPY-EFA EFA-EEM IWD-IWF EWG-EWQ EWU-EWG EWI-EWP EWA-EWC EWH-FXI EWY-EWT EWJ-EFA GLD-SLV GLD-GDX XLE-USO IEF-TLT LQD-IEF HYG-SPY FXA-FXC FXE-FXF FXE-FXB XLF-KRE'.split()]
def coppia(a,b,tipo='V1',soglia=2.,w=60,stop=True,veloce=False,can=(60,20),rng=None):
    x=pd.concat([a,b],axis=1).dropna(); p=np.log(x.to_numpy()); r=np.diff(p,axis=0,prepend=p[:1]); T=len(p); R=[]; g=x.index; lib=0
    ra,rb=pd.Series(r[:,0]),pd.Series(r[:,1]); beta=(ra.rolling(252).cov(rb)/rb.rolling(252).var()).to_numpy()
    for t in range(262,T-2):
        if t<lib or g[t]<pd.Timestamp('2004-01-02'): continue
        B=beta[t]; s=p[t-251:t+1,0]-B*p[t-251:t+1,1]; q=s[-w:]; z=(s[-1]-q.mean())/q.std(); sd=np.diff(s[-61:]).std()
        if tipo=='V1':
            if not abs(z)>soglia: continue
            l=-np.sign(z)
            if veloce:
                y=s-s.mean(); k=(y[:-1]*np.diff(s)).sum()/(y[:-1]**2).sum()
                if not k<0 or np.log(2)/-np.log(max(1+k,1e-6))>20: continue
        else:
            u=s[-can[0]-1:-1]
            if s[-1]>u.max(): l=1
            elif s[-1]<u.min(): l=-1
            else: continue
        if rng is not None: l=rng.choice([-1,1])
        e=p[t+1,0]-B*p[t+1,1]; R1=4*sd; j=t+1
        while j<T-1:
            j+=1; n=p[j,0]-B*p[j,1]; f=l*(n-e)
            if stop and f<=-R1: break
            S=p[max(0,j-251):j+1,0]-B*p[max(0,j-251):j+1,1]
            if tipo=='V1':
                v=S[-w:]
                if abs((v[-1]-v.mean())/v.std())<.5 or j-t-1>=40: break
            else:
                v=S[-can[1]-1:-1]
                if (l>0 and S[-1]<v.min()) or (l<0 and S[-1]>v.max()): break
        j2=min(j+(0 if stop and f<=-R1 else 1),T-1); f=l*(p[j2,0]-B*p[j2,1]-e); R.append((g[t+1],f,f-.0008,(f-.0008)/R1,j2-t-1)); lib=j2
    return pd.DataFrame(R,columns='g lordo netto R h'.split())
def conta(x,n):
    m=x.groupby(x.g.dt.strftime('%Y-%m')).R.sum(); m=m.reindex([str(k) for k in pd.period_range('2004-02','2020-12',freq='M')],fill_value=0); A=x.g<'2012-07-01'
    return dict(regola=n,n=len(x),vinte=round((x.R>0).mean()*100),R=round(x.R.mean(),3),A=round(x.R[A].mean(),3),B=round(x.R[~A].mean(),3),lordo=round(x.lordo.mean()*1e4,1),netto=round(x.netto.mean()*1e4,1),giorni=round(x.h.mean()),t=round(m.mean()/m.std()*len(m)**.5,2))
if __name__=='__main__':
    D=pd.read_pickle(sys.argv[1])['Adj Close']; D=D[D.index<'2021']; V={'V1 rientro':{},'V1 soglia 2,5':dict(soglia=2.5),'V1 media 20':dict(w=20),'V1 media 120':dict(w=120),'V1 senza stop':dict(stop=False),'V1 solo veloci':dict(veloce=True),'V2 tendenza 60/20':dict(tipo='V2'),'V2 120/40':dict(tipo='V2',can=(120,40)),'a caso':dict(rng=np.random.default_rng(1))}
    for n,k in V.items():
        X={'-'.join(c):coppia(D[c[0]],D[c[1]],**k) for c in CP if c[0] in D and c[1] in D}; print(json.dumps(conta(pd.concat(X.values()),n)),flush=True); print('   ',{c:round(float(x.R.mean()),2) for c,x in X.items() if len(x)>5},flush=True)
