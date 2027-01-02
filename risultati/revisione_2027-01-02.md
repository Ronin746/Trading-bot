# Revisione del 2027-01-02

Configurazione in uso: 1. elenco dei titoli rinnovato: 0 nuovi

## Conto simulato

2 sedute, -0.52% contro SPY -1.75%. Percentile 16 di quello che lo storico faceva aspettare (90% dei casi tra -1.1% e 1.1%). Chiuse 0, costi 11.81 $.
Risultato chiuso per parte, in dollari: regime -58.
Prove fatte in tutto, giri di ricerca compresi: 8486. Soglia della prima porta: t 3.39.

## Conti ombra

- osservata_261229_2209: 2 sedute su 60, -0.95%.

## Idee provate oggi (5)

- quote.regime = 0.35, quote.trend = 0.35, quote.rimbalzi_etf = 0.1: **scartata**, vantaggio non distinguibile dal caso (t -0.45, soglia 3.39); non regge in tutti e due i periodi. (piu' fonti indipendenti con parti di rischio simili: nelle prove tra sistemi il rischio diviso in parti uguali batte ogni scelta dei migliori)
- regime.amp_media = 100: **scartata**, vantaggio non distinguibile dal caso (t 0.43, soglia 3.39); non regge in tutti e due i periodi. (ampiezza misurata su una media piu' lenta: meno cambi e meno costi)
- quote.rimbalzi = 0.1, quote.regime = 0.45, quote.trend = 0.45: **scartata**, vantaggio non distinguibile dal caso (t -0.03, soglia 3.39); non regge in tutti e due i periodi. (i rimbalzi su azioni sono la parte piu' gonfiata dai titoli spariti: provarne meta')
- trend.paniere = ['SPY', 'QQQ', 'IWM', 'EFA', 'EEM', 'VNQ', 'TLT', 'IEF', 'LQD', 'TIP', 'GLD', 'DBC', 'UUP']: **scartata**, vantaggio non distinguibile dal caso (t 0.10, soglia 3.39); non regge in tutti e due i periodi. (via HYG, che si muove come le azioni, e SLV e USO, che perdono nel rinnovo dei contratti o doppiano l'oro e le materie prime)
- rimbalzi.max_giorni = 7: **scartata**, vantaggio non distinguibile dal caso (t -0.14, soglia 3.39); non regge in tutti e due i periodi. (l'effetto dei ribassi rapidi si esaurisce in pochi giorni: liberare prima il posto)

## La configurazione in uso sullo storico

- 2004-2020: {"annuo": 7.4, "vol": 7.43, "sharpe": 0.83, "perdita_max": -9.75, "totale": 236.45, "beta": 0.25, "alfa": 3.76, "t_alfa": 2.73}
- dal 2021: {"annuo": 7.91, "vol": 9.09, "sharpe": 0.52, "perdita_max": -13.08, "totale": 57.63, "beta": 0.41, "alfa": 0.38, "t_alfa": 0.16}
- SPY dal 2021: {"annuo": 13.18, "vol": 16.91, "sharpe": 0.62, "perdita_max": -24.5, "totale": 109.58}

In tutto: 47 idee provate, 47 scartate, 0 adottate, dati dal 2021 aperti 19 volte.
