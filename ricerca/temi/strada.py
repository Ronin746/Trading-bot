"""Descrittivo: in che seduta scatta lo stop iniziale e quanta strada fa il prezzo, in volte il rischio, prima dello stop. 20 sedute, nessuna uscita. Non serve a scegliere regole.
La seduta d'entrata conta solo la chiusura (il massimo se si entra in apertura); il massimo della seduta dello stop non conta. Rotture: il primo giorno e' visto al minuto."""
import json; import numpy as np, pandas as pd; from numba import njit; import temi as te, rotture as r
@njit(cache=False)
def segui(o,h,l,k,t,z,e,S,colpito,apre,N):
    n=len(t); g=np.full(n,99); m=np.zeros(n); fine=np.full(n,-1.)
    for i in range(n):
        a,q,x=t[i],z[i],e[i]-S[i]
        if colpito[i]: g[i]=0; continue
        mm=max(0.,((h[a,q] if apre[i] else k[a,q])-e[i])/x); u=k[a,q]
        for j in range(1,N+1):
            if a+j>=len(o): break
            if not k[a+j,q]==k[a+j,q]: continue
            if o[a+j,q]<=S[i] or l[a+j,q]<=S[i]: g[i]=j; mm=max(mm,(o[a+j,q]-e[i])/x); u=min(o[a+j,q],S[i]); break
            mm=max(mm,(h[a+j,q]-e[i])/x); u=k[a+j,q]
        m[i]=mm; fine[i]=(u-e[i])/x
    return g,m,fine
def prove(d,no,A,B,barre=None,stampa=print):
    G=te.gruppi(d,no,A,B); P,f=te.posti(d,G); x,res,sup=te.entrate(d,no,G,A,B); R=[]
    if barre is not None: y=te.minuti5(d,G,P,f,res,sup,A,B,barre,stampa); x=pd.concat([x,y[y.nome=='ROT']])
    x=x[(x.S<x.e)&np.isfinite(x.S)].sort_values(['t','z']).reset_index(drop=True); x['A']=d.A[x.t-1,x.z]; x['P']=P[x.t-1,x.z]; x['f']=f[x.t-1,x.z]; x=x[np.isfinite(x.A)]
    def riga(nome,y,S=None):
        if len(y)<30: return
        cambia=S is not None; S=y.S.to_numpy() if S is None else np.asarray(S); t,z,e=y.t.to_numpy(),y.z.to_numpy(),y.e.to_numpy(float); apre=np.abs(e/d.o[t,z]-1)<1e-9; col=(d.l[t,z]<=S) if cambia else y.colpito.to_numpy(bool)
        g,m,fi=segui(d.o,d.h,d.l,d.k,t,z,e,S.astype(float),col,apre,20); v=g>0; pc=lambda c:round(100*float(np.mean(c)),1); costo=(2*np.nan_to_num(r.MEZZO(d.med[t-1,z]),nan=.0006)+2*.00012)/(1-S/e); ne=fi-costo; me=pd.Series(ne).groupby(np.array([a[:7] for a in d.g[t]])).sum()
        q=dict(regola=nome,n=len(y),stop_pct=round(100*float(np.median(1-S/e)),2),primo_giorno=pc(g==0),entro={str(j):pc(g<=j) for j in(1,2,5,10)},vivi20=pc(g==99),strada_media=round(float(m.mean()),2),strada_mediana=round(float(np.median(m)),2),strada_chi_passa=[round(float(m[v].mean()),2),round(float(np.median(m[v])),2)],arrivano={str(j):pc(m>=j) for j in(1,2,3,5,10)},lordo_R=round(float(fi.mean()),3),netto_R=round(float(ne.mean()),3),t=round(float(me.mean()/me.std()*len(me)**.5),2)); R.append(q); print(json.dumps(q),flush=True)
    F=(('primi 4',x.P<=4),('forti fuori',(x.P>4)&(x.P<999)&(x.f>=80)),('tutti',x.P<999))
    for nome in('ROT','RET','SUP','REC','SUC'):
        for gr,c in F: (nome=='ROT' and gr=='tutti') or riga(f'{nome} {gr}',x[(x.nome==nome)&c])
    due=x.nome.isin(['RET','SUP'])
    for gr,c in F:
        riga('RET+SUP '+gr,x[due&c])
        for w in(.3,.5,1.,1.5,2.): y=x[due&c]; riga(f'RET+SUP {gr}, stop {w} escursioni',y,y.e*(1-w*y.A))
    y=x[due&(x.P<=4)]; c=te.caso(d,pd.concat([y]*3,ignore_index=True),P); riga('a caso nei primi 4, apertura, stesso stop',c); return R
