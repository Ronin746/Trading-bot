import json, os, sys, numpy as np, pandas as pd; sys.path.insert(0,'ricerca/crypto'); import prova_crypto as p
def regolata(E,fin=0):
    d=pd.Series(E,p.ore)[23::24]; r=d.pct_change().fillna(0); i=np.flatnonzero(r.to_numpy()); r=r.iloc[i[0]:]; s=r.rolling(60,min_periods=20).std().shift(1)*365**.5; return r*(.15/s).clip(upper=1.5).fillna(0)
def regola(a=20,b=10,mb=50,ore24=True,prime=50,lato=0,rit=0):
    D=24; T,N=p.T,p.N; C=p.C; h=p.sh(p.hh(a*D),1); l=p.sh(p.ll(a*D),1); hu=p.sh(p.hh(b*D),1); lu=p.sh(p.ll(b*D),1); m=pd.Series(p.F.iloc[:,p.btc] if hasattr(p.F,'iloc') else p.F[:,p.btc]); bs=(m>m.rolling(mb*D,min_periods=int(mb*D*.8)).mean()).to_numpy()[:,None]
    if ore24:
        q=(p.hod==23)[:,None]; g=lambda x:x[23::24]; su=np.zeros((T,N),bool); gi=su.copy(); x=g(C>h); su[23::24]=x&~np.vstack([np.zeros((1,N),bool),x[:-1]]); x=g(C<l); gi[23::24]=x&~np.vstack([np.zeros((1,N),bool),x[:-1]]); e=((C<lu)&q,(C>hu)&q)
    else: su,gi=p.prima(C>h),p.prima(C<l); e=(C<lu,C>hu)
    ok=p.rk<=prime; seg=np.where(su&bs&ok&(lato>=0),1,np.where(gi&~bs&ok&(lato<=0),-1,0)); seg=np.vstack([np.zeros((rit,N),int),seg[:T-rit]]) if rit else seg; return dict(seg=seg,stopd=1.5*p.adr,esci=e)
def misura(n,k,costo=1.,taglio='2020-01-01'):
    E,ops,_=p.gira(**k,costo=costo); 
    # i corti pagano il finanziamento come i lunghi: si toglie dal conto, operazione per operazione, nel giorno d'uscita
    r=regolata(E); d=pd.Series(E,p.ore)[23::24]; c=np.zeros(p.T//24)
    for t0,t1,j,s,g,R in ops:
        if s<0: c[int(t1)//24]+=.0001*(t1-t0)/8*costo*min(.0075/max(g/R if R else .1,.005),.15)
    f=pd.Series(c,d.index).reindex(r.index); s=(regolata(E)/d.pct_change().reindex(r.index).replace(0,np.nan)).ffill().fillna(1); r=r-f*s.clip(0,1.5); b=pd.Series(np.asarray(p.F)[23::24,p.btc],d.index).pct_change().reindex(r.index).fillna(0); w=(1+r).cumprod(); o=dict(regola=n,n=len(ops),vinti=round(100*float((ops[:,4]>0).mean()),1),R=round(float(ops[:,5].mean()),3),senza_migliori_10=round(float(np.sort(ops[:,5])[:-10].mean()),3),anno=round(100*(float(w.iloc[-1])**(365/len(r))-1),1),calo=round(100*float((w/w.cummax()-1).min()),1),sharpe=round(float(r.mean()/r.std()*365**.5),2),per_anno={int(y):round(100*float((1+z).prod()-1),1) for y,z in r.groupby(r.index.year)})
    o['serie']={str(a)[:10]:round(float(x),5) for a,x in r.items()} if n=='base' and costo==1 else None
    if not all(len(q) and q.std()>0 for q in(b[b.index<taglio],b[b.index>=taglio])): raise SystemExit(f'confronto con Bitcoin impossibile: giorni {len(b)}, dal {b.index[0]:%Y-%m-%d}, prima {int((b[b.index<taglio]!=0).sum())}, dopo {int((b[b.index>=taglio]!=0).sum())}, operazioni {len(ops)}')
    for z,m in(('t',r.index>'2000'),('t_1',r.index<taglio),('t_2',r.index>=taglio)): x=r[m]; o[z]=round(float(p.tnw(x.to_numpy(),np.column_stack([np.ones(len(x)),b[m]]))[1]),2); o['anno'+z[1:]]=round(100*(float((1+x).prod())**(365/len(x))-1),1)
    return o
if __name__=='__main__':
    dove,fase=sys.argv[1:3]; p.prepara(dove); G=dict(base={},**{'10/5':dict(a=10,b=5),'30/15':dict(a=30,b=15),'40/20':dict(a=40,b=20),'55/20':dict(a=55,b=20),'Bitcoin a 30':dict(mb=30),'Bitcoin a 100':dict(mb=100),'ogni ora':dict(ore24=False),'prime 20':dict(prime=20),'solo lunghi':dict(lato=1),'solo corti':dict(lato=-1)}); out=[]
    if fase!='aperti':
        G={k:v|dict(ore24=False) for k,v in G.items() if k!='ogni ora'}|{'ritardo di un\'ora':dict(ore24=False,rit=1)}
    if fase=='chiusi': G={k:G[k] for k in('base','solo lunghi','solo corti')}; i0=int(np.searchsorted(p.ore,pd.Timestamp('2022-01-01')))
    for n,k in G.items():
        q=regola(**k)
        if fase=='chiusi': q['seg'][:i0]=0
        tg='2020-01-01' if fase!='chiusi' else '2024-07-01'; a=misura(n,q,taglio=tg); a['anno_costi_doppi']=misura(n,q,2.,tg)['anno']
        if n=='base':
            c=[]
            for s in range(10):
                g=np.random.default_rng(s); w=q['seg']; z=np.zeros_like(w)
                for t in np.flatnonzero((w!=0).any(1)): U=np.flatnonzero(p.ok[t]); j=g.permutation(U)[:(w[t]!=0).sum()]; z[t,j]=g.choice([-1,1],len(j))
                c.append(misura('caso',q|dict(seg=z),taglio=tg)['sharpe'])
            a['sharpe_a_caso']=sorted(c)
        out.append(a); print(json.dumps({x:v for x,v in a.items() if x!='serie'},ensure_ascii=False),flush=True)
    b=pd.Series(np.asarray(p.F)[23::24,p.btc],p.ore[23::24]); b=b['2021-12-31':] if fase=='chiusi' else b.dropna()
    json.dump(dict(bitcoin_per_anno={int(y):round(100*float(z.iloc[-1]/z.iloc[0]-1),1) for y,z in b.groupby(b.index.year)},fonte='Binance Vision, CC BY-NC-SA 4.0; solo statistiche',fase=fase,risultati=out),open(f'{dove}/risultati/giro2_{fase}.json','w'),ensure_ascii=False,indent=1)
