"""Moneta vera contro future venduto: finanziamento dei perpetui e premio dei future con scadenza. Regole in CARRY.md. Le barre restano in memoria."""
import csv, io, json, sys, time, zipfile, concurrent.futures as cf, datetime as dt
import numpy as np, pandas as pd
import scarica_crypto as sc
def file_(k):
    r=sc.prendi(sc.ARCHIVIO+k)
    if r.status_code!=200: return []
    z=zipfile.ZipFile(io.BytesIO(r.content)); return [x for x in csv.reader(io.TextIOWrapper(z.open(z.namelist()[0]))) if x and x[0].isdigit()]
def elenco(p,m0,m1): return [k for k in sc.elenca(p) if k.endswith('.zip') and m0<=k[-11:-4]<=m1]
def unisci(ks):
    with cf.ThreadPoolExecutor(6) as ex: return [r for x in ex.map(file_,ks) for r in x]
ms=lambda t:pd.to_datetime(int(t)//(1000 if int(t)>10**14 else 1),unit='ms')
def finanz(tipo,s,m0,m1): R=unisci(elenco(f'data/futures/{tipo}/monthly/fundingRate/{s}/',m0,m1)); return pd.Series({ms(r[0]).round('h'):float(r[-1]) for r in R}).sort_index()
def candele(p,m0,m1): R=unisci(elenco(p,m0,m1)); d=pd.DataFrame({ms(r[0]):[float(r[2]),float(r[4])] for r in R},index=['h','k']).T.sort_index(); return d
def yahoo(s):
    import yfinance as yf; x=yf.download(s,start='2017-01-01',auto_adjust=False,progress=False,threads=False); x.columns=[c[0] if isinstance(c,tuple) else c for c in x.columns]; return x['Close'].dropna()
def tratti(seg,entra,esce,stop,pnl,costo,fine=None):
    """seg: segnale noto alla fine del giorno t; pnl[t]: rendimento per unita' di ammontare nel giorno t. Entra alla fine di t e guadagna da t+1"""
    T=len(seg); w=np.zeros(T); c=np.zeros(T); op=[]; st=False; cum=0.; t0=0
    for t in range(1,T):
        if st:
            x=pnl[t] if np.isfinite(pnl[t]) else 0.; w[t]=1; cum+=x; via='stop' if stop and cum<=-stop else 'segnale' if seg[t]<esce else 'scadenza' if fine is not None and fine[t] else 'fine' if t==T-1 else None
            if via: c[t]+=costo; op.append((t0,t,cum-2*costo,via)); st=False
        if not st and np.isfinite(seg[t]) and seg[t]>entra and t<T-1 and not (fine is not None and fine[t]): st=True; t0=t; cum=0.; c[t]+=costo
    return w,c,op
def conto(n,parti,rf,cap,taglio,per,an=365):
    """parti: lista di (w,c,op,pnl,cal) una per moneta, a meta' capitale l'una"""
    cal=parti[0][4]; r=sum((p[0]*np.nan_to_num(p[3])-p[1])/cap/len(parti) for p in parti); occ=sum(p[0]/len(parti) for p in parti); x=pd.Series(r-occ*rf.reindex(cal).ffill().fillna(0).to_numpy()/an,cal)[per[0]:per[1]]; op=pd.DataFrame([(cal[a],cal[b],g,v) for p in parti for a,b,g,v in p[2]],columns='da a g via'.split())
    if not len(op): return dict(regola=n,n=0)
    t=lambda z:float(z.mean()/z.std()*len(z)**.5) if len(z)>5 and z.std()>0 else None; E=(1+x).cumprod(); m=x.groupby(x.index.to_period('M')).sum(); g=op.g.sort_values(ascending=False); ac=x.autocorr(1); nw=t(x)*np.sqrt(1/max(1+2*sum((1-k/8)*(x.autocorr(k) or 0) for k in range(1,8)),.2)) if t(x) else None
    return dict(regola=n,n=len(op),vinte=round((op.g>0).mean()*100),bp=round(op.g.mean()*1e4),peggiore_op_bp=round(op.g.min()*1e4),giorni=round((op.a-op.da).dt.days.mean(),1),dentro=round(float(occ.mean())*100),extra_anno=round(100*((E.iloc[-1])**(an/len(x))-1),2),calo=round(100*float((E/E.cummax()-1).min()),2),sharpe=round(float(x.mean()/x.std()*365**.5),2),t=round(t(x),2),t_nw=round(float(nw),2) if nw else None,t_mesi=round(t(m),2),meta=[round(float(z.mean()*an*100),2) for z in(x[:taglio],x[taglio:])],peggior_giorno_bp=round(x.min()*1e4),stop=int((op.via=='stop').sum()),somma=round(float(op.g.sum())*1e4),dieci=round(float(g[:10].sum())*1e4),anni={str(k):round(float(v)*100,2) for k,v in x.groupby(x.index.year).sum().items()})
def prove(m0='2019-12',m1='2022-12',per=('2020-01-15','2022-12-31'),taglio='2021-06-30'):
    R=[]; D={}; su=lambda q:(R.append(q),print(json.dumps(q),flush=True))
    irx=yahoo('^IRX')/100; irx.index=pd.to_datetime(irx.index).tz_localize(None).normalize()
    for a in('BTC','ETH'):
        sp=candele(f'data/spot/monthly/klines/{a}USDT/1h/',m0,m1); um=candele(f'data/futures/um/monthly/klines/{a}USDT/1h/',m0,m1); cm=candele(f'data/futures/cm/monthly/klines/{a}USD_PERP/1h/',m0,m1); fu=finanz('um',a+'USDT',m0,m1); fc=finanz('cm',a+'USD_PERP',m0,m1); D[a]=dict(sp=sp,um=um,cm=cm,fu=fu,fc=fc); print(a,{k:(len(v),str(v.index[0])[:10],str(v.index[-1])[:10]) for k,v in D[a].items() if len(v)},flush=True)
    def pezzi(a,tipo,finestra=7):
        d=D[a]; p=d['um' if tipo=='um' else 'cm']; f=d['fu' if tipo=='um' else 'fc']; cal=pd.date_range(p.index[0].normalize()+pd.Timedelta(days=1),p.index[-1].normalize(),freq='D')       # chiusura del giorno = ultima ora prima di mezzanotte
        u=lambda s:s.groupby((s.index+pd.Timedelta(hours=1)).ceil('D')).last().reindex(cal).ffill(); S,F=u(d['sp'].k),u(p.k); ff=f.groupby(f.index.ceil('D')).sum().reindex(cal).fillna(0)
        fr=F/F.shift(1)-1; sr=S/S.shift(1)-1; pnl=(ff*1.0-fr+sr) if tipo=='um' else ((1+sr)/(1+fr)-1+ff); an=ff.rolling(finestra).mean()*365; base=(F/S-1)
        hh=p.h.rolling(24).max()/p.k.shift(24)-1; return an.to_numpy(),pnl.to_numpy(),cal,base,hh,ff
    def k1(n,tipo='um',monete=('BTC','ETH'),entra=.15,esce=.05,fin=7,stop=.03,mult=1.,sempre=False,caso=None):
        P=[]
        for a in monete:
            an,pnl,cal,base,hh,ff=pezzi(a,tipo,fin); s=an.copy()
            if sempre: s=np.where(np.isfinite(an),9.,np.nan); 
            if caso is not None:      # stessa quota di tempo, tratti spostati nel tempo
                w,_,_=tratti(an,entra,esce,stop,pnl,0); g=np.random.default_rng(caso).integers(60,len(an)-60); s=np.where(np.roll(w,g)>0,9.,-9.)
            P.append((*tratti(s,entra,esce,None if sempre else stop,pnl,(.0010+.0005+.0004)*mult),pnl,cal))
        P2=[]; c0=max(p[4][0] for p in P); c1=min(p[4][-1] for p in P); z=pd.date_range(c0,c1,freq='D')
        for w,c,op,pnl,cal in P: i=cal.get_loc(c0); k=i+len(z); P2.append((w[i:k],c[i:k],[(a-i,b-i,g,v) for a,b,g,v in op if a>=i and b<k],pnl[i:k],z))
        return conto(n,P2,irx,1.5 if tipo=='um' else 1.,taglio,per)
    su(k1('K1 perpetuo in dollari','um')); su(k1('K1b perpetuo in moneta (finanziamento in archivio solo da luglio 2022)','cm'))
    for n,k in {'soglie 10/0':dict(entra=.10,esce=0.),'soglie 20/10':dict(entra=.20,esce=.10),'soglie 30/10':dict(entra=.30,esce=.10),'media 1 giorno':dict(fin=1),'media 3 giorni':dict(fin=3),'media 30 giorni':dict(fin=30),'solo Bitcoin':dict(monete=('BTC',)),'solo Ether':dict(monete=('ETH',)),'senza stop':dict(stop=None),'costi doppi':dict(mult=2.),'sempre dentro':dict(sempre=True)}.items(): su(k1('K1 '+n,**k))
    z=[k1('caso',caso=i) for i in range(20)]; z=[q for q in z if q.get('n')]; su(dict(regola='K1 giorni a caso, media di 20',extra_anno=round(float(np.mean([q['extra_anno'] for q in z])),2),sharpe=round(float(np.mean([q['sharpe'] for q in z])),2)))
    for a in('BTC','ETH'):
        an,pnl,cal,base,hh,ff=pezzi(a,'um'); w,_,_=tratti(an,.15,.05,.03,pnl,0); q=pd.Series(w,cal); den=q.reindex(hh.index,method='ffill')>0; F_=D[a]['um'].k; F_=F_.groupby((F_.index+pd.Timedelta(hours=1)).ceil('D')).last().reindex(cal).ffill().to_numpy(); rif=None; agg=0
        for t in range(1,len(cal)):
            if w[t] and not w[t-1]: rif=F_[t-1]
            if w[t] and rif and (.5*rif-(F_[t]-rif))/F_[t]<.2: agg+=1; rif=F_[t]
        b=base[per[0]:per[1]]; su(dict(regola=f'{a}: rischi',finanziamento_medio_anno={str(k):round(float(v)*365*100,1) for k,v in ff.groupby(ff.index.year).mean().items()},giorni_negativi=round(float((ff[per[0]:per[1]]<0).mean())*100),peggior_giorno_spot_contro_perpetuo_bp=round(float(np.nanmin(pnl))*1e4),premio_max=round(float(b.max())*100,2),premio_min=round(float(b.min())*100,2),rialzo_24_ore_max_dentro=round(float(hh[den].max())*100,1),margine_aggiunto_volte=agg,rialzo_24_ore_max=round(float(hh.max())*100,1)))
    # K2: future con scadenza in moneta
    P=[]
    for a in('BTC','ETH'):
        nomi=sorted({k.split('/')[-2] for k in sc.elenca('data/futures/cm/monthly/klines/',True) if f'/{a}USD_2' in k}); S=D[a]['sp'].k; S=S.groupby((S.index+pd.Timedelta(hours=1)).ceil('D')).last(); C={}
        for n in nomi:
            sc_=pd.Timestamp('20'+n[-6:]); 
            if sc_>pd.Timestamp(per[1])+pd.Timedelta(days=100): continue
            c=candele(f'data/futures/cm/monthly/klines/{n}/1d/',m0,m1)
            if len(c): C[sc_]=pd.Series(c.k.to_numpy(),c.index+pd.Timedelta(days=1))
        cal=S.index; T=len(cal); s=np.full(T,np.nan); pnl=np.zeros(T); fine=np.zeros(T,bool); att=None; print(a,'scadenze',[str(x)[:10] for x in C],flush=True)
        for t in range(1,T):
            g=cal[t]
            if att is not None: v=C[att]; x,y=v.get(g,np.nan),v.get(cal[t-1],np.nan); pnl[t]=(S.iloc[t]/S.iloc[t-1])/(x/y)-1 if np.isfinite(x) and np.isfinite(y) else 0.
            if att is None or (att-g).days<=1: fine[t]=att is not None; ok=[k for k,v in C.items() if 20<=(k-g).days<=100 and g in v.index]; att=min(ok) if ok else None
            if att is not None and g in C[att].index: s[t]=(C[att][g]/S.iloc[t]-1)/max((att-g).days,1)*365
        P.append((*tratti(s,.10,.02,.03,pnl,.0019,fine),pnl,cal))
    su(conto('K2 future con scadenza, in moneta',P,irx,1.,taglio,per))
    # K3: CME e ETP
    f=yahoo('BTC=F'); f.index=pd.to_datetime(f.index).tz_localize(None).normalize(); h=D['BTC']['sp'].k; import zoneinfo; ora=[pd.Timestamp(dt.datetime(x.year,x.month,x.day,14,tzinfo=zoneinfo.ZoneInfo('America/Chicago'))).tz_convert('UTC').tz_localize(None) for x in f.index]; S=pd.Series(h.reindex(ora).to_numpy(),f.index); ok=S.notna()&f.notna(); S,f=S[ok],f[ok]; cal=S.index
    def scad(x):
        e=x+pd.offsets.MonthEnd(0); e=e-pd.Timedelta(days=(e.weekday()-4)%7); return e
    E=[]
    for x in cal: e=scad(x); E.append(e if x<=e else scad(x+pd.offsets.MonthBegin(1)))
    E=pd.DatetimeIndex(E); giorni=(E-cal).days.to_numpy(); s=((f/S-1).to_numpy()/np.maximum(giorni,1)*365)-irx.reindex(cal).ffill().fillna(0).to_numpy(); T=len(cal); pnl=np.r_[0,(S/S.shift(1)-f/f.shift(1)).to_numpy()[1:]]-.005/252; cambio=np.r_[False,E[1:]!=E[:-1]]; pnl[cambio]=0.; fine=np.zeros(T,bool); fine[giorni<=4]=True; s=np.where(giorni>=11,s,np.where(s>.02,.05,s))
    su(conto('K3 ETP contro micro future CME',[(*tratti(s,.10,.02,.03,pnl,.0015,fine),pnl,cal)],irx,1.5,taglio,per,252)); q=pd.Series((f/S-1).to_numpy(),cal)[per[0]:per[1]]; su(dict(regola='K3: premio CME sullo spot',media=round(float(q.mean())*100,2),peggiore=round(float(q.min())*100,2),migliore=round(float(q.max())*100,2),sopra_soglia=round(float((s[(cal>=per[0])]>.10).mean())*100)))
    return R
if __name__=='__main__':
    dove=sys.argv[1]; ch=len(sys.argv)>2 and sys.argv[2]=='chiusi'
    if ch and 'CARRY' not in open('ricerca/crypto/APERTURA.md').read(): raise SystemExit('anni chiusi')
    R=prove('2022-11','2026-11',('2023-01-01','2026-11-30'),'2024-12-31') if ch else prove(); json.dump(dict(fonte='Binance Vision (CC BY-NC-SA 4.0), Yahoo; solo statistiche',risultati=R),open(f'{dove}/risultati/carry_{"chiusi" if ch else "aperti"}.json','w'),indent=1)
