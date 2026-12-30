# Giro 6: metodi dagli studi e combinazioni (30/12/2026)
Richiesta: ricerca larga, anche insiemi di metodi, tornare solo con qualcosa che regge. Regole scritte prima dei numeri. Porte invariate. Scelta sul 2004-2020; il 2021-26 si apre una volta per idea.

## 6.1 Fondi chiusi municipali a gennaio (scritto prima di guardare)
**Fonte:** Starks, Yong, Zheng 2006 (1990-2000: gennaio +2,4%, altri mesi -0,3%); Carrion e Zhang 2024, 512 fondi (2007-2019: gennaio +3,3%, altri mesi -0,27%, piu' forte che in passato; gli ETF municipali quasi niente); Kotomin 2021 (indici municipali). Letti: il primo per intero, il secondo nella versione di lavoro 2021, il terzo solo in sintesi.
**Perche':** chi ha perdite vende a fine anno per dedurle; i compratori sono pochi e il fondo non si puo' arbitraggiare col patrimonio. A gennaio la pressione finisce.
**Regola base (dello studio):** tutti i fondi chiusi municipali con almeno 300 mila $ di scambi al giorno (mediana 20 sedute) e prezzo sopra 3 $, pesi uguali; compra alla chiusura dell'ultima seduta di dicembre, vende alla chiusura dell'ultima di gennaio. Costo 0,20% a lato.
**Prove, tutte contate:** entrata ultima seduta oppure 10 sedute prima della fine dell'anno; uscita a fine gennaio oppure dopo 10 sedute (4). Meta' dei fondi con il rendimento dell'anno peggiore (1), meta' con lo sconto piu' largo rispetto al suo solito (1). Coperta col fondo ETF MUB dal 2008 (1). Gli stessi 4 calendari su obbligazionari tassabili e su azionari chiusi, esclusi dai confronti dello studio (8). Un gennaio vale una osservazione: t calcolato sugli anni.
**Si apre il 2021-26** se la base o una delle due selezioni ha t annuale almeno 3,3 e meta' positive sul 2004-2020.

### Esito 2004-2020 (17 gennai)
Replica riuscita: municipali +3,0% netto a gennaio (t 3,0, 82% degli anni), 2,0 punti piu' dei titoli sottostanti; altri mesi circa zero. Sotto la soglia di 3,3 che mi ero dato: non si apre in questa forma. Entrando 10 sedute prima della fine dell'anno il guadagno sale in tutti e tre i gruppi (municipali +4,6%, tassabili +4,6% con t 4,1, azionari +3,4% con t 3,2).

## 6.2 Combinazione: chi decide quando (fine anno), chi sceglie (sconto), chi toglie il mercato (copertura). Scritta dopo 6.1 e prima di calcolarla
**Ragione:** le vendite per le tasse spiegano QUANDO i fondi chiusi costano troppo poco; lo sconto rispetto al solito dice QUALI sono stati venduti; il rischio che resta e' quello dei titoli dentro il fondo, che si copre con ETF liquidi. Tre ruoli diversi, tre fonti diverse (Starks e altri; Pontiff e Patro, Piccotti, Wu; copertura standard). Diverso dal conto `fondi_lenti`, che e' lungo e corto tutto l'anno e paga il prestito dei fondi: qui i fondi si comprano soltanto.
**Regola:** tutti e tre i gruppi insieme. 10 sedute prima dell'ultima dell'anno si compra, dentro ogni gruppo, la meta' dei fondi con lo sconto piu' largo rispetto alla media di 250 sedute (in deviazioni); pesi uguali tra tutti; vendita alla chiusura dell'ultima seduta di gennaio. Copertura: vendita di SPY, IEF e HYG (HYG dal 2007, prima solo i due) coi pesi stimati sulle 250 sedute prima; costo 0,05% a lato, prestito 0,5% l'anno. Fondi 0,20% a lato.
**Prove (4):** tutti i fondi o la meta' a sconto, coperti o no. **Principale: meta' a sconto, coperta.**
**Controllo:** la stessa operazione fatta partire negli altri mesi dell'anno; gennaio deve essere fuori dal mucchio.
**Si apre il 2021-26** (sei fini d'anno, tutte dopo la fine dei dati degli studi) se la principale ha t sugli anni almeno 3,3, meta' tutte e due positive e batte tutti gli 11 altri mesi. Confermata se t almeno 2,4 sui rendimenti giornalieri coi sei anni in fila e almeno 5 anni su 6 positivi.

### Esito 2004-2020
Principale (meta' a sconto, coperta): +3,7% a ogni giro di circa 30 sedute, 15 anni su 17 positivi, peggiore -1,4%, t sui giorni 5,0; ma t sugli anni 2,8, sotto il 3,3 fissato (pesa il 2009, +23%, che alza la media e ancora di piu' la dispersione). Scoperta: +5,3%, 16 su 17, t 3,4. Negli altri 11 mesi la stessa operazione coperta rende tra -1,3 e +0,2: fine anno e' l'unico mese che funziona. **La regola non cambia: 2021-26 non aperto.**

## 6.3 Piu' anni invece di una porta piu' bassa (scritto prima di scaricare i dati)
La soglia resta 3,3 sugli anni. Si allungano i dati: prezzi dal 1990 al 2003, mai guardati. Il patrimonio netto prima del 2003 su Yahoo quasi manca, quindi si usa la versione "tutti i fondi, coperta" (e scoperta come controllo). Copertura coi fondi aperti VFINX (azioni), VUSTX (Treasury), VWEHX (alto rendimento), stessa stima a 250 sedute. Lo studio del 2006 aveva guardato solo i municipali 1990-2000; tassabili e azionari sono nuovi.
**Si apre il 2021-26 per la principale** se "tutti, coperta" ha nel solo 1991-2003 t almeno 1,7 e sull'insieme 1991-2020 t almeno 3,3. 2 prove.

### Esito 6.3
1991-2003: +2,3% a giro, 10 anni su 13, t 2,6 (serviva 1,7). Insieme 1991-2020: 30 anni, +2,6%, 83% positivi, **t 3,75** (serviva 3,3); senza il 2009 t 4,3. Positivi tutti e tre i gruppi. **Condizioni soddisfatte: si apre il 2021-26, una volta, solo per la principale (meta' a sconto, coperta).** E' l'apertura numero 12. Avvertenza scritta prima: il 2021-26 dei fondi chiusi e' gia' servito per `fondi_lenti`, quindi non e' del tutto intatto, anche se questa regola non era mai stata guardata li'.

### Prove di rottura e apertura
Fino al 2020 regge a tutto: costi 0,5% a lato +3,1% (t 2,3), entrata da 15 a 0 sedute prima (t 2,5-3,1), uscita dopo 5-15 sedute, un giorno di ritardo +3,4%.
**2021-26, aperto una volta:** +1,1, -1,3, +2,8, +0,7, +0,3, +2,2% (5 su 6 positivi, media +1,0%); t sui giorni 1,2 contro 2,4 richiesto. **Non confermata:** il segno resta, la grandezza e' un quarto. Aperture totali 12. Varianti: 15 + 4 + 2 + 13 di rottura = 34.

## 6.4 Combinazione sui fondi chiusi: sconto, velocita' di rientro, ritardo sul patrimonio, rimbalzo (scritta prima di calcolarla)
**Perche' qui:** e' l'unico nostro vantaggio che ha retto dopo il 2020; il punto debole e' il costo del prestito dei fondi venduti. Obiettivo: una versione che NON vende fondi, coperta con ETF, abbastanza forte da stare in piedi.
**Metodi uniti, ognuno con la sua fonte e il suo ruolo:** livello dello sconto (Pontiff 1995); scostamento dal solito a 60, 120, 250 sedute e velocita' di rientro (Patro, Piccotti, Wu 2017: 18,2% l'anno, Sharpe 1,9 lordo, 1984-2011, contro 14,9% col solo sconto); rimbalzo a 1 e 5 giorni del prezzo rispetto al gruppo (chi vende in fretta paga); ritardo del prezzo sul patrimonio, rendimento del patrimonio a 1, 5 e 20 giorni (fondi poco scambiati si adeguano piano); scambi rispetto al solito; stagione di fine anno (6.2).
**Modello:** regressione ridge (penalita' 10 su variabili in posti di graduatoria tra -0,5 e 0,5), stesso peso ai giorni, obiettivo il rendimento dei 5 giorni dopo l'esecuzione meno quello del gruppo; rifatta ogni gennaio con tutti gli anni passati, almeno 3: niente futuro. Informazioni della sera prima, esecuzione alla chiusura del giorno dopo (caso severo).
**Portafogli:** 20 fondi, si tiene chi resta tra i primi 35% (come `fondi_lenti`), controllo ogni giorno. (a) lungo 20 e corto 20, prestito 3% e 8%; (b) lungo 20 coperto con SPY, IEF, HYG, MUB (prima del 2008 il fondo VWLTX) coi pesi a 250 sedute, ribilanciati ogni 20 giorni; (c) lungo i 20 migliori meno tutti gli altri fondi, solo per misura. Costo 0,20% a lato sui fondi, 0,03% sugli ETF.
**Confronti:** le stesse tre costruzioni col solo scostamento medio. In tutto 2 segnali x 3 costruzioni = 6 prove. **Principale: (b) col modello.** Si apre il 2021-26 se t giornaliero almeno 3,3 nel 2007-2020 e meta' positive.

### Esito 6.4 (2007-2020)
Il modello a 16 variabili e' peggio del solo sconto in tutte le costruzioni: scambia tre volte di piu' (176 contro 60 volte l'anno) e dopo il 2014 non rende (t tra -1,2 e 0,8). Lungo coperto con ETF generici: t 1,8 col modello, 2,5 col solo sconto, 0,8 dopo il 2014. **Niente apertura.** Imparato: sommare segnali senza tener conto dei costi peggiora; la copertura con azioni e bond non toglie il movimento comune degli sconti, che e' il rischio vero (contro la media dei fondi il solo sconto fa t 6,4).

## 6.5 Lo stesso sconto, coperto con ETF che contengono fondi chiusi (scritta prima di calcolarla)
**Ragione:** serve vendere "la media dei fondi chiusi", non singoli fondi. Esistono ETF di fondi chiusi: PCEF (obbligazionari tassabili e azionari con opzioni, 2010) e XMPT (municipali, luglio 2011), piu' facili da prendere in prestito.
**Regola:** solo sconto (media degli scostamenti a 60, 120, 250), 20 fondi, resta chi e' tra i primi 35%, esecuzione alla chiusura del giorno dopo; corto XMPT per la quota di municipali e PCEF per il resto, stesso importo; ETF 0,05% a lato, prestito 2% l'anno; fondi 0,20%. Dal settembre 2011.
**Prove:** (1) principale; (2) selezione dentro ogni gruppo, 7 per gruppo, cosi' i gruppi non cambiano; (3) meno scambi: controllo ogni 5 sedute; (4) lungo fondi con prestito al 4% e costi 0,30%, prova severa della principale. Si apre se la principale ha t almeno 3,3 e meta' positive.

### Esito 6.5 (set 2011-2020)
Principale +5,5% l'anno con 5,5% di volatilita', Sharpe 1,0, t 2,7, positiva in tutte e due le meta' ma correlata 0,5 con SPY; severa +0,7%. Controllando ogni 5 sedute il guadagno sparisce: va eseguito subito. Non passa, non si apre. Varianti 6.4 e 6.5: 12.

## 6.6 Altre repliche dagli studi (regole scritte prima; una versione ciascuna salvo dove detto; 2004-2020)
Costi: ETF 0,03% a lato, ETF di materie prime 0,06%, azioni 0,10%; prestito ETF 0,5%, USO/UNG 4%. Rendimenti sopra la cassa.
| n | idea e fonte | regola |
|---|---|---|
| a | Bond e azioni si segnalano a vicenda. Pitkajarvi, Suominen, Vaittinen 2020 | SPY se rendimento a 12 mesi sopra la cassa positivo sia per SPY sia per IEF; IEF se positivo per IEF e negativo per SPY; altrimenti cassa. Mensile. Anche con EFA al posto di SPY (2) |
| b | Trend vivo solo sui contratti a scatto grande. arXiv 2607.01550 | segnale media 50 meno media 200 esponenziali, diviso la sua deviazione, tetto 2; pesi inversi al rischio; bond (SHY, IEF, TLT) contro indici, valute e oro (2) |
| c | Curva delle materie prime: chi tiene il contratto vicino paga il rollover. Mou 2011 e studi sulla curva | lungo USL e corto USO, pari rischio; lungo UNL e corto UNG; meta' e meta' (3) |
| d | Premio del mese del dividendo. Hartzmark, Solomon 2013 | tra le 500 piu' scambiate: lungo chi ha staccato un dividendo 3, 6, 9 o 12 mesi prima dello stesso mese (previsto), corto gli altri che pagano dividendi; mensile, pesi uguali. E solo lungo contro la lista (2) |
| e | Stagionalita' dello stesso mese. Heston, Sadka 2008; Keloharju e altri 2016 | media dello stesso mese negli ultimi 5 anni: decimo alto contro basso, 500 azioni; e ETF di 18 paesi, 4 contro 4 (2) |
| f | Momentum dei fattori. Gupta, Kelly 2019; Ehsani, Linnainmaa 2022 | sei coppie di ETF di stile (valore, dimensione, valore piccole, crescita piccole, pesi uguali, medie), segno del mese prima (1 mese) e dei 12 mesi (2) |
| g | Premio per la volatilita' che anticipa il mercato. Bollerslev, Tauchen, Zhou 2009 | VIX^2 meno varianza realizzata a 22 giorni sopra la mediana di 5 anni: SPY, altrimenti cassa; contro SPY a pari rischio (1) |
| h | Aste dei Treasury. Lou, Yan, Zhang 2013; NY Fed 2026 | corto IEF nelle 5 sedute prima dell'asta a 10 anni, lungo nelle 5 dopo; idem TLT con il 30 anni (2) |
| i | Ribilanciamento su altri mercati, conferma del nostro `ribilanciamenti` | stesso segnale su EFA contro IEF e su SPY contro TLT e su SPY contro LQD (3) |
| l | Oro di notte. Documentato da piu' fonti sul fissaggio di Londra | lungo GLD dalla chiusura all'apertura, corto di giorno (1) |
**Combinazioni decise ora:** (I) tutte quelle con t almeno 1 e due meta' positive, a rischio uguale, nessuna scelta ulteriore. Ragione: vantaggi deboli con cause diverse (flussi obbligati, rollover, dividendi, trend) sommano il guadagno e non il rischio. (II) la I aggiunta al `nucleo`. (III) comprare i ribassi (`minimi`, chi sceglie quando) solo quando il premio per la volatilita' e' alto (chi filtra: la paura paga chi compra), con taglia inversa alla volatilita' a 20 giorni (Moreira, Muir 2017; DeMiguel 2024). 3 prove.
(Nota prima dei numeri: il calendario ufficiale delle aste del Tesoro non e' raggiungibile da qui. Si approssima: 10 anni il mercoledi' tra l'8 e il 14 del mese, 30 anni il giorno dopo, dal 2009.)

### Esito 6.6 (2004-2020, sopra la cassa)
- **Reggono solo i flussi obbligati:** lo stesso segnale di ribilanciamento su altri mercati: SPY-LQD +10,4% (t 5,2), SPY-TLT +8,2% (t 4,0), EFA-IEF +6,2% (t 3,5), tutte e due le meta' positive. Sono coppie mai provate: confermano che la causa e' il flusso e non il caso di SPY-IEF.
- Deboli ma positivi in tutte e due le meta': bond e azioni insieme (SPY t 2,2, EFA 1,4), trend sui bond 1,2, trend su indici e valute 1,6, curva del petrolio 1,7.
- Niente: aste dei Treasury (10 anni t -0,5; 30 anni bene fino al 2012 e poi no), momentum dei fattori (0), premio per la volatilita' (-1,0, dal 2012 -2,5), curva del gas, oro di notte.
- **Azioni, tutto morto dopo i costi:** mese del dividendo -3,5% l'anno (t -4,5, i costi valgono quasi 5 punti), stesso mese azioni -5,9%, stesso mese paesi -3,9%. E' quello che scrivono Chen e Velikov.
Varianti: 21.

## 6.7 Dati nuovi per i fondi chiusi: 1998-2004 (scritto prima di calcolare qualunque rendimento)
Finora si credeva che il patrimonio netto partisse dal 2003: era solo la data di inizio delle nostre richieste. Yahoo ne ha una cinquantina dal 1998-99. E' un periodo **mai usato** per nessuna scelta: una prova pulita della regola di `fondi_lenti`, cosa che il 2021-26 non e' piu'.
**Regola identica**: scostamento medio dello sconto a 60, 120, 250 sedute, resta chi e' tra i primi (ultimi) 35%, controllo ogni giorno, esecuzione alla chiusura del giorno dopo il patrimonio. Unico adattamento, per il numero di fondi: 10 per lato e almeno 30 fondi (invece di 20 e 60). Scambi minimi 100 mila $ (valori di allora). Costi 0,30% a lato (spread piu' larghi) e, come prova dura, 0,50%; prestito 3% e 8%.
**Superata se** t almeno 2 a costo 0,30% e prestito 3%, da meta' 1999 al giugno 2004. Una prova principale piu' tre di costo.
(Aggiunta dopo aver guardato solo la presenza dei dati, non i rendimenti: alcuni fondi pubblicavano il patrimonio una volta a settimana. Si usano solo quelli con il dato in almeno il 90% delle 60 sedute prima; un buco isolato si riempie col valore del giorno prima.)

### Esito 6.7, dic 1999 - giu 2004, dati mai usati
**Superata.** +14,6% l'anno sopra la cassa, volatilita' 9,7%, Sharpe 1,5, calo peggiore -9,5%, **t 3,3** (serviva 2; anche la soglia delle aperture, 2,4 con 13 aperture, e' superata). Tutti gli anni interi positivi (2000 +5,8, 2001 +30,0, 2002 +8,1, 2003 +1,5; 2004 fino a giugno +21,8). Tutti e due i lati contribuiscono: comprati contro la media dei fondi +4,3%, venduti +6,6%.
Limiti: prestito all'8% +9,6% (t 2,1); con costi di 0,50% a lato perde (-2,6%): 83 volte l'anno di scambi. Il vantaggio dipende quindi dall'eseguire bene. Aperture totali 13.

## 6.8 Quanto costa davvero vendere questi fondi, e una versione eseguibile (scritta prima di calcolarla)
**Dato nuovo, vero:** commissioni di prestito del feed di Interactive Brokers, mediana nov-dic 2026, 32 fondi (fonte curvedtrading.com). I fondi obbligazionari tassabili e azionari costano poco: PDI 0,5%, GOF 0,3%, PTY 0,8%, ADX 1,1%, UTF 1,0%, ETY 0,4%; con meno di 1 milione al giorno 2-8%. **I municipali costano molto di piu':** 1-5% i grandi (NEA, NVG, NAD, NZF, MQY), 5-18% i medi, 50-200% i piccoli. L'ipotesi unica del 3% usata finora e' giusta solo per i grandi. Stima: log(commissione) = 0,83 - 0,64 log(scambi in milioni) + 2,02 se municipale, piu' lo scarto medio; minimo 0,3%.
**Prove, stesso segnale ed esecuzione alla chiusura, costi 0,20% a lato, commissione stimata fondo per fondo e giorno per giorno coi dollari di allora (quindi piu' cara nel passato):**
V1 `fondi_lenti` com'e' (20 e 20), con la commissione stimata. V2 solo fondi non municipali, 15 e 15, venduti solo quelli con almeno 1 milione al giorno. V3 tutti, 20 e 20, ma si vendono solo non municipali da 1 milione o municipali da 7 milioni in su.
Si sceglie tra V2 e V3 sul 2004-2020 (t almeno 3,3, meta' positive). Poi la stessa regola si guarda sul 1999-2004 e sul 2021-26, dichiarando che il primo e' servito una volta e il secondo piu' volte per la regola madre. Prova dura: commissione doppia e costi 0,30%.

### Esito 6.8, 2004-2020
| versione | prestito medio stimato | l'anno sopra la cassa | Sharpe | t | 2004-12 / 2012-20 | calo | dura (costi 0,30%, prestito doppio) |
|---|---|---|---|---|---|---|---|
| V1 com'e' | 10,5% | +13,2% | 1,4 | 4,8 | +19,1 / +7,6 | -26% | -3,5% |
| **V2 senza municipali** | 2,3% | +16,2% | 1,8 | 6,4 | +21,5 / +11,2 | -10% | +7,2% (t 2,9) |
| V3 si vende il prestabile | 2,4% | +16,1% | 1,9 | 6,4 | +23,8 / +9,0 | -12% | +6,1% |
Correlazione con SPY 0,03 (V2). **Scelta V2** (stesso t, seconda meta' e prova dura migliori). Attenzione: `fondi_lenti` contava un prestito del 3%, ma coi municipali dentro il costo vero stimato e' circa il 10%.
**Verifica, regole ferme:** 1999-2004 con 8 per lato, almeno 20 fondi, venduti solo sopra 300 mila $ di allora, costi 0,30%; 2021-26 identica. Attesa scritta ora: positiva in tutti e due, con t almeno 1,6 nel primo (4,5 anni) e almeno 2,4 nel secondo (apertura 14).

### Verifica di V2
- **2021-26 (apertura 14): superata.** +10,7% l'anno sopra la cassa, volatilita' 6,8%, Sharpe 1,6, t 3,55 (serviva 2,4), calo -10,5%, correlazione con SPY -0,15, prestito stimato 2,3%. Anni: +13,5, +27,4, +6,3, +5,0, -0,8, +12,4%. A costi 0,30% scende a +5,1% (t 1,7).
- **1999-2004: non superata.** +0,2% l'anno (t 0,0), contro t 1,6 atteso. I fondi non municipali con patrimonio giornaliero erano solo una ventina: con 8 comprati e 8 venduti non si sceglie quasi nulla. La regola madre, coi municipali, nello stesso periodo faceva t 3,3. Va detto.
Da fare prima di crederci: costi veri di scambio, e provare a romperla.

### Prove di rottura di V2 (2004-12 | 2012-20 | 2021-26, rendimento l'anno sopra la cassa)
Regge a: finestra 120 o 250 sedute da sola; 8-20 fondi per lato (8: +23 | +17 | +13; 20: +18 | +9 | +9); soglia di uscita 50%; togliere i 10 fondi migliori (+19 | +9 | +9); togliere a caso un quarto dei fondi (5% peggiore +15 | +6 | +4); togliere il 2008-09 e marzo-maggio 2020 (+13 | +6 | +11); tagliare i giorni oltre il 2%. 146 fondi su 163 in guadagno, i primi 5 fanno il 12%. Lavorano tutti e due i lati (comprati +10 | +5 | +6 contro la media, venduti +13 | +8 | +7). Segnale a caso con la stessa macchina: -11 | -10 | -9 (sono i costi).
Si rompe con: un giorno di ritardo in piu' (+12 | +3 | +5), due giorni (niente), piu' scambi (uscita al 20%), pochi fondi rispetto ai posti. **Quest'ultimo punto spiega il 1999-2004:** con 8 posti su 22 fondi l'uscita al 35% (7,7 posti) costringe a cambiare ogni giorno.

### Costi veri di scambio
Spread pieno stimato in due modi: dai prezzi giornalieri (Abdi, Ranaldo 2017) mediana 21-35 punti base all'anno per anno; dal rimbalzo nelle barre a 1 minuto di dicembre 2026, 162 fondi, mediana 18 (8 sopra 5 milioni al giorno, 28 sotto mezzo milione). Chi attraversa lo spread paga la meta': 0,04-0,14% a lato. Lo 0,20% usato e' prudente, lo 0,30% e' severo.

## 6.9 Combinazione finale (decisa prima dei numeri): `nucleo2`
**Ragione:** tre flussi obbligati con cause diverse piu' il mercato. Chi sceglie: lo sconto dei fondi chiusi (V2, prestito vero). Chi decide quando: i ribilanciamenti dei fondi, media dei quattro mercati di 6.6 (SPY-IEF, SPY-LQD, SPY-TLT, EFA-IEF) invece di uno solo, cosi' un mercato storto pesa un quarto; e il fine mese dei Treasury (IEF). Chi decide quanto: stessa macchina di `nucleo` (rischio uguale tra i pezzi su 120 sedute, meta' del rischio a SPY, rischio totale pari a quello di SPY, leva massima 4, finanziamento +0,5%). Nessun parametro nuovo.
**Prove:** nucleo2 e nucleo2 senza SPY (2). Il pezzo dei ribilanciamenti a quattro mercati apre il 2021-26 per la prima volta: apertura 15, soglia t 2,48 contro SPY a pari rischio.

### Esito 6.9
| | 2004-12 | 2012-20 | 2021-26 | Sharpe | calo peggiore 21-26 | t su SPY a pari rischio 21-26 |
|---|---|---|---|---|---|---|
| SPY | +4,3% | +14,9% | +13,6% | 0,64 | -24,5% | |
| nucleo com'era, prestito 8% | +26,7% | +15,5% | +15,8% | 1,03 | -14,1% | 1,25 |
| **nucleo2, prestito vero** | +29,1% | +21,6% | **+20,9%** | 1,48 | -12,7% | **2,65 (soglia 2,48): porta 2 superata** |
| nucleo2 senza SPY | +31,2% | +16,9% | +17,3% | 1,46 | -11,5% | 1,42 |
Tutti gli anni dal 2004 al 2026 positivi; peggiori 12 mesi di fila +3,6%; peggior mese -11,3%. Pezzi quasi scorrelati tra loro (da -0,07 a 0,07). Probabilita' che il vantaggio 2021-26 sia caso, a blocchi di 20 giorni: 0,8%.
**Prove di rottura (2021-26):** costi 0,25% e prestito per 1,5: +17,8%, Sharpe 1,24; costi 0,30% e prestito doppio: +14,8%, 1,01; un giorno di ritardo sui fondi: +16,1%, 1,11; finanziamento +1,5%: +17,3%, 1,20; leva massima 2: +12,2% con calo -6%, Sharpe 1,52; tutto peggio insieme (costi 0,25, prestito 1,5, leva 3, finanziamento +1,5%): +12,0%, calo -11%, Sharpe 1,02. Senza fondi chiusi +14,6%, 0,95. In tutti i casi lo Sharpe resta sopra quello di SPY, ma nelle versioni severe il t scende sotto la soglia (1,2-1,9).
**Limiti da dire:** il segnale dei fondi chiusi era gia' stato visto sul 2021-26, e li' la scelta nuova (via i municipali) e' stata fatta coi dati di prestito e col 2004-2020; l'unico periodo del tutto intatto (1999-2004) conferma la regola madre (t 3,3) ma non la versione senza municipali (troppi pochi fondi). I ribilanciamenti vanno eseguiti alla chiusura. Le commissioni di prestito sono una fotografia di fine 2026, estese al passato con una formula. Manca la porta 3: 60 sedute vere.

## Conti aperti il 30/12/2026
`fondi_scelti` (V2), `ribilanciamenti4`, `nucleo2`. Il patrimonio dei fondi compare su Yahoo la mattina dopo, prima dell'apertura: alle 2:19 UTC non c'era ancora, alle 13:01 si'. Per questo il giro ha un orario in piu', 12:47 UTC, e il conto aspetta finche' il dato non c'e'. Controllo del codice dal vivo contro la ricerca, 1 luglio - 29 dicembre 2026: fondi_scelti +9,7% contro +9,4% (correlazione 0,95), ribilanciamenti4 0,999.
**Varianti del giro 6: 112.** Totale 6.164. Aperture del periodo tenuto da parte: 15.
