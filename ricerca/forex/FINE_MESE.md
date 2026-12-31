# Il dollaro a fine mese (scritto prima dei numeri, 31 dicembre 2026)
**Idea:** stesso meccanismo della parte migliore di `colpi` (chi deve riportare i pesi a posto a fine mese), su un altro mercato. Chi investe all'estero e copre il cambio, quando le azioni estere sono salite nel mese deve vendere altra valuta estera. Se le azioni americane hanno corso piu' di quelle di un paese, a fine mese si vendono dollari contro la valuta di quel paese. (Melvin e Prins 2015, sul fixing di Londra.)
**Dati:** cambi e indici giornalieri Yahoo dal 2004. Sei valute contro dollaro: euro (Euro Stoxx 50), sterlina (FTSE 100), yen (Nikkei 225), dollaro australiano (ASX 200), canadese (TSX), franco (SMI). Indici in valuta locale; per tutti si usa la chiusura del giorno prima, che a quell'ora e' nota ovunque.
**F1:** alla quarta seduta prima di fine mese, per ogni valuta: rendimento del mese di S&P 500 meno quello dell'indice del paese. Oltre +2% compra la valuta contro dollaro, sotto -2% la vende, fino all'ultima chiusura del mese. Peso per volatilita' uguale, rischio dell'insieme 1%. Un'operazione = il paniere del mese. **Stop:** 2,5 escursioni del paniere, in chiusura.
Una cosa alla volta: 1, 2, 3 e 6 sedute prima; soglia 0 e 4%; solo il rendimento dell'S&P 500 (oltre 2%) contro tutte e sei; solo trimestri; al contrario nelle prime 3 sedute del mese dopo.
**A caso:** stesso segnale a meta' mese (decima seduta, 4 sedute). Costi 2 punti base per lato, prova dura il doppio. Scelta sul 2004-20 (meta' luglio 2012), mostrato 2021-26. Porta uguale alle altre, salvo il numero di operazioni.
Righe: 1, 9 cambi, 1 a caso, 6 valute da sole (solo per capire).

## Esito: scartata
2004-20: 179 panieri, 51% vinti, zero dopo i costi (t 0,6). Il meglio e' guardare solo l'S&P 500, o solo i trimestri: 10 e 20 punti base, t 1,8 e 1,9, ma nel 2021-26 +3 e -2. Nessuna versione regge. (GIRO8 aveva gia' provato la seduta sola, con lo stesso esito.)
