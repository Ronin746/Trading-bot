import json, os, sys; from pathlib import Path; import numpy as np, pandas as pd
sys.path.insert(0,'ricerca/alpaca'); import scarica_alpaca as s
from datetime import datetime; from zoneinfo import ZoneInfo
NY=ZoneInfo('America/New_York'); utc=lambda d,h,m:datetime.fromisoformat(f'{d}T{h:02d}:{m:02d}:00').replace(tzinfo=NY).astimezone(ZoneInfo('UTC')); B=78
REG=['R','M','V','N','R5','M5','V5','N5','C']
def giorno(d,sim):
    a,_=s.sicure(sim,utc(d,9,30).strftime('%Y-%m-%dT%H:%M:%SZ'),utc(d,15,59).strftime('%Y-%m-%dT%H:%M:%SZ'),'5Min',asof='-'); X=np.full((5,B,len(sim)),np.nan); ix={k:j for j,k in enumerate(sim)}; t0=utc(d,9,30).timestamp()
    for k,b in a:
        i=int((datetime.fromisoformat(b['t'].replace('Z','+00:00')).timestamp()-t0)//300)
        if 0<=i<B: X[:,i,ix[k]]=b['o'],b['h'],b['l'],b['c'],b['v']
    return X
def segnali(X,esc,lo1,hi20,c1):
    """esc, minimo di ieri, massimo a 20 e chiusura di ieri nella scala di prezzo di oggi. Rende per regola la barra del segnale (-1 se non c'e') e lo stop in frazione"""
    O,H,L,C,V=X; n=C.shape[1]; C=pd.DataFrame(C).ffill().to_numpy(); O=np.where(np.isfinite(O),O,C); H=np.fmax(H,np.fmax(O,C)); L=np.fmin(L,np.fmin(O,C)); V=np.nan_to_num(V); vw=np.cumsum(np.nan_to_num((H+L+C)/3)*V,0)/np.maximum(np.cumsum(V,0),1); k=np.arange(B)[:,None]; ap=O[0]; h30=np.nanmax(H[:6],0); ming=np.fmin.accumulate(L,0); maxg=np.fmax.accumulate(H,0)
    def primo(m): m=m&np.isfinite(C); return np.where(m.any(0),m.argmax(0),-1)
    P={}; f=lambda i,x:x[np.maximum(i,0),np.arange(n)]
    i=primo((k>=6)&(k<30)&(C>h30)&(C>vw)); P['R']=(i,.5*esc)
    i=primo((k<72)&(ming<lo1)&(C>lo1)&(np.vstack([np.full((1,n),np.inf),ming[:-1]])<lo1)); P['M']=(i,np.maximum(1-f(i,ming)/f(i,C),.3*esc))
    i=primo((k>=12)&(k<66)&(maxg/ap-1>.5*esc)&(L<=vw)&(C>vw)&(C>ap)); P['V']=(i,.4*esc)
    i=primo((k>=6)&(k<72)&(C>hi20)&(c1<hi20)); P['N']=(i,.75*esc)
    P['C']=(np.where(C[71]/ap-1<-esc,71,-1),1.5*esc); return P,(O,H,L,C)
def dentro(q,i,stop):
    """dalla barra dopo il segnale alla chiusura: prezzo d'ingresso, livello di stop, uscita (nan se arriva a sera), ultima chiusura"""
    O,H,L,C=q; n=C.shape[1]; e=np.full(n,np.nan); u=np.full(n,np.nan); st=np.full(n,np.nan)
    for b in range(1,B):
        x=(i>=0)&(i==b-1); e=np.where(x,O[b],e); st=np.where(x,O[b]*(1-stop),st); viv=np.isfinite(e)&np.isnan(u); u=np.where(viv&(O[b]<=st)&~x,O[b],np.where(viv&(L[b]<=st),st,u))
    return e,st,u,C[-1]
if __name__=='__main__':
    D=Path(sys.argv[1]); s.giornaliere(D,'aperti'); prima=None; R=[]; nomi={}; tot=0
    for y in range(2016,2021):
        x=s.tabella(D,y); y0=x; dopo=s.tabella(D,y+1); dopo=dopo[dopo.d<f'{y+1}-01-20']; x=pd.concat(([prima] if prima is not None else [])+[x,dopo]); prima=y0; P=lambda c:x.pivot_table(index='d',columns='simbolo',values=c).astype(float); O,H,L,G,V,CS=map(P,('o','h','l','c','v','c_split')); f=CS/G; O,H,L,K=O*f,H*f,L*f,G*f
        med=(G*V).rolling(20,min_periods=15).median().shift(1); esc=(H/L-1).rolling(20,min_periods=15).mean().shift(1); ok=(med>=5e7)&(G.shift(1)>=5)&O.notna()&(s.eta(K).shift(1)>=65)&esc.gt(.003); lo1,hi20,c1=L.shift(1),H.rolling(20,min_periods=15).max().shift(1),K.shift(1); o_,l_,k_,f_=[z.to_numpy() for z in(O,L,K,f)]
        for t,d in enumerate(O.index):
            if d[:4]!=str(y) or pd.Timestamp(d).isocalendar()[1]%3!=0: continue
            sim=list(ok.columns[ok.loc[d]]); 
            if len(sim)<20: continue
            j=ok.columns.get_indexer(sim); tot+=len(sim); fa=f_[t,j]; g=lambda z:z.to_numpy()[t,j]; e_=g(esc); X=giorno(d,sim); 
            if np.isfinite(X[3,-1]).mean()<.5: continue     # mezza giornata
            S,q=segnali(X,e_,g(lo1)/fa,g(hi20)/fa,g(c1)/fa); dv=g(med); co=np.where(dv>=2e8,.0005,.0008)
            for r,(i,sp) in S.items():
                e,st,u,ch=dentro(q,i,sp)
                for lungo in((False,True) if r!='C' else(True,)):
                    fine=u.copy(); aperti=np.flatnonzero(np.isfinite(e)&np.isnan(u)); ng=np.zeros(len(sim),int)
                    if not lungo: fine[aperti]=ch[aperti]
                    else:
                        for a in aperti:
                            z=j[a]; S_=st[a]*fa[a]; m=1 if r=='C' else 5; usc=ch[a]*fa[a]
                            if t+1<len(o_) and r!='C' and ch[a]*fa[a]<l_[t-1,z]: m=0
                            for h in range(1,m+1):
                                if t+h>=len(o_) or not np.isfinite(k_[t+h,z]): break
                                ng[a]=h
                                if o_[t+h,z]<=S_: usc=o_[t+h,z]; break
                                if l_[t+h,z]<=S_: usc=S_; break
                                usc=k_[t+h,z]
                                if usc<l_[t+h-1,z]: break
                            fine[a]=usc/fa[a]
                    ret=fine/e-1-2*co; nome=r if not lungo or r=='C' else r+'5'
                    for a in np.flatnonzero(np.isfinite(ret)&(np.abs(ret)<2)): R.append((d,sim[a],nome,int(dv[a]>=1e8),round(ret[a]/sp[a],3),round(ret[a]*1e4),round(co[a]*2e4),ng[a]))
        print(y,tot,'titoli-giorno',len(R),'operazioni',flush=True)
    b=pd.DataFrame(R,columns='giorno simbolo regola oltre100 R bp costo notti'.split()); os.makedirs(D/'libro',exist_ok=True); b.to_csv(D/'libro/libro.csv.gz',index=False); out=[]
    for r in REG:
        for n,m in(('50 milioni',b.regola==r),('100 milioni',(b.regola==r)&(b.oltre100==1))):
            z=b[m]; a=dict(regola=r,universo=n,n=len(z))
            if len(z)>50:
                g=z.groupby('giorno').R.mean(); h=g.index<'2018-07-01'; w=g.groupby([pd.Timestamp(q).strftime('%G-%V') for q in g.index]).mean() if r[-1]=='5' or r=='C' else g; t=float(w.mean()/w.std()*len(w)**.5); a|=dict(vinti=round(float((z.bp>0).mean()*100),1),R=round(float(z.R.mean()),3),R_1=round(float(z.R[z.giorno<'2018-07-01'].mean()),3),R_2=round(float(z.R[z.giorno>='2018-07-01'].mean()),3),bp=round(float(z.bp.mean()),1),bp_doppi=round(float((z.bp-z.costo).mean()),1),t=round(t,2)); a['passa']=bool(len(z)>=200 and min(a['R_1'],a['R_2'],a['bp_doppi'])>0 and t>=3.4)
            out.append(a); print(json.dumps(a),flush=True)
    os.makedirs(D/'risultati',exist_ok=True); json.dump(dict(fonte='Alpaca; solo operazioni simulate',risultati=out),open(D/'risultati/giornata.json','w'),indent=1)
