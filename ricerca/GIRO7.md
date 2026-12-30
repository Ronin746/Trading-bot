# Giro 7: trading, non investimento (scritto prima dei numeri, 30/12/2026)

Obiettivo: operazioni distinte, con entrata, stop e uscita decise prima, tenute da un giorno a poche settimane, al massimo 15 insieme. Nessuna posizione fissa sull'indice.
Si guarda: guadagno medio per operazione in punti base e in R (rischio fino allo stop), % vinte, operazioni al mese, calo, costi compresi. Confronto con ingressi a caso (stesso mercato, stesso stop, stessa uscita) e con SPY.
Porte: le solite (scelta 2004-20 sopra la soglia che cresce con le varianti; un'apertura sola del 2021-26 per il sistema finale; poi 60 sedute vere).

## Mattoni, dal piu' provato al meno
1. **Chiusure sui minimi** (Pagonidis 2013; riprova di Quantpedia 2013-26: il lato lungo regge a un terzo della forza, il corto e' morto). Regola gia' congelata nel giro 2: chi chiude nel 10% basso del range del giorno si compra in chiusura, si vende quando chiude sopra il massimo del giorno prima, al massimo 10 sedute. NUOVO: provarla su indici esteri veri (Germania, Francia, UK, Giappone, Hong Kong, Corea, India, Brasile...), mai guardati, come future/CFD. Stop di emergenza a 3 escursioni medie.
2. **Fondi chiusi come operazioni singole**: si entra quando lo sconto e' molto lontano dal solito (z oltre 2), si esce quando torna vicino al normale, stop e tempo massimo. Lungo e corto, 15 posizioni. Il segnale ha gia' superato il controllo; cambia la forma.
3. **Ribilanciamenti**: un colpo a fine mese quando azioni e obbligazioni si sono allontanate molto. Gia' provato, qui come operazione singola.
4. **Rimbalzo di azioni grandi quando la paura e' alta** (Nagel 2012: chi fornisce liquidita' e' pagato quando il VIX e' alto; Dai e altri 2024: piu' forte con volatilita' alta). Entrata in chiusura, uscita 1-5 giorni, solo con VIX sopra 20 o 25, scarto rispetto al settore.
5. **Pullback verso la chiusura** con stop a un'escursione (dal giro 5, t 1,9 sul 2024-26).
6. Prima mezz'ora sulle azioni in movimento (Zarattini 2024): servono barre a 1 minuto dal 2016 su migliaia di titoli; con quelle a 60 minuti era negativa.

Insieme: ogni operazione rischia la stessa quota, tetto di 15 posizioni; il filtro di mercato decide solo la misura.

## Aggiunta 7 (scritta prima di provarla)
7. **Stessa azienda, due titoli** (Schultz e Shive 2010): classi A e B, o due listini. Il rapporto fra i prezzi torna alla sua media: si compra la classe a sconto e si vende l'altra. Stesso motore delle coppie di fondi, regola gia' fissata: scarto z (media di 60/120/250 sedute) oltre 2, esce sotto 0,5, stop 6%, 20 sedute, costi 0,10% per lato (0,20% se scambia meno di 5 M$ al giorno).

## Primi esiti (2004-2020)
- Chiusure sui minimi: USA +44 e +54 punti base a operazione (a caso +12 e +11), ma niente prima del 2004 e **niente su 27 indici esteri** (13 grandi +12 e +7, altri +5 e -3): e' un effetto della chiusura americana, non una legge generale. 
- Fondi chiusi un fondo alla volta (24 varianti): +20-50 punti base, t 1-3: peggio. A coppie (24 varianti): tutte positive, +35-86 punti base dopo costi e prestito, t 2-4,3; a caso -120.
- Rimbalzo azioni (Nagel): sotto VIX 20 zero; 20-30 circa 17 punti base per lato, meno dei costi; sopra 30 circa 100-120 per lato in 5 giorni, in tutti e due i periodi. Pochi giorni, quindi t 2.

- Stessa azienda, due titoli: 42 coppie, +44 punti base lordi, -11 netti: non passa.
- Colpi su indici (ETF, 2004-20): minimi SPY +57, QQQ +68 (stop 3 escursioni; 74% vinte); ribilanciamento SPY contro TLT a 4 sedute da fine mese, +72 (a caso +32); Treasury 7-10 anni ultime 3 sedute +19 (63% vinte).

## Apertura n. 16 del 2021-26, regole bloccate (scritte prima di guardare)
Sistema `colpi`: ogni operazione rischia l'1% del capitale fino allo stop. Al massimo 15 posizioni.
1. Fondi chiusi a coppie (non municipali, stesso tipo): compra il piu' a sconto, vende il piu' caro, se la differenza di z supera 2,5; esce sotto 0,5, a -6% o dopo 20 sedute; 5 coppie al massimo; costi 0,20% per lato, prestito stimato dalle commissioni vere.
2. SPY e QQQ che chiudono nel 10% basso della giornata: compra in chiusura, vende quando chiude sopra il massimo del giorno prima, stop 3 escursioni medie, 10 sedute.
3. A 4 sedute da fine mese, se SPY ha battuto o perso contro TLT per piu' del 2% nel mese: contro chi ha corso, fino a fine mese, stop 2,5.
4. IEF comprato a 3 sedute da fine mese, venduto a fine mese, stop 2,5.
2004-20: +21,7% l'anno, calo -12%, t di alfa 5,9, 11,5 operazioni al mese, 60% vinte, +0,14 R a operazione. Dipende molto da 2008 (+97%) e 2020 (+86%); mediana degli anni circa +13%.
Serve: t di alfa su SPY >= 2,50 nel 2021 - 29/12/2026. I singoli pezzi erano gia' stati visti su quel periodo in altre forme: anche se passa, la conferma e' parziale e decidono le 60 sedute.
Le regole non si ritoccano dopo.

### Esito apertura 16: superata di misura
2021-26: +16,0% l'anno (SPY +13,5%), calo -13% (SPY -24,5%), t di alfa **2,58** contro 2,50. Tutti e sei gli anni positivi. 11,4 operazioni al mese, 61% vinte, +0,08 R (era +0,14).
Ma e' fragile: con i fondi chiusi un giorno piu' tardi 2,30, costi 0,25% 1,60, costi 0,30% e prestito doppio 0,52. Le coppie di fondi scendono da +93 a +33 punti base a operazione.
**La parte solida sono i colpi su indici e Treasury (riga "senza fondi", gia' prevista prima di aprire): t 3,33, Sharpe 1,45, calo -4,2% con l'1% di rischio.** Prima 5,46.

### Correzione dell'apertura 16 (stesso giorno)
I numeri qui sopra contavano due volte l'interesse sulla parte investita in ETF. Corretto: il sistema a cinque pezzi fa +15,2% l'anno, calo -13,4%, t di alfa **2,40 contro 2,50: non superata**, per poco. Le coppie di fondi chiusi restano fuori.

## Apertura n. 17: `colpi`, solo indici e Treasury (regole identiche ai punti 2, 3 e 4)
Riga gia' prevista prima di aprire come "senza fondi", ma scelta dopo aver visto che i fondi erano il pezzo debole: conta come apertura in piu', soglia 2,52.

| rischio 2% a operazione | 2004-20 | 2021 - 29/12/2026 | SPY 2021-26 |
|---|---|---|---|
| rendimento annuo | +14,7% | +16,6% | +13,5% |
| calo peggiore | -14,0% | -9,1% | -24,5% |
| Sharpe | 1,31 | 1,30 | 0,64 |
| t di alfa su SPY | 5,1 | **2,88** (serve 2,52) | |
| operazioni al mese | 4,8 | 4,8 | |
| vinte | 70% | 72% | |
| guadagno medio | +0,118 R | +0,120 R | |
| fattore di guadagno | 1,88 | 1,89 | |

(R e fattore di guadagno sono prima dell'interesse sulla parte investita, circa 1 punto base al giorno.)
1999-2003: +0,09 R, 66% vinte. Dal 1999 un solo anno in perdita, il 2001 (-4,6%). In media 3-4 sedute a operazione, in mercato il 44% dei giorni, serie nera piu' lunga 6 operazioni, operazione peggiore -2,4 R (salto oltre lo stop), mese peggiore -6,7%.
**Dati mai guardati, SPY 1993 - maggio 1999, sola regola dei minimi:** 136 operazioni, +61 punti base, 73% vinte, t 5,0, fattore 2,96, tutti gli anni in guadagno; ingressi a caso con la stessa uscita +33 (95 su 100 sotto 52).

**Provato a romperlo (t 2021-26):** soglia dei minimi 5/15/20%: 2,3/2,2/2,2; stop 1,5/2/5: 2,4/2,5/3,2; uscita al primo rialzo 3,4; entra all'apertura dopo 2,05; costi tripli 1,85; costi sei volte 0,3; solo SPY 2,6; con IWM e DIA 2,3; senza ribilanciamento 2,2; senza Treasury 3,1. Sempre positivo, ma diverse varianti vicine non superano la soglia. Ingressi a caso: Sharpe 2021-26 tra -0,5 e 0,4.
**Si puo' eseguire?** Sul future S&P 500 a 1 minuto del 2025, nei giorni di segnale il prezzo 5 minuti dopo la chiusura e' in media a 0,3 punti base da quello delle 16, a 15 minuti 1,1.

**Limiti:** su 27 indici esteri i minimi non rendono; la versione su sette mercati del giro 2 non aveva passato il 2021-26; i pezzi erano gia' stati visti su quel periodo; l'esposizione arriva a 4 volte il capitale quando si sommano Treasury e indici, di solito 0,6. Mancano 60 sedute vere, cioe' solo una quindicina di operazioni: poche per decidere da sole.
Conto finto `colpi` dal 30/12/2026, con il libro delle operazioni in registro/osservati/colpi/libro.csv. Dal vivo contro ricerca, luglio 2024 - dicembre 2026: 122 operazioni uguali su 123, 136.728 $ contro 137.394 $.
Varianti del giro: 156, in tutto 6.320.
