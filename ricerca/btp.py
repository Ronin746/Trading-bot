"""BTP contro Bund. Regole in BTP.md"""
import sys, json; import numpy as np, pandas as pd
def prepara(A,B):
    x=pd.concat([A,B],axis=1).dropna(); x=x[(x.pct_change().abs()<.08).all(axis=1)]; r=np.log(x).diff().fillna(0); v=r.rolling(120).std(); q=(v.iloc[:,0]/v.iloc[:,1]).clip(.3,2).shift(1); s=(r.iloc[:,0]-q*r.iloc[:,1]); return s[q.notna()]
def aste(g):
    o=[]; G=pd.DatetimeIndex(g)
    for m in pd.date_range(G[0],G[-1],freq='MS'):
        for reg,salta in((m+pd.Timedelta(days=14),m.month in(8,12)),(m+pd.offsets.MonthBegin(1),False)):
            if salta: continue
            while reg.weekday()>4 or (reg.month==1 and reg.day==1): reg+=pd.Timedelta(days=1)
            a=reg-pd.offsets.BDay(2); i=G.searchsorted(a)
            if i<len(G)-8 and (G[i]-a).days<=1 and i>10: o.append(i)
    return o
def righe(s,meta):
    g=s.index; c=s.cumsum().to_numpy(); sd=s.rolling(60).std().to_numpy(); T=len(c); Q=aste(g); rg=np.random.default_rng(0); R=[]
    op=lambda a,b,l: (g[a],l*(c[b]-c[a])) if 0<a<b<T and np.isfinite(sd[a]) else None
    V={'B1 contro prima dell asta':[op(i-4,i-1,-1) for i in Q],'B2 a favore dopo l asta':[op(i,i+5,1) for i in Q]}; V['B3 tutte e due']=V['B1 contro prima dell asta']+V['B2 a favore dopo l asta']
    X=[]; p=0; C=pd.Series(c); hi,lo=C.rolling(60).max().shift(1).to_numpy(),C.rolling(60).min().shift(1).to_numpy(); h2,l2=C.rolling(20).max().shift(1).to_numpy(),C.rolling(20).min().shift(1).to_numpy(); M=C.rolling(100).mean().to_numpy(); t=101
    while t<T-2:
        l=1 if c[t]>hi[t] else -1 if c[t]<lo[t] else 0
        if not l: t+=1; continue
        e=t+1; j=e+1
        while j<T-1 and not((l>0 and c[j]<l2[j]) or (l<0 and c[j]>h2[j]) or l*(c[j]-c[e])<-4*sd[e]): j+=1
        X.append(op(e,min(j+1,T-1),l)); t=j+1
    V['B4 tendenza']=X; X=[]; t=101
    while t<T-2:
        if not c[t]>M[t]: t+=1; continue
        e=t+1; j=e+1
        while j<T-1 and c[j]>M[j]: j+=1
        X.append(op(e,min(j+1,T-1),1)); t=j+1
    V['B5 sopra la media a 100']=X; X=[]; t=70
    while t<T-12:
        if c[t]-c[t-5]<-3*sd[t-5]*5**.5: X.append((t+1,t+11)); t+=11
        else: t+=1
    V['B6 dopo una caduta, a favore']=[op(a,b,1) for a,b in X]; V['B7 dopo una caduta, contro']=[op(a,b,-1) for a,b in X]; V['a caso']=[op(a,a+5,1) for a in np.sort(rg.choice(np.arange(70,T-8),len(Q),replace=False))]
    for n,L in V.items():
        x=pd.DataFrame([q for q in L if q],columns='g f'.split()); y=(x.f-.0006)*1e4; A=x.g<meta
        R.append(dict(regola=n,n=len(x),vinte=round(float((y>0).mean()*100)),lordo=round(float(x.f.mean()*1e4),1),netto=round(float(y.mean()),1),A=round(float(y[A].mean()),1),B=round(float(y[~A].mean()),1),t=round(float(y.mean()/y.std()*len(y)**.5),2)) if len(x)>5 else dict(regola=n,n=len(x)))
    return R
if __name__=='__main__':
    D=pd.read_pickle(sys.argv[1])['Adj Close']
    for a,b,m in(('IITB.MI','EXX6.DE','2016-10'),('IBGM.MI','EXX6.DE','2014-07')):
        print(a,b)
        for q in righe(prepara(D[a],D[b]),m): print('  ',json.dumps(q))
