"""Societa' veicolo riconosciute dai depositi, vendute prima della fusione. Regole in REGOLE.md, parte S, secondo giro"""
import json,gzip,re; from pathlib import Path; import numpy as np, pandas as pd; import rotture as r
QUI=Path(__file__).parent
def piu(g,n): return str((pd.Timestamp(str(g))+pd.Timedelta(days=n)).date())
def dentro(s,nome):
    """le lettere della sigla stanno nel nome, in ordine, e la prima e' un'iniziale di parola"""
    n=re.sub(r'[^A-Z0-9 ]','',nome.upper().replace('&','')); iniz={i for i,c in enumerate(n) if c!=' ' and (i==0 or n[i-1]==' ')}
    for i in iniz:
        if n[i]!=s[0]: continue
        k=i; ok=True
        for c in s[1:]:
            k=n.find(c,k+1)
            if k<0: ok=False; break
        if ok: return True
    return False
def punti(s,v):
    if s in v['pre'] or s in v['oggi'] or s+'U' in v['pre']: return 3
    u=sum(dentro(s,n) for n in v['nomi']); q=''.join(w[0] for n in v['nomi'][:1] for w in re.sub(r'[^A-Z ]','',n.upper()).split()); return 2 if u and (s==q[:len(s)] or s[:2]==q[:2]) else 1 if u else 0
def abbina(d,V):
    g=np.array([str(x) for x in d.g]); S=[str(x) for x in d.s]; W=set(S); G=d.G; cand={}
    for z,s in enumerate(S):
        w=np.flatnonzero(np.isfinite(G[:,z]))
        if len(w)<20 or len(s)>5 or '.' in s or (s.endswith('U') and s[:-1] in W): continue
        for w in np.split(w,np.flatnonzero(np.diff(w)>10)+1):                               # la stessa sigla puo' servire a piu' veicoli, uno dopo l'altro
            x=G[w[:40],z]
            if len(w)>=20 and x.min()>=9 and x.max()<=15 and np.median(x)<12.5 and np.median(np.abs(np.diff(x)/x[:-1]))<.01: cand[(z,int(w[0]),int(w[-1]))]=(g[w[0]],g[w[-1]])
    prop=[]
    for i,v in enumerate(V):
        fine=min([x[:10] for x in v['v201'] if x[:10]>piu(v['ipo'],60)]+[x for x in v['can'] if x>piu(v['ipo'],60)]+['2022-12-31'])
        for zz,(a,b) in cand.items():
            z=zz[0]
            vecchio=a<='2016-01-08' and v['ipo']<'2016-01-04'<fine
            if not(vecchio or v['ipo']<=a<=piu(v['ipo'],75)) or b<piu(a,20): continue
            p=punti(S[z],v)
            if p and not(fine<'2021-12-20' and b<piu(fine,-40)): prop.append((p,i,zz,abs((pd.Timestamp(str(b))-pd.Timestamp(fine)).days)<=8,abs((pd.Timestamp(str(a))-pd.Timestamp(v['ipo'])).days-52)<=8))
            elif not p and fine<'2021-12-01' and piu(fine,-8)<=b<=piu(fine,8): prop.append((.5,i,zz,True,abs((pd.Timestamp(str(a))-pd.Timestamp(v['ipo'])).days-52)<=8))   # le lettere non tornano, ma nascita e fine si'
    E={}; presi=set()
    for p,x,y in [(p,x,y) for p in (3,2,1,.5) for x,y in ((1,1),(1,0),(0,1),(0,0)) if p>.5 or x+y==2]:          # a pari lettere vale di piu' chi finisce il giorno giusto, poi chi nasce circa 52 giorni dopo il prospetto
        q=[(i,z) for k,i,z,fi,na in prop if k==p and fi>=x and na>=y and i not in E and z not in presi]
        for i in sorted({i for i,_ in q}):
            zz=[z for j,z in q if j==i]
            if len(zz)>1 or sum(1 for j,z in q if z==zz[0])>1: continue
            E[i]=zz[0]; presi.add(zz[0])
    dubbi=len({i for _,i,_,_,_ in prop}-set(E))
    return E,dubbi,len(cand)
def prove(d,da='2016-04-01',a='2021-12-31',meta='2019-07',mosse=40):
    V=json.load(gzip.open(QUI/'veicoli.json.gz','rt')); E,dubbi,nc=abbina(d,V); T,N=d.k.shape; g=np.array([str(x) for x in d.g]); G=d.G; i0,i1=np.searchsorted(g,da),np.searchsorted(g,a,'right'); R=[]; ris=np.random.default_rng(7)
    f=d.G/d.k; oo=d.o*f
    with np.errstate(all='ignore'): med=pd.DataFrame(d.V*d.k).rolling(20,min_periods=15).median().to_numpy()
    vivo=np.zeros((T,N),bool); aff=np.zeros((T,N),bool); via={}
    for i,(z,w0,w1) in E.items():
        v=V[i]; w=w0+np.flatnonzero(np.isfinite(G[w0:w1+1,z])); x60=piu(v['ipo'],60)
        fus=min([x[:10] for x in v['v201'] if x[:10]>x60]+[x for x in v['can'] if x>x60]+['2099'])
        an=min(v['d425']+v['s4']+v['prem']+[x for x in v['def_'] if x>x60]+['2099']); conv=min([x for x in v['def_'] if x>x60]+[x for x in v['b3'] if x>max(an,x60)]+['2099'])
        ic=np.searchsorted(g,conv,'right'); iF=np.searchsorted(g,fus,'right'); ev=sorted({int(np.searchsorted(g,x[:10],'right')) for x in v['v507'] if x[:10]>x60}|{int(ic+15),int(iF)}); via[z]=np.array(sorted([*via.get(z,[]),*[e for e in ev if e<=min(ic+15,iF)]]))
        vivo[w[min(19,len(w)-1)]:min(ic,iF,w1+1),z]=True; aff[np.searchsorted(g,an,'right'):w1+1,z]=True
        b=w[G[w,z]<5]                                                                       # un prezzo sotto 5 vuol dire che la sigla e' sbagliata
        if len(b): vivo[b[0]:w1+1,z]=False
    vivo&=np.isfinite(G)
    R.append(dict(regola='elenco',veicoli=len(V),trovati=len(E),dubbi=dubbi,candidati=nc,per_anno={y:int(vivo[[t for t in range(T) if g[t][:4]==y]].any(0).sum()) for y in ('2016','2017','2018','2019','2020','2021')})); print(R[-1],flush=True)
    def op(t,z,su_,coda=None,tiene=500):
        t0=t+1
        if t0>=T-1 or not np.isfinite(oo[t0,z]): return None
        e=oo[t0,z]; u=e; j=t0; motivo='tempo'; ev=via[z][via[z]>t0]; tv=int(ev[0]) if len(ev) else T; top=e
        for j in range(t0,min(t0+tiene,T-1)):
            if j>=tv and np.isfinite(oo[j,z]): u=oo[j,z]; motivo='convocazione'; break
            k=G[j,z]
            if not np.isfinite(k):
                if j+5<T and np.isfinite(G[j:j+6,z]).any(): continue
                motivo='finita'; break
            u=k; top=max(top,k)
            if (coda is None and k>=su_) or (coda and top>=su_ and k<=top*(1-coda)):
                n=next((q for q in range(j+1,min(j+6,T)) if np.isfinite(oo[q,z])),None); motivo='salita'
                if n: u=oo[n,z]; j=n
                break
        if motivo=='tempo' and j>=min(i1,T-1)-2: motivo='fine dati'
        return (g[t0],z,t0,e,.05,u/e-1,max(j-t0,1),1.,.0015,motivo)
    def lancia(M,**k):
        Q=[]; lib={}
        for t in range(i0,min(i1,T-2)):
            for z in np.flatnonzero(M[t]):
                if lib.get(z,-1)>=t: continue
                q=op(t,z,**k)
                if q: Q.append(q); lib[z]=q[2]+q[6]
        return pd.DataFrame(Q,columns='g z t e d lordo h res mezzo motivo'.split())
    def conto(y):
        P=np.zeros(T); n=np.zeros(T,int); presi=0; y=y.assign(p=[G[int(t)-1,int(z)] for t,z in zip(y.t,y.z)])
        for q in y.sort_values(['t','p']).itertuples():
            x0,x1=int(q.t),int(min(q.t+q.h,T-1))
            if n[x0]>=15: continue
            presi+=1; n[x0:x1+1]+=1; k=pd.Series(np.r_[q.e,G[x0:x1+1,int(q.z)]]).ffill().to_numpy(); v=k/k[0]-1; x=np.diff(v); x[-1]+=q.netto-v[-1]; P[x0:x1+1]+=.05*x
        x=pd.Series(P[i0:i1],pd.to_datetime(g[i0:i1])); F=(1+x).cumprod(); mm=x.index.strftime('%Y-%m'); M_=x.groupby(mm).sum(); c=~((M_.index>='2020-06')&(M_.index<='2021-03')); tt=lambda q: round(float(q.mean()/q.std()*len(q)**.5),2)
        return dict(presi=presi,anno=round(float((F.iloc[-1]**(252/len(x))-1)*100),2),calo=round(float((F/F.cummax()-1).min()*100),2),t=tt(M_),t_senza_moda=tt(M_[c]),anno_senza_moda=round(float(M_[c].mean()*1200),2),per_anno={str(k):round(float(v.sum()*100),2) for k,v in x.groupby(x.index.year)},aperte=round(float(n[i0:i1].mean()),1))
    def mis(x):
        y=r.misura(d,x.drop(columns='motivo'),prestito=0.,rischio=.0025,tetto=.05); y['motivo']=x.motivo.values; return y
    def su(n,M,caso=False,**k):
        x=lancia(M,**k)
        if len(x)<20: R.append(dict(regola=n,n=len(x))); print(n,len(x),flush=True); return
        y=mis(x); b=y.netto*1e4; c=y.lordo*1e4-y.netto*1e4; mo=(y.g>='2020-06')&(y.g<'2021-04')
        w=dict(regola=n,n=len(y),vinte=round(float((b>0).mean()*100)),bp=round(float(b.mean())),mediana=round(float(b.median())),lordo=round(float(y.lordo.mean()*1e4)),doppi_costi=round(float((b-c).mean())),A=round(float(b[y.g<meta].mean())) if (y.g<meta).any() else None,B=round(float(b[y.g>=meta].mean())) if (y.g>=meta).any() else None,senza_moda=[int((~mo).sum()),round(float(b[~mo].mean()))],peggiore=round(float(b.min())),senza_10=round(float(b.sort_values()[:-10].mean())),giorni=round(float(y.h.mean())),bp_al_mese=round(float(b.sum()/y.h.sum()*21)),sotto_950=int((y.e*(1+y.lordo)<9.5).sum()),motivi={k:[int(len(v)),round(float(v.netto.mean()*1e4))] for k,v in y.groupby('motivo')},chiuse=round(float(b[y.motivo!='fine dati'].mean())),peggiori=[[str(d.s[int(q.z)]),q.g,q.motivo,round(q.lordo*100)] for q in y.sort_values('netto').head(6).itertuples()],conto=conto(y))
        if caso:
            m=[]
            for _ in range(mosse):
                Q=[]
                for t in x.t:
                    zz=np.flatnonzero(vivo[t-1]&(med[t-1]>=3e5)&~M[t-1]); s_=int(ris.choice(zz)) if len(zz) else None; q=op(t-1,s_,**{**k,'su_':max(k['su_'],1.05*G[t-1,s_])}) if s_ is not None else None
                    if q: Q.append(q)
                m.append(float(mis(pd.DataFrame(Q,columns=x.columns)).netto.mean()*1e4)) if len(Q)>19 else None
            if m: w['a_caso']=[round(np.mean(m)),round(np.std(m))]
        R.append(w); print(json.dumps(w),flush=True)
    c=lambda q,dv=3e5: vivo&(G<=q)&(med>=dv)
    su('Z1 sotto 9,90',c(9.9),su_=10.5); su('Z2 sotto 10',c(10.),caso=True,su_=10.5); su('Z3 sotto 10, lascia correre',c(10.),su_=10.5,coda=.10); su('Z4 scambi oltre un milione',c(10.,1e6),su_=10.5); su('Z5 affare gia\' annunciato',c(10.)&aff,su_=10.5); su('Z6 senza affare',c(10.)&~aff,su_=10.5); return R
