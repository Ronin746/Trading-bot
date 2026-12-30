"""Rotture, gap e parabole con l'ingresso il giorno stesso, su barre a 1 minuto. Le barre restano in memoria: escono le operazioni simulate in percentuale e le statistiche.
  python rotture_minuti.py CARTELLA"""
import json, os, re, sys; from datetime import timedelta; from pathlib import Path; import numpy as np, pandas as pd
sys.path[:0]=['ricerca/alpaca','ricerca/giornata']; import scarica_alpaca as s, rotture as r, libro as lb
B=390; f1=lambda z:z.strftime('%Y-%m-%dT%H:%M:%SZ')
def minuti(g,sim):
    X=np.full((5,B,len(sim)),np.nan); ix={k:j for j,k in enumerate(sim)}; t0=lb.utc(g,9,30).timestamp()
    for i in range(0,len(sim),50):
        a,_=s.sicure(sim[i:i+50],f1(lb.utc(g,9,30)),f1(lb.utc(g,15,59)),'1Min',asof='-')
        for k,b in a:
            q=int((lb.datetime.fromisoformat(b['t'].replace('Z','+00:00')).timestamp()-t0)//60)
            if 0<=q<B: X[:,q,ix[k]]=b['o'],b['h'],b['l'],b['c'],b['v']
    return X
def pieni(X):
    o,h,l,c,v=X.copy(); c=pd.DataFrame(c).ffill().to_numpy(); o=np.where(np.isfinite(o),o,c); h=np.where(np.isfinite(h),h,c); l=np.where(np.isfinite(l),l,c); return o,h,l,c,np.nan_to_num(v)
def primo(m,da=0,a=B-6):
    i=np.flatnonzero(m[da:a]); return int(i[0])+da if len(i) else -1
def dopo(o,b):
    """prezzo del minuto dopo b in cui si scambia"""
    i=np.flatnonzero(np.isfinite(o[b+1:])); return (float(o[b+1+i[0]]),int(b+1+i[0])) if len(i) else (np.nan,-1)
def giorno0(raw,q,b,e,ie,S,lato):
    """dall'ingresso alla sera: prezzo d'uscita se tocca lo stop (al minuto dopo), altrimenti nan"""
    o,h,l,c,v=q; m=(l<=S) if lato>0 else (h>=S); i=primo(m,ie,B)
    if i<0: return np.nan
    u,_=dopo(raw,i); return u if np.isfinite(u) else float(c[-1])
USC={'m10':(10,4,.5,1),'m20':(20,4,.5,1),'m50':(50,4,.5,1),'m10_terzo':(10,4,1/3,1),'m10_g3':(10,3,.5,1),'m10_g5':(10,5,.5,1),'m10_tutto':(10,4,0.,0),'m20_tutto':(20,4,0.,0),'m10_senzapari':(10,4,.5,0),'g5':(50,5,1.,0)}
def lancia(d,barre,notizie=None,da='2016-08-01',a='2021-12-31',seme=5,ncaso=6,stampa=print,no=None,schemi=None):
    SW,lw,posto,BW=r.larga(d,top=400,no=no); nf=d.fondo.sum(1)
    TT,rs,asc,v50=r.tendenza(d,no); CO=r.contrazioni(d.h,d.l,d.k,d.A,150)
    with np.errstate(all='ignore'): SM=TT&(CO[0]>=2)&(CO[2]<=.12)&(CO[1]<=.4)&(CO[5]>=15)&(d.k<CO[3])
    S,l5=r.rottura(d,q=.95,adr=.03,dv=1e6,mossa=1.2,nmin=5,nmax=62,cresce=False,stringe=False,medie=False); mx=d.b[7]; lead=r.leader(d,.98)&(d.A>=.03)&(d.med>=1e6); liq=(d.A>=.03)&(d.med>=2e6)&(d.G>=1)&(d.eta>=126); lar=r.leader(d,.98); G=r.gap(d,.08,False); P1=r.parabola(d,'grande',.4,2); P2=r.parabola(d,'piccolo',1.,2)
    with np.errstate(all='ignore'): c5=pd.DataFrame(d.h).rolling(5,min_periods=3).max().to_numpy(); mi=pd.DataFrame(d.l).rolling(30,min_periods=15).min().to_numpy(); X30=pd.DataFrame(d.h).rolling(30,min_periods=15).max().to_numpy(); CR=(d.k/c5-1<=-.4)&(X30/mi>=2)&(d.med>=2e6)&(d.G>=1)
    rg=np.random.default_rng(seme); R=[]; i0,i1=np.searchsorted(d.g,da),np.searchsorted(d.g,a,'right'); campi='schema ingresso g z ora e d perc0 h res mezzo'.split(); fz=d.k/d.G; T=len(d.g)
    for t in range(max(i0,1),min(i1,T-1)):
        g=d.g[t]; h,o=d.h[t],d.o[t]
        with np.errstate(all='ignore'): jb=np.flatnonzero(S[t-1]&(h>l5[t-1])&(o/d.k[t-1]-1<=d.A[t-1]))
        jg=np.flatnonzero(G[t]); jp=np.flatnonzero((P1[t-1]|P2[t-1])&np.isfinite(o)); jl=np.flatnonzero(CR[t-1]&np.isfinite(o)); cl=np.flatnonzero(lead[t-1]&~S[t-1]&np.isfinite(o)); cq=np.flatnonzero(liq[t-1]&~lar[t-1]&np.isfinite(o)); cl=rg.permutation(cl)[:ncaso]; cq=rg.permutation(cq)[:ncaso]
        with np.errstate(all='ignore'): jw=np.flatnonzero(SW[t-1]&(h>lw[t-1])&np.isfinite(o))
        wc=np.flatnonzero(BW[t-1]&~SW[t-1]&(posto[t-1]<200)&(h>d.h[t-1])&np.isfinite(o)); wc=rg.permutation(wc)[:8]
        with np.errstate(all='ignore'): jm=np.flatnonzero(SM[t-1]&(h>CO[3][t-1])&np.isfinite(o))
        mc=np.flatnonzero(TT[t-1]&~SM[t-1]&(h>d.h[t-1])&np.isfinite(o)); mc=rg.permutation(mc)[:6]
        if schemi: v0=np.zeros(0,int); jb,jg,jp,jl,cl,cq,jw,wc,jm,mc=[j if q in schemi else v0 for q,j in zip(('B','E','P','L','CL','CQ','W','WC','M','MC'),(jb,jg,jp,jl,cl,cq,jw,wc,jm,mc))]
        tut=np.unique(np.concatenate([jb,jg,jp,jl,cl,cq,jw,wc,jm,mc])).astype(int)
        if not len(tut): continue
        X=barre(g,list(d.s[tut]))
        for a_,z in enumerate(tut):
            x=X[:,:,a_]
            if np.isfinite(x[3]).sum()<30 or not np.isfinite(x[0,:3]).any(): continue
            q=pieni(x[:,:,None]); q=tuple(y[:,0] for y in q); o_,h_,l_,c_,v_=q; f=fz[t,z]; A=d.A[t-1,z]; ieri=d.k[t-1,z]/f; mz=float(r.MEZZO(d.med[t-1,z])); hh=np.fmax.accumulate(np.nan_to_num(h_)); ll=np.fmin.accumulate(np.where(np.isfinite(l_),l_,1e18))
            if not np.isfinite(ieri) or abs(np.log(np.nanmean(c_[:30])*f/d.o[t,z]))>.35: continue      # scala o sigla sbagliata
            def apri(schema,ing,b,lato,cap,sp0=None):
                e,ie=dopo(x[0],b)
                if ie<0: return
                sd=(1-ll[b]/e) if lato>0 else (hh[b]/e-1); sd=min(max(sd,.25*A),cap); S_=e*(1-lato*sd); u=giorno0(x[0],q,b,e,ie,S_,lato); base=dict(schema=schema,ing=ing,g=g,s=d.s[z],ora=ie,e=round(e,3),d=round(sd,5),lato=lato,adr=round(A,4),dv=round(float(d.med[t-1,z])/1e6,2),mezzo=mz,verde=bool(d.verde[t-1]),fuori0=bool(np.isfinite(u)),salto=round(o_[0]/ieri-1,4) if np.isfinite(o_[0]) else np.nan,scarto=round((e/sp0-1)*1e4,1) if sp0 else np.nan)
                E,S2=e*f,S_*f
                if schema in('P','L'):
                    if np.isfinite(u): base|=dict(P=(u/e-1)*lato,P_h=0,P_res=1.)
                    else:
                        m1=d.m[10][t-1,z]/f; w=l_[ie:] if lato<0 else h_[ie:]; pr=(m1/e-1)*lato if np.isfinite(m1) and ((w-m1)*lato>=0).any() and (m1-e)*lato>0 else np.nan; y=r.porta_corto(d.o,d.h,d.l,d.k,d.m[10],d.m[20],t,z,E,S2,pr,10,lato); base|=dict(P=y[0],P_h=max(1,y[1]),P_res=y[2])
                else:
                    for n,(m,np_,qq,pp) in USC.items():
                        if np.isfinite(u): y=(u/e-1,0,1.)
                        else: y=r.porta(d.o,d.h,d.l,d.k,d.m[m],t,z,E,S2,1,np_,qq,bool(pp),1 if n=='m10_tutto' or n=='m20_tutto' else np_+1,250,True)
                        base|={n:y[0],n+'_h':max(1,y[1]) if not np.isfinite(u) else 0,n+'_res':y[2]}
                if schema in('B','E'):       # lo stesso segnale comprato il giorno dopo in apertura, stop al minimo del giorno della rottura
                    e2=d.o[t+1,z]
                    if np.isfinite(e2) and e2>0:
                        s2=min(max(1-min(d.l[t,z],e2)/e2,.25*A),cap); S3=e2*(1-s2)
                        if d.l[t+1,z]<=S3: y=(-s2,0)
                        else: y=r.porta(d.o,d.h,d.l,d.k,d.m[10],t+1,z,e2,S3,1,4,.5,True,5,250,True)
                        base|=dict(dopo=y[0],dopo_d=s2)
                R.append(base)
            for sc,w,v in(('W',jw,lw[t-1,z]/f),('WC',wc,d.h[t-1,z]/f)):       # rottura larga, stop in escursioni; WC: gli stessi titoli forti in giorni senza segnale
                if z not in w: continue
                b=primo(h_>v)
                if b<0: continue
                e,ie=dopo(x[0],b)
                if ie<0: continue
                w_=dict(schema=sc,ing='0',g=g,s=d.s[z],ora=ie,e=round(e,3),d=round(2.5*A,5),lato=1,adr=round(A,4),dv=round(float(d.med[t-1,z])/1e6,2),mezzo=mz,verde=bool(d.verde[t-1]),spy=bool(d.spy[t-1]),posto=int(posto[t-1,z]),su100=round(float(posto[t-1,z]/max(nf[t-1],1)),4),salto=round(o_[0]/ieri-1,4) if np.isfinite(o_[0]) else np.nan,scarto=round((e/max(v,o_[b] if np.isfinite(o_[b]) else v)-1)*1e4,1))
                for ks in(1.5,2,2.5,3,4):
                    S_=e*(1-min(ks*A,.9)); u=giorno0(x[0],q,b,e,ie,S_,1)
                    for mm in((10,20,50,100) if ks==2.5 else (20,50)):
                        y=(u/e-1,0,1.) if np.isfinite(u) else r.porta(d.o,d.h,d.l,d.k,d.m[mm],t,z,e*f,S_*f,1,4,0.,False,1,250,True); w_|={f'w{ks}_{mm}':y[0],f'w{ks}_{mm}_h':max(1,y[1]) if not np.isfinite(u) else 0}
                e2=d.o[t+1,z]
                if np.isfinite(e2) and e2>0:
                    S3=e2*(1-min(2.5*A,.9)); y=(-min(2.5*A,.9),1) if d.l[t+1,z]<=S3 else r.porta(d.o,d.h,d.l,d.k,d.m[50],t+1,z,e2,S3,1,4,0.,False,1,250,True); w_|=dict(wdopo=y[0],wdopo_h=max(1,y[1]))
                R.append(w_)
            for sc,w,v in(('M',jm,CO[3][t-1,z]/f),('MC',mc,d.h[t-1,z]/f)):       # contrazioni via via piu' strette; MC: stesso modello di tendenza, giorni senza segnale
                if z not in w: continue
                b=primo(h_>v)
                if b<0: continue
                e,ie=dopo(x[0],b)
                if ie<0 or e/v>1.05: continue
                lo=(CO[4][t-1,z] if sc=='M' else np.nanmin(d.l[max(0,t-10):t,z]))/f; sm=max(1-lo/e,.01); cv=float(np.sum(v_[:b+1])); vm=v50[t-1,z]*f
                w_=dict(schema=sc,ing='0',g=g,s=d.s[z],ora=ie,e=round(e,3),d=round(min(sm,.08),5),lato=1,adr=round(A,4),dv=round(float(d.med[t-1,z])/1e6,2),mezzo=mz,verde=bool(d.verde[t-1]),spy=bool(d.spy[t-1]),forza=round(float(rs[t-1,z]),3),asciutto=round(float(asc[t-1,z]),3),passo=round(cv/vm/((b+1)/390),2) if vm>0 else np.nan,volgiorno=round(float(d.V[t,z]/v50[t-1,z]),2),scarto=round((e/max(v,o_[b] if np.isfinite(o_[b]) else v)-1)*1e4,1))
                if sc=='M': w_|=dict(ncon=int(CO[0][t-1,z]),prima=round(float(CO[1][t-1,z]),4),ultima=round(float(CO[2][t-1,z]),4),base=int(CO[5][t-1,z]))
                for n_,(cap,mm,kR,qq) in{'b':(.08,50,3.,.5),'intero':(.08,50,99.,0.),'m20':(.08,20,3.,.5),'s5':(.05,50,3.,.5),'min':(9.,50,3.,.5)}.items():
                    sd=min(sm,cap)
                    if n_=='min': sd=min(max(1-ll[b]/e,.25*A),.08)       # stop al minimo del giorno
                    S_=e*(1-sd); u=giorno0(x[0],q,b,e,ie,S_,1); y=(u/e-1,0,1.) if np.isfinite(u) else r.portaR(d.o,d.h,d.l,d.k,d.m[mm],t,z,e*f,S_*f,kR,qq,250); w_|={'v_'+n_:y[0],'v_'+n_+'_h':max(1,y[1]) if not np.isfinite(u) else 0,'v_'+n_+'_res':y[2],'v_'+n_+'_d':round(sd,5)}
                e2=d.o[t+1,z]
                if np.isfinite(e2) and e2>0:
                    sd=min(max(1-lo*f/e2,.01),.08); S3=e2*(1-sd); y=(-sd,1,1.) if d.l[t+1,z]<=S3 else r.portaR(d.o,d.h,d.l,d.k,d.m[50],t+1,z,e2,S3,3.,.5,250); w_|=dict(v_dopo=y[0],v_dopo_h=max(1,y[1]),v_dopo_res=y[2],v_dopo_d=round(sd,5))
                R.append(w_)
            if z in jb:
                L5=l5[t-1,z]/f; n=d.b[0][t-1,z]; k0=len(R)
                for nome,k in(('0',0),('1',1),('5',5),('60',60)):
                    v=max(L5,hh[k-1]) if k else L5; b=primo(h_>v,k)
                    if b>=0 and max(v,o_[b])/ieri-1<=A: apri('B',nome,b,1,A,max(v,o_[b]) if np.isfinite(o_[b]) else v)
                v=max(mx[t-1,z]/f,hh[4]); b=primo(h_>v,5)
                if b>=0 and max(v,o_[b])/ieri-1<=A: apri('B','cima',b,1,A,v)
                K=d.b[:,t-1,z]; lo=K[7]/K[1]
                for y in R[k0:]: y|=dict(base=int(n),mossa=round(K[1],3),tiene=round((K[2]-lo)/(K[7]-lo),3) if K[7]>lo else np.nan,cresce=bool(K[3]>K[8]),stringe=round(K[5]/K[6],3) if K[6]>0 else np.nan,rango=round(float(np.nanmax([np.nan_to_num(d.pct[p][max(0,t-20):t,z]).max() for p in(21,63,126)])),4),vicina=round(float(min(abs(d.k[t-1,z]/d.m[10][t-1,z]-1),abs(d.k[t-1,z]/d.m[20][t-1,z]-1))/A),3),su20=bool(d.m[20][t-1,z]>d.m[20][t-6,z]),dieci=round(float(d.m[10][t-1,z]/d.m[20][t-1,z]),4))
            if z in jg:
                k0=len(R); cv=np.cumsum(v_)*1.; vm=d.vm[t-1,z]*f; pace=cv>=vm*np.minimum(1,(np.arange(B)+1)/30)      # v grezzo; vm in scala corretta -> grezza
                for nome,k in(('1',1),('5',5)):
                    b=primo((h_>hh[k-1])&pace,k,60)
                    if b>=0: apri('E',nome,b,1,.9,hh[k-1])
                b=primo(h_>hh[4],5,60)
                if b>=0: apri('E','5senzavol',b,1,.9,hh[4])
                e0,ie=dopo(x[0],-1)
                if ie==0: apri('E','apertura',0,1,1.5*A)
                for y in R[k0:]: y|=dict(r63=round(float(d.ret[63][t-1,z]),3),r126=round(float(d.ret[126][t-1,z]),3),r21=round(float(d.ret[21][t-1,z]),3),eta=int(d.eta[t-1,z]),vol30=round(float(cv[29]/vm),2) if vm>0 else np.nan)
            if z in jp:
                k0=len(R); vw=np.cumsum((h_+l_+c_)/3*v_)/np.maximum(np.cumsum(v_),1)
                for nome,k in(('1',1),('5',5)):
                    v=ll[k-1]; b=primo(l_<v,k,120)
                    if b>=0: apri('P',nome,b,-1,.9,v)
                sotto=np.maximum.accumulate((c_<vw)&(np.arange(B)>=2)); b=primo(np.r_[False,sotto[:-1]]&(h_>=vw*.998)&(c_<vw)&(c_<o_),3,240)
                if b>=0: apri('P','vwap',b,-1,.9)
                lo=np.nanmin(d.l[max(0,t-10):t,z]); u=0
                while t-2-u>=0 and d.k[t-1-u,z]>d.k[t-2-u,z]: u+=1
                for y in R[k0:]: y|=dict(corsa=round(float(d.k[t-1,z]/lo-1),3),fila=u,grande=bool(P1[t-1,z]))
            if z in jl:
                b=primo(h_>hh[4],5,120)
                if b>=0: apri('L','5',b,1,.9,hh[4]); R[-1]|=dict(corsa=round(float(d.k[t-1,z]/c5[t-1,z]-1),3)) if R and R[-1]['schema']=='L' and R[-1]['s']==d.s[z] else {}
            for sc,w in(('CL',cl),('CQ',cq)):
                if z in w:
                    b=primo(h_>hh[4],5)
                    if b>=0 and max(hh[4],np.nan_to_num(o_[b]))/ieri-1<=A: apri(sc,'5',b,1,A,hh[4])
        if t%60==0: stampa(g,len(R),flush=True)
    x=pd.DataFrame(R)
    if notizie is not None and len(x): x=x.merge(notizie(x[x.schema=='E'][['g','s']].drop_duplicates(),d.g),on=['g','s'],how='left')
    return x
NUM=r'\(?-?\$?\(?-?([\d.,]+)\)?'
def leggi(t):
    """dal titolo: (utile sopra le attese, ricavi sopra le attese, sorpresa sull'utile, crescita dell'utile sull'anno, crescita dei ricavi)"""
    n=lambda a:float(a.replace(',','').rstrip('.')); o={}; T=t.replace('\u2019',"'")
    m=re.search(r"EPS[^$]{0,25}(\(?-?\$?\(?-?[\d.]+\)?)[^,;]{0,12}\b(Beats?|Miss(?:es)?|Inline|May Not Compare)\b[^$]{0,8}\$?\(?-?\(?([\d.]+)?",T,re.I)
    if m:
        o['utile']=1 if m[2].lower().startswith('beat') else -1 if m[2].lower().startswith('miss') else 0
        try: a=float(re.sub(r'[^\d.]','',m[1]).rstrip('.')); a=-a if ('-' in m[1] or '(' in m[1]) else a; o['sorpresa']=round(a/float(m[3].rstrip('.'))-1,3) if m[3] and float(m[3].rstrip('.'))>0 else None
        except (ValueError,ZeroDivisionError): pass
    m=re.search(r'(?:Sales|Revenue)[^,;]{0,40}\b(Beats?|Miss(?:es)?)\b',T,re.I)
    if m: o['ricavi']=1 if m[1].lower().startswith('beat') else -1
    if re.search(r'(raises?|lifts?|boosts?|increases?)[^.]{0,40}(guidance|outlook|forecast|view)|(guidance|outlook)[^.]{0,20}(above|raised)',T,re.I): o['stime']=1
    m=re.search(r'EPS[^$]{0,25}\$?([\d.]+)[^,;]{0,30}(Up|Down) From \$?\(?-?([\d.]+)',T,re.I)
    if m:
        try: o['crescita']=round(float(m[1].rstrip('.'))/float(m[3].rstrip('.'))-1,3)
        except (ValueError,ZeroDivisionError): pass
    return o
def notizie(q,cal):
    out=[]; pos={g:i for i,g in enumerate(cal)}
    for g,sub in q.groupby('g'):
        da=f1(lb.utc(cal[pos[g]-1],15,59)); a=f1(lb.utc(g,9,30)); tok=None; per={k:[] for k in sub.s}
        while True:
            j=s.chiedi(s.DATI,'/v1beta1/news',symbols=','.join(per),start=da,end=a,limit=50,include_content='false',page_token=tok)
            for w in j.get('news') or []:
                for k in w.get('symbols',[]):
                    if k in per: per[k].append((w.get('headline') or '',len(w.get('symbols',[]))))
            tok=j.get('next_page_token')
            if not tok: break
        for k,h in per.items():
            y=dict(g=g,s=k,nnot=sum(n<=5 for _,n in h),utile=np.nan,ricavi=np.nan,sorpresa=np.nan,stime=0,crescita=np.nan)
            for t,n in h:
                if n<=5: y|={a_:b for a_,b in leggi(t).items() if b is not None}
            out.append(y)
    return pd.DataFrame(out)
def fondi_quotati():
    """sigle che sono ETF o simili, dal nome nell'elenco; gli usciti senza nome restano"""
    pat=re.compile(r"\b(ETF|ETN|ETNs|ETFs|Fund|iShares|ProShares|Direxion|SPDR|VelocityShares|MicroSectors|WisdomTree|Invesco|VanEck|Vanguard|GraniteShares|iPath|Bull|Bear|2X|3X|Ultra|UltraPro|Index)\b",re.I); return {x['symbol'] for st in('active','inactive') for x in s.chiedi(s.CONTO,'/v2/assets',status=st,asset_class='us_equity') if pat.search(x.get('name') or '')}|{'SPY','QQQ','IWM','DIA'}
def differenziale(x,n=1200,seme=3):
    """mezzo differenziale quotato nel minuto dell'ingresso, su un campione"""
    y=x[(x.schema!='CQ')&(x.ing.isin(['5','1']))].drop_duplicates(['g','s']); y=y.sample(min(n,len(y)),random_state=seme); R=[]
    for w in y.itertuples():
        t=lb.utc(w.g,9,30)+timedelta(minutes=int(w.ora)); j=s.chiedi(s.DATI,'/v2/stocks/quotes',symbols=w.s,start=f1(t),end=f1(t+timedelta(seconds=59)),limit=300,feed='sip',asof='-'); z=[(b['ap']-b['bp'])/(b['ap']+b['bp']) for b in (j.get('quotes') or {}).get(w.s,[]) if b['ap']>b['bp']>0]
        if len(z)>4: R.append((w.dv,w.e,w.adr,int(w.ora),w.schema,float(np.median(z))*1e4))
    q=pd.DataFrame(R,columns='dv prezzo adr ora schema mezzo_pb'.split()); q['fascia']=pd.cut(q.dv,[0,2,5,20,100,1e9],labels=['1-2','2-5','5-20','20-100','oltre 100']); q['prima']=q.ora<30; return q.groupby(['fascia','prima'],observed=True).mezzo_pb.describe(percentiles=[.25,.5,.75]).round(1).reset_index().to_dict('records')
def carica(D_,anni=range(2016,2022),soglia=1.5e6):
    x=pd.concat([s.tabella(D_,y)[['simbolo','d','o','h','l','c','v','c_split']] for y in anni]); x['dv']=x.c*x.v; q=x.groupby('simbolo').dv.quantile(.9); x=x[x.simbolo.isin(q.index[q>=soglia])]; P=lambda c:x.pivot_table(index='d',columns='simbolo',values=c).astype(float); O,H,L,G,V,CS=map(P,('o','h','l','c','v','c_split')); f=CS/G; return O*f,H*f,L*f,CS,G,V/f
if __name__=='__main__':
    C=Path(sys.argv[1]); s.giornaliere(C,'aperti'); Q=carica(C); print('titoli',Q[0].shape,flush=True); d=r.prepara(*Q,'QQQ'); spy=d.k[:,list(d.s).index('SPY')]; d.spy=spy>pd.Series(spy).ewm(span=140,min_periods=60).mean().to_numpy(); et=fondi_quotati(); no=np.isin(d.s,list(et)); print('fondi quotati',int(no.sum()),flush=True); x=lancia(d,minuti,notizie,no=no); x['etf']=x.s.isin(et); os.makedirs(C/'risultati',exist_ok=True); num=x.select_dtypes('float').columns; x[num]=x[num].round(5); os.makedirs(C/'libro',exist_ok=True); y=x.copy(); y['e']=[float(f'{v:.2g}') for v in y.e]; y=y.rename(columns={'e':'fascia_prezzo'}); y.to_csv(C/'libro/libro.csv.gz',index=False)       # nessun prezzo: solo la fascia, a due cifre; print(x.groupby(['schema','ing']).size().to_string())
    try: z=differenziale(x)
    except Exception as e: z=type(e).__name__
    json.dump(dict(fonte='Alpaca; solo operazioni simulate',titoli=Q[0].shape[1],differenziale=z),open(C/'risultati/rotture.json','w'),indent=1)
