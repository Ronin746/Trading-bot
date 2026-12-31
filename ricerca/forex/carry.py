"""Differenza di tassi tra valute, stimata dai future. Regole in CARRY.md. Prezzi da Yahoo, letti dalla ricerca (file locale passato come argomento)."""
import json, sys, numpy as np, pandas as pd
F={'AUD':('6A=F','AUDUSD=X',1),'CAD':('6C=F','CAD=X',-1),'CHF':('6S=F','CHF=X',-1),'EUR':('6E=F','EURUSD=X',1),'GBP':('6B=F','GBPUSD=X',1),'JPY':('6J=F','JPY=X',-1),'NZD':('6N=F','NZDUSD=X',1),'MXN':('6M=F','MXN=X',-1),'ZAR':('6Z=F','ZAR=X',-1)}
def terzo_mer(y,m): d=pd.Timestamp(y,m,1); return d+pd.Timedelta(days=(2-d.weekday())%7+14)
def prepara(x):
    c=x['Close']; cal=c['^VIX'].dropna().index; S={}; D={}
    conta=lambda mesi:(lambda sc:np.array([(min(s for s in sc if (s-g).days>=2)-g).days for g in cal]))([terzo_mer(y,m) for y in range(2000,2028) for m in mesi]); GG=[conta((3,6,9,12)),conta(range(1,13))]; anni=np.array([g.year for g in cal])
    for k,(f,s,v) in F.items():
        a=c[s].reindex(cal).ffill(limit=5); a=a if v>0 else 1/a; b=c[f].reindex(cal); r=(b/a-1); r=r.where(r.abs()<.06); d=pd.Series(np.nan,cal); ms=[]
        for y in np.unique(anni):       # il contratto piu' vicino di Yahoo e' trimestrale o mensile a seconda della valuta e dell'anno: vale il calendario che spiega meglio il divario
            w=(anni==y)&r.notna().to_numpy(); e=[]
            if w.sum()<60: continue
            for q in GG: X=np.c_[np.ones(w.sum()),q[w]]; b_=np.linalg.lstsq(X,r[w],rcond=None)[0]; b_=np.linalg.lstsq(X*(np.abs(r[w].to_numpy()-X@b_)<.006)[:,None],r[w]*(np.abs(r[w].to_numpy()-X@b_)<.006),rcond=None)[0]; e.append(np.median(np.abs(r[w].to_numpy()-X@b_)))
            i=int(np.argmin(e)); ms.append('TM'[i]); q=GG[i]; d[anni==y]=(-(r/q*365).where(q>=(15 if i==0 else 8)))[anni==y]
        print(k,''.join(ms)); S[k]=a; D[k]=d.rolling(20,min_periods=10).median()       # mediana: qualche prezzo sbagliato non conta
    S,D=pd.DataFrame(S),pd.DataFrame(D); S['USD'],D['USD']=1.,0.; return cal,S,D,c['^VIX'].reindex(cal).ffill()
def gira(P,quante=1,contro=False,filtro=True,vmax=25,tiene=60,minimo=.03,nomi=None,media=None,extra=0.,caso=None,mult=1.,da='2004-07-01',a='2020-12-31'):
    cal,S,D,V=P; nomi=nomi or list(F); g=np.random.default_rng(caso or 0); lib=[]; T=len(cal); v=V.to_numpy(); s5=v/np.r_[np.full(5,np.nan),v[:-5]]-1; R=S.pct_change(fill_method=None); op=[]; giorno=np.zeros(T); ap={}; s,dd=S,D.ffill(limit=60)
    co=lambda k:0. if k=='USD' else (.0005 if k in('MXN','ZAR') else .0002)*mult
    for t in range(60,T):
        for k in list(ap):
            q=ap[k]; x=R[k[0]].iat[t]-R[k[1]].iat[t]; x=0. if not np.isfinite(x) else x; car=(dd[k[0]].iat[t-1]-dd[k[1]].iat[t-1]-extra)*(cal[t]-cal[t-1]).days/365; x+=car if np.isfinite(car) else 0.; q['g']+=x; giorno[t]+=x*q['w']/quante; dif=dd[k[0]].iat[t]-dd[k[1]].iat[t]
            m='stop' if q['g']<=-3*q['A'] else 'paura' if filtro and (v[t]>vmax or s5[t]>.4) else 'tasso' if dif<.01 and caso is None else 'tempo' if t-q['t']>=tiene else None
            if m: c=co(k[0])+co(k[1]); giorno[t]-=c*q['w']/quante; op.append((cal[q['t']],cal[t],k,q['g']-2*c,(q['g']-2*c)/(3*q['A']),m,t-q['t'])); del ap[k]
        if cal[t].weekday()==4 and (not filtro or (v[t]<20 and s5[t]<.2)):
            z=dd.iloc[t][[n for n in nomi+['USD'] if np.isfinite(S[n].iat[t])]].dropna().sort_values()
            if len(z)<4: continue
            if caso is not None: p=g.permutation(z.index); cp=[(p[2*i],p[2*i+1]) for i in range(quante)]
            elif contro: cp=[(k,'USD') for k in z.index[::-1][:quante] if k!='USD']
            else: cp=[(z.index[-1-i],z.index[i]) for i in range(quante)]
            for k in cp:
                if len(ap)>=quante or k in ap or k[0]==k[1] or (caso is None and z[k[0]]-z[k[1]]<minimo): continue
                y=np.log(S[k[0]]/S[k[1]]).iloc[max(t-60,0):t+1].dropna(); A=y.diff().abs().iloc[-20:].mean()*1.25      # escursione delle sole chiusure, portata a quella col massimo e minimo
                if not A>0 or (media and y.iloc[-1]<np.log(S[k[0]]/S[k[1]]).iloc[t-media:t+1].mean()): continue
                w=.01/(3*A); c=co(k[0])+co(k[1]); ap[k]=dict(t=t,g=0.,A=A,w=w); giorno[t]-=c*w/quante
    return pd.Series(giorno,cal)[da:a],pd.DataFrame(op,columns='da a coppia g R via sedute'.split()).query('da>=@da and da<=@a')
def riga(n,x,o,taglio):
    if len(o)<10: return dict(regola=n,n=len(o))
    m=x.groupby(x.index.to_period('M')).sum(); E=(1+x).cumprod(); s=o.R.sort_values(ascending=False)
    return dict(regola=n,n=len(o),vinte=round((o.g>0).mean()*100),bp=round(o.g.mean()*1e4),R=round(o.R.mean(),3),meta=[round(float(z.mean()),3) for z in(o.R[o.da<taglio],o.R[o.da>=taglio])],peggiore=round(o.g.min()*1e4),sedute=round(o.sedute.mean(),1),t=round(o.R.mean()/o.R.std()*len(o)**.5,2),anno=round((E.iloc[-1]**(252/len(x))-1)*100,2),calo=round((E/E.cummax()-1).min()*100,1),sharpe=round(x.mean()/x.std()*252**.5,2),t_mesi=round(m.mean()/m.std()*len(m)**.5,2),somma=round(o.R.sum(),1),dieci=round(s[:10].sum(),1),paura=round((o.via=='paura').mean()*100))
if __name__=='__main__':
    P=prepara(pd.read_pickle(sys.argv[1])); print(P[2].groupby(P[2].index.year).mean().mul(100).round(1).to_string()); G=['AUD','CAD','CHF','EUR','GBP','JPY','NZD']; ris={}
    V={'V1 base':{},'tre contro tre':dict(quante=3),'solo contro il dollaro':dict(contro=True),'senza VIX':dict(filtro=False),'esce a VIX 30':dict(vmax=30),'20 sedute':dict(tiene=20),'120 sedute':dict(tiene=120),'differenza 1%':dict(minimo=.01),'differenza 5%':dict(minimo=.05),'sette principali':dict(nomi=G),'sopra la media a 50':dict(media=50),'broker al dettaglio':dict(extra=.025),'costi doppi':dict(mult=2.)}
    for per,(da,a,tg) in {'2004-20':('2004-07-01','2020-12-31','2012-07-01'),'2021-26':('2021-01-01','2026-12-31','2024-01-01')}.items():
        R=[riga(n,*gira(P,da=da,a=a,**k),tg) for n,k in V.items()]; Z=[riga('caso',*gira(P,caso=i+1,da=da,a=a),tg) for i in range(12)]; R.append(dict(regola='a caso, media di 12')|{k:round(float(np.mean([z[k] for z in Z if k in z])),2) for k in('n','bp','R','t','anno','sharpe')}); ris[per]=R; print(per); print(pd.DataFrame(R).to_string(index=False),flush=True)
    json.dump(dict(fonte='Yahoo; solo statistiche',risultati=ris),open('ricerca/forex/risultati/carry.json','w'),indent=1)
