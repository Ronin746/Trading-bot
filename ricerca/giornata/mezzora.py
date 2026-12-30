"""Ultima mezz'ora contro la giornata, 2016-21 (idea nata sul 2024-26, qui mai guardata). Regole in ricerca/COLPI_VARIANTI.md, punto 5. Barre da 5 minuti, escono solo statistiche."""
import sys, json, os; import numpy as np, pandas as pd
sys.path[:0]=['ricerca/alpaca','ricerca/giornata']
BASE=['SPY','QQQ','IWM']; ALTRI=['DIA','TLT','GLD','USO','EFA','EEM','XLF','XLK','XLE']; AZ=['AAPL','AMZN','FB','MSFT','TSLA','NVDA','GOOGL','NFLX','BAC','BABA']
def scarica(a0=2016,a1=2021):
    import scarica_alpaca as s; P={}
    for y in range(a0,a1+1):
        for m in range(1,13):
            a=f'{y}-{m:02d}-01'; b=str((pd.Timestamp(a)+pd.offsets.MonthEnd(0)).date()); w,_=s.sicure(BASE+ALTRI+AZ,f'{a}T00:00:00Z',f'{b}T23:59:59Z','5Min',asof='-')
            for k,v in w: P.setdefault(k,[]).append((v['t'],v['o'],v['c']))
    return {k:pd.DataFrame(v,columns='t o c'.split()) for k,v in P.items()}
def griglia(x):
    """giorni x 78 barre da 5 minuti: aperture e chiusure"""
    t=pd.to_datetime(x.t).dt.tz_convert('America/New_York'); x=x.assign(g=t.dt.date.astype(str),q=(t.dt.hour*60+t.dt.minute-570)//5); x=x[(x.q>=0)&(x.q<78)].drop_duplicates(['g','q']); O=x.pivot(index='g',columns='q',values='o').reindex(columns=range(78)); C=x.pivot(index='g',columns='q',values='c').reindex(columns=range(78)).ffill(axis=1); return O,C
def prova(O,C,ora=72,soglia=0.,fuori='chiusura',meta=False,lato=-1,rng=None):
    """ora: barra d'ingresso (72 = 15:30). lato -1 contro la giornata"""
    o,c=O.to_numpy(float),C.to_numpy(float); n=len(o); R=np.full(n,np.nan)
    for i in range(1,n-1):
        if not np.isfinite(o[i,75:]).any() or not np.isfinite(o[i,ora]): continue        # sedute corte fuori
        p=c[i-1,77]; g=c[i,ora-1]/p-1; 
        if not np.isfinite(g) or abs(g)>.4 or abs(g)<=soglia: continue
        z={'chiusura':c[i,77],'apertura':o[i+1,0],'dieci':c[i+1,5],'chiusura dopo':c[i+1,77]}; s=lato*np.sign(g) if rng is None else rng.choice([-1,1]); f=s*(z[fuori]/o[i,ora]-1)
        if meta: f=(f+s*(z['chiusura']/o[i,ora]-1))/2
        if abs(f)<.3: R[i]=f
    return pd.Series(R,O.index)
def conta(r,nome,costo,strum):
    x=r.dropna()-costo; f=lambda y:[len(y),round(float(y.mean()*1e4),1)] if len(y) else [0,None]
    if len(x)<30: return dict(strumento=strum,regola=nome,n=len(x))
    return dict(strumento=strum,regola=nome,n=len(x),bp=round(float(x.mean()*1e4),2),t=round(float(x.mean()/x.std()*len(x)**.5),2),vinte=round(float((x>0).mean()*100)),A=f(x[x.index<'2019']),B=f(x[x.index>='2019']),anno={k:round(float(v.mean()*1e4),1) for k,v in x.groupby(x.index.str[:4])},senza_1pc=round(float(np.sort(x)[:-max(1,len(x)//100)].mean()*1e4),2))
def tutto(D):
    G={k:griglia(x) for k,x in D.items()}; R=[]; dire=lambda q:(R.append(q),print(json.dumps(q),flush=True))
    V={'base 15:30':{},'14:30':dict(ora=60),'15:00':dict(ora=66),'15:45':dict(ora=75),'oltre 0,5%':dict(soglia=.005),'oltre 1%':dict(soglia=.01),'fuori all apertura':dict(fuori='apertura'),'fuori alle 10':dict(fuori='dieci'),'fuori alla chiusura dopo':dict(fuori='chiusura dopo'),'meta alle 16 e meta all apertura':dict(fuori='apertura',meta=True),'a favore':dict(lato=1)}
    for n,k in V.items(): dire(conta(pd.concat([prova(*G[s],**k) for s in BASE],axis=1).mean(axis=1),n,.0001,'SPY QQQ IWM'))
    for i in(1,2): dire(conta(pd.concat([prova(*G[s],rng=np.random.default_rng(i)) for s in BASE],axis=1).mean(axis=1),f'a caso {i}',.0001,'SPY QQQ IWM'))
    for s in BASE+ALTRI:
        for n in('base 15:30','oltre 1%'):
            if s in G: dire(conta(prova(*G[s],**V[n]),n,.0001 if s in BASE else .0002,s))
    for n in('base 15:30','oltre 1%','fuori all apertura'): dire(conta(pd.concat([prova(*G[s],**V[n]) for s in AZ if s in G],axis=1).mean(axis=1),n,.0004,'dieci azioni piu scambiate'))
    return R
if __name__=='__main__':
    os.makedirs('ricerca/alpaca/risultati',exist_ok=True); json.dump(dict(fonte='Alpaca; solo statistiche',risultati=tutto(scarica())),open('ricerca/alpaca/risultati/mezzora.json','w'),indent=1)
