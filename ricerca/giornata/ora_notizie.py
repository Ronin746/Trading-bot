"""Movimento attorno ai dati a orario fisso, 2016-21. Regole in ORA_NOTIZIE.md. Barre da un minuto, escono solo statistiche."""
import sys, json, os; import numpy as np, pandas as pd
from pandas.tseries.holiday import USFederalHolidayCalendar
sys.path[:0]=['ricerca/alpaca','ricerca/giornata']
COSTO=dict(SPY=1.,GLD=1.5,TLT=2.,USO=3.,XOP=3.,UNG=4.); FED='2016-01-27 2016-03-16 2016-04-27 2016-06-15 2016-07-27 2016-09-21 2016-11-02 2016-12-14 2017-02-01 2017-03-15 2017-05-03 2017-06-14 2017-07-26 2017-09-20 2017-11-01 2017-12-13 2018-01-31 2018-03-21 2018-05-02 2018-06-13 2018-08-01 2018-09-26 2018-11-08 2018-12-19 2019-01-30 2019-03-20 2019-05-01 2019-06-19 2019-07-31 2019-09-18 2019-10-30 2019-12-11 2020-01-29 2020-04-29 2020-06-10 2020-07-29 2020-09-16 2020-11-05 2020-12-16 2021-01-27 2021-03-17 2021-04-28 2021-06-16 2021-07-28 2021-09-22 2021-11-03 2021-12-15'.split()
def date(giorni):
    """{dato: (minuto di New York, date, strumenti)}"""
    g=pd.DatetimeIndex(giorni); F=set(USFederalHolidayCalendar().holidays('2015-12-01','2022-01-10')); S=set(g); o={}
    libera=lambda x,n:not any(x-pd.Timedelta(days=k) in F for k in range(n+1))
    o['petrolio']=(630,[x for x in g if x.weekday()==2 and libera(x,2)],['USO','XOP']); o['gas']=(630,[x for x in g if x.weekday()==3 and libera(x,3)],['UNG'])
    L=[]
    for m in pd.date_range('2015-12-01','2021-11-01',freq='MS'):
        t=m+pd.Timedelta(days=11); sab=t+pd.Timedelta(days=(5-t.weekday())%7); v=sab+pd.Timedelta(days=20)          # terzo venerdi' dopo la settimana col 12
        if v in F or v.month==(m+pd.Timedelta(days=1)).month: v+=pd.Timedelta(days=7)
        if v not in S and v-pd.Timedelta(days=1) in S: v-=pd.Timedelta(days=1)
        L.append(v)
    o['occupazione']=(510,[x for x in L if x in S],['SPY','TLT','GLD']); o['ism']=(600,[y[0] for _,y in pd.Series(g,index=g).groupby(g.to_period('M')) for y in [list(y)]],['SPY','TLT','GLD']); o['fed']=(840,[pd.Timestamp(x) for x in FED if pd.Timestamp(x) in S],['SPY','TLT','GLD']); return o
def scarica(a0=2016,a1=2021):
    import scarica_alpaca as s; P={}
    for y in range(a0,a1+1):
        for m in range(1,13):
            a=f'{y}-{m:02d}-01'; b=str((pd.Timestamp(a)+pd.offsets.MonthEnd(0)).date()); w,_=s.sicure(list(COSTO),f'{a}T00:00:00Z',f'{b}T23:59:59Z','1Min',asof='-')
            for k,v in w: P.setdefault(k,[]).append((v['t'],v['o'],v['h'],v['l'],v['c']))
        print('anno',y,{k:len(v) for k,v in P.items()},flush=True)
    return {k:cubo(pd.DataFrame(v,columns='t o h l c'.split())) for k,v in P.items()}
def cubo(x):
    """{data: matrice minuti (dalle 7 alle 16) x o,h,l,c}; minuti senza scambi = ultimo prezzo"""
    t=pd.to_datetime(x.t).dt.tz_convert('America/New_York'); q=(t.dt.hour*60+t.dt.minute-420).to_numpy(); ok=(q>=0)&(q<540); g=t.dt.tz_localize(None).dt.normalize()[ok]; v=x[['o','h','l','c']].to_numpy(float)[ok]; q=q[ok]; o={}
    for k,i in pd.Series(np.arange(len(g))).groupby(g.to_numpy()):
        i=i.to_numpy(); M=np.full((540,4),np.nan); M[q[i]]=v[i]; c=pd.Series(M[:,3]).ffill().to_numpy(); vuoto=np.isnan(M[:,0]); M[vuoto]=c[vuoto][:,None]; o[pd.Timestamp(k)]=M
    return o
def uno(C,D,T,regola,rng=None):
    """rendimento lordo per data"""
    R={}; vis=[]; T=T-420
    for g in D:
        M=C.get(g)
        if M is None or not np.isfinite(M[T-31:T+66]).all() or np.isnan(M[500]).any(): continue
        p=M[T-1,3]; m=M[T+4,3]/p-1; med=np.median(np.abs(vis[-12:])) if len(vis)>=12 else np.nan; vis.append(m)
        if regola=='N5':
            z=M[T-6,3]/M[T-31,3]-1
            if z==0: continue
            R[g]=np.sign(z)*(M[T+1,3]/M[T-5,0]-1); continue
        if m==0 or (regola=='N3' and not abs(m)>med) or (regola=='N4' and not abs(m)>2*med): continue
        l=np.sign(m)*(-1 if regola=='N4' else 1); e=M[T+5,0]
        if rng is not None: l=rng.choice([-1,1])
        st=e*(1-l*max(abs(m),.0005)) if regola=='N4' or rng is not None else p
        if l*(e-st)<=0: continue
        f=539 if regola=='N2' else T+64; u=None
        for j in range(T+5,f+1):
            if l*((M[j,2] if l>0 else M[j,1])-st)<=0: u=st if j==T+5 or l*(M[j,0]-st)>0 else M[j,0]; break
        R[g]=l*((M[f,3] if u is None else u)/e-1)
    return pd.Series(R,dtype=float)
def conta(r,nome,meta='2019-01-01'):
    if len(r)<20: return dict(regola=nome,n=len(r))
    f=lambda y:round(float(y.mean()*1e4),1) if len(y) else None; n=r.netto
    return dict(regola=nome,n=len(r),vinte=round(float((n>0).mean()*100)),lordo=f(r.lordo),netto=f(n),doppi=f(2*n-r.lordo),t=round(float(n.mean()/n.std()*len(n)**.5),2),A=f(n[n.index<meta]),B=f(n[n.index>=meta]),senza_10=f(n.sort_values()[:-10]),anno={str(k):f(v) for k,v in n.groupby(n.index.year)})
def tutto(P):
    G=sorted(P['SPY']); R=[]
    for d,(T,D,S) in date(G).items():
        for k in('N1','N2','N3','N4','N5','caso'):
            X=[uno(P[s],D,T,'N1' if k=='caso' else k,np.random.default_rng(len(s)+T) if k=='caso' else None) for s in S if s in P]; L=pd.concat(X,axis=1); c=np.array([COSTO[s]/1e4 for s in S if s in P]); q=pd.DataFrame(dict(lordo=L.mean(axis=1),netto=(L-c).mean(axis=1))); w=conta(q,f'{k} {d}'); w['strumenti']={s:round(float((x-COSTO[s]/1e4).mean()*1e4),1) for s,x in zip([s for s in S if s in P],X) if len(x)}; R.append(w); print(json.dumps(w),flush=True)
    return R
if __name__=='__main__':
    os.makedirs('ricerca/alpaca/risultati',exist_ok=True); json.dump(dict(fonte='Alpaca; solo statistiche',risultati=tutto(scarica())),open('ricerca/alpaca/risultati/ora_notizie.json','w'),indent=1)
