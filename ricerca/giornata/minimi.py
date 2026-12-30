"""Chiusure nel decimo basso della barra: indici su barre di un'ora e di mezza giornata, e azioni piu' scambiate barre di un giorno coi titoli usciti dal listino."""
import sys, json, os; import numpy as np, pandas as pd
sys.path[:0]=['ricerca/alpaca','ricerca/giornata']; import scarica_alpaca as s, libro as lb, rotture as r
def giro(K,H,L,A,ent,mx=10,stop=3.,cst=.0001,prima=False):
    """compra alla chiusura della barra, esce alla prima chiusura sopra il massimo della barra prima (o alla prima in salita), dopo mx barre o a -stop escursioni"""
    o=[]; t0=-1
    for t in range(1,len(K)):
        if t0>=0 and np.isfinite(K[t]):
            g=K[t]/K[t0]-1
            if (K[t]>K[t-1] if prima else K[t]>H[t-1]) or t-t0>=mx or g<-stop*A[t0]: o.append((t0,t,g-2*cst,(g-2*cst)/(stop*A[t0]))); t0=-1
        if t0<0 and ent[t] and A[t]>0: t0=t
    return pd.DataFrame(o,columns='a b g R'.split())
def barre(X,passo):
    """X: tabella a 15 minuti con giorno e quarto; passo in quarti"""
    X=X.assign(b=X.q//passo); return X.groupby(['g','b']).agg(o=('o','first'),h=('h','max'),l=('l','min'),c=('c','last')).reset_index()
def ore(sim=('SPY','QQQ','IWM','GLD','TLT','USO'),a0=2016,a1=2021):
    R=[]
    for z in sim:
        P=[]
        for y in range(a0,a1+1):
            for m in range(1,13):
                a=f'{y}-{m:02d}-01'; b=str((pd.Timestamp(a)+pd.offsets.MonthEnd(0)).date()); w,_=s.sicure([z],f'{a}T00:00:00Z',f'{b}T23:59:59Z','15Min',asof='-')
                for k,v in w: P.append((v['t'],v['o'],v['h'],v['l'],v['c']))
        X=pd.DataFrame(P,columns='t o h l c'.split()); t=pd.to_datetime(X.t).dt.tz_convert('America/New_York'); X['g']=t.dt.date.astype(str); X['q']=(t.dt.hour*60+t.dt.minute-570)//15; X=X[(X.q>=0)&(X.q<26)].sort_values(['g','q']); med='2018-12-31'
        for nome,p in(('ora',4),('mezza giornata',13),('giorno',26)):
            B=barre(X,p); K,H,L=[B[c].to_numpy() for c in 'chl']; n=max(1,round(26/p)); A=pd.Series((H-L)/K).rolling(20*n,min_periods=15*n).mean().shift(0).to_numpy(); ib=(K-L)/(H-L+1e-12); e0=(ib<.1)&np.isfinite(A)
            for v,k in {'base':{},'limite 30 barre':dict(mx=30),'prima in salita':dict(prima=True)}.items():
                o=giro(K,H,L,A,e0,**k); o['g0']=B.g.to_numpy()[o.a]; f=lambda y:[len(y),round(y.g.mean()*1e4,1),round(y.R.mean(),3),round((y.g>0).mean()*100)]; rg=np.random.default_rng(1); C=[]
                for _ in range(20): e=np.zeros(len(K),bool); e[rg.integers(20*n,len(K)-1,int(e0.sum()))]=True; C.append(giro(K,H,L,A,e,**k).g.mean()*1e4)
                q=dict(strumento=z,barre=nome,regola=v,tutto=f(o),A=f(o[o.g0<=med]),B=f(o[o.g0>med]),t=round(float(o.g.mean()/o.g.std()*len(o)**.5),2),barre_tenute=round(float((o.b-o.a).mean()),1),caso_pb=round(float(np.mean(C)),1),lordo_pb=round(float(o.g.mean()*1e4+2),1)); R.append(q); print(json.dumps(q),flush=True)
    return R
def azioni(d,no,da,a,meta,su):
    """d: preparato da rotture.py. Le prime n per controvalore mediano a 20 sedute, prezzo oltre 5 dollari"""
    rk=pd.DataFrame(np.where(d.fondo&~no&(d.G>=5),-d.med,np.nan)).rank(axis=1).to_numpy(); ib=(d.k-d.l)/(d.h-d.l+1e-12); i0,i1=np.searchsorted(d.g,da),min(np.searchsorted(d.g,a,'right'),len(d.g)-1); sp=d.k[:,list(d.s).index('SPY')]
    for n in(10,25,50):
        for nome,modo in((f'prime {n}',0),(f'prime {n}, coperte con SPY',1),(f'prime {n}, a caso',2)):
            if modo==1 and n!=25 or modo==2 and n!=25 and n!=10: continue
            X=[]; rg=np.random.default_rng(n)
            for z in np.flatnonzero((rk[i0:i1]<=n).any(0)):
                w=np.isfinite(d.k[:,z]); e=(rk[:,z]<=n)&(ib[:,z]<.1)&w; e[:i0]=False; e[i1:]=False
                if modo==2: q=np.flatnonzero(e); j=np.flatnonzero((rk[:,z]<=n)&w); j=j[(j>=i0)&(j<i1)]; e=np.zeros_like(e); e[rg.choice(j,min(len(q),len(j)),replace=False)]=True
                for u in giro(d.k[:,z],d.h[:,z],d.l[:,z],d.A[:,z],e,cst=0.).itertuples():
                    g=u.g-((sp[u.b]/sp[u.a]-1+.0002) if modo==1 else 0); X.append((d.g[u.a],z,u.a,d.G[u.a,z],3*d.A[u.a,z],g,u.b-u.a,1.,float(r.MEZZO(d.med[u.a,z]))))
            su('minimi, '+nome,pd.DataFrame(X,columns='g z t e d lordo h res mezzo'.split()))
if __name__=='__main__':
    os.makedirs('ricerca/alpaca/risultati',exist_ok=True); json.dump(dict(fonte='Alpaca; solo statistiche',risultati=ore()),open('ricerca/alpaca/risultati/minimi_ore.json','w'),indent=1)
