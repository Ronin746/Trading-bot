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
