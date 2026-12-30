# Giro 8: altri tipi di operazione da aggiungere a `colpi` (scritto prima dei numeri, 30/12/2026)

Regola d'ingresso: un tipo nuovo entra solo se da solo ha un t sopra 2 in tutto il 2004-20 con guadagno positivo nelle due meta', batte gli ingressi a caso con la stessa uscita, e soprattutto alza lo Sharpe di `colpi` intero a **parita' di rischio totale** (niente leva in piu'). Una regola per idea, al massimo due varianti dichiarate. Si apre il 2021-26 una volta sola, per l'insieme.

| | Idea | Chi e' obbligato | Regola fissata |
|---|---|---|---|
| a | ETF di paese: minimi contro massimi (arXiv 2306.12434; Quantpedia 2026) | chi vende fondi esteri nelle ore americane, a borsa locale chiusa | ogni chiusura compra i 2 ETF col range peggiore (sotto 0,1) e vende altrettanto EFA; esce dopo 1 seduta, o 3; costo 0,05% per lato |
| b | Valute a fine mese (Melvin e Prins 2015) | fondi esteri che coprono il cambio | se nel mese la borsa locale ha battuto quella USA, a 1 seduta da fine mese vende la valuta locale; esce l'ultimo giorno; se ha perso, compra. EUR JPY GBP AUD CAD CHF. Seconda forma: entra a 3 sedute |
| c | Pesi degli indici di materie prime a gennaio | fondi che copiano BCOM e GSCI | alla 4a seduta vende le 5 materie che sono salite di piu' l'anno prima e compra le 5 peggiori; esce alla 9a |
| d | Settimana delle scadenze | chi ha venduto opzioni e copre il delta | compra SPY il venerdi' prima della settimana di scadenza, esce il giovedi'; e contro: vende il lunedi' dopo per 4 sedute |
| e | Inizio mese e vigilie sulle azioni | stipendi, fondi pensione, chi chiude i corti prima della festa | compra SPY all'ultima seduta meno 1, esce alla 3a; vigilia: compra 2 sedute prima, esce alla vigilia |
| f | Bitcoin ed Ether dopo un crollo | posizioni a leva liquidate | chiude a -10% in un giorno (o -2,5 volte la sua volatilita'): compra, esce dopo 3 giorni o a +meta' del crollo, stop -10% |
| g | Azioni privilegiate | pochi compratori, prezzo legato alla cedola | come le coppie di fondi: scarto dal gruppo, dati da scaricare |
| h | Fine mese su altri bond (gilt, euro, municipali, ipotecari, societari) | indici che allungano la durata | come IEF: ultime 3 sedute |

**Scartata prima dei numeri:** c. Yan, Irwin e Sanders 2016 (letto): sul 2004-16 nessun effetto affidabile dei nuovi pesi, e in una settimana l'anno non si dimostra nulla. Al suo posto niente.
**Avviso dagli studi:** b, l'effetto sta nell'ora prima delle 16 di Londra e il 72% rientra entro il giorno dopo, quindi uscendo alla chiusura americana puo' sparire; d, deteriorata negli ultimi quattro anni; f, su scala di minuti gia' arbitraggiata, qui si prova su giorni.

## Primi numeri e due idee in piu' (scritte prima di provarle)
a: senza costi Sharpe 1,86, ma 15 operazioni al mese da 4 lati e nel 2012-20 perde dopo 5 punti base per lato: non entra. b: niente. d, e: positive ma t intorno a 1: non entrano. h: AGG, TIP, TLT, LQD, MBB vanno come IEF (t 3-5), ma e' la stessa operazione nello stesso giorno: conferma la causa, non aggiunge.
| i | Settori USA che chiudono sui minimi contro SPY | vendite in blocco alla chiusura di un settore | come a, sugli 11 XL e SMH, IBB, XRT; costo 0,02% per lato (gli spread sono di un centesimo) |
| j | ETF di credito e municipali che chiudono sui minimi | riscatti: il prezzo dell'ETF scende sotto il valore dei bond | HYG JNK LQD EMB PFF CWB MUB: stessa regola di SPY e QQQ, stop 3 escursioni; costo 0,02%, MUB PFF CWB 0,04% |
i: 0,02% per lato, t 1,6 e 2,7 ma negativo nel 2012-20: non entra. j: quasi tutti negativi (LQD t 2,2, da solo non basta): non entra. f: Bitcoin ed Ether +120 punti base, ma tutto prima del 2018 (dopo: -34/+82, t sotto 1,5): non entra.

## k. Fondi chiusi, pochi e scelti: operazioni singole invece delle coppie (scritto prima di aprire il 2021-26)
Le coppie del giro 7 obbligavano a entrare e uscire insieme. Qui ogni fondo e' un'operazione a se': **sei comprati e sei venduti** (con i tre colpi su indici e Treasury fa 15 posizioni, il tetto). Entra quando e' tra i sei piu' lontani dal suo sconto abituale (media degli z a 60, 120 e 250 sedute; non municipali; si vende solo chi scambia piu' di 1 M$ al giorno), esce quando non e' piu' nel 35% estremo, oppure stop a -10%. Informazioni della sera, esecuzione alla chiusura dopo, 0,20% per lato, prestito stimato fondo per fondo.
2004-20: provati 5, 6, 7 e 15 per lato, tutti con t sopra 6; con costi 0,30% e prestito doppio t 4,2-4,4 (15 per lato: 2,9); con un giorno di ritardo t 4,0. Sei e' il numero che sta nel tetto, non il migliore.
**Insieme `colpi2`:** meta' del rischio ai colpi su indici e Treasury (1,4% a operazione invece di 2%), meta' ai fondi (8,5% del capitale a fondo), cosi' il rischio totale resta quello di `colpi` (volatilita' circa 9,7%).
**Apertura 18, soglia t 2,54** di alfa su SPY per l'insieme; deve anche battere `colpi` come Sharpe e come calo.

**Regola finale di k, bloccata:** stop di emergenza a -15% (a -10% toglie, 1,40 di Sharpe contro 1,55-1,71; per i ritorni alla media gli stop stretti fanno male; serve solo contro i disastri), un fondo fermato non si riprende per 20 sedute.
2004-20, `colpi2` contro `colpi` a pari volatilita': +21,9% l'anno contro +14,7%, Sharpe 2,03 contro 1,31, calo -11,9% contro -14,0%, t di alfa 7,5 contro 5,1. Costi 0,30% e prestito doppio: Sharpe 1,64. Correlazione tra i due pezzi: 0. Circa 17 operazioni al mese contro 5.
Ora si apre il 2021-26 (apertura 18).

### Esito apertura 18: superata, con margine
A pari rischio, 2021 - 29/12/2026:

| | `colpi2` | `colpi` | SPY |
|---|---|---|---|
| rendimento annuo | **+20,6%** | +16,6% | +13,5% |
| calo peggiore | **-6,2%** | -9,1% | -24,5% |
| Sharpe | **1,94** | 1,30 | 0,64 |
| t di alfa su SPY (serve 2,54) | **4,63** | 2,88 | |
| operazioni al mese | 15 | 5 | |
| vinte | 61% | 72% | |
| fattore di guadagno | 1,52 | 1,89 | |

2004-20: +21,9% l'anno, calo -11,9%, 17 operazioni al mese, 60% vinte. Anni 2021-26: +21,7 +22,3 +23,6 +30,9 +8,2 +17,2 (SPY +28,7 -18,2 +26,2 +24,9 +17,7 +9,2). Mese peggiore dal 2021 -2,8%, dal 2004 -9,1%; peggiori 12 mesi dal 2021 +4,1%. Dal 2004 un anno in perdita, il 2011 (-0,7%).

**Provato a romperlo (2021-26):** fondi a 0,25% per lato e prestito x1,5: t 4,0; 0,30% e prestito doppio: t 3,5, +16,5% l'anno; un giorno di ritardo: t 3,8. Solo i fondi: senza i 10 migliori Sharpe 1,12 invece di 1,40; senza un quarto dei fondi a caso tra 0,81 e 1,67; solo fondi sopra 1 M$ al giorno 1,04, sopra 2 M$ 0,78 (il vantaggio sta nei fondi meno scambiati: il sistema regge capitali piccoli, non grandi). Zona di uscita 25% o 50%: 1,16 e 0,98. 110 fondi su 158 in guadagno. Operazione peggiore -38% del fondo (3% del capitale).

**Limiti:** il segnale dei fondi chiusi era gia' stato visto sul 2021-26 in altre forme (non questa); prezzo di chiusura e prestito sono stime; i venduti da soli non guadagnano, servono a togliere il mercato; Yahoo non ha i fondi spariti. Mancano 60 sedute vere, circa 45 operazioni.
Conto finto `colpi2` dal 30/12/2026. Codice dal vivo contro ricerca, agosto - dicembre 2026, partendo da vuoto: +10,0% contro +13,1%, correlazione 0,90; stesse operazioni quasi ovunque, la differenza viene dalle posizioni che la ricerca aveva gia' aperte.
Varianti del giro 38, in tutto 6.358. Aperture 18.

## colpi2 coi costi di Interactive Brokers (30/12/2026)
Commissione fissa 0,005 $ ad azione (minimo 1 $, massimo 1%) sul prezzo vero del giorno, conto da 100.000 $. Mezzo differenziale misurato sulle quotazioni degli ultimi dieci minuti, 1.001 casi del 2016-21: fondi chiusi mediana 7,9 punti base, media 10,5; SPY 0,2, QQQ 0,3, IEF 0,5. Prima si contavano 20 punti base per i fondi e 2 per gli ETF, commissione compresa.

| 2021-26 | l'anno | calo massimo |
|---|---|---|
| com'era | +20,6% | -6,2% |
| costi veri (mezzo differenziale 10) | +23,0% | -5,7% |
| costi veri, senza interessi sull'incasso dei corti e cassa al tasso meno 0,5% | +20,7% | -6,7% |
| lo stesso con differenziale doppio | +18,1% | -7,3% |
| conto da 10.000 $, prima degli interessi | +21,1% | -6,0% |

Cambia poco: i costi scendono, gli interessi si portano via il vantaggio. Il prestito dei corti resta stimato. Attenzione per chi e' un cliente al dettaglio in Europa: gli ETF USA non si possono comprare senza il documento KID, quindi SPY, QQQ, TLT e IEF vanno sostituiti con micro future, CFD o ETF europei; per i fondi chiusi USA la pagina del broker non dice nulla e probabilmente vale lo stesso divieto.
Nessuna regola scartata rinasce coi costi veri: la piu' vicina, i minimi sugli ETF di paese, nel 2012-20 resta a zero anche a 3 punti base.

## Senza fondi chiusi e con strumenti aperti a un cliente al dettaglio in Europa
Solo le tre regole su indici e Treasury, rischio 2% per operazione (costi letti sulle pagine del broker: micro future 0,25 $ a contratto piu' borsa, CFD azionari 0,005 $ ad azione, CFD sull'S&P 0,005%; finanziamento dei CFD a tasso piu' 1,5% e un altro 1% per i clienti al dettaglio, su lunghi e corti; futures: 1 punto base per lato e 0,2% l'anno di costo implicito).

| | 2004-20 l'anno / calo | 2021-26 l'anno / calo | t di alfa 2021-26 |
|---|---|---|---|
| ETF USA, costi veri | +16,3% / -13,7% | +18,1% / -9,0% | 3,2 |
| futures | +15,7% / -13,8% | +17,5% / -9,0% | 3,1 |
| CFD | +13,5% / -14,2% | +15,6% / -9,3% | 2,6 |

Circa 5 operazioni al mese. Le posizioni sui Treasury arrivano a 4-5 volte il capitale, quindi coi futures serve un conto intorno ai 100.000 $ (un contratto a 10 anni vale circa 110.000 $); sotto, solo CFD o quantita' arrotondate. Nessuna scelta nuova: stesse regole gia' guardate sul 2021-26.
