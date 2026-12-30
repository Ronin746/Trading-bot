# Giro 9: regole concatenate sui dati giornalieri che abbiamo (scritto prima dei numeri, 30/12/2026)

Ogni regola passa i suoi candidati alla successiva. Per ogni catena si prova anche la stessa catena meno un anello alla volta: un anello resta solo se toglierlo peggiora il guadagno medio in tutte e due le meta' (2004-12 e 2012-20). Azioni dei primi 1.000 per scambi, 0,10% per lato, al massimo 10 posizioni, rischio 0,75% a operazione, tetto 15%. Yahoo non ha i titoli spariti: i guadagni sono gonfiati, conta la differenza tra le versioni e contro titoli a caso negli stessi giorni.

**G. Notizia, pausa, ripresa.** 1 notizia: salto in apertura oltre 6%, volume oltre 2 volte, chiude sopra l'apertura (*c'e' qualcosa di nuovo e i grandi comprano*). 2 pausa: tra 3 e 15 sedute dopo, torna alla media a 10 senza chiudere sotto il minimo del giorno della notizia (*i deboli sono usciti, chi ha comprato la notizia tiene*). 3 volume asciutto: media di 3 giorni sotto quella di 50 (*nessuno vende piu'*). 4 ripresa: chiude sopra il massimo di ieri (*tornano i compratori*); entra in chiusura. 5 mercato: SPY sopra la media a 200. Stop sotto il minimo degli ultimi 5 giorni; esce sotto la media a 21 o dopo 20 sedute.
**H. Chi tiene quando tutti vendono.** 1 SPY chiude nel 10% basso della giornata (*vendite in blocco*). 2 forte: primo 15% a 63 sedute, sopra la media a 50 (*c'e' chi lo vuole*). 3 tiene: quel giorno chiude nella meta' alta della sua giornata (*qualcuno assorbe le vendite*). 4 non tirato: meno di 2 escursioni sopra la media a 21 (*non e' gia' corso*). Entra in chiusura, 5 titoli, esce quando SPY chiude sopra il massimo del giorno prima o dopo 10 sedute; stop 2 escursioni.
**I. Catena rovesciata di H:** al punto 3 il titolo forte chiude anche lui sui minimi (*venduto senza motivo suo, rimbalza di piu'*).
Prove: G 1+5, H 1+3, I 1, a caso 2 = 13.

## Esito (2004-2020, ingresso all'apertura dopo il segnale; 13 prove, in tutto 6.371)
| | operazioni | punti base 04-12 | punti base 12-20 | t |
|---|---|---|---|---|
| **G intera** | 894 | 66 | 75 | 1,4 |
| senza notizia | 2.811 | 40 | 40 | 1,0 |
| senza pausa | 1.791 | 15 | 50 | 1,1 |
| senza volume asciutto | 1.139 | 75 | 32 | 0,6 |
| senza ripresa | 2.016 | 45 | 32 | 1,2 |
| senza filtro di mercato | 1.163 | 149 | 102 | 1,5 |
| H intera | 1.581 | -20 | 53 | 0,2 |
| I rovesciata | 1.654 | -3 | 64 | 1,3 |
| a caso nei giorni di H | 1.685 | 44 | 32 | 0,4 |

**Nessuna passa (serve circa 3,4), 2021-26 non aperto.** Ma la catena G insegna qualcosa: notizia, pausa e ripresa servono tutte e tre (toglierne una peggiora entrambe le meta'), volume asciutto e filtro di mercato no. Ogni operazione rende +0,15 volte il rischio in tutte e due le meta', con 34% di vinte. E' la stessa idea delle catene A e B sui minuti, dove l'ingresso e lo stop possono essere piu' stretti: li' si decide. H e I: chi tiene o chi cade il giorno della paura non fa meglio di titoli a caso, il rimbalzo e' dell'indice e basta (gia' in `colpi`).
