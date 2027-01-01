"""Contrazioni, volume d'accumulo e rottura larga su barre di un giorno, 2016-21, anche i titoli usciti dal listino. Escono solo statistiche."""
import json, os, sys; from pathlib import Path; import numpy as np, pandas as pd
sys.path[:0]=['ricerca/alpaca','ricerca/giornata']; import scarica_alpaca as s, rotture as r, rotture_minuti as rm
def tutto(d,no,da,a,meta):
    R=[]; spy=d.mk*0+d.k[:,list(d.s).index('SPY')]; v2=spy>pd.Series(spy).rolling(200,min_periods=150).mean().to_numpy(); d.verde0=d.verde
    def su(nome,x):
        if len(x)<20: R.append(dict(regola=nome,n=len(x))); return
        y=r.misura(d,x); q=r.riga(y,nome,mezzo=meta); q['anno']=y.groupby(y.g.str[:4]).R.mean().round(2).to_dict()
        for n,v in(('conto',None),('conto_spy200',v2)): q[n]=r.conto(d,y,da,a,verde=v)
        R.append(q); print(json.dumps(q),flush=True)
    TT,rs,asc,_=r.tendenza(d,no); CO=r.contrazioni(d.h,d.l,d.k,d.A,150)
    for f in(.7,.9):
        for m in('livello','dopo','caso'): su(f'contrazioni forza {f} {m}',r.prova_contrazioni(d,TT,rs,asc,CO,da,a,f,modo=m))
    su('contrazioni forza 0.9 intere',r.prova_contrazioni(d,TT,rs,asc,CO,da,a,.9,99.,0.))
    for f in(.8,.9):
        S,m50=r.accumulo(d,f,no=no)
        for m in('chiusura','dopo','caso'): su(f'accumulo forza {f} {m}',r.prova_accumulo(d,S,m50,da,a,m))
    d.verde=spy>pd.Series(spy).ewm(span=140,min_periods=60).mean().to_numpy(); k=dict(k_stop=2.5,media=50,q=0.,m_da=1,pari=False,salta=9.); S,h,_,base=r.larga(d,top=100,no=no); su('larga',r.giornaliero(d,S,h,da,a,**k)); su('larga giorno dopo',r.giornaliero(d,S,h,da,a,ingresso='dopo',**k)); rg=np.random.default_rng(1); Q=np.zeros_like(S)
    for t in range(len(S)): j=np.flatnonzero(base[t]&~S[t]); Q[t,rg.permutation(j)[:4]]=True
    su('forti a caso',r.giornaliero(d,Q,d.h,da,a,**k)); d.verde=d.verde0; S,l=r.rottura(d); S[:,no]=False; su('stretta',r.giornaliero(d,S,l,da,a)); return R
def seconda(d,no,da,a,meta):
    import riprese as rp; R=[]; v2=(lambda x:x>pd.Series(x).rolling(200,min_periods=150).mean().to_numpy())(d.k[:,list(d.s).index('SPY')])
    def su(nome,x):
        if len(x)<20: R.append(dict(regola=nome,n=len(x))); return
        y=r.misura(d,x); q=r.riga(y,nome,mezzo=meta); q['anno']=y.groupby(y.g.str[:4]).R.mean().round(2).to_dict()
        for n,v in(('conto',None),('conto_spy200',v2)): q[n]=r.conto(d,y,da,a,verde=v)
        R.append(q); print(json.dumps(q),flush=True)
    for f in(.8,.9):
        S,m50=r.accumulo(d,f,no=no)
        for m in('chiusura','caso'): su(f'accumulo forza {f} stop minimo 1 {m}',r.prova_accumulo(d,S,m50,da,a,m,minimo=1.))
    pk=rp.riprese(d,no,da,a)
    for c,n in zip('PXB',('perno dopo lo scivolo','ripresa della 10','rottura di una pausa')):
        for v,k in((' base',{}),(' uscita sulla 10',dict(veloce=True)),(' con volume triplo',dict(sbuffo=True)),(' a caso',dict(spost=1))): su(n+v,pk(c,**k))
    ph=rp.aste(d,no,da,a); su('bandiera dopo un raddoppio',ph()); su('bandiera a caso',ph(spost=1)); return R
def terza(d,no,da,a,meta):
    import riprese as rp, stadi as st; R=[]; v2=(lambda x:x>pd.Series(x).rolling(200,min_periods=150).mean().to_numpy())(d.k[:,list(d.s).index('SPY')])
    def su(nome,x):
        if len(x)<20: R.append(dict(regola=nome,n=len(x))); return
        y=r.misura(d,x); q=r.riga(y,nome,mezzo=meta); q['anno']=y.groupby(y.g.str[:4]).R.mean().round(2).to_dict()
        for n,v in(('conto',None),('conto_spy200',v2)): q[n]=r.conto(d,y,da,a,verde=v)
        R.append(q); print(json.dumps(q),flush=True)
    w=st.settimane(d,no,da,a)
    for n,k in (('base lunga a settimane, chiusura con volume',{}),('base lunga, ordine in giornata',dict(modo='A')),('base lunga, al ritorno',dict(modo='C')),('base lunga senza volume',dict(volume=False)),('base lunga senza resistenza sopra',dict(libero=True)),('base lunga, uscita sotto le 10 settimane',dict(veloce=True)),('base lunga a caso',dict(spost=1))): su(n,w(**k))
    q=st.ancorati(d,no,da,a)
    for n,k in (('medio ancorato alla notizia',{}),('medio ancorato al massimo',dict(c='H')),('medio ancorato al minimo',dict(c='L')),('sopra tutti e tre',dict(c='tutti')),('notizia, uscita sulla 20',dict(media_=20)),('notizia, senza terzo',dict(terzo=0.)),('notizia, giorno d ingresso ottimista',dict(ott=True)),('massimo, ottimista',dict(c='H',ott=True)),('minimo, ottimista',dict(c='L',ott=True)),('notizia a caso',dict(spost=1))): su(n,q(**k))
    ph=rp.aste(d,no,da,a)
    for n,k in (('bandiera stop 5%',{}),('bandiera stop 5%, asta 70%',dict(su=1.7)),('bandiera stop 5%, uscita sulla 10',dict(media=10)),('bandiera stop 5%, mercato verde',dict(verde=True)),('bandiera stop 5%, ottimista',dict(ott=True)),('bandiera stop 5% a caso',dict(spost=1))): su(n,ph(stop=.05,insegue=.02,**k))
    return R
def quarta(d,no,da,a,meta):
    import riprese as rp; R=[]; v2=(lambda x:x>pd.Series(x).rolling(200,min_periods=150).mean().to_numpy())(d.k[:,list(d.s).index('SPY')])
    def su(nome,x):
        if len(x)<20: R.append(dict(regola=nome,n=len(x))); return
        y=r.misura(d,x); q=r.riga(y,nome,mezzo=meta); q['anno']=y.groupby(y.g.str[:4]).R.mean().round(2).to_dict()
        for n,v in(('conto',None),('conto_spy200',v2)): q[n]=r.conto(d,y,da,a,verde=v)
        R.append(q); print(json.dumps(q),flush=True)
    pk=rp.ripresa(d,no,da,a)
    V={'base':{},'forza 0,5':dict(forza=.5),'forza 0,9':dict(forza=.9),'5 milioni':dict(dv=5e6),'50 milioni':dict(dv=5e7),'volume entro 30':dict(fin=30),'volume entro 120':dict(fin=120),'volume doppio':dict(volte=2.),'sotto da 3':dict(giu=3),'sotto da 8':dict(giu=8),'larghezza 2':dict(largo=2.),'larghezza 4':dict(largo=4.),'stop 1':dict(capA=1.),'stop 2':dict(capA=2.),'uscita 10':dict(uscita=10),'uscita 50':dict(uscita=50),'meta estesa':dict(mezza=True),'senza mercato':dict(mer=False),'ottimista':dict(ott=True),'caso 1':dict(spost=1),'caso 2':dict(spost=2),'caso 3':dict(spost=3)}
    for n,k in V.items(): su('ripresa, '+n,pk(**k))
    return R
def quinta(d,no,da,a,meta):
    import riprese as rp; R=[]; v2=(lambda x:x>pd.Series(x).rolling(200,min_periods=150).mean().to_numpy())(d.k[:,list(d.s).index('SPY')])
    def su(nome,x):
        if len(x)<20: R.append(dict(regola=nome,n=len(x))); return
        y=r.misura(d,x); q=r.riga(y,nome,mezzo=meta); q['anno']=y.groupby(y.g.str[:4]).R.mean().round(2).to_dict()
        for n,v in(('conto',None),('conto_spy200',v2)): q[n]=r.conto(d,y,da,a,verde=v)
        R.append(q); print(json.dumps(q),flush=True)
    import bandiera_minuti as bm
    for n,x in bm.prove(d,no,da,a,rm.minuti,lambda *z:print(*z,flush=True)).items(): su('bandiera al minuto, '+n,x)
    return R
def sesta(d,no,da,a,meta):
    import riprese as rp; R=[]; v2=(lambda x:x>pd.Series(x).rolling(200,min_periods=150).mean().to_numpy())(d.k[:,list(d.s).index('SPY')])
    def su(nome,x):
        if len(x)<20: R.append(dict(regola=nome,n=len(x))); return
        y=r.misura(d,x); q=r.riga(y,nome,mezzo=meta); q['anno']=y.groupby(y.g.str[:4]).R.mean().round(2).to_dict()
        for n,v in(('conto',None),('conto_spy200',v2)): q[n]=r.conto(d,y,da,a,verde=v)
        R.append(q); print(json.dumps(q),flush=True)
    import uscite, libro as lb
    try: uscite.tutto(d,no,su,lb.giorno,da,a,'S')
    except Exception as e: print('S fermata:',type(e).__name__,e,flush=True)
    return R+quinta(d,no,da,a,meta)
def settima(d,no,da,a,meta,parti=('rotazione','rimbalzo','minimi','uscite')):
    """solo barre di un giorno: rotazione, rimbalzo con VIX alto, minimi, contrazioni e ritracciamenti"""
    R=[]; v2=(lambda x:x>pd.Series(x).rolling(200,min_periods=150).mean().to_numpy())(d.k[:,list(d.s).index('SPY')])
    def su(nome,x):
        if len(x)<20: R.append(dict(regola=nome,n=len(x))); return
        y=r.misura(d,x); q=r.riga(y,nome,mezzo=meta); q['anno']=y.groupby(y.g.str[:4]).R.mean().round(2).to_dict()
        for n,v in(('conto',None),('conto_spy200',v2)): q[n]=r.conto(d,y,da,a,verde=v)
        R.append(q); print(json.dumps(q),flush=True)
    sys.path.insert(0,'ricerca/utili'); import utili as ut, depositi as dp, fusioni as fu, spin as sp, voci as vo, bilanci as bi, annunci as an, rotazione_usciti as ru, minimi, rimbalzo, uscite, libro as lb; J=ut.carica_date(); E=ut.abbina(d,J)
    for n,f in {'utili':lambda:ut.prove(d,E,no),'depositi':lambda:dp.prove(d,E,J,no),'fusioni':lambda:fu.prove(d,no,dp.buoni(d,J,E)),'spin':lambda:sp.prove(d,E,J,no),'voci':lambda:vo.prove(d,E,J,no),'bilanci':lambda:bi.prove(d,E,J,no),'flussi':lambda:__import__('flussi').prove(d,E,J,no),'annunci':lambda:an.prove(d,E,J,no),'insieme':lambda:__import__('insieme').prove(d,E,J,no),'rotazione':lambda:ru.prove(d,no),'rimbalzo':lambda:rimbalzo.prove(d,no,rimbalzo.paura(d.g),'2016-04-01',a),'minimi':lambda:minimi.azioni(d,no,da,a,meta,su),'uscite':lambda:uscite.tutto(d,no,su,lb.giorno,da,a,'CP')}.items():
        if n not in parti: continue
        try: R+=f() or []
        except Exception as e: print(n,'fermo:',type(e).__name__,e,flush=True); R.append(dict(regola=n+' FERMO',errore=type(e).__name__))
    return R
def nona(d,no,da,a,meta): return settima(d,no,da,a,meta,('utili','depositi','fusioni','spin'))
def decima(d,no,da,a,meta):
    """societa' in via di acquisto"""
    sys.path.insert(0,'ricerca/utili'); import utili as ut, depositi as dp, fusioni as fu; J=ut.carica_date(); return fu.prove(d,no,dp.buoni(d,J,ut.abbina(d,J)))
def ottava(d,no,da,a,meta):
    """aperture lontane dalla chiusura, in giornata, barre da 5 minuti"""
    sys.path.insert(0,'ricerca/utili'); import utili as ut, aperture as ap, libro as lb; J=ut.carica_date(); return ap.prove(d,ut.abbina(d,J),J,no,lb.giorno)
def tredicesima(d,no,da,a,meta):
    """in che seduta scatta lo stop e quanta strada si fa prima: solo descrittivo"""
    sys.path.insert(0,'ricerca/temi'); import strada; return strada.prove(d,no,da,a,rm.minuti)
def diciassettesima(d,no,da,a,meta):
    """societa' veicolo; si ricarica con una soglia di scambi piu' bassa, per non scegliere solo quelle che poi hanno concluso un affare"""
    sys.path.insert(0,'ricerca/utili'); import veicolo_vero; d=r.prepara(*rm.carica(Path(sys.argv[1]),soglia=3e5),'QQQ'); return veicolo_vero.prove(d)   # il primo giro era veicolo.prove
def sedicesima(d,no,da,a,meta): return settima(d,no,da,a,meta,('flussi',))
def quindicesima(d,no,da,a,meta):
    """depositi 8-K letti al minuto d'arrivo"""
    sys.path.insert(0,'ricerca/utili'); import utili as ut, minuto as mi; J=ut.carica_date(); return mi.prove(d,ut.abbina(d,J),J,no,rm.minuti)
def quattordicesima(d,no,da,a,meta): return settima(d,no,da,a,meta,('annunci','bilanci','insieme'))
def dodicesima(d,no,da,a,meta): return settima(d,no,da,a,meta,('voci',))
def undicesima(d,no,da,a,meta):
    """supporti e resistenze sui titoli dei gruppi in testa, giorno e minuto"""
    sys.path.insert(0,'ricerca/temi'); import temi as te; R=[]
    def su(nome,x):
        if len(x)<20: R.append(dict(regola=nome,n=len(x))); return
        y=r.misura(d,x); q=r.riga(y,nome,mezzo=meta); q['anno']=y.groupby(y.g.str[:4]).R.mean().round(2).to_dict()
        if ' primi ' in nome and 'caso' not in nome: q['conto']=r.conto(d,y,da,a)
        R.append(q); print(json.dumps(q),flush=True)
    def st(*z): print(*z,flush=True); R.append(dict(regola='spinta',spinta=z[3])) if z[0]=='gruppi' else None
    te.prove(d,no,da,a,meta,su,st,rm.minuti); return R
if __name__=='__main__':
    quale=sys.argv[2] if len(sys.argv)>2 else 'prima'; nome={'prima':'tendenza_usciti','seconda':'riprese_usciti','terza':'stadi_usciti','quarta':'ripresa_usciti','quinta':'bandiera_usciti','sesta':'uscite_usciti','settima':'azioni_usciti','ottava':'aperture_usciti','nona':'utili_usciti','decima':'fusioni_usciti','undicesima':'temi_usciti','dodicesima':'voci_usciti','tredicesima':'strada_usciti','quattordicesima':'bilanci_usciti','quindicesima':'minuto_usciti','sedicesima':'flussi_usciti','diciassettesima':'veicolo_vero_usciti'}[quale]
    C=Path(sys.argv[1]); s.giornaliere(C,'aperti'); Q=rm.carica(C); print('titoli',Q[0].shape,flush=True); d=r.prepara(*Q,'QQQ'); no=np.isin(d.s,list(rm.fondi_quotati())); R=dict(prima=tutto,seconda=seconda,terza=terza,quarta=quarta,quinta=quinta,sesta=sesta,settima=settima,ottava=ottava,nona=nona,decima=decima,undicesima=undicesima,dodicesima=dodicesima,tredicesima=tredicesima,quattordicesima=quattordicesima,quindicesima=quindicesima,sedicesima=sedicesima,diciassettesima=diciassettesima)[quale](d,no,'2017-01-03','2021-12-31','2019-07'); os.makedirs(C/'risultati',exist_ok=True); json.dump(dict(fonte='Alpaca; solo statistiche',titoli=Q[0].shape[1],risultati=R),open(C/f'risultati/{nome}.json','w'),indent=1)
