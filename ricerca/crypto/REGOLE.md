# Crypto a barre di un'ora: regole scritte prima di vedere un numero (30 dicembre 2026)

**Dati:** archivio pubblico Binance Vision, coppie spot contro USDT, barre di un'ora, comprese le monete tolte dal listino. Licenza CC BY-NC-SA 4.0: uso personale e di ricerca, nessuna barra ripubblicata qui, solo statistiche. Fonte da citare: Binance Vision.
**Anni aperti:** agosto 2017 - dicembre 2021. Meta': fino al 2019, e 2020-21. **Chiusi:** 2022-26, scaricati solo se una regola passa (serve `APERTURA.md`).
**Universo, ogni ora con dati fino all'ora prima:** le 50 coppie piu' scambiate nei 30 giorni prima, almeno 60 giorni di storia, senza monete stabili, valute e gettoni a leva.
**Esecuzione:** segnale a barra chiusa, ingresso all'apertura dell'ora dopo. Nella stessa ora lo stop vale prima dell'uscita buona; se il prezzo apre oltre lo stop si esce all'apertura. Moneta che sparisce: uscita all'ultimo prezzo meno 5%.
**Costi per lato:** 10 punti base le prime 10, 20 le altre; chi tiene un lungo paga 0,01% ogni 8 ore, il corto non incassa niente. Prova dura: costi doppi.
**Conto:** rischio 0,75% fino allo stop, tetto 15% a posizione, al massimo 10 aperte.
**Porta:** almeno 200 operazioni; guadagno netto in tutte e due le meta'; positivo a costi doppi; t dell'extra su Bitcoin a parita' di esposizione almeno 3,4; meglio dello stesso schema con ingressi a caso.

"Escursione" = media a 14 giorni della differenza tra massimo e minimo di 24 ore.

| famiglia | regola | varianti |
|---|---|---|
| rottura | chiude sopra il massimo di N giorni; stop 1,5 escursioni; esce sotto il minimo di M giorni | 20/10, 55/20, 20/10 anche corti, 20/10 solo con Bitcoin sopra la media a 50 giorni |
| spinta a 6 ore | alle 0,6,12,18 UTC, rendimento a 7 giorni oltre 10%; stop mobile 2,5 escursioni | lunghi, lunghi e corti, 28 giorni oltre 20% |
| crollo | ora che perde oltre 4 volte l'ora tipica con volume 5 volte; compra; stop 1 escursione | esce dopo 4, 24 ore; solo se anche Bitcoin perde oltre 2 volte l'ora tipica |
| scossa di volume | ora che sale oltre 3 volte l'ora tipica, volume 5 volte, chiude nel quarto alto; stop 1 escursione | esce dopo 24, 72 ore; solo Bitcoin sopra la media a 50 |
| ora del giorno | compra alle 21 UTC, vende dopo 2 ore, stop 1 escursione | Bitcoin ed Ether, prime 10 |
| fine settimana | domenica 21 UTC, contro il movimento da venerdi 21, oltre 1 escursione; esce dopo 24 ore | tutte |
| forza relativa | lunedi 0 UTC, prime 5 su 30 per rendimento a N giorni; esce dopo una settimana; stop 1,5 escursioni | 28, 7 giorni, 28 con corte le ultime 5, 28 con Bitcoin sopra la media a 50 |
| ritracciamento | sopra la media a 50 giorni, chiude sotto il minimo di 3 giorni; esce sopra il massimo di 24 ore o dopo 5 giorni; stop 1,5 escursioni | tutte, prime 10 |
| ritardo su Bitcoin | Bitcoin sale oltre 2% in un'ora, la moneta meno di un quarto; esce dopo N ore; stop 1 escursione | 4, 12 |
| rottura del mattino | dalle 4 UTC chiude sopra il massimo delle prime 4 ore con volume 1,5 volte; esce a mezzanotte; stop 0,5 escursioni | lunghi, lunghi e corti |

Ventisei regole. Per ognuna anche gli ingressi a caso: stesso numero di segnali per ora, monete a caso dell'universo e ore spostate.
