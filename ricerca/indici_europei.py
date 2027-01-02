"""Indici europei in giornata e per pochi giorni, 2004-2020. Regole in INDICI_EUROPEI.md"""
import numpy as np, pandas as pd, yfinance as y, json
M={'^GDAXI':3,'^FCHI':3,'^AEX':3,'^IBEX':6,'FTSEMIB.MI':6}; A='2004-01-01'
def p(t): d=y.download(t,start='2003-01-01',end='2021-01-01',progress=False,auto_adjust=False); d.columns=[c[0] for c in d.columns]; d.index=pd.DatetimeIndex(d.index).tz_localize(None); return d[['Open','High','Low','Close']].dropna()
us=p('SPY').Close.pct_change(); R=[]
def tratta(d,i,lato,tipo,c,est):
    o,h,l,k=(d[x].to_numpy() for x in('Open','High','Low','Close'))
    e=o[i]; st=est[i]; 
    if lato*((l[i] if lato>0 else h[i])/e-1)<=-st: return -st-c,st
    return lato*(k[i]/e-1)-c,st
O={f'E{i}':[] for i in range(1,10)}
for t,c in M.items():
    d=p(t); c=c/1e4; o,h,l,k=(d[x].to_numpy() for x in('Open','High','Low','Close')); r=pd.Series(k).pct_change().to_numpy(); n=len(k); ma=pd.Series(np.abs(r)).rolling(20).mean().shift(1).to_numpy(); est=pd.Series(h/l-1).rolling(20).mean().shift(1).to_numpy(); gap=o/np.r_[np.nan,k[:-1]]-1
    u=us.reindex(d.index.union(us.index)).reindex(us.index); um=pd.Series(us.to_numpy(),us.index); ieri=np.array([um[um.index<x].iloc[-1] if (um.index<x).any() else np.nan for x in d.index[:1]]+[0]*(n-1)); pos=np.searchsorted(us.index.values,d.index.values)-1; ieri=us.to_numpy()[np.maximum(pos,0)]; stessa=us.index.values[np.maximum(pos,0)]>=np.r_[np.datetime64('1900'),d.index.values[:-1]]
    buona=np.abs(gap)>1e-5; m200=pd.Series(k).rolling(200).mean().to_numpy(); m5=pd.Series(k).rolling(5).mean().to_numpy(); mese=d.index.month.to_numpy()
    def su(n_,i,x,st): O[n_].append((d.index[i],t,x,st))
    for i in range(220,n):
        if d.index[i]<pd.Timestamp(A): continue
        if buona[i] and np.isfinite(est[i]):
            if abs(gap[i])>ma[i]: s=int(np.sign(gap[i])); su('E1',i,*tratta(d,i,s,0,c,est)); su('E2',i,*tratta(d,i,-s,0,c,est))
            if stessa[i]:
                q=ieri[i]-r[i-1]-gap[i]
                if abs(q)>.005: su('E3',i,*tratta(d,i,int(np.sign(q)),0,c,est))
                if abs(ieri[i])>.01: su('E4',i,*tratta(d,i,int(np.sign(ieri[i])),0,c,est))
            su('E5',i,gap[i]-c-1e-4,est[i])
            if r[i-1]<-.01: su('E6',i,gap[i]-c-1e-4,est[i])
        if i+4<n and mese[i+1]!=mese[i+2] if i+2<n else False:
            j=min(i+5,n-1); su('E7',j,k[j]/k[i]-1-c-1e-4*(j-i),est[i])
    for nome,f in(('E8',True),('E9',False)):
        i=220
        while i<n-6:
            if d.index[i]>=pd.Timestamp(A) and r[i]<0 and r[i-1]<0 and r[i-2]<0 and (k[i]>m200[i] or not f):
                j=next((q for q in range(i+1,i+6) if r[q]>0 and k[q]>m5[q]),i+5); su(nome,j,k[j]/k[i]-1-c-1e-4*(j-i),est[i]); i=j
            i+=1
for n_,x in O.items():
    x=pd.DataFrame(x,columns=['g','t','x','st']); m=x.groupby([x.g.dt.to_period('M'),'t']).x.sum().groupby(level=0).sum()/5; m=m.reindex(pd.period_range('2004-01','2020-12',freq='M'),fill_value=0); a=x.g<'2012-07-01'; c2=x.t.map(M)/1e4
    w=dict(regola=n_,n=len(x),vinte=round((x.x>0).mean()*100),bp=round(x.x.mean()*1e4,1),doppi=round((x.x-c2).mean()*1e4,1),A=round(x.x[a].mean()*1e4,1),B=round(x.x[~a].mean()*1e4,1),R=round((x.x/x.st).mean(),3),t=round(m.mean()/m.std()*len(m)**.5,2),per_mercato=x.groupby('t').x.mean().mul(1e4).round(1).to_dict()); R.append(w); print(json.dumps(w))
json.dump(R,open('ricerca/indici_europei.json','w'),indent=1)
