"""Barre di un'ora dall'archivio pubblico Binance Vision (CC BY-NC-SA 4.0, uso di ricerca). Le barre restano nella cartella temporanea."""
import csv, datetime as dt, io, os, re, sys, time, zipfile, concurrent.futures as cf, xml.etree.ElementTree as ET
import numpy as np, requests
INDICE='https://s3-ap-northeast-1.amazonaws.com/data.binance.vision'; ARCHIVIO='https://data.binance.vision/'; BASE='data/spot/monthly/klines/'; H=3_600_000
FUORI=re.compile(r'(UP|DOWN|BULL|BEAR)USDT$'); STABILI={x+'USDT' for x in 'USDC BUSD TUSD PAX USDP DAI FDUSD USDS USDSB SUSD UST USTC EUR GBP AUD TRY BRL RUB NGN BIDR IDRT BVND UAH PAXG WBTC AEUR EURI USD1 XUSD USDE BFUSD'.split()}
BUCHI=[]; S=requests.Session(); S.mount('https://',requests.adapters.HTTPAdapter(pool_maxsize=8))
def prendi(u,**k):
    for i in range(6):
        try:
            r=S.get(u,timeout=60,**k)
            if r.status_code in(200,404): return r
            if r.status_code in(403,451): raise SystemExit(f'accesso rifiutato ({r.status_code}): mi fermo')
        except requests.RequestException: pass
        time.sleep(2**i)
    raise SystemExit('archivio non raggiungibile')
def elenca(prefisso,delim=False):
    out=[]; segno=''
    while True:
        p=dict(prefix=prefisso,marker=segno); 
        if delim: p['delimiter']='/'
        x=ET.fromstring(prendi(INDICE,params=p).content); ns={'a':x.tag.split('}')[0][1:]}
        v=[e.text for e in x.findall('a:CommonPrefixes/a:Prefix' if delim else 'a:Contents/a:Key',ns)]; out+=v
        if x.findtext('a:IsTruncated',namespaces=ns)!='true' or not v: return out
        segno=x.findtext('a:NextMarker',namespaces=ns) or v[-1]
def moneta(s,m0,m1):
    k=[x for x in elenca(f'{BASE}{s}/1h/') if x.endswith('.zip') and m0<=x[-11:-4]<=m1]; R=[]; mesi={x[-11:-4] for x in k}
    if mesi:        # mese assente in mezzo alla serie: si prendono i file di un giorno
        a,b=min(mesi),max(mesi); tutti=[f'{y}-{m:02d}' for y in range(int(a[:4]),int(b[:4])+1) for m in range(1,13) if a<=f'{y}-{m:02d}'<=b]
        for m in [m for m in tutti if m not in mesi]: BUCHI.append((s,m)); k+=[x for x in elenca(f'data/spot/daily/klines/{s}/1h/{s}-1h-{m}') if x.endswith('.zip')]
    for x in k:
        r=prendi(ARCHIVIO+x)
        if r.status_code!=200: BUCHI.append((s,x[-14:-4])); continue
        z=zipfile.ZipFile(io.BytesIO(r.content))
        for riga in csv.reader(io.TextIOWrapper(z.open(z.namelist()[0]))):
            if not riga[0].isdigit(): continue
            t=int(riga[0]); t=t//1000 if t>10**14 else t; R.append((t//H,*map(float,riga[1:5]),float(riga[7])))
    return s,np.array(R)
if __name__=='__main__':
    dove,fase=sys.argv[1:3]; m0,m1=('2017-08','2021-12') if fase=='aperti' else ('2021-06','2026-11')
    if fase!='aperti' and not os.path.exists('ricerca/crypto/APERTURA.md'): raise SystemExit('anni chiusi')
    nomi=[p.split('/')[-2] for p in elenca(BASE,True)]; nomi=[n for n in nomi if n.endswith('USDT') and not FUORI.search(n) and n not in STABILI]; print(len(nomi),'coppie nell\'archivio')
    with cf.ThreadPoolExecutor(6) as ex: D=dict(ex.map(lambda s:moneta(s,m0,m1),nomi))
    print(len(BUCHI),'mesi assenti o file mancanti; Bitcoin:',[m for a,m in BUCHI if a=='BTCUSDT']); E={}
    for k,v in D.items():       # sigla sospesa oltre 3 giorni, o ripartita a un prezzo oltre 4 volte diverso: e' un'altra storia, colonna a parte
        if not len(v): continue
        v=v[np.argsort(v[:,0])]; v=v[np.r_[True,np.diff(v[:,0])>0]]; dt_=np.diff(v[:,0]); s=np.abs(np.log(v[1:,1]/v[:-1,4])); tagli=np.flatnonzero((dt_>72)|((dt_>1)&(s>np.log(4))))+1
        for i,z in enumerate(np.split(v,tagli)): E[k if i==0 else f'{k}#{i+1}']=z
    D={k:v for k,v in E.items() if len(v)>24*60}; g0=min(int(v[0,0]) for v in D.values()); g0-=g0%24; g1=max(int(v[-1,0]) for v in D.values())+1; T=g1-g0; T+=-T%24; nn=sorted(D); X=np.full((5,T,len(nn)),np.nan,'f4')
    for j,n in enumerate(nn):
        i=D[n][:,0].astype(int)-g0; X[:,i,j]=D[n][:,1:].T
    b=np.isfinite(X[3,:,nn.index('BTCUSDT')]).reshape(-1,24).any(1); g=np.datetime64('1970-01-01')+(g0//24+np.arange(T//24)); print('Bitcoin, sedute con dati per anno:',{int(y):f'{int(b[g.astype("datetime64[Y]").astype(int)+1970==y].sum())}/{int((g.astype("datetime64[Y]").astype(int)+1970==y).sum())}' for y in range(2017,2027)}); print('serie di Bitcoin:',[n for n in nn if n.startswith('BTCUSDT')])
    np.save(f'{dove}/crypto.npy',X); np.savez(f'{dove}/crypto_nomi.npz',nomi=np.array(nn),g0=g0); print(len(nn),'coppie con almeno 60 giorni,',T//24,'giorni,',sum(1 for j in range(len(nn)) if np.isnan(X[3,-240:,j]).all()),'non piu\' scambiate alla fine')
