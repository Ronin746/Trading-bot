# Price action sui titoli dei temi in testa

Scritte il 31/12/2026 prima di vedere i numeri. Dati 2016-21 coi titoli usciti dal listino; 2022-26 chiuso.

**Domanda:** le stesse entrate su supporti e resistenze rendono di piu' se si comprano solo i titoli dei primi 1, 2, 3 o 4 temi del momento?

**Temi senza senno di poi.** A fine mese i 1.000 titoli piu' scambiati (mediana di 20 sedute, prezzo da 5 dollari, almeno 130 sedute di storia, niente fondi) si dividono in 60 gruppi per come si sono mossi nelle ultime 126 sedute: rendimenti meno la media del mercato, correlazione, metodo di Ward. Valgono dal giorno dopo fino al fine mese seguente. Gruppi con meno di 3 titoli esclusi.
**Classifica,** ogni sera: media semplice dei titoli a 21 e 63 sedute, ognuna in percentile tra i gruppi; ordine per la somma. Vale dal giorno dopo.

**Livelli.** Massimi e minimi di svolta: il piu' alto (basso) tra 3 sedute prima e 3 dopo, noti solo dopo le 3. Un livello ha almeno due tocchi in 120 sedute, a 5 o piu' sedute l'uno dall'altro, entro 0,25 escursioni medie. Resistenza: la piu' vicina sopra la chiusura, mai superata in chiusura dal primo tocco. Supporto: il piu' vicino sotto, mai perso in chiusura dal primo tocco. A = escursione media di 20 sedute.

**Entrate**
- ROT: ordine sopra la resistenza; niente se apre oltre 0,5 A sopra. Stop 0,5 A sotto il livello. Seguita al minuto: sulle barre di un giorno non si sa se il minimo viene prima o dopo la rottura, e una prova di programma sui vecchi dati lo contava sempre come stop.
- RET: dopo una chiusura sopra la resistenza, ordine a limite a livello + 0,1 A per 10 sedute, finche' nessuna chiusura torna sotto. Stop 0,5 A sotto il livello; niente se apre a meno di 0,3 A dallo stop (vale anche per SUP).
- REC: come RET, ma il giorno del tocco deve chiudere sopra il livello e nella meta' alta; si compra in apertura il giorno dopo, stop sotto il minimo del tocco (0,3-1,5 A).
- SUP: titolo sopra la media di 50 sedute in salita; ordine a limite a supporto + 0,1 A. Stop 0,5 A sotto.
- SUC: come SUP con la conferma di REC.
- In giornata, barre da 5 minuti: R5, la barra chiude sopra la resistenza, il prezzo torna al livello (entro 0,1 A), una barra chiude sopra il massimo della precedente: si compra, stop sotto il minimo del ritorno (almeno 0,25 A). S5: tocca il supporto, una barra chiude sopra il massimo della precedente: si compra, stop sotto il minimo del giorno.

**Uscite:** 2 volte il rischio entro 20 sedute; 3 volte entro 20; seguito (da 1 volta il rischio lo stop sale sotto il minimo di 5 sedute, al piu' 60).
**Varianti contate:** 7 entrate x 4 (primi 1, 2, 3, 4 temi) x 3 uscite = 84.
**Confronti, non sceglibili:** tutti i titoli dei gruppi; titoli altrettanto forti (percentile proprio a 21 e 63 sedute da 80 in su) fuori dai primi 4; gli stessi titoli dei primi 4 comprati a caso in apertura con lo stesso stop.
**Per passare:** t mensile da 3,6, due meta' positive, almeno 200 operazioni, positivo a costi doppi e senza le 10 migliori, meglio dei tre confronti.

## Risultato, 2016-21, titoli usciti dal listino compresi (31/12/2026)
**Non passa niente, e il gruppo in testa non aggiunge niente alle stesse entrate.**
- Primi 4 gruppi: 21 combinazioni su 21 a zero o sotto, da 0,00 a -0,47 volte il rischio. Rottura con uscita a 2 volte: 1.279 operazioni, 34% vinte, -0,07; ritorno sul livello: 785, 35%, -0,02; supporto: 185, 32%, -0,12.
- Titoli altrettanto forti fuori dai primi 4: rottura -0,02 (3.304), ritorno -0,03 (2.543), supporto -0,09 (370). Uguale o un po' meglio.
- A caso negli stessi titoli: il ritorno sul livello batte il caso (-0,18), la rottura no (+0,04).
- Solo il primo gruppo: poche operazioni (29-225) e segno che cambia tra le due meta'; la riga migliore ha t 1,3.
- Il motivo: dopo essere arrivati in testa i gruppi non corrono piu' della media. Primi 4 contro tutti: 0 punti base in 5 sedute, -60 in 21 (t -0,6).
- In giornata, barre da 5 minuti: peggio, tra -0,14 e -0,47 coi primi 3-4 gruppi: gli stop stretti pagano troppi costi.
Limite: i gruppi vengono da come si muovono i prezzi, non da una classificazione fatta a mano, che per quegli anni non esiste.
Nessuna apertura del 2022-26.

## Dove finisce chi entra (descrittivo, 31/12/2026)
`strada.py`, 2017-21 coi titoli usciti, primi 4 gruppi, stop scritto nelle regole, 20 sedute senza obiettivo. Ritorni e supporti (1.010): 29% fuori il primo giorno, 16% vivi dopo 20 sedute, strada media 2,3 volte il rischio e mediana 0,7; arrivano a 1, 2, 3, 5 volte 45, 35, 26, 16 su cento: le frequenze del caso. Rotture al minuto (1.506): 28% il primo giorno. Netto -0,08 in tutti e due.
