# Strategie sull'S&P 500 (future ES) a 1, 5 e 15 minuti (30/12/2026)
Scritto prima di guardare un solo rendimento. Dati: barre a 1 minuto, 30/12/2024 - 29/12/2026 con licenza, non pubblicate. Barre a 5 e 15 minuti costruite da quelle.

## Cosa possono dire due anni
Circa 500 sedute: per distinguere dal caso serve uno Sharpe vicino a 1,4 netto gia' con una sola prova. Possono scartare, non dimostrare. In piu' il periodo 2024-26 e' gia' stato guardato a barre orarie (area di rumore e ultima mezz'ora): per quelle idee non e' una prova pulita.

## Dagli studi
- **Area di rumore** (Zarattini, Aziz, Barbon 2024): banda = apertura per (1 +- media a 14 giorni dello spostamento assoluto dall'apertura a quella stessa ora), corretta per il gap; compra sopra, vende sotto, controllo alle ore e mezz'ore, stop alla banda o al VWAP, fuori alle 16. SPY 2007-24 Sharpe 1,33 dichiarato.
- **Rottura del range di apertura** (Zarattini, Aziz 2023): replica indipendente su cinque indici 2015-26: vantaggio lordo confermato, zero dopo spread e scivolamento; S&P 500 -0,08 volte il rischio a operazione.
- **Prima mezz'ora che anticipa l'ultima** (Gao, Han, Li, Zhou 2018).
- **Salita notturna delle 2-3 di New York** (Boyarchenko, Larsen, Whelan): 3,7% l'anno 1998-2020, circa zero dal 2021 secondo gli stessi autori (luglio 2026).
- **Rimbalzo dopo scatti forti** (Vlasiuk, Smirnov 2025, SPY 2018-23): dopo grandi ribassi risposta positiva piu' forte che dopo grandi rialzi; costi non considerati.

## Regole congelate
Seduta 9:30-16:00 di New York. Segnale a barra chiusa, ingresso all'apertura del minuto dopo. Fuori alle 16 salvo dove detto. Una posizione alla volta, un contratto (rendimento in % del prezzo). Se una barra tocca stop e obiettivo vale lo stop; stop saltato = prezzo di apertura del minuto. Costo andata e ritorno 0,6 punti (uno scatto di spread, commissioni 0,1, un scatto di scivolamento in tutto); prova dura 1,1. Fuori le sedute corte e quelle con buchi nei dati. Mai attraverso un cambio di contratto.
A. Area di rumore: controllo ogni 30, 15, 5, 1 minuti; banda x1 e x1,5 (8).
B. Rottura del range dei primi 5, 15, 30, 60 minuti, alla chiusura di una barra a 1 o 5 minuti fuori dal range, stop al lato opposto, una operazione al giorno (8); versione dello studio, direzione della prima candela da 5 e da 15 minuti, obiettivo 10 volte il rischio (2).
C. Ultima mezz'ora nella direzione della prima mezz'ora (dalla chiusura prima alle 10), e nella direzione della giornata fino alle 15:30 (2).
D. VWAP: sempre dalla parte del prezzo rispetto al VWAP, barre 1, 5, 15 (3); contro gli eccessi: oltre 2 o 2,5 deviazioni dal VWAP, uscita al VWAP, stop un'altra deviazione, dalle 10 alle 15:30, barre 1, 5, 15 (6).
E. Scatti: movimento negli ultimi 5, 15, 30 minuti oltre 2,5 volte il solito di quell'ora (14 giorni): contro, per 30 o 60 minuti; solo acquisti dopo ribassi, oppure tutti e due (12).
F. Ritorno nella tendenza: prezzo sopra VWAP e sopra l'apertura, la barra tocca la media mobile a 20 e chiude sopra; compra, stop al minimo delle ultime 3 barre, obiettivo 2 volte il rischio; barre 1, 5, 15; due lati o solo acquisti (6).
G. Gap oltre un quarto dell'escursione media: contro fino alla chiusura prima, o a favore; ingresso alle 9:31 o alle 9:45; stop pari a mezza escursione (4).
H. Notte: dalle 16 alle 9:30, sempre; solo se l'ultima ora e' scesa oltre una deviazione; solo se la seduta chiude nel quinto basso del suo range; e dalle 16 alle 3 dopo l'ultima ora in ribasso (4).
I. Con la notte: area di rumore ogni 30 minuti e rottura dei primi 30 minuti, tenendo fino alle 9:30 dopo se in guadagno (2); area di rumore solo acquisti (1).
J. Compressione: range delle ultime 12 barre (5 o 15 minuti) tra il quinto piu' stretto dei 14 giorni prima alla stessa ora; rottura con volume oltre 1,5 volte; stop al lato opposto (2).
K. Notizia delle 8:30: movimento 8:30-8:35 oltre 3 volte il solito: a favore o contro, dalle 8:35 alle 9:30 o alle 12 (4).
In tutto 62.
**Scelta sul 2025.** Al massimo 3 varianti: t netto almeno 2, positivo in tutte e due le meta' dell'anno, positivo anche a costo 1,1, meglio del 95% di 500 serie di ingressi a caso (stesse ore, stessa durata, stesse direzioni, giorni mescolati). **Il 2026 resta chiuso** e si apre una volta sola per quelle: si considera confermata con t almeno 1,83 (10% diviso 3). Se nessuna supera, il 2026 non si apre.

(Le varianti contate dal programma sono 64, non 62: la F ne ha 6 e la K 4, somma sbagliata a mano.)

## Secondo gruppo, scritto dopo aver visto che nessuna delle 64 passa sul 2025. Stesse porte, 2026 ancora chiuso
Non si ritoccano le regole andate meglio. Si aggiungono due cose che riducono la fortuna o portano informazione da fuori:
- **Medie di famiglia:** tutte le versioni di una famiglia insieme, capitale diviso in parti uguali: rumore (8), rottura (8), scatti solo acquisti (6), ritorno nella tendenza (6) (4 prove).
- **Volatilita':** secondo gli studi la spinta in giornata e' piu' forte quando il mercato e' mosso. Rumore e rottura solo nei giorni in cui l'escursione media a 14 giorni e' sopra la sua mediana delle 60 sedute prima, scatti e ritorno solo sotto (4).
- **Contesto di piu' giorni:** la nostra ricerca 2004-2020 dice che dopo una chiusura nel quinto basso del range l'S&P 500 tende a salire. Il giorno dopo: compra alle 9:31; alla prima barra a 5 minuti che chiude sopra il VWAP dopo le 10; oppure alla prima barra a 15 minuti che chiude sopra il massimo della precedente. Fuori alle 16, stop un'escursione media (3).
In tutto 11, totale 75.

## Risultato (2025, 231 sedute utili; % l'anno senza leva, contratto intero sempre uguale)
Nessuna delle 75 varianti passa. **Il 2026 non e' stato aperto** e resta buono per un controllo futuro.
40 varianti su 64 sono positive prima dei costi, 21 dopo. Con 75 prove, per puro caso ce ne aspetteremmo una o due con t sopra 2: non ce n'e' nessuna.
Piu' vicina: contro la notizia delle 8:30 fino alle 12, t 1,96 ma 19 operazioni soltanto, tutte in un anno; poi ritorno nella tendenza a 15 minuti solo acquisti, +11,6% e t 1,43, quasi tutto nella prima meta' dell'anno (26,0 contro -0,7).
Le regole pubblicate: area di rumore ogni 30 minuti -1,0% (t -0,1); rottura del range di apertura tra -2,6 e +7,1% (t massimo 0,8); ultima mezz'ora nella direzione della giornata -7,1% (t -1,7).
Barre: a 1 minuto i costi si mangiano tutto (fino a 17 operazioni al giorno, 40 punti l'anno di costi); a 15 minuti restano in piedi un po' meglio.
Secondo gruppo (11): medie di famiglia da -4,4 a +2,4%, t massimo 0,2; col filtro di volatilita' peggio; comprare in giornata dopo una chiusura sui minimi +5-7% con 30 operazioni, t 1,1-1,2, positivo in tutte e due le meta': stesso segno della nostra ricerca 2004-2020, gia' seguito dal conto `minimi`.
Tenere un contratto comprato in seduta: +7,6% (t 0,4). Tenere fino al giorno dopo se in guadagno: nessun aiuto affidabile (rumore da -1,0 a +6,0, rottura da -0,9 a -1,4).
Controllo del motore su prezzi a caso: nessuna variante guadagna per errore di molto; dove c'e' un piccolo favore (stop stretti a 1 minuto riempiti al prezzo esatto) e' a favore della strategia, e perde lo stesso.
**Limite:** un anno riconosce solo uno Sharpe sopra 2. Un vantaggio vero ma normale (Sharpe 1) qui passerebbe inosservato; servono almeno 4 anni, con Sharpe 0,5 sedici.
**Dal vivo:** nessun conto nuovo. Se un giorno servisse, bastano le barre a 5 minuti di Yahoo lette dopo la chiusura, senza giri a mercato aperto: i conti sono finti e la regola si puo' ricalcolare la sera. Le barre a 1 minuto di Yahoo coprono solo pochi giorni.

| variante | operazioni | lordo | netto | t | prima / seconda meta' | meglio di ingressi a caso |
|---|---|---|---|---|---|---|
| A rumore ogni 30 x1 | 196 | 1.1 | -1.0 | -0.13 | 7.1 / -7.8 | 57% |
| A rumore ogni 30 x1.5 | 125 | 5.2 | 3.9 | 0.60 | 19.1 / -8.9 | 85% |
| A rumore ogni 15 x1 | 277 | -9.8 | -12.8 | -1.37 | -15.9 / -10.1 | 14% |
| A rumore ogni 15 x1.5 | 196 | -3.5 | -5.6 | -0.65 | -2.5 / -8.3 | 28% |
| A rumore ogni 5 x1 | 460 | 2.0 | -2.8 | -0.33 | -7.1 / 0.8 | 65% |
| A rumore ogni 5 x1.5 | 319 | 3.9 | 0.5 | 0.07 | 3.7 / -2.2 | 77% |
| A rumore ogni 1 x1 | 1089 | 0.3 | -11.2 | -1.35 | -12.5 / -10.0 | 56% |
| A rumore ogni 1 x1.5 | 765 | 1.9 | -6.1 | -0.79 | 4.0 / -14.6 | 65% |
| B rottura primi 5 barre 1 | 245 | -0.1 | -2.6 | -0.34 | -2.1 / -3.0 | 53% |
| B rottura primi 5 barre 5 | 245 | 0.8 | -1.7 | -0.21 | 1.1 / -4.0 | 53% |
| B rottura primi 15 barre 1 | 245 | 5.1 | 2.7 | 0.29 | 9.6 / -3.3 | 68% |
| B rottura primi 15 barre 5 | 245 | 9.5 | 7.1 | 0.76 | 14.8 / 0.5 | 78% |
| B rottura primi 30 barre 1 | 245 | 4.4 | 2.0 | 0.21 | 2.4 / 1.7 | 64% |
| B rottura primi 30 barre 5 | 245 | 1.5 | -0.9 | -0.10 | -2.6 / 0.6 | 57% |
| B rottura primi 60 barre 1 | 239 | 0.4 | -1.9 | -0.20 | 0.3 / -3.9 | 51% |
| B rottura primi 60 barre 5 | 234 | 2.2 | -0.1 | -0.01 | -4.4 / 3.6 | 52% |
| B prima candela 5 | 243 | 0.6 | -1.8 | -0.29 | -3.5 / -0.3 | 52% |
| B prima candela 15 | 243 | 2.6 | 0.2 | 0.02 | 3.7 / -2.8 | 64% |
| C ultima mezzora, prima mezzora | 244 | -0.5 | -2.9 | -0.69 | -5.3 / -0.9 | 44% |
| C ultima mezzora, giornata | 244 | -4.7 | -7.1 | -1.70 | -8.3 / -6.1 | 10% |
| D dalla parte del VWAP 1 | 4127 | 3.2 | -37.7 | -2.33 | -38.3 / -37.2 | 62% |
| D dalla parte del VWAP 5 | 1813 | 22.1 | 4.2 | 0.28 | 20.2 / -9.3 | 93% |
| D dalla parte del VWAP 15 | 1047 | -7.5 | -17.9 | -1.13 | -23.4 / -13.3 | 33% |
| D contro il VWAP 1 2ds | 1065 | -12.6 | -23.3 | -2.30 | -39.6 / -9.4 | 10% |
| D contro il VWAP 1 2.5ds | 451 | -4.6 | -9.1 | -1.20 | -12.5 / -6.2 | 23% |
| D contro il VWAP 5 2ds | 682 | -10.5 | -17.3 | -1.78 | -32.2 / -4.7 | 12% |
| D contro il VWAP 5 2.5ds | 209 | -7.2 | -9.2 | -1.84 | -19.7 / -0.3 | 4% |
| D contro il VWAP 15 2ds | 397 | -4.2 | -8.1 | -1.18 | -17.0 / -0.6 | 23% |
| D contro il VWAP 15 2.5ds | 91 | -1.7 | -2.6 | -0.96 | -7.4 / 1.6 | 23% |
| E scatti 5m tieni 30 solo acquisti | 912 | 5.3 | -4.3 | -0.33 | 0.8 / -8.7 | 61% |
| E scatti 5m tieni 30 due lati | 1261 | 14.5 | 1.2 | 0.09 | 15.9 / -11.2 | 92% |
| E scatti 5m tieni 60 solo acquisti | 646 | 8.3 | 1.5 | 0.11 | 8.4 / -4.3 | 72% |
| E scatti 5m tieni 60 due lati | 825 | 1.5 | -7.1 | -0.66 | 1.4 / -14.4 | 55% |
| E scatti 15m tieni 30 solo acquisti | 585 | 14.5 | 8.3 | 0.58 | 14.4 / 3.2 | 95% |
| E scatti 15m tieni 30 due lati | 956 | 8.3 | -1.8 | -0.11 | -1.4 / -2.2 | 83% |
| E scatti 15m tieni 60 solo acquisti | 448 | 12.2 | 7.5 | 0.46 | 19.7 / -2.9 | 89% |
| E scatti 15m tieni 60 due lati | 650 | 1.5 | -5.3 | -0.37 | -9.0 / -2.2 | 58% |
| E scatti 30m tieni 30 solo acquisti | 394 | 9.5 | 5.4 | 0.60 | 15.3 / -3.1 | 95% |
| E scatti 30m tieni 30 due lati | 704 | -1.2 | -8.6 | -0.97 | -14.5 / -3.6 | 42% |
| E scatti 30m tieni 60 solo acquisti | 308 | -0.8 | -4.0 | -0.44 | 3.6 / -10.5 | 40% |
| E scatti 30m tieni 60 due lati | 503 | -13.0 | -18.3 | -1.42 | -27.1 / -10.8 | 5% |
| F ritorno media 1 due lati | 2879 | 1.7 | -27.0 | -2.55 | -19.8 / -33.1 | 59% |
| F ritorno media 1 solo acquisti | 1506 | -4.0 | -19.1 | -2.26 | -15.7 / -21.9 | 25% |
| F ritorno media 5 due lati | 714 | 5.3 | -1.8 | -0.21 | 4.6 / -7.2 | 68% |
| F ritorno media 5 solo acquisti | 379 | 6.0 | 2.3 | 0.46 | 5.4 / -0.4 | 74% |
| F ritorno media 15 due lati | 346 | 14.3 | 10.9 | 1.33 | 30.8 / -6.0 | 94% |
| F ritorno media 15 solo acquisti | 180 | 13.3 | 11.6 | 1.43 | 26.0 / -0.7 | 92% |
| G gap contro 1m | 114 | 2.9 | 1.7 | 0.21 | 4.5 / -0.6 | 61% |
| G gap a favore 1m | 114 | -3.0 | -4.1 | -0.50 | -7.7 / -1.1 | 40% |
| G gap contro 15m | 112 | 9.1 | 7.9 | 0.86 | 12.1 / 4.4 | 89% |
| G gap a favore 15m | 114 | -6.4 | -7.6 | -1.02 | -10.7 / -5.0 | 24% |
| H notte sempre | 244 | 4.7 | 2.3 | 0.19 | -21.2 / 22.2 | 51% |
| H notte ultima ora giu | 31 | -2.2 | -2.5 | -0.41 | -12.5 / 6.0 | 28% |
| H notte chiude in basso | 32 | -6.5 | -6.8 | -1.14 | -16.9 / 1.7 | 6% |
| H notte ultima ora giu, fuori alle 3 | 31 | -2.7 | -3.0 | -0.47 | -14.0 / 6.2 | 22% |
| I rumore 30 con notte | 196 | 8.1 | 6.0 | 0.66 | 20.7 / -6.5 | 80% |
| I rottura 30 con notte | 245 | 1.0 | -1.4 | -0.10 | -7.2 / 3.5 | 54% |
| I rumore 30 solo acquisti | 98 | 0.7 | -0.3 | -0.06 | 2.6 / -2.8 | 53% |
| J compressione 5 | 56 | 0.4 | -0.2 | -0.08 | 0.4 / -0.8 | 53% |
| J compressione 15 | 18 | -0.8 | -1.0 | -0.52 | 0.0 / -1.8 | 30% |
| K notizia 8:30 a favore fino alle 9:30 | 19 | -2.4 | -2.7 | -1.51 | -5.0 / -0.7 | 2% |
| K notizia 8:30 a favore fino alle 12 | 19 | -9.8 | -10.0 | -2.03 | -16.3 / -4.6 | 0% |
| K notizia 8:30 contro fino alle 9:30 | 19 | 2.4 | 2.2 | 1.31 | 4.5 / 0.3 | 98% |
| K notizia 8:30 contro fino alle 12 | 19 | 9.8 | 9.6 | 1.96 | 15.9 / 4.3 | 100% |
