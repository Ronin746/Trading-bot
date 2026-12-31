# Bitcoin ed Ether senza direzione (scritto prima dei numeri, 31 dicembre 2026)
**Idea, fonte di guadagno diversa:** chi vuole comprare a leva paga chi gli sta di fronte. Si compra la moneta vera e si vende lo stesso ammontare di future: il prezzo non conta, resta quello che paga chi e' a leva. (BIS Working Paper 1087, "Crypto carry": premio alto, spezzato da liquidazioni.)
**Dati:** archivio pubblico Binance Vision (CC BY-NC-SA 4.0): finanziamento ogni 8 ore dei perpetui in dollari e in moneta, candele di un'ora di spot e perpetui, candele giornaliere dei future con scadenza. Per la versione da broker: chiusure giornaliere del future CME da Yahoo contro lo spot alla stessa ora (15 di Chicago).
**Anni aperti:** 2020-22. **Mostrati solo se una regola passa:** 2023-26. Tassi: per ogni giorno si toglie il rendimento dei Treasury a 3 mesi sul capitale impegnato, perche' i soldi stanno fermi li'.
**K1, perpetuo in dollari:** ogni giorno a mezzanotte UTC, media del finanziamento degli ultimi 7 giorni in ragione d'anno. Entra sopra il 15%, esce sotto il 5%. Compra 1 di moneta, vende 1 di perpetuo. Capitale impegnato 1,5 (margine al 50%): se il margine scende sotto il 20% della posizione si vende un po' di moneta e lo si riporta al 50%, coi costi. **Stop:** se la perdita dell'operazione supera il 3% dell'ammontare, fuori. Rischio per operazione = 3%.
**K1b, perpetuo in moneta:** lo stesso, ma la moneta comprata fa da margine al corto: capitale 1, non puo' essere liquidato da un rialzo.
**K2, future con scadenza:** ogni giorno, sul contratto con 20-100 giorni davanti: premio in ragione d'anno oltre il 10% -> compra spot, vende future; esce sotto il 2% o a scadenza.
**K3, da broker italiano:** ETP su Bitcoin (costo 0,5% l'anno, 10 punti base per lato) contro micro future CME (margine 50% dell'ammontare, 5 punti base per lato): premio del future piu' vicino oltre il 10% l'anno sopra il tasso dei Treasury, con almeno 8 sedute davanti; esce sotto il 2% o tre sedute prima della scadenza.
**Costi per lato K1-K2:** spot 10 punti base, future 5, piu' 2 di differenziale su ciascuno.
**Una cosa alla volta su K1b:** soglie 10/0, 20/10, 30/10; media di 1, 3 e 30 giorni; solo Bitcoin; solo Ether; senza stop; costi doppi. **Controllo:** sempre dentro, e giorni a caso con la stessa quota di tempo.
**Da dire comunque:** la peggior perdita in un giorno tra spot e future, il rialzo peggiore in 24 ore durante un'operazione (margine), quante volte si e' dovuto aggiungere margine, i giorni di finanziamento negativo.
**Porta:** la solita (t 3,6 sui rendimenti giornalieri oltre il tasso, due meta' positive, costi doppi, meglio del caso, positiva senza le 10 migliori), ma le 200 operazioni qui non si possono fare: si scrive quante sono.
Righe: K1 2 monete insieme, K1b, K2, K3 (4), 10 cambi, 2 controlli.

**Nota dopo il primo giro (31 dicembre):** il finanziamento dei perpetui in moneta e' in archivio solo da luglio 2022, quindi K1b sul 2020-22 non si puo' provare. I cambi uno alla volta e i controlli si fanno su K1. Nessuna soglia e' stata toccata.

## Esito 2020-22
- **K1:** 10 operazioni, tutte in guadagno, +11,9% l'anno oltre il tasso, calo 1,1%, t dei mesi 4,0; 2020 +11,9, 2021 +21,4, 2022 zero. Tutte le versioni fanno lo stesso; a giorni a caso +5,1%. Il guadagno viene dagli anni di euforia.
- **Rischi:** giorno peggiore tra moneta e perpetuo -1,1% (Bitcoin) e -1,7% (Ether); finanziamento negativo nel 13-14% dei giorni; margine da aggiungere 6 e 15 volte. Il rialzo del 237% in 24 ore su Ether e' un prezzo isolato del perpetuo: chi avesse avuto lo stop sul prezzo dell'ultimo scambio sarebbe stato chiuso.
- **K2, future con scadenza:** 18 operazioni, +4,7%, t dei mesi 2,1, peggiore -4,1%. **K3, ETP contro CME:** 20 operazioni, +0,4% l'una, +1,8% l'anno oltre il tasso: e' la sola che un broker italiano permette di certo, e rende poco.
