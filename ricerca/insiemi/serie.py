"""Rende serie giornaliere di rendimenti simulati (non prezzi) di poche regole crypto, per provarle insieme ad altri mercati. Fonte: Binance Vision, CC BY-NC-SA 4.0."""
import json, sys, numpy as np, pandas as pd; sys.path.insert(0,'ricerca/crypto'); import prova_crypto as p
dove=sys.argv[1]; p.prepara(dove); R=p.regole(); reg=json.load(open('ricerca/insiemi/spy_sopra_200.json')); g=pd.Series(1,pd.to_datetime(reg)); g=g.reindex(pd.date_range('2017-01-01','2022-01-01')).fillna(0)
s=g[g.index.dayofweek<5].shift(1).reindex(g.index).ffill()       # chiusura di SPY del giorno prima
ap=(s.reindex(p.ore.normalize()).to_numpy()>0)[:,None]; k=R['rottura 20/10 anche corti']; seg=k['seg']; prove={'20/10 lunghe e corte':k,'55/20 lunghe':R['rottura 55/20'],'20/10, SPY sopra 200':k|dict(seg=np.where(ap,seg,0)),'20/10, lato della media a 50 di Bitcoin':k|dict(seg=np.where((seg>0)&p.b50|(seg<0)&~p.b50,seg,0))}; out={}
for n,q in prove.items():
    E,ops,_=p.gira(**q); d=pd.Series(E,p.ore)[23::24]; r=d.pct_change().fillna(0); out[n]={str(a)[:10]:round(float(b),5) for a,b in r.items() if b}; a=p.riga(n,E,ops,None); a={x:(v.item() if hasattr(v,'item') else v) for x,v in a.items()}; b=p.riga(n,*p.gira(**q,costo=2.)); a['anno_costi_doppi']=float(b.get('anno',0)); print(json.dumps(a,ensure_ascii=False))
b=pd.Series(np.asarray(p.F)[:,p.btc],p.ore); w={}
for l in pd.date_range('2017-10-02','2021-12-27',freq='W-MON'):
    a,c=l-pd.Timedelta(hours=52),l+pd.Timedelta(hours=12)       # chiusura della barra delle 20 di venerdi, chiusura di quella delle 12 di lunedi
    if a in b.index and c in b.index: w[str(l)[:10]]=round(float(b[c]/b[a]-1),4)
json.dump(dict(fonte='Binance Vision, CC BY-NC-SA 4.0; serie derivate',serie=out,fine_settimana_bitcoin=w),open(f'{dove}/risultati/serie.json','w'))
