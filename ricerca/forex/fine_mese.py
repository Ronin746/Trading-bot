"""Dollaro a fine mese contro sei valute. Regole in FINE_MESE.md."""
import json, sys, numpy as np, pandas as pd
V={'EUR':('EURUSD=X',1,'^STOXX50E'),'GBP':('GBPUSD=X',1,'^FTSE'),'JPY':('JPY=X',-1,'^N225'),'AUD':('AUDUSD=X',1,'^AXJO'),'CAD':('CAD=X',-1,'^GSPTSE'),'CHF':('CHF=X',-1,'^SSMI')}
def prepara(x,y):
    cal=y['^GSPC'].dropna().index; cal=cal[cal>='2003-12-01']; S={}; E={'US':y['^GSPC'].reindex(cal)}
    for k,(s,v,i) in V.items(): a=x[s].reindex(cal); r=(a/a.shift(1)-1).abs(); a=a.where(r<.12).ffill(limit=5); S[k]=a if v>0 else 1/a; E[k]=y[i].reindex(cal,method='ffill')
    return cal,pd.DataFrame(S),pd.DataFrame(E)
def prova(D,prima=4,soglia=.02,solo_us=False,trim=False,dopo=False,mezzo=False,nomi=None,mult=1.,da='2004-07',a='2020-12'):
    cal,S,E=D; nomi=nomi or list(V); R=S.pct_change(fill_method=None); vol=R.rolling(60,min_periods=40).std(); mese=cal.to_period('M'); op=[]; g=pd.Series(0.,cal)
    pos=pd.Series(np.arange(len(cal)),cal).groupby(mese); I={m:(int(v.iloc[0]),int(v.iloc[-1])) for m,v in pos}
    for m,(i0,i1) in I.items():
        if i0<70 or i1-i0<15 or str(m)<da or str(m)>a or (trim and m.month%3): continue
        t=i1-prima if not mezzo else i0+9; fine=i1 if not mezzo else t+4
        if dopo: t0=i1-4
        else: t0=t
        e=E.iloc[t0-1]/E.iloc[i0-1]-1; w={}
        for k in nomi:
            d=e['US'] if solo_us else e['US']-e[k]
            if np.isfinite(d) and abs(d)>soglia and vol[k].iat[t0]>0: w[k]=np.sign(d)/vol[k].iat[t0]
        if not w: continue
        if dopo: t,fine=i1,min(i1+3,len(cal)-1); w={k:-q for k,q in w.items()}
        L=sum(abs(q) for q in w.values()); w={k:q/L for k,q in w.items()}; z=sum(q*R[k].fillna(0) for k,q in w.items()); A=z.iloc[t-60:t].abs().mean()*1.25
        cum=0.; b=t
        for b in range(t+1,fine+1):
            cum+=z.iat[b]; g.iat[b]+=.01/(2.5*A)*z.iat[b]
            if cum<-2.5*A: break
        c=.0004*mult; g.iat[b]-=.01/(2.5*A)*c; op.append((cal[t],cum-c,(cum-c)/(2.5*A)))
    o=pd.DataFrame(op,columns='g x R'.split()); return g[da:a],o
def riga(n,g,o,taglio):
    if len(o)<8: return dict(regola=n,n=len(o))
    s=o.R.sort_values(ascending=False); q=(1+g).cumprod(); return dict(regola=n,n=len(o),vinte=round((o.x>0).mean()*100),bp=round(o.x.mean()*1e4,1),R=round(o.R.mean(),3),m1=round(o.R[o.g<taglio].mean(),3),m2=round(o.R[o.g>=taglio].mean(),3),t=round(o.R.mean()/o.R.std()*len(o)**.5,2),somma=round(o.R.sum(),1),dieci=round(s[:10].sum(),1),peggiore=round(o.x.min()*1e4),anno=round((q.iloc[-1]**(252/len(g))-1)*100,2),calo=round((q/q.cummax()-1).min()*100,1))
if __name__=='__main__':
    D=prepara(pd.read_pickle(sys.argv[1])['Close'],pd.read_pickle(sys.argv[2])); K={'F1 base':{},'1 seduta':dict(prima=1),'2 sedute':dict(prima=2),'3 sedute':dict(prima=3),'6 sedute':dict(prima=6),'soglia 0':dict(soglia=0.),'soglia 4%':dict(soglia=.04),'solo S&P 500':dict(solo_us=True),'solo trimestri':dict(trim=True),'al contrario dopo':dict(dopo=True),'costi doppi':dict(mult=2.),'a caso: meta mese':dict(mezzo=True)}|{'solo '+k:dict(nomi=[k]) for k in V}; out={}
    for p,(da,a,tg) in {'2004-20':('2004-07','2020-12','2012-07-01'),'2021-26':('2021-01','2026-12','2024-01-01')}.items(): out[p]=[riga(n,*prova(D,da=da,a=a,**k),tg) for n,k in K.items()]; print(p); print(pd.DataFrame(out[p]).to_string(index=False))
    json.dump(dict(fonte='Yahoo; solo statistiche',risultati=out),open('ricerca/forex/risultati/fine_mese.json','w'),indent=1)
