"""Date di flussi obbligati. Regole in FLUSSI_CALENDARIO.md"""
import sys; import numpy as np, pandas as pd
E=pd.read_pickle(sys.argv[1])['Adj Close']; M=pd.read_pickle(sys.argv[2])['Adj Close']; S=lambda k: (E[k] if k in E else M[k]).dropna().loc['2003-06':'2020-12-31']; B=pd.offsets.BDay
mesi=pd.date_range('2004-01-01','2020-12-01',freq='MS')
def prova(n,k,date,a,b,l,costo,da='2004'):
    x=S(k); g=x.index; R={}
    for q in date:
        i=g.searchsorted(pd.Timestamp(q))
        if i>=len(g) or (g[i]-pd.Timestamp(q)).days>3 or i+a<1 or i+b>=len(g) or str(g[i])<da: continue
        R[g[i]]=l*(x.iloc[i+b]/x.iloc[i+a]-1)*1e4-costo
    r=pd.Series(R); A=r.index<'2012-07-01'; print(f'{n:34} {k:8} n {len(r):4} netto {r.mean():7.1f} A {r[A].mean():7.1f} B {r[~A].mean():7.1f} vinte {(r>0).mean()*100:3.0f} t {r.mean()/r.std()*len(r)**.5:5.2f}')
op=[m+pd.offsets.BMonthEnd(0)-B(4) for m in mesi]
for k,c in(('GLD',2),('SLV',4)): prova('O corto prima della scadenza',k,op,-5,0,-1,c); prova('O lungo dopo',k,op,0,5,1,c)
pe=[(m+pd.Timedelta(days=24)+B(0)-B(3)) for m in mesi]; prova('P corto prima della scadenza','USO',pe,-5,0,-1,4); prova('P lungo dopo','USO',pe,0,5,1,4)
fm=[m+pd.offsets.BMonthEnd(0) for m in mesi]; prova('G lungo ultime 5','UNG',fm,-5,0,1,5); prova('G corto dopo','UNG',fm,0,5,-1,5)
t3=[m for m in mesi if m.month in(3,6,9,12)]; prova('D il 15 dei mesi di fine trimestre','SPY',[m+pd.Timedelta(days=14) for m in t3],-1,1,1,1); prova('D il 10','SPY',[m+pd.Timedelta(days=9) for m in t3],-1,1,1,1)
prova('C cedole','IEF',[m+pd.Timedelta(days=14) for m in mesi if m.month in(2,5,8,11)],-2,2,1,1)
uv=[m+pd.offsets.MonthEnd(0)-pd.Timedelta(days=(m+pd.offsets.MonthEnd(0)).weekday()-4 if (m+pd.offsets.MonthEnd(0)).weekday()>=4 else (m+pd.offsets.MonthEnd(0)).weekday()+3) for m in mesi]
prova('B corto prima della scadenza','BTC-USD',uv,-3,0,-1,15,'2018'); prova('B lungo dopo','BTC-USD',uv,0,3,1,15,'2018')
