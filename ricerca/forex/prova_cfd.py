import json, os, sys, numpy as np, pandas as pd
from motore import Mercato
P='SPY QQQ IWM DIA EEM FEZ EWJ GLD SLV USO UNG TLT'.split(); BP=np.array([1,1,2,1.5,3,3,4,1.5,4,5,10,2])/1e4; B=78
def scarica(dove,a):
    sys.path.insert(0,'ricerca/alpaca'); import scarica_alpaca as s; R=[]; an=pd.Timestamp('2016-01-04')
    while an<pd.Timestamp(a):
        f=min(an+pd.Timedelta(days=60),pd.Timestamp(a))
        for x in P: R+=[(x,b['t'],b['o'],b['h'],b['l'],b['c'],b['v']) for _,b in s.barre([x],str(an)[:10],str(f)[:10],'5Min',adj='all')]
        an=f+pd.Timedelta(days=1)
    pd.DataFrame(R,columns=list('stohlcv')).to_pickle(f'{dove}/cfd.pkl'); print(len(R),'barre')
def carica(dove):
    x=pd.read_pickle(f'{dove}/cfd.pkl').drop_duplicates(['s','t']); t=pd.to_datetime(x.t,utc=True).dt.tz_convert('America/New_York').dt.tz_localize(None); k=(t.dt.hour*60+t.dt.minute-570)//5; x=x.assign(g=t.dt.normalize(),k=k)[(k>=0)&(k<B)]
    n=x[x.s=='SPY'].groupby('g').size(); gg=n.index[n>=B-1]; x=x[x.g.isin(gg)]; ix=pd.MultiIndex.from_product([gg,range(B)]); f=lambda c:x.pivot_table(index=['g','k'],columns='s',values=c).reindex(ix)[P].to_numpy(float); O,H,L,C,V=map(f,'ohlcv')   # mezze giornate fuori
    ore=ix.get_level_values(0)+pd.to_timedelta(ix.get_level_values(1)*5+570,unit='m'); C=pd.DataFrame(C).ffill(limit=12).to_numpy(); O=np.where(np.isfinite(O),O,np.vstack([C[:1],C[:-1]])); H=np.fmax(H,np.fmax(O,C)); L=np.fmin(L,np.fmin(O,C)); g=ore.year*10000+ore.month*100+ore.day
    m=Mercato(O,H,L,C,ore,np.tile(BP,(len(ix),1)),.05/(252*B),np.tile(np.arange(B)==B-1,len(gg)),g.to_numpy()); m.V=np.nan_to_num(V); return m
def regole(m):
    T,N=m.T,m.N; G=T//B; C=m.F; c3=lambda a:a.reshape(G,B,N); k=np.tile(np.arange(B),G)[:,None]; rip=lambda a:np.repeat(a,B,0); ie=lambda a,n=1:np.vstack([np.full((n,N),np.nan),a[:-n]])
    oo,hh,ll,cc=c3(m.O)[:,0],np.nanmax(c3(m.H),1),np.nanmin(c3(m.L),1),c3(C)[:,-1]; dm=lambda a,n:pd.DataFrame(a).rolling(n,min_periods=int(n*.8)).mean().to_numpy(); adr=rip(ie(dm((hh-ll)/cc,14))); cp,op=rip(ie(cc)),rip(oo); m50,m200=rip(ie(dm(cc,50))),rip(ie(dm(cc,200))); vivo=np.isfinite(adr)&np.isfinite(C)
    lc=lambda a,b:np.where(a&vivo,1,np.where(b&vivo,-1,0)); z=np.zeros((T,N),bool); al=lambda i:c3(C)[:,i]   # chiusura della barra i
    dopo=C/op-1; mv=c3(np.abs(dopo)); band=np.full(mv.shape,np.nan)
    x=pd.DataFrame(mv.reshape(G,-1)).rolling(14,min_periods=12).mean().shift(1).to_numpy().reshape(G,B,N).reshape(T,N); tp=(m.H+m.L+C)/3*np.maximum(m.V,1e-9); vw=(np.nancumsum(c3(tp),1)/np.nancumsum(c3(np.maximum(m.V,1e-9)),1)).reshape(T,N)
    idx=np.array([p in('SPY','QQQ') for p in P])[None]; K={}; mez=k%6==5
    p30=rip(al(5))/cp-1; a,b=(k==71)&(p30>0),(k==71)&(p30<0); K['prima mezz\'ora']=dict(seg=lc(a,b),stopd=adr,intraday=True); f=np.abs(p30)>.3*adr; K['prima mezz\'ora, forte']=dict(seg=lc(a&f,b&f),stopd=adr,intraday=True)
    su,gi=np.maximum(op,cp)*(1+x),np.minimum(op,cp)*(1-x); t=mez&(k<72); a,b=t&(C>su)&(C>vw),t&(C<gi)&(C<vw); u=(C<vw)&mez,(C>vw)&mez; K['zona di rumore']=dict(seg=lc(a,b),stopd=adr,esci=u,intraday=True); K['zona di rumore, SPY e QQQ']=dict(seg=lc(a&idx,b&idx),stopd=adr,esci=u,intraday=True); K['zona di rumore, lato della media a 50']=dict(seg=lc(a&(cp>m50),b&(cp<m50)),stopd=adr,esci=u,intraday=True)
    h30,l30=rip(np.nanmax(c3(m.H)[:,:6],1)),rip(np.nanmin(c3(m.L)[:,:6],1)); v30=c3(m.V)[:,:6].sum(1); rv=rip(v30/ie(dm(v30,14)))
    def primo(q): w=np.cumsum(c3(q.astype(int)),1).reshape(T,N); return q&(w==1)
    t=(k>=6)&(k<66); a,b=t&(C>h30),t&(C<l30); p=primo(a|b); d=np.where(C>h30,C/l30-1,h30/C-1); K['primi 30 minuti']=dict(seg=lc(p&a,p&b),stopd=np.minimum(d,adr),intraday=True); K['primi 30 minuti, con volume']=dict(seg=lc(p&a&(rv>1.5),p&b&(rv>1.5)),stopd=np.minimum(d,adr),intraday=True)
    g=op/cp-1; a,b=(k==0)&(g>.5*adr),(k==0)&(g<-.5*adr); K['salto d\'apertura, contro']=dict(seg=lc(b,a),stopd=.75*adr,intraday=True); K['salto d\'apertura, a favore']=dict(seg=lc(a,b),stopd=.75*adr,intraday=True)
    a=(k==71)&(dopo<-adr); K['caduta in giornata']=dict(seg=lc(a,z),stopd=1.5*adr,maxh=84); K['caduta in giornata, sopra la media a 200']=dict(seg=lc(a&(cp>m200),z),stopd=1.5*adr,maxh=84)
    hg,lg=np.maximum.accumulate(c3(m.H),1).reshape(T,N),np.minimum.accumulate(c3(m.L),1).reshape(T,N); t=(k>=12)&(k<66); a,b=t&(hg/op-1>.5*adr)&(C>op)&(m.L<=vw)&(C>vw),t&(1-lg/op>.5*adr)&(C<op)&(m.H>=vw)&(C<vw); p=primo(a|b); K['ritorno alla media pesata']=dict(seg=lc(p&a,p&b),stopd=.4*adr,intraday=True); K['ritorno alla media pesata, SPY e QQQ']=dict(seg=lc(p&a&idx,p&b&idx),stopd=.4*adr,intraday=True)
    a,b=(k==41)&(dopo<-.75*adr),(k==41)&(dopo>.75*adr); K['pomeriggio contro mattina']=dict(seg=lc(a,b),stopd=.75*adr,intraday=True)
    r=lambda a,n,f:rip(ie(getattr(pd.DataFrame(a).rolling(n),f)().to_numpy())); a=primo(C>r(hh,20,'max'))&(cp<r(hh,20,'max')); e=(C<r(ll,10,'min'),z); mp=np.array([p in('GLD','SLV','USO','UNG') for p in P])[None]; K['rottura a 20 giorni']=dict(seg=lc(a,z),stopd=1.5*adr,esci=e); K['rottura a 20 giorni, materie prime']=dict(seg=lc(a&mp,z),stopd=1.5*adr,esci=e)
    return K
if __name__=='__main__':
    dove,fase=sys.argv[1:3]
    if fase!='aperti' and not os.path.exists('ricerca/forex/APERTURA.md'): raise SystemExit('anni chiusi')
    if sys.argv[3:]==['scarica']: scarica(dove,'2021-12-31' if fase=='aperti' else '2026-12-29'); raise SystemExit
    m=carica(dove); print(m.T//B,'giorni'); json.dump(dict(fonte='Alpaca, barre di 5 minuti; solo statistiche',fase=fase,dal=str(m.ore[0])[:10],al=str(m.ore[-1])[:10],risultati=m.esame(regole(m),20190101 if fase=='aperti' else 20220101,B,bench=0)),open(f'{dove}/risultati/cfd_{fase}.json','w'),ensure_ascii=False,indent=1)
