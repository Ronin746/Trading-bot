"""Aperture lontane dalla chiusura, comprate o vendute in giornata su barre vere da 5 minuti. Regole in REGOLE.md. Le barre restano in memoria."""
import json, numpy as np, pandas as pd, utili as u, rotture as r
IN=lambda dv:np.select([dv>=1e8,dv>=2e7],[.00095,.0016],.0026); FU=lambda dv:np.select([dv>=1e8,dv>=2e7],[.0004,.0009],.0013)
def prove(d,E,J,no,giorno,da='2016-04-01',a='2021-12-31',meta='2019-01',ogni=1):
    m=u.M(d,E,no,da,a); sh=r.sh; note=np.zeros(len(d.s),bool); ix={s:i for i,s in enumerate(d.s)}; Eg=np.zeros_like(E); g=np.array(d.g)
    for c in J:
        for s in c['simboli']:
            z=ix.get(s)
            if z is None or not E[:,z].any(): continue
            note[z]=True
            for x in c['date']:
                t=np.searchsorted(g,x[:10])
                if t<len(g): Eg[t+(1 if g[t]==x[:10] and x[11:]>='16:00' and t+1<len(g) else 0),z]=True
    with np.errstate(all='ignore'): sal=d.o/sh(d.k)-1; sal=sal-(m.os/np.r_[np.nan,m.ks[:-1]]-1)[:,None]; U=m.U&note[None,:]&(m.dv>=1e7)&(np.abs(sal)>=.03)&(np.abs(sal)>=m.A)&(np.abs(sal)<=.4)
    X=[]; rotti=[]; rg=np.random.default_rng(0); T=len(g); lib_=(m.U&note[None,:]&(m.dv>=1e7)&(np.abs(np.nan_to_num(sal))<.5*np.nan_to_num(m.A)))
    for t in range(m.i0,min(m.i1,T-6),ogni):
        S=[]
        for lato in(1,-1):
            for tipo in(0,1):
                w=np.flatnonzero(U[t]&(np.sign(sal[t])==-lato)&(Eg[t]==bool(tipo))); w=w[np.argsort(-np.abs(sal[t,w])/m.A[t,w])][:10]; S+=[(z,-lato,tipo) for z in w]        # -lato = verso del salto
        c=rg.permutation(np.flatnonzero(lib_[t]))[:4]; S+=[(z,1 if i%2 else -1,2) for i,z in enumerate(c)]
        if not S: continue
        nomi=list(dict.fromkeys([str(d.s[z]) for z,_,_ in S]))+['SPY']
        try: Q=giorno(pd.Timestamp(str(g[t])).date(),nomi)
        except Exception as e:
            rotti.append(g[t]); print(g[t],type(e).__name__,str(e)[:80],flush=True) if len(rotti)<4 else None; continue
        o,h,l,k=Q[0],Q[1],Q[2],pd.DataFrame(Q[3]).ffill().to_numpy(); js=len(nomi)-1
        if not np.isfinite(k[-1,js]) or np.isfinite(k[75:,js]).sum()<3 or not np.isfinite(Q[3][70:,js]).any(): continue      # sedute corte fuori
        for z,v,tipo in S:
            j=nomi.index(str(d.s[z])); A=m.A[t,z]; q=dict(g=str(g[t]),t=t,z=z,v=v,tipo=tipo,sal=abs(sal[t,z])/A,dv=m.dv[t,z],A=A,p=d.G[t,z])
            scala=d.k[t,z]/k[-1,j] if k[-1,j]>0 else np.nan        # dalla scala delle barre a quella corretta
            if not .5<scala*d.G[t,z]/d.k[t,z]<2: continue
            for n,b in(('935',1),('945',3),('1000',6),('1030',12)):
                e=o[b,j]; e=e if np.isfinite(e) else k[b,j]; s0=o[b,js]
                if not e>0 or not s0>0: q['e'+n]=np.nan; continue
                q['e'+n]=e
                for lato in(1,-1):
                    st=e*(1-lato*A); hit=np.flatnonzero((l[b:,j]<=st) if lato>0 else (h[b:,j]>=st)); i=b+hit[0] if len(hit) else -1; fs=st if i>=0 else k[-1,j]; ps=k[i if i>=0 else -1,js]; x='l' if lato>0 else 'c'
                    if i>b: fs=min(st,o[i,j]) if lato>0 and np.isfinite(o[i,j]) else max(st,o[i,j]) if np.isfinite(o[i,j]) else st
                    q[f'{x}{n}']=lato*(fs/e-1); q[f'{x}{n}_s']=lato*(ps/s0-1)
                    if n=='935':
                        q[x+'nostop']=lato*(k[-1,j]/e-1); q[x+'nostop_s']=lato*(k[-1,js]/s0-1); q[x+'dodici']=lato*(k[29,j]/e-1); q[x+'dodici_s']=lato*(k[29,js]/s0-1)
                        for nn,f in(('giorno',1),('cinque',5)):
                            kk=d.k[t+f,z] if np.isfinite(d.k[t+f,z]) else np.nan; q[x+nn]=lato*(kk/scala/e-1); q[x+nn+'_s']=lato*(m.ks[t+f]/m.ks[t]*k[-1,js]/s0-1)
            X.append(q)
    X=pd.DataFrame(X); R=[]; print('operazioni possibili',len(X),X.tipo.value_counts().to_dict(),flush=True)
    def su(n,y,c,lato,h=1,ora='935',cop=False):
        col=('l' if lato>0 else 'c')+c; y=y[y[col].notna()&y['e'+ora].notna()&(np.abs(y[col])<.8)]; y=y[y.dv>=2e7] if lato<0 else y
        if len(y)<20: R.append(dict(regola=n,n=len(y))); return
        L=y[col]-((y[col+'_s']+.0002) if cop else 0); dv=y.dv.to_numpy(); x=pd.DataFrame(dict(g=y.g,z=y.z,t=y.t,e=y.p,d=y.A,lordo=L,h=h,res=1.,mezzo=(np.where(ora in('935','945'),IN(dv),FU(dv))+FU(dv))/2)); w=r.misura(d,x,prestito=.05 if lato<0 and h>1 else 0.); q=r.riga(w,n,mezzo=meta); q['anno']={k:[len(v),round(v.netto.mean()*1e4)] for k,v in w.groupby(w.g.str[:4])}; R.append(q); print(json.dumps(q),flush=True)
    B={'G1 giu senza utili, compra':(X[(X.tipo==0)&(X.v==-1)],1),'G2 su senza utili, corto':(X[(X.tipo==0)&(X.v==1)],-1),'G3 giu sugli utili, corto':(X[(X.tipo==1)&(X.v==-1)],-1),'G4 su sugli utili, compra':(X[(X.tipo==1)&(X.v==1)],1),'a caso, compra':(X[X.tipo==2],1),'a caso, corto':(X[X.tipo==2],-1)}
    for n,(y,l) in B.items(): su(n,y,'935',l); su(n+', coperto',y,'935',l,cop=True)
    for n in list(B)[:2]:
        y,l=B[n]; p=n[:2]
        for o_ in('945','1000','1030'): su(f'{p} ingresso {o_}, coperto',y,o_,l,ora=o_,cop=True)
        su(f'{p} salto oltre 2, coperto',y[y.sal>=2],'935',l,cop=True); su(f'{p} senza stop, coperto',y,'nostop',l,cop=True); su(f'{p} fuori alle 12, coperto',y,'dodici',l,cop=True); su(f'{p} fino al giorno dopo, coperto',y,'giorno',l,2,cop=True); su(f'{p} cinque giorni, coperto',y,'cinque',l,6,cop=True); su(f'{p} oltre 50 milioni, coperto',y[y.dv>=5e7],'935',l,cop=True)
    return R
