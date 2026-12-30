# Rotture, gap su notizia e parabole, con l'ingresso il giorno stesso

Scritto prima dei risultati, 30/12/2026. Tre operazioni classiche di chi fa swing sui titoli piu' forti, provate come vengono fatte davvero: si entra mentre il prezzo rompe, non il giorno dopo.

## Le tre operazioni
- **Rottura (B).** Un titolo tra i primi 2% per forza a 1, 3 o 6 mesi, con escursione media di almeno il 4% al giorno, sale almeno del 30%, poi riposa da 10 a 42 sedute senza perdere piu' di meta' della salita, con minimi crescenti ed escursione che si stringe, sopra le medie a 10 e 20 in salita. Si compra quando supera il massimo degli ultimi 5 giorni e quello dei primi minuti (1, 5 o 60). Si lascia se e' gia' salito piu' della sua escursione media.
- **Gap su notizia (E).** Apertura almeno il 10% sopra la sera prima, titolo che nei tre mesi prima non era gia' salito oltre il 30%, scambi che nella prima mezz'ora arrivano al volume medio di un giorno. Si compra sopra il massimo dei primi 1 o 5 minuti, entro le 10:30.
- **Parabola (P).** Titolo grande salito almeno del 50% in due settimane, o piccolo del 300%, con almeno tre chiusure in salita di fila. Si va corti quando scende sotto il minimo dei primi minuti, o quando torna al prezzo medio della giornata e non lo supera. Meta' si chiude alla media a 10 giorni, il resto a quella a 20. **L** e' il contrario: lungo dopo un crollo di meta' in 5 giorni.

## Stop e uscita
Stop al minimo del giorno (massimo per i corti), mai oltre un'escursione media per le rotture e mai sotto un quarto. Alla quarta seduta, se in guadagno, si vende meta' e lo stop va a pari; il resto esce alla prima chiusura sotto la media a 10. Varianti contate: media a 20 e 50, un terzo invece di meta', giorno 3 e 5, niente vendita parziale, niente stop a pari, solo 5 giorni. Mercato: media a 10 di QQQ sopra quella a 20, tutte e due in salita.

## Come si misura
- Barre a 1 minuto Alpaca, 2016-21, anche titoli usciti dal listino. L'ordine si esegue all'apertura del minuto dopo quello della rottura o dello stop.
- Costi di Interactive Brokers sul prezzo vero del giorno: 0,005 $ ad azione, minimo 1 $, massimo 1%; conto da 100.000 $, rischio 0,5%, posizione al massimo 20%. Il mezzo differenziale e' misurato a parte sulle quotazioni di un campione.
- Confronti: gli stessi segnali comprati il giorno dopo in apertura; titoli forti a caso e titoli liquidi a caso con lo stesso ingresso, stop e uscita.
- Su prezzi inventati a caso (8 serie) il programma non trova guadagni.
- Passa se: almeno 200 operazioni, t almeno 3,4, positivo nelle due meta' e a costi doppi, meglio del caso. Il 2022-26 resta chiuso.

## La versione larga (W)
Chi ha provato a scrivere questa operazione in regole ferme dichiara che lo stop stretto rende male su barre di un giorno e che serve piu' spazio. Rifatta sui titoli USA che abbiamo (2004-20, solo quelli ancora in borsa, quindi numeri gonfiati): tra i primi 100 per forza a 1, 3, 6 o 12 mesi e su di almeno il 30%, chiusura entro un'escursione dalla media a 10 e due dalla 20, si compra al superamento del massimo di 20 giorni, stop a 2,5 escursioni, uscita alla prima chiusura sotto la media a 50, solo con SPY sopra la sua media esponenziale a 140.

| 2004-20, costi del broker compresi | operazioni | vinte | R media | R 2004-12 | R 2012-20 | t |
|---|---|---|---|---|---|---|
| base | 6.853 | 35% | 0,26 | 0,19 | 0,32 | 4,6 |
| 25 versioni vicine (stop 2-4, media 20-100, primi 50-200, massimi di 10-50 giorni...) | | 32-56% | 0,11-0,40 | tutte positive | tutte positive | 3,0-5,0 |
| stessi titoli forti in giorni a caso | 13.300 | 37% | 0,13-0,14 | 0,07-0,09 | 0,17-0,19 | 3,6-3,8 |

Meta' del guadagno viene dall'aver scelto titoli forti che oggi esistono ancora. Percio' conta la prova sul 2016-21 con gli usciti e l'ingresso al minuto: passa solo se resta positiva nelle due meta', con t almeno 3,4 e meglio dei titoli forti a caso. Versione scelta prima di guardare: base, sui primi 100. Le altre combinazioni si contano.
La versione stretta, 2004-20: 944 operazioni, 45% vinte, 0,10 R, t 1,4; comprata il giorno dopo 0,07 R; titoli forti a caso -0,06 R. Il gap comprato all'apertura senza guardare il volume non rende nulla (12 versioni, t da -0,9 a 1,6).

## Contrazioni via via piu' strette (M)
Titolo sopra le medie a 50, 150 e 200 in ordine, la 200 in salita, almeno il 30% sopra il minimo e entro il 25% dal massimo dell'anno, tra il 30% piu' forte. Dentro una base di 15-150 sedute, profonda al piu' il 35%, almeno due discese, ognuna al piu' tre quarti della precedente, l'ultima entro il 10%, con il volume di 5 giorni sotto l'80% di quello di 50. Si compra al superamento del massimo dell'ultima contrazione, non oltre il 5%. Stop sotto il minimo dell'ultima contrazione, al massimo 8%. Meta' si vende a 3 volte il rischio e lo stop va a pari; il resto esce alla prima chiusura sotto la media a 50.

2004-20, titoli ancora in borsa, costi del broker compresi: 5.968 operazioni, 31% vinte, 0,20 R (0,24 e 0,18 nelle due meta'), t 4,0; tra il 10% piu' forte 0,29 R (0,26 e 0,31), t 4,0. Le 12 versioni vicine danno da 0,12 a 0,34 R, tutte positive nelle due meta'. Gli stessi titoli comprati da 30 a 120 sedute dopo: 0,06 R. La stessa idea comprata il giorno dopo in chiusura, provata prima, si fermava a t 1,4.
Prova decisiva, scritta prima: 2016-21 con gli usciti, ingresso al minuto. Passa con le stesse soglie delle altre; versione principale quella descritta qui, seconda quella sul 10% piu' forte.

## Scatole dopo il massimo dell'anno
Cima non toccata per 3 giorni, fondo non toccato per 3 giorni, ordine sopra la cima, stop sotto il fondo della scatola piu' recente. 2004-20: 27.421 operazioni, 0,07 R, t 2,6; lo stesso titolo comprato in un giorno a caso con lo stesso stop rende di piu' (0,17 R). La scatola non aggiunge nulla.

## Le contrazioni fuori dagli USA, dati mai guardati prima
Stesse regole, 1.200 azioni di Europa, Giappone, Canada, Australia e Hong Kong, 2004-20, titoli ancora in borsa, costi stimati 0,19% per lato in tutto. Sul 10% piu' forte: 1.781 operazioni, 32% vinte, 0,26 R (0,22 e 0,30), t 3,8, a costi doppi 0,19; stesso titolo in giorni a caso 0,14. Europa 0,24 contro 0,06; Canada 0,28 contro 0,06; Australia e Hong Kong 0,55 contro 0,35; Giappone 0,12 contro 0,20, dove non aggiunge.

## Volume d'accumulo (A)
Giorno in salita col volume sopra il piu' alto dei volumi in calo delle 10 sedute prima; chiude sopra la media a 10 dopo averla toccata o a meno del 2%; sopra 50 e 200; tra il 20% piu' forte. Si compra alla chiusura dello stesso giorno, stop sotto il minimo del giorno e al massimo 7%, uscita alla prima chiusura sotto la 50, o sotto la 10 dopo sette settimane. 2004-20: 17.508 operazioni, 21% vinte, 0,26 R (0,21 e 0,29), t 3,6; stesso titolo in giorni a caso 0,01. Fuori dagli USA positivo in tutte e quattro le regioni (0,21-0,72 contro -0,08-0,23). Punto debole: senza l'1% di operazioni piu' grandi va sotto zero, e i costi doppi ne tolgono meta'.

## Prova con gli usciti su barre di un giorno (scritta prima, `tendenza_usciti.py`)
2017-21: contrazioni (forza 0,7 e 0,9), accumulo (0,8 e 0,9), rottura larga e stretta, ognuna col confronto a caso, e il conto con al massimo 15 posizioni, rischio 0,5%, con e senza SPY sopra la media a 200. Dopo tante prove, un pezzo va avanti solo se qui e' positivo nelle due meta', sopra il caso e positivo a costi doppi; poi si apre il 2022-26 una volta sola.

## Altre provate e scartate, 2004-20
Tazza e base piatta con incasso al 20%: 0,30 R ma il caso fa 0,25. Bandiera dopo un raddoppio: 0,02. Scatto del 4%: -0,07. Ripresa delle medie a 10 e 20 il giorno stesso: 0,14, t 2,0. Rottura larga su ETF: 0,14, t 1,6; al ribasso perde.

### Risultato con gli usciti: nessuna passa, il 2022-26 resta chiuso
8.762 titoli, 2017-21, costi del broker compresi. Ultima colonna: stesse regole, 2017-20, coi soli titoli ancora in borsa.

| | operazioni | R | t | a caso | R coi soli superstiti |
|---|---|---|---|---|---|
| contrazioni, 10% piu' forte | 1.219 | 0,13 | 1,8 | -0,06 | 0,40 |
| contrazioni, 30% piu' forte | 4.197 | 0,06 | 1,2 | -0,02 | 0,20 |
| accumulo, 20% piu' forte | 13.069 | -0,02 | -0,2 | -0,12 | 0,32 |
| accumulo, 10% piu' forte | 6.201 | 0,05 | 0,5 | -0,05 | 0,48 |
| rottura larga | 3.955 | 0,05 | 0,8 | 0,04 | 0,36 |
| rottura stretta | 1.226 | 0,01 | 0,2 | | 0,17 |

Gran parte del guadagno visto sul 2004-20 veniva dal guardare solo titoli ancora quotati. Da qui in poi una regola sui titoli forti si giudica soltanto con gli usciti dentro. Le contrazioni battono ancora il caso, ma guadagnano solo nel 2017 e nel 2020.

## Seconda prova con gli usciti (scritta prima, `tendenza_usciti.py` seconda)
Stesse date e soglie della prima: accumulo con stop di almeno un'escursione media (forza 0,8 e 0,9); perno dopo lo scivolo, ripresa della media a 10 e rottura di una pausa sopra la 20, comprati il giorno stesso, ognuno con uscita sulla 20, sulla 10, dopo un volume triplo e a caso; bandiera dopo un raddoppio. Le versioni principali sono le "base".

## Rientri di pochi giorni su azioni molto liquide, 2004-20 (`rientri.py`)
500 titoli piu' scambiati, sopra la 200, RSI a 2 giorni sotto 5, comprati in chiusura e venduti sopra la media a 5: 33.200 operazioni, 67% vinte, +27 punti base, 0,03 R, t 2,3. Vendendo SPY contro, il guadagno sparisce: e' il rimbalzo dell'indice, che colpi compra gia' con una sola operazione. Scartati.

## Al minuto con gli usciti, agosto 2016 - 2021: risultati
8.762 titoli, costi del broker compresi. Mezzo differenziale quotato all'ingresso, mediana: 4-10 punti base sopra i 100 milioni scambiati al giorno, 9-16 tra 20 e 100, 13-26 tra 5 e 20, 22-33 tra 2 e 5; il valore piu' alto e' nella prima mezz'ora.

| | operazioni | vinte | R | R 2016-mar 2019 | R apr 2019-21 | t |
|---|---|---|---|---|---|---|
| rottura stretta, massimo dei primi 5 minuti | 1.382 | 29% | 0,05 | -0,17 | 0,16 | 0,4 |
| stesso, primi 60 minuti | 954 | 35% | 0,10 | -0,11 | 0,22 | 1,0 |
| stesso, comprata il giorno dopo | 1.230 | 27% | -0,13 | -0,37 | 0,01 | -1,4 |
| titoli forti in momenti a caso | 2.584 | 21% | -0,17 | -0,21 | -0,15 | -2,3 |
| gap di almeno il 10% | 2.312 | 29% | -0,15 | 0,01 | -0,25 | -2,6 |
| parabola al ribasso, grandi, sotto il prezzo medio | 1.396 | 27% | 0,12 | -0,37 | 0,18 | 0,8 |
| rottura larga | 4.196 | 29% | 0,03 | -0,01 | 0,05 | 0,4 |
| contrazioni, 10% piu' forte | 1.212 | 29% | 0,10 | 0,18 | -0,03 | 1,4 |

Nessuna passa e nessuna delle 74 versioni e' positiva nelle due meta' con t sopra 1,6. Comprare il giorno stesso vale circa 0,2 R piu' del giorno dopo e del caso, ma i costi ne prendono 0,14 e il resto sta in poche operazioni: le 10 migliori valgono piu' di tre volte la somma di tutte. Il 2022-26 resta chiuso.

I gap restano **non giudicati**: sono stati provati solo come gap con volume alto. Lo schema vero chiede utili sorprendenti dietro il gap, e le notizie storiche non sono piu' disponibili dalla fonte dei dati. Il -0,15 riguarda tutti i gap insieme, non quelli sugli utili.

## Due regole nuove per tutte le prove (30/12)
1. Le regole sui titoli forti si scelgono solo su dati che contengono anche i titoli usciti dal listino. I dati coi soli superstiti servono a controllare le definizioni e il codice, mai a scegliere.
2. Per ogni candidato si mostra la somma dei guadagni in R e quanto ne viene dalle 10 operazioni migliori (`somma` e `dieci` nelle tabelle). Se senza le 10 migliori la somma va sotto zero, va detto accanto al risultato.

## Terza prova con gli usciti (scritta prima, `stadi.py`, `tendenza_usciti.py` terza)
Tre idee, regole fissate prima, scelte solo qui sul 2017-21 con gli usciti. 1) Base lunga a settimane: media a 30 settimane piatta o in salita, chiusura settimanale sopra il massimo di 30 settimane con volume doppio delle 4 prima, forza sull'indice, stop sotto le ultime 4 settimane; anche con ordine in giornata e al ritorno. 2) Prezzo medio ancorato all'ultima notizia, al massimo e al minimo di 60 sedute: lo tocca, ci chiude sopra, si compra sopra il massimo di ieri. 3) Bandiera dopo +90% in 40 sedute, stop 5%, non oltre il 2% sopra la cima. Ognuna ha i vicini e il caso. "Ottimista" conta lo stop del giorno d'ingresso solo se la chiusura e' sotto: il vero sta in mezzo.

### Risultato della seconda prova: nessuna passa
2017-21, 8.762 titoli con gli usciti, costi del broker.

| | operazioni | vinte | R | R 2017-giu 2019 | R lug 2019-21 | t | a caso |
|---|---|---|---|---|---|---|---|
| accumulo, stop di almeno un'escursione, 10% piu' forte | 5.905 | 22% | 0,08 | 0,11 | 0,04 | 0,8 | 0,01 |
| perno dopo lo scivolo | 2.361 | 24% | 0,13 | -0,02 | 0,21 | 1,7 | -0,02 |
| lo stesso dopo un giorno di volume triplo | 1.248 | 26% | 0,24 | 0,09 | 0,32 | 2,2 | -0,02 |
| ripresa della 10 | 11.010 | 29% | 0,10 | 0,07 | 0,12 | 1,1 | 0,04 |
| rottura di una pausa sopra la 20 | 2.424 | 31% | 0,03 | -0,05 | 0,07 | 0,4 | 0,04 |
| bandiera dopo un raddoppio | 985 | 26% | -0,15 | -0,33 | -0,11 | -2,3 | 0,09 |

La migliore, il perno dopo un volume triplo, e' stata riletta sugli anni prima coi soli superstiti, che semmai abbelliscono: 0,06 R nel 2004-10 e -0,22 R (t -3,5) da meta' 2010 al 2016. Guadagna solo nel 2017 e nel 2020, e nel 2017-20 le 10 operazioni migliori fanno 180 R su 198. Scartata senza aprire il 2022-26.

## Quarta prova con gli usciti: la bandiera al minuto (scritta prima, `bandiera_minuti.py`, quale=quinta)
La bandiera dopo +90% in 40 sedute non si puo' giudicare con barre di un giorno: con uno stop del 5% il minimo del giorno d'ingresso conta anche se viene prima dell'acquisto, e su prezzi inventati perde 0,28 R per questo solo motivo. Qui si compra al primo minuto che supera la cima, non oltre il 2%, e lo stop si segue dal minuto dopo. Vicini: dopo 5 minuti, stop 8%, uscita sulla 10, un terzo a 2 volte il rischio, asta 70%. Caso: stesso titolo in un altro giorno alle 10. Su prezzi inventati, 960 operazioni: +0,08 R, t 0,7, quindi non guarda avanti.
