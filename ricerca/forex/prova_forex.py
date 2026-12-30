import gzip, io, json, os, re, sys, time, concurrent.futures as cf, numpy as np, pandas as pd, requests
from motore import Mercato
P='AUDCAD AUDCHF AUDJPY AUDNZD CADCHF EURAUD EURCHF EURGBP EURJPY EURUSD GBPCHF GBPJPY GBPNZD GBPUSD NZDCAD NZDCHF NZDJPY NZDUSD USDCAD USDCHF USDJPY'.split(); U='https://candledata.fxcorporate.com/H1/{}/{}/{}.csv.gz'
S=requests.Session(); S.mount('https://',requests.adapters.HTTPAdapter(pool_maxsize=6))
def uno(a):
    for i in range(5):
        try:
            r=S.get(U.format(*a),timeout=40)
            if r.status_code==200: b=r.content; b=gzip.decompress(b) if b[:2]==b'\x1f\x8b' else b; return pd.read_csv(io.BytesIO(b.replace(b'\x00',b'')))
            if r.status_code in(403,404): return None
        except requests.RequestException: pass
        time.sleep(2**i)
    return None
def scarica(dove,anni):
    prova={a:uno(('EURUSD',a,10)) for a in anni}; ci=[a for a in anni if prova[a] is not None]; print('anni presenti nell\'archivio:',ci)
    if not ci: raise SystemExit('archivio FXCM: nessun file trovato, mi fermo')
    print('colonne:',list(prova[ci[0]].columns)); k=[(p,a,w) for p in P for a in ci for w in range(1,54)]
    with cf.ThreadPoolExecutor(6) as ex: R=list(ex.map(uno,k))
    D={}
    for p in P:
        x=pd.concat([r for (q,_,_),r in zip(k,R) if q==p and r is not None]); x.index=pd.to_datetime(x.pop(x.columns[0]),format='mixed'); D[p]=x[~x.index.duplicated()].sort_index()
    pd.to_pickle(D,f'{dove}/forex.pkl'); print({p:len(x) for p,x in D.items()})
def carica(dove,fino):
    D=pd.read_pickle(f'{dove}/forex.pkl'); ix=sorted(set().union(*[x.index for x in D.values()])); ix=pd.DatetimeIndex(ix); ix=ix[(ix<fino)]; ix=ix[~((ix.dayofweek==5)|((ix.dayofweek==4)&(ix.hour>=22))|((ix.dayofweek==6)&(ix.hour<21)))]
    f=lambda c:np.column_stack([pd.to_numeric(D[p][c],errors='coerce').reindex(ix).to_numpy(float) for p in P]); q={a:(f('Bid'+a)+f('Ask'+a))/2 for a in('Open','High','Low','Close')}; sp=(f('AskClose')-f('BidClose'))/q['Close']/2
    H=np.fmax(q['High'],np.fmax(q['Open'],q['Close'])); L=np.fmin(q['Low'],np.fmin(q['Open'],q['Close'])); gg=((ix+pd.Timedelta(hours=2)).normalize()); g=gg.year*10000+gg.month*100+gg.day
    return Mercato(q['Open'],H,L,q['Close'],ix,np.maximum(sp,0)+.00005,.015/(24*260),np.zeros(len(ix),bool),g.to_numpy()),sp
def regole(m):
    T,N=m.T,m.N; h=m.ore.hour.to_numpy(); dw=m.ore.dayofweek.to_numpy(); F=pd.DataFrame(m.F); C=m.F; R=lambda a,n:pd.DataFrame(a).rolling(n,min_periods=int(n*.8)); hh=lambda n:R(m.H,n).max().to_numpy(); ll=lambda n:R(m.L,n).min().to_numpy()
    def sh(a,k): b=np.full(a.shape,np.nan); b[k:]=a[:-k]; return b
    pr=lambda x:x&~np.vstack([np.zeros((1,N),bool),x[:-1]]); adr=R((hh(24)-ll(24))/C,336).mean().to_numpy(); r1=F.pct_change(fill_method=None).to_numpy(); sg=R(r1,336).std().shift(1).to_numpy(); vivo=np.isfinite(m.C)&np.isfinite(adr)
    lc=lambda a,b:np.where(a&vivo,1,np.where(b&vivo,-1,0)); q=lambda *x:np.isin(h,x)[:,None]; z=np.zeros((T,N),bool); esc=lambda ora:(np.broadcast_to(q(ora),(T,N)),)*2
    ult=lambda x,ora:pd.DataFrame(np.where(q(ora),x,np.nan)).ffill(limit=30).to_numpy()   # valore alla chiusura dell'ultima barra di quell'ora
    lon=m.ore.tz_localize('UTC').tz_convert('Europe/London').hour.to_numpy(); ultL=lambda x,o:pd.DataFrame(np.where((lon==o)[:,None],x,np.nan)).ffill(limit=30).to_numpy()
    nh,nl=ult(hh(9),6),ult(ll(9),6); w=(nh-nl)/C; med=pd.DataFrame(np.where(q(6),w,np.nan)).rolling(480,min_periods=10).median().to_numpy(); med=pd.DataFrame(med).ffill(limit=30).to_numpy(); mat=q(7,8,9,10); K={}
    def primo(x):
        k=pd.DataFrame(x.astype(int)).groupby(m.giorno).cumsum().to_numpy(); return x&(k==1)
    a,b=mat&(C>nh),mat&(C<nl); p=primo(a|b); K['rottura della notte']=dict(seg=lc(p&a,p&b),stopd=.5*adr,esci=esc(19)); s=w<.7*med; K['rottura della notte, notti strette']=dict(seg=lc(p&a&s,p&b&s),stopd=.5*adr,esci=esc(19))
    mv=C/ultL(C,11)-1; f=(lon==15)[:,None]; K['contro il fissaggio, sera']=dict(seg=lc(f&(mv<-.5*adr),f&(mv>.5*adr)),stopd=.75*adr,esci=esc(20)); K['contro il fissaggio, 24 ore']=dict(seg=lc(f&(mv<-.5*adr),f&(mv>.5*adr)),stopd=.75*adr,maxh=24)
    us=np.array([1 if x[:3]=='USD' else -1 if x[3:]=='USD' else 0 for x in P]); K['dollaro prima dei fissaggi']=dict(seg=(np.where(q(6)&vivo,us,0)),stopd=adr,maxh=8); K['dollaro dopo i fissaggi']=dict(seg=np.where(q(15)&vivo,-us,0),stopd=adr,maxh=5)
    d=C/ult(C,20)-1; n=q(22,23,0,1,2); a,b=n&(d<-.3*adr),n&(d>.3*adr); K['rientro notturno']=dict(seg=lc(pr(a),pr(b)),stopd=.5*adr,esci=esc(5),prio=np.abs(d)/adr); K['rientro notturno, incroci']=dict(seg=lc(pr(a),pr(b))*(us==0),stopd=.5*adr,esci=esc(5),prio=np.abs(d)/adr)
    for x,y in((20,10),(55,20)): K[f'tendenza {x}/{y}']=dict(seg=lc(pr(C>sh(hh(24*x),1)),pr(C<sh(ll(24*x),1))),stopd=1.5*adr,esci=(C<sh(ll(24*y),1),C>sh(hh(24*y),1)))
    r20=C/sh(C,480)-1; lu=((dw==0)&(h==6))[:,None]; K['spinta a 20 giorni']=dict(seg=lc(lu&(r20>2*adr),lu&(r20<-2*adr)),stopd=1.5*adr,maxh=120,prio=np.abs(r20)/adr)
    m50=R(C,1200).mean().to_numpy(); a,b=pr(C<sh(ll(72),1))&(C>m50),pr(C>sh(hh(72),1))&(C<m50); e=(C>sh(hh(24),1),C<sh(ll(24),1)); K['ritracciamento']=dict(seg=lc(a,b),stopd=1.5*adr,esci=e,maxh=120); K['ritracciamento concorde']=dict(seg=lc(a&(r20>0),b&(r20<0)),stopd=1.5*adr,esci=e,maxh=120)
    i=(C-ll(24))/(hh(24)-ll(24)+1e-12); K['chiusura estrema']=dict(seg=lc(q(20)&(i<.1),q(20)&(i>.9)),stopd=adr,maxh=24)
    a,b=r1>4*sg,r1<-4*sg; pz=np.abs(r1)/sg; K['scossa, si segue 4 ore']=dict(seg=lc(a,b),stopd=.75*adr,maxh=4,prio=pz); K['scossa, si segue 24 ore']=dict(seg=lc(a,b),stopd=.75*adr,maxh=24,prio=pz); K['scossa, contro 4 ore']=dict(seg=lc(b,a),stopd=.75*adr,maxh=4,prio=pz)
    ap=np.r_[False,(m.ore[1:]-m.ore[:-1])>pd.Timedelta(hours=30)][:,None]; g=m.O/sh(C,1)-1; a,b=ap&(g<-.3*adr),ap&(g>.3*adr); lun=np.broadcast_to(((dw==0)&(h==19))[:,None],(T,N)); K['salto della domenica, contro']=dict(seg=lc(a,b),stopd=.75*adr,esci=(lun,lun),maxh=30); K['salto della domenica, si segue']=dict(seg=lc(b,a),stopd=.75*adr,esci=(lun,lun),maxh=30)
    return K
if __name__=='__main__':
    dove,fase=sys.argv[1:3]
    if fase!='aperti' and not os.path.exists('ricerca/forex/APERTURA.md'): raise SystemExit('anni chiusi')
    if not os.path.exists(f'{dove}/forex.pkl'): scarica(dove,range(2012,2019 if fase=='aperti' else 2027))
    m,sp=carica(dove,'2019-01-01' if fase=='aperti' else '2100'); hs={int(o):round(float(np.nanmedian(sp[m.ore.hour==o])*2e4),2) for o in range(24)}; print('spread mediano per ora, punti base:',hs)
    json.dump(dict(fonte='FXCM, dati a uso personale; solo statistiche',fase=fase,dal=str(m.ore[0])[:10],al=str(m.ore[-1])[:10],spread_per_ora=hs,risultati=m.esame(regole(m),20160101 if fase=='aperti' else 20190101,24)),open(f'{dove}/risultati/forex_{fase}.json','w'),ensure_ascii=False,indent=1)
