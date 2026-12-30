"""Mezzo differenziale tra domanda e offerta dei fondi chiusi di colpi2 e degli ETF, negli ultimi dieci minuti di seduta, su un campione 2016-21. Escono solo mediane."""
import json, os, re, sys; import numpy as np, pandas as pd
sys.path[:0]=['ricerca/alpaca','ricerca/giornata']; import scarica_alpaca as s, libro as lb
f1=lambda z:z.strftime('%Y-%m-%dT%H:%M:%SZ'); t=open('bot/osservati.py').read(); F=re.search(r'^PRESTABILI\s*=\s*"+([^"]+)"',t,re.M)[1].split(); GG=['2016-10-12','2018-02-14','2019-05-15','2020-09-16','2021-06-16']; R=[]
for g in GG:
    for k in F+['SPY','QQQ','TLT','IEF']:
        for h,m,n in((15,50,'chiusura'),):
            j=s.chiedi(s.DATI,'/v2/stocks/quotes',symbols=k,start=f1(lb.utc(g,h,m)),end=f1(lb.utc(g,h,m+9)),limit=2000,feed='sip',asof='-'); q=[((b['ap']-b['bp'])/(b['ap']+b['bp'])*1e4,(b['ap']+b['bp'])/2) for b in (j.get('quotes') or {}).get(k,[]) if b['ap']>b['bp']>0]
            if len(q)>5: R.append((g,k,k in F,float(np.median([a for a,_ in q])),float(np.median([p for _,p in q]))))
x=pd.DataFrame(R,columns='g s fondo mezzo prezzo'.split()); f=x[x.fondo]; out=dict(fonte='Alpaca, quotazioni; solo mediane',fondi=dict(n=len(f),mediana=round(f.mezzo.median(),1),media=round(f.mezzo.mean(),1),p25=round(f.mezzo.quantile(.25),1),p75=round(f.mezzo.quantile(.75),1),p90=round(f.mezzo.quantile(.9),1),per_anno=f.groupby(f.g.str[:4]).mezzo.median().round(1).to_dict(),centesimi=round(float((f.mezzo*f.prezzo/1e4).median()*200),2)),etf=x[~x.fondo].groupby('s').mezzo.median().round(2).to_dict())
print(json.dumps(out)); json.dump(out,open('ricerca/alpaca/risultati/quotazioni_fondi.json','w'),indent=1)
