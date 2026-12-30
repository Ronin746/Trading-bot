import json, sys, numpy as np, pandas as pd
def prepara(dove):
    global O,H,L,C,V,T,N,ore,nomi,ok,rk,adr,sig,rv,giorno,btc,sopra50,b50,dow,hh,ll,F,hod
    X=np.load(f'{dove}/crypto.npy'); z=np.load(f'{dove}/crypto_nomi.npz'); nomi=list(z['nomi'])
    if X.shape[2]>300:      # tante monete: si tengono solo quelle che almeno un'ora stanno tra le 50 (i posti in classifica non cambiano)
        k=pd.DataFrame(X[4]).fillna(0).rolling(720,min_periods=720).mean().to_numpy('f4'); k=np.where((np.cumsum(np.isfinite(X[3]),0)>=1440)&np.isfinite(X[3])&(k>0),-k,np.nan); k=(pd.DataFrame(k).rank(axis=1)<=50).any().to_numpy(); X=X[:,:,k]; nomi=[n for n,b in zip(nomi,k) if b]
    O,H,L,C,V=X; T,N=C.shape; ore=pd.to_datetime((int(z['g0'])+np.arange(T))*3600,unit='s'); hod=ore.hour.to_numpy(); dow=ore.dayofweek.to_numpy()
    F=pd.DataFrame(C).ffill(limit=24); v=pd.DataFrame(V).fillna(0); R=lambda a,n:pd.DataFrame(a).rolling(n,min_periods=int(n*.8))
    hh=lambda n:R(H,n).max().to_numpy(); ll=lambda n:R(L,n).min().to_numpy()
    dv=v.rolling(720,min_periods=720).mean().to_numpy(); eta=np.cumsum(np.isfinite(C),0); dv=np.where((eta>=1440)&np.isfinite(C)&(dv>0),dv,np.nan); rk=pd.DataFrame(-dv).rank(axis=1).to_numpy(); ok=rk<=50
    adr=R((hh(24)-ll(24))/C,336).mean().to_numpy(); r=F.pct_change(fill_method=None); sig=r.rolling(336,min_periods=268).std().shift(1).to_numpy(); globals()['r1']=r.to_numpy(); rv=(v/v.rolling(336,min_periods=268).mean().shift(1)).to_numpy()
    btc=nomi.index('BTCUSDT'); m=F.rolling(1200,min_periods=960).mean().to_numpy(); sopra50=C>m; b50=sopra50[:,[btc]]
def prima(m): return m&~np.vstack([np.zeros((1,N),bool),m[:-1]])
def sh(a,k): b=np.full(a.shape,np.nan); b[k:]=a[:-k]; return b
def gira(seg,stopd,maxh=10**9,esci=None,scia=None,costo=1.,prio=None,mp=10,rischio=.0075,tetto=.15,finegiorno=False):
    """seg +1/-1/0 a barra chiusa; stopd distanza dello stop in frazione; esci matrice o coppia (lunghi, corti); scia = stop mobile in frazione (matrice)"""
    c=np.where(rk<=10,.0010,.0020)*costo; eq=1.; E=np.ones(T); pos={}; ops=[]; att=[]; cassa=0.; esp=np.zeros(T); ev={int(t):np.flatnonzero(seg[t]) for t in np.flatnonzero((seg!=0).any(1))}; uscire=set(); P=np.asarray(F)
    for t in range(1,T):
        for j in list(pos):
            p=pos[j]; s=p['s']; px=None; o=O[t,j]
            if np.isnan(o):
                p['buco']=p.get('buco',0)+1
                if p['buco']>=48: px=p['u']*(1-.05*s)
            else:
                p['buco']=0
                if s*(o-p['st'])<=0: px=o
                elif j in uscire: px=o
                elif (L[t,j]<=p['st']) if s>0 else (H[t,j]>=p['st']): px=p['st']
                else:
                    p['u']=C[t,j]; p['n']+=1
                    if p['n']>=maxh or (finegiorno and hod[t]==23): px=C[t,j]
                    else:
                        if esci is not None and (esci[0] if s>0 else esci[1])[t,j]: p['fuori']=1
                        if scia is not None and np.isfinite(scia[t,j]):
                            p['m']=max(p['m'],H[t,j]) if s>0 else min(p['m'],L[t,j]); n=p['m']*(1-s*scia[t,j]); p['st']=max(p['st'],n) if s>0 else min(p['st'],n)
            if px is not None:
                g=s*(px/p['e']-1)-p['c']-(c[t,j] if np.isfinite(c[t,j]) else .002*costo)-(.0001*p['n']/8*costo if s>0 else 0); cassa+=p['q']*g; ops.append((p['t'],t,j,s,g,g/p['d'])); del pos[j]
        uscire={j for j in pos if pos[j].pop('fuori',0)}
        val=1+cassa+sum(p['q']*p['s']*(p['u']/p['e']-1) for p in pos.values())
        if val<=.05: E[t:]=max(val,.05); break
        if t-1 in ev:
            J=ev[t-1]; J=J[np.argsort(-(prio[t-1,J] if prio is not None else -rk[t-1,J]))]
            for j in J:
                if len(pos)>=mp: break
                d=stopd[t-1,j]; o=O[t,j]
                if j in pos or not np.isfinite(o) or not np.isfinite(d) or d<=0: continue
                d=max(d,.005); s=int(seg[t-1,j]); q=val*min(rischio/d,tetto); st=o*(1-s*d); pos[j]=dict(s=s,e=o,d=d,q=q,st=st,u=C[t,j],n=1,t=t,m=o,c=c[t,j] if np.isfinite(c[t,j]) else .002*costo)
                if (L[t,j]<=st) if s>0 else (H[t,j]>=st):
                    p=pos.pop(j); g=-d-2*p['c']; cassa+=q*g; ops.append((t,t,j,s,g,g/d))
        val=1+cassa+sum(p['q']*p['s']*(p['u']/p['e']-1) for p in pos.values()); E[t]=val; esp[t]=sum(p['q']*p['s'] for p in pos.values())/val
    return E,np.array(ops).reshape(-1,6),esp
def tnw(y,X,k=7):
    b=np.linalg.lstsq(X,y,rcond=None)[0]; e=y-X@b; Z=X*e[:,None]; S=Z.T@Z
    for l in range(1,k+1): G=Z[l:].T@Z[:-l]; S+=(1-l/(k+1))*(G+G.T)
    A=np.linalg.inv(X.T@X); return b,b[0]/np.sqrt((A@S@A)[0,0])
def riga(n,E,ops,esp,taglio='2020-01-01'):
    d=pd.Series(E,ore)[23::24]; r=d.pct_change().fillna(0); b=pd.Series(np.asarray(F)[23::24,btc],r.index).pct_change().fillna(0); o=dict(regola=n,n=len(ops),vinti=round(100*(ops[:,4]>0).mean(),1) if len(ops) else 0); vivo=np.flatnonzero(r.to_numpy()); 
    if len(ops)<30: return o
    i0=vivo[0]; r=r.iloc[i0:]; b=b.iloc[i0:]
    for s,m in(('',r.index>'2000'),('_1',r.index<taglio),('_2',r.index>=taglio)):
        x=r[m]; k=(ore[ops[:,0].astype(int)]>='2000') if s=='' else((ore[ops[:,0].astype(int)]<taglio) if s=='_1' else(ore[ops[:,0].astype(int)]>=taglio)); q=ops[k]
        if len(x)<60 or x.std()==0: continue
        be,t=tnw(x.to_numpy(),np.column_stack([np.ones(len(x)),b[m]])); o|={'R'+s:round(float(q[:,5].mean()),3) if len(q) else None,'bp'+s:round(float(q[:,4].mean()*1e4)) if len(q) else None,'anno'+s:round(100*((1+x).prod()**(365/len(x))-1),1),'t'+s:round(float(t),2)}
        if s=='': o|=dict(calo=round(100*float((d/d.cummax()-1).min()),1),sharpe=round(float(x.mean()/x.std()*365**.5),2),beta=round(float(be[1]),2),ore_medie=round(float((ops[:,1]-ops[:,0]).mean()),1),al_mese=round(len(ops)/len(x)*30.4,1))
    return o
def regole():
    z=np.zeros((T,N)); a15,a1,a05,a25=1.5*adr,adr,.5*adr,2.5*adr; lung=lambda m:np.where(m&ok,1,0); lc=lambda m,k:np.where(m&ok,1,np.where(k&ok,-1,0)); D=24; rr=lambda n:C/sh(np.asarray(F),n)-1; col=(C-L)/(H-L+1e-12); top=rk<=10; R={}
    h20,h55,l10,l20,h10=sh(hh(20*D),1),sh(hh(55*D),1),sh(ll(10*D),1),sh(ll(20*D),1),sh(hh(10*D),1); su,giu=prima(C>h20),prima(C<l20)
    R['rottura 20/10']=dict(seg=lung(su),stopd=a15,esci=(C<l10,z)); R['rottura 55/20']=dict(seg=lung(prima(C>h55)),stopd=a15,esci=(C<l20,z)); R['rottura 20/10 anche corti']=dict(seg=lc(su,giu),stopd=a15,esci=(C<l10,C>h10)); R['rottura 20/10, Bitcoin sopra 50']=dict(seg=lung(su&b50),stopd=a15,esci=(C<l10,z))
    q=(hod%6==5)[:,None]; r7,r28=rr(7*D),rr(28*D); R['spinta 7 giorni']=dict(seg=lung(q&(r7>.1)),stopd=a25,scia=a25,prio=r7); R['spinta 7 giorni anche corti']=dict(seg=lc(q&(r7>.1),q&(r7<-.1)),stopd=a25,scia=a25,prio=np.abs(r7)); R['spinta 28 giorni']=dict(seg=lung(q&(r28>.2)),stopd=a25,scia=a25,prio=r28)
    cr=(r1<-4*sig)&(rv>5); R['crollo, 4 ore']=dict(seg=lung(cr),stopd=a1,maxh=4); R['crollo, 24 ore']=dict(seg=lung(cr),stopd=a1,maxh=24); R['crollo, con Bitcoin']=dict(seg=lung(cr&(r1[:,[btc]]<-2*sig[:,[btc]])),stopd=a1,maxh=24)
    sc=(r1>3*sig)&(rv>5)&(col>.75); R['scossa, 24 ore']=dict(seg=lung(sc),stopd=a1,maxh=24); R['scossa, 72 ore']=dict(seg=lung(sc),stopd=a1,maxh=72); R['scossa, Bitcoin sopra 50']=dict(seg=lung(sc&b50),stopd=a1,maxh=72)
    be=np.zeros((1,N),bool); be[0,[j for j,n in enumerate(nomi) if n in('BTCUSDT','ETHUSDT')]]=True; h=(hod==20)[:,None]; R['ora 21, Bitcoin ed Ether']=dict(seg=lung(h&be),stopd=a1,maxh=2); R['ora 21, prime 10']=dict(seg=lung(h&top),stopd=a1,maxh=2)
    f=((dow==6)&(hod==20))[:,None]; w=rr(48); R['fine settimana']=dict(seg=lc(f&(w<-adr),f&(w>adr)),stopd=a1,maxh=24)
    lu=((dow==6)&(hod==23))[:,None]
    def forza(n,corte=False,flt=None):
        x=np.where((rk<=30),rr(n*D),np.nan); a=pd.DataFrame(-x).rank(axis=1).to_numpy(); b=pd.DataFrame(x).rank(axis=1).to_numpy(); m=lu&(a<=5) if flt is None else lu&(a<=5)&flt; return dict(seg=lc(m,lu&(b<=5)) if corte else lung(m),stopd=a15,maxh=167,prio=np.abs(x))
    R['forza 28 giorni']=forza(28); R['forza 7 giorni']=forza(7); R['forza 28 anche corti']=forza(28,True); R['forza 28, Bitcoin sopra 50']=forza(28,flt=b50)
    ri=sopra50&prima(C<sh(ll(72),1)); u=(C>sh(hh(24),1),z); R['ritracciamento']=dict(seg=lung(ri),stopd=a15,esci=u,maxh=120); R['ritracciamento, prime 10']=dict(seg=lung(ri&top),stopd=a15,esci=u,maxh=120)
    la=(r1[:,[btc]]>.02)&(r1<.25*r1[:,[btc]]); R['ritardo, 4 ore']=dict(seg=lung(la),stopd=a1,maxh=4,prio=-r1); R['ritardo, 12 ore']=dict(seg=lung(la),stopd=a1,maxh=12,prio=-r1)
    G=T//24; h4=np.repeat(np.nanmax(np.where(np.isfinite(H[:G*24]),H[:G*24],-1).reshape(G,24,N)[:,:4],1),24,0); l4=np.repeat(np.min(np.where(np.isfinite(L[:G*24]),L[:G*24],1e18).reshape(G,24,N)[:,:4],1),24,0); t4=((hod>=4)&(hod<20))[:,None]
    def primo(m): k=np.cumsum(m.reshape(G,24,N),1).reshape(T,N); return m&(k==1)
    a,b=primo(t4&(C>h4)&(rv>1.5)),primo(t4&(C<l4)&(rv>1.5)); R['mattino']=dict(seg=lung(a),stopd=a05,finegiorno=True); R['mattino anche corti']=dict(seg=lc(a,b),stopd=a05,finegiorno=True); return R
def acaso(k,seme):
    g=np.random.default_rng(seme); s=k['seg']; out=np.zeros_like(s); U=[np.flatnonzero(ok[t]) for t in range(T)]
    for t in np.flatnonzero((s!=0).any(1)):
        t2=t+int(g.integers(-20,21))*24
        if not 0<=t2<T-1 or not len(U[t2]): continue
        v=s[t][s[t]!=0]; j=g.permutation(U[t2])[:len(v)]; out[t2,j]=v[:len(j)]
    return k|dict(seg=out,prio=None)
if __name__=='__main__':
    dove,fase=sys.argv[1:3]; prepara(dove); out=[]; solo=sys.argv[3:] 
    for n,k in regole().items():
        if solo and n not in solo: continue
        a=riga(n,*gira(**k)); b=riga(n,*gira(**k,costo=2.)); c=[riga(n,*gira(**acaso(k,s))) for s in(1,2,3)]; a|=dict(anno_costi_doppi=b.get('anno'),anno_a_caso=float(np.median([x.get('anno',0) for x in c])),R_a_caso=float(np.median([x.get('R',0) or 0 for x in c]))); 
        a['passa']=bool(a['n']>=200 and min(a.get('anno_1',-1),a.get('anno_2',-1),a.get('R_1',-1) or -1,a.get('R_2',-1) or -1,a['anno_costi_doppi'] or -1)>0 and a.get('t',0)>=3.4 and a.get('anno',-1)>a['anno_a_caso']); a={k:(v.item() if hasattr(v,'item') else v) for k,v in a.items()}; out.append(a); print(json.dumps(a,ensure_ascii=False),flush=True)
    b=np.asarray(F)[23::24,btc]; b=b[np.isfinite(b)]; json.dump(dict(fonte='Binance Vision, CC BY-NC-SA 4.0; solo statistiche',fase=fase,dal=str(ore[0])[:10],al=str(ore[-1])[:10],coppie=N,bitcoin_anno=round(float(100*((b[-1]/b[0])**(365/len(b))-1)),1),risultati=out),open(f'{dove}/risultati/crypto_{fase}.json','w'),ensure_ascii=False,indent=1)
