import json, os, sys; from pathlib import Path; import numpy as np, pandas as pd
sys.path[:0]=['ricerca/alpaca','ricerca/giornata']; import scarica_alpaca as s, basi_lunghe as bl
def prova(O,H,L,K,G,V,da='2017-01-03',a='2021-12-31',costo=.001):
    ro=lambda x,n,q:getattr(x.rolling(n,min_periods=int(n*.8)),q)(); T,N=K.shape; q50=(K['QQQ']>ro(K['QQQ'],50,'mean')).to_numpy()[:,None]; m50,m200=ro(K,50,'mean').to_numpy(),ro(K,200,'mean').to_numpy(); med=(K*V).rolling(20,min_periods=15).median(); eta=s.eta(K).to_numpy()
    h10,l10,mx,h126=[ro(*z).to_numpy() for z in((H,10,'max'),(L,10,'min'),(H,252,'max'),(H,126,'max'))]; l126=ro(L,126,'min').to_numpy(); o,h,l,k=[x.to_numpy() for x in(O,H,L,K)]; giu=lambda x,n:np.vstack([np.full((n,N),np.nan),x[:-n]])
    quando=np.full((T,N),-1); 
    for j in range(60,126): quando=np.where(giu(h,j)>=h126*(1-1e-9),j,quando)
    prima=np.full((T,N),np.nan); basso=prima.copy()
    for j in range(60,126):
        z=quando==j
        if z.any(): prima=np.where(z,giu(l126,j+1),prima); basso=np.where(z,L.rolling(j,min_periods=j//2).min().to_numpy(),basso)
    lista=(med.rank(axis=1,ascending=False)<=1500).to_numpy()&(G.to_numpy()>10)&(eta>=252)&q50&(k>m50)&((h10-l10)/k<=.10)
    D=lista&(quando>=60)&(h126>=.95*mx)&(h126>=1.3*prima)&(basso>=.65*h126)&(k>=.85*h126)&(h10<=.97*h126)&(m50>m200); gg=np.array(O.index); R=[]
    def fai(nome,sig,tetto):
        libero=np.zeros(N,int)
        for t in np.flatnonzero((gg>=da)&(gg<=a)):
            for i in np.flatnonzero(sig[t-1]&(libero<=t)):
                tr,st=h10[t-1,i]*1.001,l10[t-1,i]; e=max(o[t,i],tr); lim=min(tetto[t-1,i],st/.92)
                if not np.isfinite(o[t,i]) or e>lim or h[t,i]<tr: continue
                q,g,x,f=1.,0.,e,T
                if l[t,i]<=st: g,f=st/e-1,t
                else:
                    for j in range(t,T):
                        if not np.isfinite(k[j,i]):
                            if not np.isfinite(k[j:j+5,i]).any(): g+=q*(x/e-1); f=j; break
                            continue
                        if j>t:
                            if l[j,i]<=st: g+=q*(min(o[j,i],st)/e-1); f=j; break
                            if q==1. and h[j,i]>=1.1*e: g+=.75*(max(o[j,i],1.1*e)/e-1); q=.25
                        x=k[j,i]
                        if (q==1. and j-t>=20) or (q<1 and x<m50[j,i]): g+=q*((o[j+1,i] if j+1<T and np.isfinite(o[j+1,i]) else x)/e-1); f=j+1; break
                    else: g+=q*(x/e-1)
                libero[i]=f+1; R.append((gg[t],nome,(g-2*costo)/(1-st/e),(g-2*costo)*1e4))
    fai('D',D,h126)
    for e in range(5):
        z=np.random.default_rng(e).random((T,N)); z[~lista]=9; fai('D a caso',(np.argsort(np.argsort(z,1),1)<D.sum(1)[:,None])&lista,np.full((T,N),1e18))
    b=pd.DataFrame(R,columns='giorno regola R bp'.split()); out=[]; caso=b[b.regola=='D a caso']
    for r in('D','D a caso'):
        z=b[b.regola==r]; w=z.groupby(z.giorno.str[:7]).R.sum(); y=z.giorno<'2019-07'; a_=dict(regola=r,n=len(z),vinti=round(float((z.bp>0).mean()*100),1),R=round(float(z.R.mean()),3),R_1=round(float(z.R[y].mean()),3),R_2=round(float(z.R[~y].mean()),3),bp=round(float(z.bp.mean()),1),bp_doppi=round(float(z.bp.mean()-20),1),t=round(float(w.mean()/w.std()*len(w)**.5),2)); out.append(a_)
    m=b.assign(m=b.giorno.str[:7]).groupby(['m','regola']).R.mean().unstack(); x=(m['D']-m['D a caso']).dropna(); out[0]['t_contro_caso']=round(float(x.mean()/x.std()*len(x)**.5),2); out[0]['passa']=bool(out[0]['n']>=200 and min(out[0]['R_1'],out[0]['R_2'],out[0]['bp_doppi'])>0 and out[0]['t_contro_caso']>=3.4)
    for z in out: print(json.dumps(z),flush=True)
    return out
if __name__=='__main__':
    D=Path(sys.argv[1]); s.giornaliere(D,'aperti'); r=prova(*bl.carica(D)); os.makedirs(D/'risultati',exist_ok=True); json.dump(dict(fonte='Alpaca; solo statistiche',risultati=r),open(D/'risultati/strette.json','w'),indent=1)
