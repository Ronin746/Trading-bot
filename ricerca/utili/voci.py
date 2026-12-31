"""Operazioni dopo depositi 8-K meno letti, fine del silenzio, raggruppamenti. Regole in REGOLE.md, 'Altri fatti depositati'."""
import gzip, json, os; import numpy as np, pandas as pd; import utili as u, rotture as r
from depositi import buoni, eventi
def prove(d,E0,J,no,da='2016-04-01',a='2021-12-31',meta='2019-01'):
    m=u.M(d,E0,no,da,a); U=m.U; T,N=d.k.shape; R=[]; Y=json.load(gzip.open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'date_voci.json.gz'))); J=buoni(d,J,E0); B=[{**c,**Y.get(str(c['cik']),{})} for c in J]; ev=lambda t:eventi(d,B,t)
    ut=ev('2.02')|E0; q=lambda t:ev(t)&U&~ut; ecc=np.nan_to_num(m.ecc); vol=np.nan_to_num(m.vol)
    def su(n,S,lato=1,tiene=20):
        x=m.lancia(S,lato=lato,tiene=tiene,coperto=True)
        if len(x)<20: R.append(dict(regola=n,n=len(x))); print(n,len(x),flush=True); return
        y=r.misura(d,x,prestito=.10 if lato<0 else 0.); w=r.riga(y,n+', coperto',mezzo=meta); w['anno']={k:[len(v),round(v.R.mean(),2)] for k,v in y.groupby(y.g.str[:4])}; w['sedute']=int(y.g.nunique()); R.append(w if (w.get('t') or 0)<2.5 else {**w,'serie':u.serie(m,y,lato,True)}); print(json.dumps(w),flush=True)
    S=q('3.02'); su('K1 azioni a privati, corto 20',S,-1); su('K1 corto 5',S,-1,5); su('K1 a caso, corto',m.caso(S,21),-1)
    S=q('4.01'); su('K2 cambio revisore, corto 20',S,-1); su('K2 corto 60',S,-1,60); su('K2 a caso, corto',m.caso(S,22),-1)
    for k,v,n in(('K3','2.05','ristrutturazione'),('K6','5.02','uscita dirigenti')):
        S=q(v); su(f'{k} {n}, sale, compra',S&(ecc>=2)); su(f'{k} {n}, scende, corto',S&(ecc<=-2),-1)
        su(f'{k} a caso',m.caso(S&(np.abs(ecc)>=2),23))
    su('K4 svalutazione, corto 20',q('2.06'),-1); su('K5 avviso del listino, corto 20',q('3.01'),-1)
    g=pd.to_datetime(pd.Series(list(d.g))); Z={5:np.zeros((T,N),bool),10:np.zeros((T,N),bool)}; ix={s:i for i,s in enumerate(d.s)}; dvm=pd.DataFrame(d.k*d.V).rolling(10,min_periods=1).median().to_numpy(); nq=0
    for c in B:
        if not c.get('ipo'): continue
        for s in c['simboli']:
            z=ix.get(s)
            if z is None or no[z]: continue
            w=np.flatnonzero(np.isfinite(d.k[:,z]))
            if len(w)<60 or w[0]<=5: continue
            p=w[0]; x=pd.Timestamp(str(d.g[p]))
            if not any(0<=(x-pd.Timestamp(i[:10])).days<=400 for i in c['ipo']): continue
            t=int(np.searchsorted(g,x+pd.Timedelta(days=25))); nq+=1
            for a_ in Z:
                j=t-a_
                if p<j<T and d.G[j,z]>=5 and dvm[j,z]>=5e6: Z[a_][j,z]=True
            break
    print('collocamenti',nq,flush=True)
    # le quotazioni nuove non hanno ancora l'escursione a 20 sedute: si usa quella delle sedute che ci sono
    A0=m.A; m.A=np.where(np.isfinite(m.A)&(m.A>0),m.A,pd.DataFrame((d.h-d.l)/d.k).rolling(20,min_periods=3).mean().to_numpy()); dv0=m.dv; m.dv=np.where(np.isfinite(m.dv),m.dv,dvm)
    su('K7 fine silenzio, da -5 a +2',Z[5],1,7); su('K7 da -10 a +2',Z[10],1,12); su('K7 a caso',m.caso(Z[5],27),1,7); m.A=A0; m.dv=dv0
    f=d.k/d.G; S=np.zeros((T,N),bool)
    with np.errstate(all='ignore'): h=f[1:]/f[:-1]; S[1:]=(h<=.55)&(h>.002)&np.isfinite(h)
    S=S&(r.sh(d.eta)>=60)&~no&np.isfinite(d.k)&(d.G>=5)&(r.sh(d.med)>=2e6); su('K8 raggruppamento, corto 20',S,-1); su('K8 corto 60',S,-1,60); su('K8 a caso, corto',m.caso(S,28),-1)
    def k8(n,S,pres=.10,cop=True,**k):
        x=m.lancia(S,lato=-1,coperto=cop,**{'tiene':20,**k})
        if len(x)<15: R.append(dict(regola=n,n=len(x))); return
        y=r.misura(d,x,prestito=pres); w=r.riga(y,n,mezzo=meta); w['anno']={q_:[len(v),round(v.R.mean(),2)] for q_,v in y.groupby(y.g.str[:4])}; w['mediana_bp']=round(float(y.netto.median()*1e4)); w['peggiori']=[round(float(v)*100,1) for v in y.netto.nsmallest(5)]; R.append(w); print(json.dumps(w),flush=True)
    h5=np.zeros((T,N),bool); h5[1:]=np.nan_to_num(h,nan=9)<=.22
    k8('K8 base',S); k8('K8 10 sedute',S,tiene=10); k8('K8 40 sedute',S,tiene=40); k8('K8 apertura dopo',S,dopo=True); k8('K8 cinque in una',S&h5); k8('K8 oltre 10 milioni',S&(m.dv>=1e7)); k8('K8 prestito 50',S,.5); k8('K8 prestito 100',S,1.); k8('K8 senza stop',S,senza=True); k8('K8 oltre 10 dollari',S&(d.G>=10)); k8('K8 non coperta',S,cop=False); [k8(f'K8 a caso {i}',m.caso(S,40+i)) for i in range(3)]
    S=(ev('7.01')|ev('8.01'))&U&~ut&(vol>=3)
    for h in(20,60): su(f'K9 comunicato, sale, compra {h}',S&(ecc>=3),1,h); su(f'K9 comunicato, scende, corto {h}',S&(ecc<=-3),-1,h)
    su('K9 a caso, compra',m.caso(S&(ecc>=3),29)); su('K9 a caso, corto',m.caso(S&(ecc<=-3),30),-1); return R
