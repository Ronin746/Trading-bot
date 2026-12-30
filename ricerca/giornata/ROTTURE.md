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
