# Revisione del 2026-12-29

Configurazione in uso: 1. 

## Conto simulato

Nessuna seduta ancora registrata.

## Conti ombra

Nessuno aperto.

## Idee provate oggi (41)

- rimbalzi.peso = rischio: **scartata**, vantaggio non distinguibile dal caso (t -0.14); non regge in tutti e due i periodi. (i titoli piu' mossi ricevono una posizione piu' piccola)
- quote.rimbalzi_etf = 0.2: **scartata**, vantaggio non distinguibile dal caso (t -0.50); non regge in tutti e due i periodi. (rimbalzi su ETF: niente titoli spariti dal listino, quindi storico piu' pulito)
- regime.voti = ['prezzo', 'ampiezza', 'vix', 'credito', 'piccole']: **scartata**, vantaggio non distinguibile dal caso (t 0.56); non regge in tutti e due i periodi. (forza delle piccole societa')
- quote.momentum = 0.1: **scartata**, vantaggio non distinguibile dal caso (t 0.62). (momentum come quarta parte)
- quote.rotture = 0.1: **scartata**, vantaggio non distinguibile dal caso (t 0.38); non regge in tutti e due i periodi. (rotture dei massimi con stop che segue)
- quote.gap = 0.1: **scartata**, vantaggio non distinguibile dal caso (t 0.40); non regge in tutti e due i periodi. (gap con volume, tenuti fino a 60 giorni)
- trend.ogni = settimana: **scartata**, vantaggio non distinguibile dal caso (t -1.10); non regge in tutti e due i periodi. (trend rifatto ogni settimana)
- regime.strumenti = {'SPY': 1.0}: **scartata**, vantaggio non distinguibile dal caso (t -1.91); non regge in tutti e due i periodi. (azioni solo SPY, senza QQQ scelto col senno di poi)
- regime.voti = ['prezzo', 'ampiezza', 'vix', 'credito', 'anno']: **scartata**, vantaggio non distinguibile dal caso (t -0.37); non regge in tutti e due i periodi. (voto in piu': SPY meglio della cassa in un anno)
- regime.voti = ['ampiezza', 'vix', 'credito']: **scartata**, vantaggio non distinguibile dal caso (t 1.34). (senza il voto sul prezzo)
- regime.voti = ['prezzo', 'vix', 'credito']: **scartata**, vantaggio non distinguibile dal caso (t -0.10); non regge in tutti e due i periodi. (senza il voto sull'ampiezza)
- regime.voti = ['prezzo', 'ampiezza', 'credito']: **scartata**, vantaggio non distinguibile dal caso (t -0.55); non regge in tutti e due i periodi. (senza il voto sul VIX)
- regime.voti = ['prezzo', 'ampiezza', 'vix']: **scartata**, vantaggio non distinguibile dal caso (t -1.79); non regge in tutti e due i periodi. (senza il voto sul credito)
- regime.media = 150: **scartata**, vantaggio non distinguibile dal caso (t 1.13). (media del prezzo piu' corta)
- regime.media = 100: **scartata**, vantaggio non distinguibile dal caso (t 0.74). (media del prezzo piu' corta)
- regime.amp_soglia = 0.6: **scartata**, vantaggio non distinguibile dal caso (t -0.11); non regge in tutti e due i periodi. (ampiezza piu' severa)
- regime.amp_soglia = 0.4: **scartata**, vantaggio non distinguibile dal caso (t -1.06); non regge in tutti e due i periodi. (ampiezza piu' larga)
- regime.vix_soglia = 0.95: **scartata**, vantaggio non distinguibile dal caso (t -0.50); non regge in tutti e due i periodi. (VIX piu' severo)
- regime.cred_media = 100: **scartata**, vantaggio non distinguibile dal caso (t -0.79); non regge in tutti e due i periodi. (media del credito piu' lunga)
- regime.strumenti = {'QQQ': 0.4, 'SPY': 0.4, 'IWM': 0.2}: **scartata**, vantaggio non distinguibile dal caso (t -1.60); non regge in tutti e due i periodi. (aggiunge le piccole societa')
- regime.strumenti = {'QQQ': 1.0}: **scartata**, vantaggio non distinguibile dal caso (t 1.15). (tutto su QQQ)
- trend.vol = 0.3: **scartata**, vantaggio non distinguibile dal caso (t -0.33); non regge in tutti e due i periodi. (trend con piu' rischio per strumento)
- trend.vol = 0.12: **scartata**, vantaggio non distinguibile dal caso (t -1.46); non regge in tutti e due i periodi. (trend con meno rischio per strumento)
- trend.tetto = 0.2: **scartata**, vantaggio non distinguibile dal caso (t -0.40); non regge in tutti e due i periodi. (tetto per strumento piu' basso)
- trend.lenta = 150: **scartata**, vantaggio non distinguibile dal caso (t 0.71). (trend piu' veloce)
- trend.lenta = 100, trend.veloce = 20: **scartata**, vantaggio non distinguibile dal caso (t -1.12); non regge in tutti e due i periodi. (trend piu' veloce)
- trend.veloce = 100: **scartata**, vantaggio non distinguibile dal caso (t 0.56); non regge in tutti e due i periodi. (trend piu' lento)
- trend.paniere = ['SPY', 'EFA', 'EEM', 'VNQ', 'TLT', 'IEF', 'LQD', 'GLD', 'DBC', 'UUP']: **scartata**, vantaggio non distinguibile dal caso (t 1.18). (paniere senza doppioni americani)
- trend.paniere = ['SPY', 'QQQ', 'IWM', 'EFA', 'EEM', 'VNQ', 'TLT', 'IEF', 'LQD', 'HYG', 'TIP', 'GLD', 'SLV', 'DBC', 'USO', 'UUP', 'XLK', 'XLF', 'XLE', 'XLV', 'XLI', 'XLP', 'XLY', 'XLU', 'XLB']: **scartata**, vantaggio non distinguibile dal caso (t -0.82); non regge in tutti e due i periodi. (paniere con i settori)
- rimbalzi.top = 100: **scartata**, vantaggio non distinguibile dal caso (t -1.05); non regge in tutti e due i periodi. (rimbalzi solo sui 100 piu' scambiati)
- rimbalzi.top = 350: **scartata**, vantaggio non distinguibile dal caso (t 0.34). (rimbalzi sui 350 piu' scambiati)
- rimbalzi.soglia = 5.0: **scartata**, vantaggio non distinguibile dal caso (t -0.67); non regge in tutti e due i periodi. (calo meno estremo)
- rimbalzi.uscita = 5: **scartata**, non regge in tutti e due i periodi. (uscita piu' veloce)
- rimbalzi.max_pos = 20: **scartata**, vantaggio non distinguibile dal caso (t -1.15); non regge in tutti e due i periodi. (piu' posizioni, piu' piccole)
- rimbalzi.max_giorni = 5: **scartata**, vantaggio non distinguibile dal caso (t 0.37); non regge in tutti e due i periodi. (si esce prima)
- rimbalzi.filtro = False: **scartata**, vantaggio non distinguibile dal caso (t 0.30); non regge in tutti e due i periodi. (rimbalzi anche quando SPY e' debole)
- rimbalzi.media = 100: **scartata**, vantaggio non distinguibile dal caso (t -0.53); non regge in tutti e due i periodi. (trend piu' corto per i rimbalzi)
- quote.trend = 0.5, quote.regime = 0.3: **scartata**, vantaggio non distinguibile dal caso (t 0.46); non regge in tutti e due i periodi. (piu' trend, meno regime)
- quote.regime = 0.5, quote.trend = 0.3: **scartata**, vantaggio non distinguibile dal caso (t -0.84); non regge in tutti e due i periodi. (piu' regime)
- quote.rimbalzi = 0.0, quote.trend = 0.5, quote.regime = 0.5: **scartata**, vantaggio non distinguibile dal caso (t -0.08); non regge in tutti e due i periodi. (senza rimbalzi)
- quote.rimbalzi = 0.0, quote.rimbalzi_etf = 0.2: **scartata**, vantaggio non distinguibile dal caso (t -0.35); non regge in tutti e due i periodi. (rimbalzi ETF al posto di quelli su azioni)

## La configurazione in uso sullo storico

- 2004-2020: {"annuo": 7.33, "vol": 7.42, "sharpe": 0.82, "perdita_max": -9.85, "totale": 232.39, "beta": 0.25, "alfa": 3.69, "t_alfa": 2.68}
- dal 2021: {"annuo": 7.5, "vol": 9.16, "sharpe": 0.48, "perdita_max": -13.21, "totale": 53.97, "beta": 0.41, "alfa": -0.16, "t_alfa": -0.07}
- SPY dal 2021: {"annuo": 13.6, "vol": 16.92, "sharpe": 0.64, "perdita_max": -24.5, "totale": 113.97}

In tutto: 41 idee provate, 41 scartate, 0 adottate, dati dal 2021 aperti 1 volte.
