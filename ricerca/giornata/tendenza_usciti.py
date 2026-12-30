"""Contrazioni, volume d'accumulo e rottura larga su barre di un giorno, 2016-21, anche i titoli usciti dal listino. Escono solo statistiche."""
import json, os, sys; from pathlib import Path; import numpy as np, pandas as pd
sys.path[:0]=['ricerca/alpaca','ricerca/giornata']; import scarica_alpaca as s, rotture as r, rotture_minuti as rm
def tutto(d,no,da,a,meta):
    R=[]; spy=d.mk*0+d.k[:,list(d.s).index('SPY')]; v2=spy>pd.Series(spy).rolling(200,min_periods=150).mean().to_numpy(); d.verde0=d.verde
    def su(nome,x):
        if len(x)<20: R.append(dict(regola=nome,n=len(x))); return
        y=r.misura(d,x); q=r.riga(y,nome,mezzo=meta); q['anno']=y.groupby(y.g.str[:4]).R.mean().round(2).to_dict()
        for n,v in(('conto',None),('conto_spy200',v2)): q[n]=r.conto(d,y,da,a,verde=v)
        R.append(q); print(json.dumps(q),flush=True)
    TT,rs,asc,_=r.tendenza(d,no); CO=r.contrazioni(d.h,d.l,d.k,d.A,150)
    for f in(.7,.9):
        for m in('livello','dopo','caso'): su(f'contrazioni forza {f} {m}',r.prova_contrazioni(d,TT,rs,asc,CO,da,a,f,modo=m))
    su('contrazioni forza 0.9 intere',r.prova_contrazioni(d,TT,rs,asc,CO,da,a,.9,99.,0.))
    for f in(.8,.9):
        S,m50=r.accumulo(d,f,no=no)
        for m in('chiusura','dopo','caso'): su(f'accumulo forza {f} {m}',r.prova_accumulo(d,S,m50,da,a,m))
        for m in('chiusura','dopo','caso'): su(f'accumulo forza {f} stop minimo 1 {m}',r.prova_accumulo(d,S,m50,da,a,m,minimo=1.))
    d.verde=spy>pd.Series(spy).ewm(span=140,min_periods=60).mean().to_numpy(); k=dict(k_stop=2.5,media=50,q=0.,m_da=1,pari=False,salta=9.); S,h,_,base=r.larga(d,top=100,no=no); su('larga',r.giornaliero(d,S,h,da,a,**k)); su('larga giorno dopo',r.giornaliero(d,S,h,da,a,ingresso='dopo',**k)); rg=np.random.default_rng(1); Q=np.zeros_like(S)
    for t in range(len(S)): j=np.flatnonzero(base[t]&~S[t]); Q[t,rg.permutation(j)[:4]]=True
    su('forti a caso',r.giornaliero(d,Q,d.h,da,a,**k)); d.verde=d.verde0; S,l=r.rottura(d); S[:,no]=False; su('stretta',r.giornaliero(d,S,l,da,a)); return R
if __name__=='__main__':
    C=Path(sys.argv[1]); s.giornaliere(C,'aperti'); Q=rm.carica(C); print('titoli',Q[0].shape,flush=True); d=r.prepara(*Q,'QQQ'); no=np.isin(d.s,list(rm.fondi_quotati())); R=tutto(d,no,'2017-01-03','2021-12-31','2019-07'); os.makedirs(C/'risultati',exist_ok=True); json.dump(dict(fonte='Alpaca; solo statistiche',titoli=Q[0].shape[1],risultati=R),open(C/'risultati/tendenza_usciti.json','w'),indent=1)
