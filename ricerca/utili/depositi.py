"""Operazioni su azioni attorno ad altri depositi (aumenti di capitale, soci attivi, bilanci in ritardo) e a scadenze note (fine del blocco, divisioni, fine anno). Regole in REGOLE.md."""
import gzip, json; import numpy as np, pandas as pd; import utili as u, rotture as r
def eventi(d,J,tipo):
    """prima seduta in cui il deposito si puo' usare. J: societa' con simboli (gia' verificati) e depositi {tipo: [date]}"""
    T,N=d.k.shape; g=np.array(d.g); ix={s:i for i,s in enumerate(d.s)}; E=np.zeros((T,N),bool)
    for c in J:
        for x in c.get(tipo,[]):
            t=np.searchsorted(g,x[:10])
            if t<T and g[t]==x[:10] and x[11:]>='16:00': t+=1
            if t>=T: continue
            for s in c['simboli']:
                z=ix.get(s)
                if z is not None and np.isfinite(d.k[t,z]): E[t,z]=True; break
    return E
def buoni(d,J,E0):
    """tiene per ogni societa' solo i simboli confermati dal volume nelle sedute dei risultati (o l'unico presente, se i risultati sono meno di tre)"""
    ix={s:i for i,s in enumerate(d.s)}; o=[]
    for c in J: S=[s for s in c['simboli'] if s in ix and E0[:,ix[s]].any()]; o.append({**c,'simboli':S} if S else {**c,'simboli':[s for s in c['simboli'][:1] if s in ix] if len(c['date'])<3 else []})
    return [c for c in o if c['simboli']]
def prove(d,E0,J,no,da='2016-04-01',a='2021-12-31',meta='2019-01'):
    m=u.M(d,E0,no,da,a); R=[]; U=m.U; T,N=d.k.shape; dv=m.dv
    def su(n,x,pres=0.):
        if len(x)<20: R.append(dict(regola=n,n=len(x))); print(n,len(x),flush=True); return
        y=r.misura(d,x,prestito=pres); q=r.riga(y,n,mezzo=meta); q['anno']={k:[len(v),round(v.R.mean(),2)] for k,v in y.groupby(y.g.str[:4])}; q['sedute']=int(y.g.nunique()); R.append(q if (q.get('t') or 0)<2.5 else {**q,'serie':u.serie(m,y,int(x.lato.iloc[0]) if 'lato' in x else 1,'copert' in n or 'D' in n[:1])}); print(json.dumps(q),flush=True)
    def due(n,S,**k): p=k.pop('pres',0.); su(n+', coperto',m.lancia(S,coperto=True,**k),p); su(n,m.lancia(S,**k),p) if k.pop('solo',True) else None
    J=buoni(d,J,E0); print('societa con simbolo',len(J)); A=eventi(d,J,'aumento'); P=eventi(d,J,'attivo'); L=eventi(d,J,'ritardo'); F=eventi(d,J,'rifare'); print('aumenti',int((A&U).sum()),'soci attivi',int((P&U).sum()),'ritardi',int((L&U).sum()),'da rifare',int((F&U).sum()))
    c=lambda n,S,**k: su(n+', coperto',m.lancia(S,coperto=True,**{a_:b_ for a_,b_ in k.items() if a_!='pres'}),k.get('pres',0.))
    D=A&U&(m.rit<=-.05)&(m.vol>=3); due('D1 aumento, giu 5%, 10 sedute',D,tiene=10); c('D1 5 sedute',D,tiene=5); c('D1 20 sedute',D,tiene=20); c('D1 giu 10%',D&(m.rit<=-.1),tiene=10); c('D1 oltre 20 milioni',D&(dv>=2e7),tiene=10); c('D1 a caso',m.caso(D,1),tiene=10)
    import os; vis=set(json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'gia_viste.json')))); An=eventi(d,[c_ for c_ in J if c_['cik'] not in vis],'aumento')
    for w_,X in(('societa nuove',An),('tutte',A)):
        for q_,C in(('giu 5%, volume 3',(m.rit<=-.05)&(m.vol>=3)),('giu 3%',m.rit<=-.03)):
            for h in(10,20): c(f'D7 corto dopo aumento, {w_}, {q_}, {h} sedute',X&U&C,lato=-1,tiene=h,pres=.10)
    c('D7 a caso, corto',m.caso(A&U&(m.rit<=-.03),7),lato=-1,tiene=20,pres=.10)
    D=P&U; due('D2 socio attivo, 20 sedute',D,tiene=20); c('D2 5 sedute',D,tiene=5); c('D2 10 sedute',D,tiene=10); c('D2 60 sedute',D,tiene=60); c('D2 sale oltre 1 escursione',D&(m.ecc>=1),tiene=20); c('D2 a caso',m.caso(D,2),tiene=20)
    D=(L|F)&U; k=dict(lato=-1,tiene=20,pres=.05); c('D3 ritardo o da rifare, corto',D,**k); c('D3 solo da rifare, corto',F&U,**k); c('D3 scende oltre 1 escursione, corto',D&(m.ecc<=-1),**k); c('D3 a caso, corto',m.caso(D,3),**k)
    # D4: prima barra dopo gennaio 2016; il blocco finisce dopo 180 giorni di calendario
    g=pd.to_datetime(pd.Series(list(d.g))); Z={q:np.zeros((T,N),bool) for q in(-5,-10,2)}
    for z in np.flatnonzero(~no):
        w=np.flatnonzero(np.isfinite(d.k[:,z]))
        if not len(w) or d.g[w[0]]<'2016-02-15': continue
        t=int(np.searchsorted(g,g[w[0]]+pd.Timedelta(days=180)))
        for q in Z:
            if 0<=t+q<T: Z[q][t+q,z]=m.A[t+q,z]>.02
    n60=(r.sh(d.G)>=5)&(r.sh(d.med)>=5e6)&np.isfinite(d.k); k=dict(lato=-1,pres=.10); c('D4 fine blocco, corto da -5 a +2',Z[-5]&n60,tiene=7,**k); c('D4 corto da -10 a 0',Z[-10]&n60,tiene=10,**k); c('D4 compra da +2, 10 sedute',Z[2]&n60,tiene=10); c('D4 a caso, corto',m.caso(Z[-5]&n60,4),tiene=7,**k)
    f=d.k/d.G; s=np.zeros((T,N),bool)
    with np.errstate(all='ignore'): q=f[1:]/f[:-1]; s[1:]=(q>=1.45)&(q<30)&np.isfinite(q)
    av=lambda X,n:np.vstack([X[n:],np.zeros((n,N),bool)]); c('D5 divisione, da -10 a -1',av(s,10)&U,tiene=9); c('D5 da -5 a -1',av(s,5)&U,tiene=4); c('D5 dal giorno stesso, 10 sedute',s&n60,tiene=10); c('D5 a caso',m.caso(av(s,10)&U,5),tiene=9)
    S=np.zeros((T,N),bool); an=np.array([x[:4] for x in d.g])
    for y in sorted(set(an)):
        w=np.flatnonzero(an==y)
        if len(w)<200: continue
        t=w[-1]-5; a0=w[0]; x=np.where(U[t],d.k[t]/d.k[a0]-1,np.nan); S[t]=(pd.Series(x).rank(pct=True).to_numpy()<=.2)&(x<=-.3)
    due('D6 vendite fiscali di fine anno',S,tiene=15); return R
