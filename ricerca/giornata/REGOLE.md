# Ingressi in giornata su azioni liquide: regole scritte prima di vedere un numero (30 dicembre 2026)

**Dati:** Alpaca, barre di 5 minuti, 9:30-16:00 di New York, titoli usciti dal listino compresi. Solo 2016-2020 e solo una settimana su tre, scelta dal calendario: basta per qualche migliaio di operazioni a regola. Le barre non escono dalla macchina di prova: escono solo operazioni simulate (titolo, giorno, regola, esito).
**Universo, saputo la sera prima:** mediana a 20 sedute dei dollari scambiati oltre 50 milioni (segnato a parte se oltre 100), prezzo oltre 5 dollari, almeno 65 sedute di storia.
**Esecuzione:** decisione a barra chiusa, ingresso all'apertura della barra dopo, solo lunghi, una volta al giorno per titolo e regola. Stop prima di tutto; se apre oltre lo stop si esce li'. Costi per lato 0,05% oltre 200 milioni al giorno, 0,08% sotto.
Escursione = media a 20 sedute di massimo/minimo meno 1.

| regola | ingresso | stop |
|---|---|---|
| R rottura del mattino | dalle 10 alle 12 chiude sopra il massimo dei primi 30 minuti e sopra la media pesata coi volumi | mezza escursione |
| M minimo di ieri ripreso | va sotto il minimo di ieri e torna a chiuderci sopra, entro le 15:30 | minimo del giorno, almeno 0,3 escursioni |
| V ritorno alla media pesata | dalle 10:30 alle 15, salito oltre mezza escursione dall'apertura, tocca la media pesata e chiude sopra | 0,4 escursioni |
| N massimo a 20 sedute | dalle 10 alle 15:30 prima chiusura sopra il massimo delle 20 sedute prima, se ieri era sotto | 0,75 escursioni |
| C caduta | alle 15:30 sotto l'apertura di oltre un'escursione | 1,5 escursioni, esce alla chiusura del giorno dopo |

Le prime quattro con due uscite: a fine giornata, oppure tenute fino a 5 sedute con uscita se chiudono sotto il minimo del giorno prima. Nove regole.
**Porta:** almeno 200 operazioni, guadagno medio netto positivo nelle due meta' (2016-18 a giugno, poi), t delle medie giornaliere almeno 3,4, positivo a costi doppi.

## Risultati (30 dicembre 2026): nessuna delle 9 passa
Tutti i titoli oltre 50 milioni al giorno, una settimana su tre, 2016-2020, titoli usciti compresi. Tenute fino a sera perdono da 17 a 19 punti base a operazione (t tra -9 e -11), cioe' piu' o meno i costi: nei primi 30 minuti, nel minimo di ieri ripreso, nel ritorno alla media pesata e nel massimo a 20 sedute non c'e' vantaggio. Tenute fino a 5 sedute perdono meno (da -4 a -26), la migliore e' la rottura dei primi 30 minuti, -4 con t -1,8. Comprare a fine giornata chi e' crollato: -21.
