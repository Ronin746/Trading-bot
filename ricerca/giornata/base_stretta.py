import json, os, sys; from pathlib import Path; import numpy as np, pandas as pd
sys.path[:0]=['ricerca/alpaca','ricerca/giornata']; import scarica_alpaca as s, libro as lb
B=78
def ema5(C,n,prima): 
    out=np.empty_like(C); e=prima.copy(); a=2/(n+1)
    for b in range(len(C)): e=np.where(np.isfinite(C[b]),e+a*(C[b]-e),e); out[b]=e
    return out
def ingresso(X,esc,c1,hi5,attesa=6,ritardo=True,rottura=False):
    O,H,L,C,V=X; n=C.shape[1]; C=pd.DataFrame(C).ffill().to_numpy(); O=np.where(np.isfinite(O),O,C); H=np.fmax(H,np.fmax(O,C)); L=np.fmin(L,np.fmin(O,C)); V=np.nan_to_num(V); vw=np.cumsum(np.nan_to_num((H+L+C)/3)*V,0)/np.maximum(np.cumsum(V,0),1); k=np.arange(B)[:,None]; ming=np.fmin.accumulate(L,0)
    if rottura: m=C>hi5
    else: a,b=ema5(C,6,O[0]),ema5(C,20,O[0]); su=a>b; m=su&~np.vstack([np.ones((1,n),bool),su[:-1]])&(C>vw)
    m=m&(k>=attesa)&(k<72)&np.isfinite(C)
    if ritardo: m&=(C/ming-1<.6*esc)&(C/c1-1<esc)
    i=np.where(m.any(0),m.argmax(0),-1); f=lambda x:x[np.maximum(i,0),np.arange(n)]; return i,np.clip(1-f(ming)/f(C),.3*esc,esc),(O,H,L,C)
if __name__=='__main__':
    D=Path(sys.argv[1]); s.giornaliere(D,'aperti'); prima=None; R=[]; rg=np.random.default_rng(16); tot=0
    for y in range(2016,2022):
        x=s.tabella(D,y); y0=x; z=[x]+([s.tabella(D,y+1).query(f"d<'{y+1}-02-10'")] if y<2021 else []); x=pd.concat(([prima] if prima is not None else [])+z); prima=y0; P=lambda c:x.pivot_table(index='d',columns='simbolo',values=c).astype(float); O,H,L,G,V,CS=map(P,('o','h','l','c','v','c_split')); f=CS/G; O,H,L,K=O*f,H*f,L*f,G*f
        ro=lambda a,n,q:getattr(a.rolling(n,min_periods=int(n*.8)),q)(); med=(G*V).rolling(20,min_periods=15).median().shift(1); e20=ro(H/L-1,20,'mean').shift(1); e5=ro(H/L-1,5,'mean').shift(1); eta=s.eta(K).shift(1); k1=K.shift(1); m10,m20,m50,m200=[ro(K,n,'mean') for n in(10,20,50,200)]
        ok=(med>=5e7)&(G.shift(1)>=5)&O.notna()&(eta>=65)&(e20>=.04); r63=(k1/K.shift(64)-1).where((med>=5e7)&(eta>=65)).rank(axis=1,pct=True); medie=(k1>m50.shift(1))&(k1>m200.shift(1))&(eta>=200)
        A=dict(forza=r63>.8,massimi=k1/H.rolling(252,min_periods=200).max().shift(1)>.85,contrazione=e5<.75*e20,tirato=(k1/m50.shift(1)-1)/e20<4); hi5=H.rolling(5).max().shift(1); NP={q:w.to_numpy() for q,w in A.items()}; okn,men=ok.to_numpy(),medie.to_numpy(); o_,h_,l_,k_,f_,m1,m2=[w.to_numpy() for w in(O,H,L,K,f,m10,m20)]; e2,c1,h5,dv=[w.to_numpy() for w in(e20,k1,hi5,med)]; nomi=np.array(O.columns); ultimo={}
        for t,d in enumerate(O.index):
            if d[:4]!=str(y): continue
            base=okn[t]&men[t]; F={'base':np.logical_and.reduce([base]+[NP[q][t] for q in A])}
            for q in A: F['senza '+q]=np.logical_and.reduce([base]+[NP[w][t] for w in A if w!=q])
            tutti=np.flatnonzero(np.logical_or.reduce(list(F.values()))); u=np.flatnonzero(okn[t]); nb=int(F['base'].sum()); caso=rg.permutation(u)[:max(nb,3)] if len(u) else u; j=np.union1d(tutti,caso)
            if not len(j): continue
            tot+=len(j); X=lb.giorno(d,list(nomi[j]))
            if np.isfinite(X[3,-1]).mean()<.5: continue
            es=e2[t,j]; fa=f_[t,j]; co=np.where(dv[t,j]>=2e8,.0005,.0008); G_={n:F[n][j] for n in F}; G_|={'un terzo, media a 20':G_['base'],'rottura di 5 sedute':G_['base'],'senza ritardo':G_['base'],'senza attesa':G_['base'],'a caso':np.isin(j,caso)}
            for n,g in G_.items():
                i,sp,q=ingresso(X,es,c1[t,j]/fa,h5[t,j]/fa,1 if n=='senza attesa' else 6,n!='senza ritardo',n=='rottura di 5 sedute'); e,st,us,ch=lb.dentro(q,np.where(g,i,-1),sp); terzo=n=='un terzo, media a 20'; q3,mm=(1/3,m2) if terzo else (.5,m1)
                for a in np.flatnonzero(np.isfinite(e)):
                    key=(n,nomi[j[a]])
                    if t-ultimo.get(key,-99)<=5: continue
                    ultimo[key]=t; ris=sp[a]*e[a]; z=j[a]; fatto=0.; resto=1.; Hd=q[1][:,a]; ob=e[a]+3*ris
                    # nel giorno: se arriva a sera, l'obiettivo vale se toccato dopo l'ingresso (lo stop, se toccato, ha gia' chiuso tutto)
                    if np.isfinite(us[a]): usc=us[a]
                    else:
                        if np.nanmax(Hd[int(i[a])+1:])>=ob: fatto=q3*(ob/e[a]-1); resto=1-q3
                        usc=ch[a]; obA,S_=ob*fa[a],st[a]*fa[a]
                        for h in range(1,21):
                            if t+h>=len(o_) or not np.isfinite(k_[t+h,z]): break
                            if o_[t+h,z]<=S_: usc=o_[t+h,z]/fa[a]; break
                            if l_[t+h,z]<=S_: usc=S_/fa[a]; break
                            if resto==1. and h_[t+h,z]>=obA: fatto=q3*(max(obA,o_[t+h,z])/fa[a]/e[a]-1); resto=1-q3
                            usc=k_[t+h,z]/fa[a]
                            if k_[t+h,z]<mm[t+h,z]: break
                    r=fatto+resto*(usc/e[a]-1)-2*co[a]; R.append((d,n,r/sp[a],r*1e4,co[a]*2e4))
        print(y,tot,'titoli-giorno',len(R),'operazioni',flush=True)
    b=pd.DataFrame(R,columns='giorno regola R bp costo'.split()); out=[]; caso=b[b.regola=='a caso'].R.mean()
    for r in dict.fromkeys(b.regola):
        z=b[b.regola==r]; a=dict(regola=r,n=len(z)); 
        if len(z)>50:
            w=z.groupby([pd.Timestamp(q).strftime('%G-%V') for q in z.giorno]).R.mean(); t=float(w.mean()/w.std()*len(w)**.5); h=z.giorno<'2019'; a|=dict(vinti=round(float((z.bp>0).mean()*100),1),R=round(float(z.R.mean()),3),R_1=round(float(z.R[h].mean()),3),R_2=round(float(z.R[~h].mean()),3),bp=round(float(z.bp.mean()),1),bp_doppi=round(float((z.bp-z.costo).mean()),1),t=round(t,2)); a['passa']=bool(len(z)>=200 and min(a['R_1'],a['R_2'],a['bp_doppi'])>0 and t>=3.4 and a['R']>caso)
        out.append(a); print(json.dumps(a),flush=True)
    os.makedirs(D/'risultati',exist_ok=True); json.dump(dict(fonte='Alpaca; solo statistiche',risultati=out),open(D/'risultati/base_stretta.json','w'),indent=1)
