# Strategie prese da studi pubblicati (30/12/2026)
Scritto prima di provarle. Le regole sono quelle pubblicate, una versione sola dove si puo'. Prima si replica sul periodo fino al 2020; il 2021-26 si apre una volta sola, e solo per chi replica (t almeno 2 dal 2004 al 2020, stesso segno nelle due meta'). I test in giornata hanno solo dati dopo la pubblicazione: un colpo solo.

## Cosa dicono gli studi sul quadro generale
- Chen e Velikov (Federal Reserve, "Zeroing in on the expected returns of anomalies"), 120 anomalie sulle azioni: 0,66% al mese lordo nello studio originale, 0,13% netto dopo la pubblicazione, 0,08% dopo il 2005; quasi zero pesando per capitalizzazione. Di quel che si perde, circa 15% e' selezione, 40% costi, 45% altri che la sfruttano. **Aspettarsi da un'idea pubblicata un quinto di quel che promette.**
- Baltussen, Swinkels e van Vliet ("Global factor premiums"), 1800-2016: trend, carry, stagionalita' e momentum su indici, bond, materie prime e valute reggono fuori campione meglio delle anomalie sulle singole azioni.

## Graduatoria, prima dei test
| n | idea e fonte | perche' dovrebbe rendere | quanto dichiarano | dopo la pubblicazione | dati | si prova |
|---|---|---|---|---|---|---|
| 1 | Anticipare i ribilanciamenti 60/40. Harvey, Mazzoleni, Melone 2025 (NBER 33554) | i fondi vendono azioni quando pesano troppo e comprano quando pesano poco, a soglia e a fine mese: flussi grandi e prevedibili | 1997-2023: +10,2% l'anno con 9,2% di volatilita', Sharpe 1,1, circa 1 netto; 0,9 senza 2008-09 e marzo 2020. Dal 1961 al 1997 niente | allungato al 2025 i coefficienti restano uguali; una replica indipendente: Sharpe 0,94 | SPY e IEF, dal 2002 | si |
| 2 | Titoli di Stato USA negli ultimi 3 giorni del mese. Hartley e Schwarz 2019 | a fine mese gli indici si allungano e gli assicuratori comprano | 10 anni: +0,25% al mese, Sharpe 0,9; 5 anni ultimi 2 giorni 1,1 (1990-2018) | 2015-19 piu' piccolo ma presente; dopo non trovato | IEF, IEI | si |
| 3 | Seguire il momentum di giornata sull'S&P 500 (area di rumore). Zarattini, Aziz, Barbon 2024 | squilibri di domanda e coperture degli operatori in opzioni | 2007-aprile 2024: 19,6% l'anno, Sharpe 1,33 netto | 2024 positivo secondo gli autori, nessuna replica indipendente letta | barre orarie SPY, QQQ dal feb 2024: tutte dopo lo studio, controllo ogni ora e non ogni mezz'ora | si |
| 4 | Ultima mezz'ora nella direzione della giornata. Baltussen, Da, Lammers, Martens 2021 | coperture di opzioni ed ETF a leva | 1974-2020: indici 6,9% l'anno con 4% di volatilita', prima dei costi | dal 2000 al 2020 piu' debole ma presente | barre orarie: 15:30-16:00 e' una barra intera, dal feb 2024 | si |
| 5 | Trend sui settori. Zarattini e Antonacci 2024 | il prezzo si adegua piano alle notizie | 1926-2024: 18,2%, Sharpe 1,39 senza costi | una replica su ETF dal 2005: 5,7-7,7% l'anno contro 10,8% di SPY, calo -23% contro -55% | ETF di settore | si |
| 6 | Obbligazioni ad alto rendimento solo sopra la media a 200. Counterpoint e altri | i fallimenti arrivano a grappoli, i prezzi si muovono piano | meno calo, rendimento simile | dipende dai prezzi poco scambiati dell'indice: con gli ETF puo' sparire | HYG, JNK dal 2007 | si |
| 7 | Trend su Bitcoin e altre crypto, insieme di canali. Zarattini, Pagani, Barbon 2025 | chi compra dopo, leva forzata | Sharpe oltre 1,5 netto, +10,8% l'anno sopra Bitcoin | recente | Yahoo, ma mancano le monete morte | si, dato gonfiato |
| 8 | Anticipare di un mese la stagionalita' delle materie prime. Quantpedia 2024 | chi anticipa chi anticipa | 6,7% l'anno, Sharpe 0,55, senza costi | nessuna prova; 4 ETF soli; la versione normale perde | DBA, DBB, DBE, DBP | si, prova debole |
| 9 | Spin-off. McConnell e altri 2015 | venduti da chi non li ha scelti | controllate +17% in 22 mesi sopra il confronto, 2001-13 | l'ETF CSD fino al 2013 meglio del mercato | elenco storico assente; solo l'ETF CSD | solo l'ETF |
| 10 | Azioni tolte dagli indici. Research Affiliates 2024 (NIXT) | vendute per forza dai fondi indice | oltre 5% l'anno sopra il mercato per 5 anni, senza costi | indietro all'S&P 500 negli ultimi 10 anni | servono le azioni cancellate dal listino: su Yahoo mancano, i test sarebbero gonfiati | no |

**Scartate perche' gli studi dicono che sono finite:** comprare la notte (New York Fed, luglio 2026: circa zero dal 2021, i due ETF nati per farlo sono stati chiusi); il giorno prima della Fed (Kurov, Wolfe, Gilbert: da 0,49% a 0,05% a riunione dopo il 2011); vendere insieme gli ETF a leva opposti (Quantpedia 2026: con il prestito titoli e prezzi veri -1,3% l'anno); futures sul VIX a ritorno alla media (NBER 24575: niente dopo i costi).

## Regole congelate
1. Peso azionario di un 60/40 che si muove coi rendimenti di SPY e IEF. Soglia: per ogni d da 0 a 2,5% a passi di 0,1% il peso torna a 60% quando se ne allontana di almeno d; segnale = media delle distanze a fine giornata, prima del ritorno. Fine mese: il peso torna a 60% l'ultimo giorno; segnale = -segno della distanza negli ultimi 5 giorni, e il primo giorno del mese dopo il segno opposto a quello di 4 giorni prima; zero altrimenti. Posizione = media di -(soglia / sua deviazione passata) e del segnale di fine mese, su SPY contro IEF. Eseguita alla chiusura stessa (come lo studio) e, per prudenza, all'apertura dopo. Costo 2 punti base a gamba.
2. IEF comprato 3 sedute prima dell'ultima del mese e venduto l'ultimo giorno, in chiusura; IEI 2 sedute prima.
3. Limite alto = max(apertura, chiusura di ieri) x (1 + media a 14 giorni della distanza assoluta dall'apertura a quell'ora); basso simmetrico con il min. Controllo a ogni barra oraria; dentro se fuori dall'area; stop = piu' vicino tra limite e prezzo medio pesato; fuori in chiusura; taglia = min(4, 2% / volatilita' a 14 giorni). Costo 1 punto base a lato.
4. Dalle 15:30 alle 16:00 nella direzione del rendimento da ieri in chiusura alle 15:30. SPY, QQQ, IWM, TLT, GLD, USO. Costo 1 punto base a lato.
5. Entrata a canale 20 (Donchian o Keltner x2,8), uscita a canale 40 con stop che sale soltanto; 1,5% / numero di ETF / volatilita' a 14 giorni; tetto 200%; costo 5 punti base, eseguito alla chiusura dopo.
6. Meta' HYG e meta' JNK sopra la media a 200, altrimenti cassa; costo 5 punti base.
7. Media di 9 canali (5, 10, 20, 30, 60, 90, 150, 250, 360 giorni), uscita a meta' canale con stop che sale soltanto, volatilita' 25% per moneta, prime 10 per scambi, costo 0,25%.
8. Ogni fine mese, per ogni ETF: graduatoria del rendimento del mese dopo il prossimo, ma un anno prima, tra i suoi ultimi 12; sopra meta' lungo 25%, sotto corto 25%.
9. Tenere CSD, contro RSP a pari rischio.

## Replica 2004-2020 e scelta di cosa aprire (scritto prima di aprire il 2021-26)
| n | rendimento sopra la cassa, l'anno | Sharpe | t | 2004-giu 2012 / lug 2012-2020 | si apre |
|---|---|---|---|---|---|
| 1 ribilanciamenti, alla chiusura | +9,4% | 1,14 | 4,65 | +13,8% / +5,6% | si |
| 1 eseguito all'apertura dopo | +3,7% | 0,45 | 2,0 | +8,2% / -0,4% | no: serve la chiusura, i future trattano subito dopo |
| 2 IEF ultimi 3 giorni | +2,1% | 0,91 | 3,76 | +2,1% / +2,0% | si |
| 2 IEI ultimi 2 giorni | +1,2% | 1,06 | 3,97 | +2,4% / +0,4% | si |
| 5 trend sui settori | +5,0% | 0,41 | 1,8 | | no |
| 6 alto rendimento sopra la media a 200 | +4,7% | 0,78 | 2,7 | +10,5% / +1,9% | si |
| 8 stagioni delle materie prime | +2,4% | 0,25 | 0,9 | | no |
Aperture: 4, che portano il totale a 11. Per la porta 2 il livello diventa 10% / 11 (t circa 2,36 a una coda).

## Esito (30/12/2026)
**2021-26, aperto una volta.** Nessuna delle quattro supera la porta 2: ribilanciamenti +2,3% l'anno sopra la cassa (t 1,29), IEF +1,2% (t 1,25), IEI +0,4% (t 0,81), alto rendimento +0,1% (t 0,11). Dopo la fine del campione dello studio (marzo 2023) i ribilanciamenti rendono +1,0% (Sharpe 0,23, contro 1,1 dichiarato). E' il calo che Chen e Velikov descrivono.
**In giornata, 705-711 sedute dopo la pubblicazione.** Ultima mezz'ora nella direzione della giornata: si e' rovesciata, SPY -6,1% l'anno prima dei costi (t -3,2), QQQ -5,5%, IWM -7,0%. Area di rumore (controllo ogni ora): SPY -3,8% (t -1,2), QQQ +6,4% (t 1,2), IWM -6,6% (t -1,6).
**Crypto a canali** (monete vive oggi, quindi gonfiato): 2016-20 Sharpe 1,8; 2021-apr 2025 1,07; dopo lo studio -0,12. **CSD** (spin-off) contro MDY: +3,9% (t 0,9), -4,9% (t -1,5), +6,3% (t 1,7) nei tre periodi: niente di stabile.
Varianti contate: 40.

## Mettere insieme
Regola decisa prima: entrano solo i sistemi che passano la porta 1 sul 2004-2020, cioe' fondi_lenti, ribilanciamenti e IEF di fine mese. Correlazione con SPY circa zero, tra loro sotto 0,1. Rischio diviso in parti uguali, meta' del totale all'S&P 500, leva massima 4 volte, finanziata a tasso + 0,5%, rischio obiettivo quello di SPY.
| | 2004-12 | 2012-20 | 2021-26 | volatilita' 21-26 | calo peggiore 21-26 | Sharpe 21-26 | t contro SPY a pari rischio |
|---|---|---|---|---|---|---|---|
| SPY | +4,3% | +14,9% | +13,6% | 16,9% | -24,5% | 0,64 | |
| nucleo, prestito titoli 3% | +30,9% | +19,0% | +20,2% | 11,7% | -12,8% | 1,35 | 2,27 |
| nucleo, prestito titoli 8% | +26,7% | +15,5% | +15,8% | 11,7% | -14,1% | 1,03 | 1,25 |
| meta' SPY e meta' ribilanciamenti + fine mese | +18,0% | +15,7% | +13,1% | 12,3% | -13,8% | 0,79 | 0,54 |
| tutti gli 11 sistemi, prestito 8% | +22,2% | +19,6% | +11,3% | 11,4% | -14,1% | 0,70 | 0,17 |
Avvertenze: il 2021-26 dei fondi chiusi era gia' stato visto; senza fondi chiusi il vantaggio su SPY non e' dimostrato; nel 2025 e 2026 il nucleo fa +6% e +3% contro +18% e +10% di SPY. Il ribilanciamento funziona solo eseguendo alla chiusura.
Conti nuovi: `ribilanciamenti`, `finemese`, `nucleo`, `mezzora` (va contro l'ultima mezz'ora: idea nata dai dati 2024-26, quindi senza nessuna prova; serve a raccoglierne).

## Cosa alzerebbe il tetto: i dati
| dato | cosa permetterebbe | fonte |
|---|---|---|
| azioni cancellate dal listino e composizione storica degli indici | azioni tolte dagli indici, spin-off, momentum e pullback senza distorsione | Norgate Data (abbonamento), Sharadar/Nasdaq Data Link, CRSP (universita') |
| barre a un minuto dal 2008, ES e SPY | area di rumore ogni mezz'ora, ultima mezz'ora | FirstRate Data (una tantum), Databento (a consumo) |
| tassi di prestito dei singoli titoli | dire se i fondi chiusi rendono davvero | broker; Interactive Brokers li mostra a chi ha un conto |
| opzioni sull'indice, storia giornaliera | vendita di volatilita' con copertura | Cboe DataShop, ORATS |

---
# Seconda ricerca, piu' larga (30/12/2026)
Regole, numeri e prove in GIRO6.md. "Letto" = testo completo o quasi; "sintesi" = solo riassunto o pagina che lo descrive.

## Cosa imparano insieme questi studi
Le anomalie sui prezzi delle singole azioni si sono spente dopo la pubblicazione e dopo il 2005 (Chen e Velikov; Martineau; annunci degli utili da 43 a 0 punti base a settimana dopo il 2004). Quello che resta ha quasi sempre una causa meccanica: qualcuno **deve** comprare o vendere (ribilanciamenti, fine mese, perdite fiscali), oppure il prezzo si puo' confrontare con un valore noto (fondi chiusi). Le prove di oggi dicono lo stesso.

| posto | metodo e fonte | perche' dovrebbe rendere | dichiarato | dopo la pubblicazione | dati | esito qui |
|---|---|---|---|---|---|---|
| 1 | Sconto dei fondi chiusi, rientro. Pontiff 1995-96 (sintesi); Patro, Piccotti, Wu 2017 (sintesi) | il patrimonio e' noto ogni sera, chi compra e' piccolo investitore, arbitraggio costoso | 18,2% l'anno, Sharpe 1,9 lordo, 1984-2011 | nessuno studio trovato | Yahoo, prezzi e patrimonio dal 1999 | **regge su dati mai usati e, senza municipali, col prestito vero** |
| 2 | Ribilanciamenti dei fondi misti. Harvey, Mazzoleni, Melone 2025 (letto) | vendite e acquisti obbligati | Sharpe circa 1 | gli autori: ancora presente fino al 2025 | ETF | confermato su tre mercati mai provati fino al 2020 (t 3,5-5,2), piu' debole dopo |
| 3 | Fondi chiusi municipali a gennaio. Starks, Yong, Zheng 2006 (letto); Carrion, Zhang 2024 (versione 2021, letta) | vendite di fine anno per le tasse | gennaio +3,3% 2007-19 | piu' forte dopo il primo studio | Yahoo dal 1990 | replicato 1991-2020 (t 3,8), un quarto dopo il 2020: non passa |
| 4 | Trend solo sui contratti a scatto grande. arXiv 2607.01550, 2026 (letto) | i market maker veloci tolgono liquidita' davanti al trend dove lo scatto e' piccolo | Sharpe 1,0-1,2 dopo il 2009 contro zero | e' gia' uno studio sul dopo | con soli tre ETF di bond e' una prova debole | t 1,2: non passa |
| 5 | Bond e azioni si segnalano a vicenda. Pitkajarvi, Suominen, Vaittinen 2020 (sintesi) | il capitale si muove piano tra mercati | Sharpe +45% sul trend normale | non trovato | ETF | t 2,2 su SPY: non passa |
| 6 | Curva delle materie prime. Mou 2011 (sintesi) | chi segue l'indice paga il rollover | alto fino al 2010 | ridotto | USL, USO, UNL, UNG | petrolio t 1,7, gas negativo |
| 7 | Mese del dividendo. Hartzmark, Solomon 2013 (sintesi); Kreidl, Scholz 2021 (letto) | acquisti prima dello stacco | 0,5% al mese | regge in Germania fino al 2017 | Yahoo | dopo i costi -3,5% l'anno |
| 8 | Stesso mese dell'anno. Heston, Sadka 2008; Keloharju e altri 2016 (sintesi) | flussi stagionali | forte lordo | in calo | Yahoo | negativo |
| 9 | Momentum dei fattori. Gupta, Kelly 2019 (sintesi) | i fattori hanno memoria | Sharpe 0,84 | non trovato | ETF di stile | zero |
| 10 | Premio per la volatilita' che anticipa il mercato. Bollerslev, Tauchen, Zhou 2009 (sintesi) | la paura si paga | forte a 3 mesi | debole | VIX | negativo |
| 11 | Aste dei Treasury. Lou, Yan, Zhang 2013 (letto); New York Fed 2026 (letto) | gli operatori scaricano il rischio | 9-18 punti base a emissione | piu' debole dal 2015 | calendario ufficiale non raggiungibile, date approssimate | niente |
| 12 | Oro di notte | fissaggio di Londra | varie | | GLD | niente |

**Studi sulle combinazioni:** DeMiguel, Martin-Utrera, Uppal 2024 (letto): pesare nove fattori insieme secondo la volatilita' porta lo Sharpe netto da 0,94 a 1,06. DeMiguel e altri 2020 (sintesi): piu' segnali insieme si dividono i costi. Qui: unire 16 segnali in una regressione sui fondi chiusi ha **peggiorato** il risultato (scambi triplicati), mentre unire tre sistemi con cause diverse a rischio uguale ha funzionato. E' `nucleo2`.

**Non provati, e perche'**
| metodo | che cosa manca |
|---|---|
| Momentum a un mese sulle azioni molto scambiate (Medhat, Schmeling 2022: +1,4% al mese, regge ai costi sulle grandi) | azioni in circolazione nel tempo e titoli spariti: Norgate Data, pacchetto Platinum, 630 $ l'anno (listino del 30/12/2026) |
| Modelli di apprendimento automatico (Azevedo, Hoegner, Velikov 2023: fino a 1,4% al mese netto, 2005-21) | bilanci storici e titoli spariti: CRSP e Compustat, di solito tramite un'universita' |
| Utili, qualita', accantonamenti | gli stessi dati; e sulle azioni grandi gli studi li danno per spenti |
| Acquisti degli amministratori | archivio SEC non raggiungibile da qui |
| Carry e curva su molti future | prezzi delle singole scadenze (Norgate, Databento) |
| Vendita di volatilita' con copertura | storia delle opzioni (Cboe DataShop, ORATS) |
| Notizie e testo | archivi datati, a pagamento |
