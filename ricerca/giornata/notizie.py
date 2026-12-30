"""Per i gap all'apertura gia' trovati (libro delle operazioni simulate): c'era una notizia sui conti tra la chiusura prima e l'apertura? Escono solo indicatori, nessun titolo di giornale."""
import sys, json; from collections import Counter; import numpy as np, pandas as pd
sys.path[:0]=['ricerca/alpaca','ricerca/giornata']; import scarica_alpaca as s, libro as lb, rotture_minuti as rm
err=Counter()
def prendi(sim,da,a):
    out=[]; tok=None
    while True:
        j=s.chiedi(s.DATI,'/v1beta1/news',symbols=','.join(sim),start=da,end=a,limit=50,page_token=tok)
        if 'errore' in j:
            err[j['errore']]+=1
            if len(sim)==1: return out
            m=len(sim)//2; return prendi(sim[:m],da,a)+prendi(sim[m:],da,a)
        out+=j.get('news') or []; tok=j.get('next_page_token')
        if not tok: return out
if __name__=='__main__':
    x=pd.read_csv(sys.argv[1],usecols=['schema','g','s','ing','salto','dv'],low_memory=False); q=x[(x.schema=='E')&(x.salto>=.08)&(x.dv>=1)][['g','s']].drop_duplicates(); q=q[q.s.str.match(r'^[A-Z]{1,5}(\.[AB])?$')]
    print('prova AAPL',len(prendi(['AAPL'],'2020-07-30T19:59:00Z','2020-07-31T13:30:00Z')),dict(err),flush=True)
    cal=sorted({str(z)[:10] for z in pd.bdate_range('2016-01-01','2021-12-31')}); pos={g:i for i,g in enumerate(cal)}; R=[]
    for i,(g,sub) in enumerate(q.groupby('g')):
        da,a=rm.f1(lb.utc(cal[pos[g]-1],15,59)),rm.f1(lb.utc(g,9,30)); L=list(sub.s); per={k:[] for k in L}
        for c in range(0,len(L),40):
            for w in prendi(L[c:c+40],da,a):
                for k in w.get('symbols',[]):
                    if k in per: per[k].append((w.get('headline') or '',len(w.get('symbols',[]))))
        for k,h in per.items():
            y=dict(g=g,s=k,nnot=sum(n<=5 for _,n in h),ntutte=len(h),utile=np.nan,ricavi=np.nan,sorpresa=np.nan,stime=0,crescita=np.nan)
            for t,n in h:
                if n<=5: y|={u:b for u,b in rm.leggi(t).items() if b is not None}
            y['conti']=int(any(rm.re.search(r'\b(Q[1-4]|quarter|EPS|earnings|results|sales|revenue|guidance|outlook)\b',t,rm.re.I) for t,n in h if n<=5)); R.append(y)
        if i%200==0: print(i,g,len(R),sum(z['ntutte']>0 for z in R),dict(err),flush=True)
    z=pd.DataFrame(R); print(z.describe().round(2).to_string(),dict(err)); z.to_csv(sys.argv[2],index=False)
