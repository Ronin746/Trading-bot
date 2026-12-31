# Trading bot simulato

Un bot che gestisce soldi finti e prova a migliorarsi da solo. **Nessun collegamento a un broker, nessun ordine vero. Non e' un consiglio di investimento.** I prezzi arrivano da Yahoo Finance con `yfinance`; qui non ci sono chiavi.

## Come gira
Tutto parte da GitHub Actions, che salva stato e registro nel repo:
| Lavoro | Quando (UTC) | Cosa fa |
|---|---|---|
| Giro del giorno | martedi'-sabato 5:23, poi 7:23, 9:23, 11:23 e 12:47 per riprovare | porta il bot e i conti osservati all'ultima seduta chiusa di New York |
| Bitcoin nel fine settimana | domenica e lunedi' 5:23 e 9:23 | solo il conto Bitcoin |
| Miglioramento del sabato | sabato 12:37 e 15:37 | prova le idee in `ricerca/idee.json` e scrive una revisione in `risultati/` |

Non girano mai due lavori insieme. Se Yahoo non e' pronto non cambia niente e si riprova all'orario dopo. **Deve girare una copia sola:** lo stato sta nel repo.

A mano: `pip install -r bot/requisiti.txt`, poi `python bot/esegui.py` (`--stato` per il riepilogo senza scaricare niente). Conto nuovo da zero: togliere `stato/` e `registro/`, poi `python bot/avvia.py`.

## Dove guardare
| Cartella | Cosa |
|---|---|
| `registro/operazioni.csv`, `registro/capitale.csv` | ogni operazione del bot e il conto giorno per giorno, accanto a SPY |
| `registro/osservati/` | lo stesso per ogni conto osservato, con le decisioni scritte prima del prezzo |
| `stato/oggi.md` | riepilogo dell'ultimo giro |
| `ricerca/STUDI.md`, `ricerca/GIRO6.md` | le strategie prese da studi pubblicati, con fonti ed esito |
| `ricerca/esperimenti.jsonl`, `conteggio.json` | che cosa e' stato provato e quante prove in tutto |

## Il bot
- **regime, 40%**: QQQ e SPY, tanto investito quanti sono i voti a favore tra media a 200 giorni, ampiezza del mercato, curva del VIX e credito.
- **trend, 40%**: 16 ETF sopra la media a 200 giorni, peso inverso alla volatilita', rifatto a inizio mese.
- **rimbalzi, 20%**: azioni molto scambiate in tendenza, scese in fretta (RSI a 2 giorni sotto 2).

Dal 2021 al 2026, periodo mai usato per scegliere le regole, ha reso circa il 7,5% l'anno contro il 13,6% di SPY, con la meta' del calo: **nessun vantaggio dimostrato**.

## Come si migliora
Una modifica entra solo se passa tre porte: meglio sul 2004-2020 con una soglia che sale col numero di prove fatte; conferma dal 2021; 60 sedute vere in un conto a parte. Quasi tutto viene scartato, ed e' voluto.

## I conti osservati
Sistemi diversi, 100.000 $ finti l'uno, che il bot non guarda: `python bot/osservati.py --stato` li elenca.

**Trading: `colpi`.** Tre tipi di operazione, ognuna con entrata, stop e uscita decisi prima e il 2% di rischio: compra SPY e QQQ quando chiudono sui minimi della giornata, va contro chi ha corso prima dei ribilanciamenti di fine mese, compra Treasury negli ultimi giorni del mese. Circa cinque operazioni al mese, tenute in media 3-4 sedute. Sullo storico 2021-26 fa +16,6% l'anno con calo -9,1% (SPY +13,5% e -24,5%), 72% vinte. Il libro delle operazioni e' in `registro/osservati/colpi/libro.csv`, prove e limiti in `ricerca/GIRO7.md`.

**Trading: `colpi2`, il migliore finora.** Le stesse operazioni con meno rischio l'una (1,4%), piu' fondi chiusi: compra i sei piu' a sconto rispetto al loro solito e vende i sei piu' cari, uno per uno, fuori quando lo sconto torna normale o a -15%. Circa quindici operazioni al mese, al massimo 15 posizioni. Sullo storico 2021-26, a pari rischio, +20,6% l'anno con calo -6,2%; con costi e prestito molto peggiori +16,5% (`ricerca/GIRO8.md`).

**Accanto: `colpi3`.** Come `colpi2`, ma sugli indici vende solo meta' al segnale e lascia correre il resto finche' sta sopra la media a 10 sedute. In passato poco meglio, differenza non provata: gira per confronto (`ricerca/COLPI_VARIANTI.md`).

**Accanto: `tendenza_colpi`.** Come `colpi`, ma sugli indici compra solo sopra la media a 200, vende meta' al segnale e lascia l'altra a uno stop che sale; 0,5% di rischio per operazione. Sul 2004-20 un po' meglio, sul 2021-26 un po' peggio: gira per confronto.

**In osservazione: `stretta`.** Azioni forti che si fermano in una pausa stretta vicino ai massimi, comprate quando ripartono in giornata, stop al minimo del giorno, un terzo venduto a tre volte il rischio, il resto sotto la media a 20. Sul 2016-21 coi titoli usciti dal listino guadagna in tutte e due le meta', ma non abbastanza da escludere la fortuna (`ricerca/giornata/BASE_STRETTA.md`): il conto serve a vederlo su sedute nuove.

**Portafogli, solo per confronto.** Il migliore e' `nucleo2`: meta' del rischio all'S&P 500, meta' a tre flussi con cause diverse (fondi chiusi non municipali a sconto contro cari, ribilanciamenti dei fondi misti, Treasury a fine mese). Sullo storico 2021-26 fa +20,9% l'anno con calo -12,7%, contro +13,6% e -24,5% di SPY, col prestito titoli stimato da commissioni vere; con costi peggiori il vantaggio si riduce (`ricerca/GIRO6.md`). Mancano 60 sedute vere.

## Limiti
Yahoo non ha i titoli usciti dal listino, quindi i risultati storici sulle azioni sono gonfiati. Le esecuzioni sono a prezzi pubblicati piu' un costo, non un mercato vero.
