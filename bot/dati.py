"""Prezzi da Yahoo (yfinance, daily, auto_adjust=False), piu'
dividendi e frazionamenti. Le sedute che Yahoo toglie si rifanno dalle barre a 60 minuti."""
import json, logging, time
from datetime import date, timedelta
from pathlib import Path
import numpy as np, pandas as pd
from nucleo import Dati, PANIERE, CONTESTO
import calendario as K
CASA = Path(__file__).resolve().parent.parent
logging.getLogger("yfinance").setLevel(logging.CRITICAL)
CAMPI = ["Open", "High", "Low", "Close", "Adj Close", "Volume"]
ETF_ALTRI = ["DIA", "MDY", "EWJ", "EWG", "EWU", "EWZ", "EWY", "EWT", "EWA", "EWC", "XLK", "XLF", "XLE", "XLV", "XLI", "XLP", "XLY", "XLU", "XLB", "SMH", "IBB", "IYT"]


class DatiNonPronti(RuntimeError): pass


def universo() -> dict: return json.loads((CASA / "dati/universo.json").read_text())


def scarica(sim, inizio, fine: date, blocco=100, pausa=1.0, dettagli=print):
    """DataFrame per campo (date x titoli), piu' 'Dividends' e 'Stock Splits'."""
    import yfinance as yf
    sim = list(dict.fromkeys(sim)); pezzi = []; vuoti = []
    for i in range(0, len(sim), blocco):
        ch = sim[i:i + blocco]; x = None
        for prova in range(4):
            try:
                x = yf.download(ch, start=inizio, end=(fine + timedelta(1)).isoformat(), interval="1d", auto_adjust=False, actions=True,
                                group_by="column", threads=8, progress=False)
                ok = int(x["Close"].notna().any().sum()) if len(x) else 0
                if ok >= .7 * len(ch): break
                dettagli(f"Yahoo: {ok} titoli su {len(ch)}, riprovo")
            except Exception as e:                      # rete o limite di Yahoo
                dettagli(f"Yahoo: {type(e).__name__}, riprovo")
            time.sleep(15 * (prova + 1))
        if x is not None and len(x):
            x.index = pd.DatetimeIndex(x.index.date); pezzi.append(x)
        time.sleep(pausa)
    if not pezzi: raise DatiNonPronti("Yahoo non risponde")
    x = pd.concat(pezzi, axis=1); x = x.loc[:, ~x.columns.duplicated()]
    out = {}
    for c in CAMPI + ["Dividends", "Stock Splits"]:
        out[c] = (x[c] if c in x.columns.get_level_values(0) else pd.DataFrame(index=x.index)).reindex(columns=sim)
    return out


def rifai_seduta(x, g: date, dettagli=print):
    """Le barre daily mancanti della seduta g, dalle 60 minuti (RTH). Volume senza aste, quindi un po' piu' basso."""
    import yfinance as yf
    t = pd.Timestamp(g)
    if t not in x["Close"].index:
        for c in x: x[c] = x[c].reindex(x[c].index.union([t]))
    ieri = x["Close"].index[x["Close"].index.get_loc(t) - 1]
    manca = [s for s in x["Close"].columns if pd.isna(x["Close"].at[t, s]) and pd.notna(x["Close"].at[ieri, s]) and not s.startswith("^")]
    if not manca: return 0
    fatti = 0
    for i in range(0, len(manca), 100):
        ch = manca[i:i + 100]
        try: h = yf.download(ch, start=g.isoformat(), end=(g + timedelta(1)).isoformat(), interval="60m", auto_adjust=False, prepost=False, group_by="ticker", progress=False)
        except Exception: continue
        for s in ch:
            try: b = h[s].dropna(subset=["Close"])
            except KeyError: continue
            if len(b) < (4 if K.chiusura(g).hour == 13 else 6): continue
            f = x["Adj Close"].at[ieri, s] / x["Close"].at[ieri, s]
            for c, v in (("Open", b.Open.iloc[0]), ("High", b.High.max()), ("Low", b.Low.min()), ("Close", b.Close.iloc[-1]), ("Adj Close", b.Close.iloc[-1] * f), ("Volume", b.Volume.sum())):
                x[c].at[t, s] = float(v)
            fatti += 1
    dettagli(f"seduta {g}: {len(manca)} barre mancanti, rifatte {fatti} dalle 60 minuti"); return fatti


def in_matrici(x, fine: date, minimo_sedute=0) -> Dati:
    cal = x["Close"]["SPY"].dropna().index; cal = cal[cal <= pd.Timestamp(fine)]
    x = {c: v.reindex(cal) for c, v in x.items()}
    tieni = [s for s in x["Close"].columns if x["Close"][s].notna().sum() > minimo_sedute]
    etf = [s in set(PANIERE + ETF_ALTRI) for s in tieni]
    d = Dati(cal.values, tieni, etf, *[x[c][tieni].to_numpy(float) for c in CAMPI])
    d.div = np.nan_to_num(x["Dividends"][tieni].to_numpy(float)); d.fraz = np.nan_to_num(x["Stock Splits"][tieni].to_numpy(float))
    g = np.where(d.fraz > 0, d.fraz, 1.0); d.dopo = np.vstack([np.cumprod(g[::-1], 0)[::-1][1:], np.ones((1, d.N))])   # frazionamenti dopo ogni giorno
    return d


def giornalieri(fine: date, extra=(), dettagli=print) -> Dati:
    """I dati per decidere alla chiusura di `fine`: circa due anni, i titoli piu' scambiati, gli ETF e il contesto."""
    sim = PANIERE + CONTESTO + universo()["giornaliero"]
    x = scarica(sim + [s for s in extra if s not in sim], (fine - timedelta(800)).isoformat(), fine, dettagli=dettagli)
    # le ultime sedute devono esserci: la barra di oggi e quelle che Yahoo a volte toglie
    att = []; g = fine
    while len(att) < 10:
        if K.seduta(g): att.append(g)
        g -= timedelta(1)
    vivi = x["Close"].iloc[-60:].notna().any()
    for g in sorted(att):
        t = pd.Timestamp(g); c = x["Close"].loc[t] if t in x["Close"].index else pd.Series(np.nan, x["Close"].columns)
        if c[vivi].isna().mean() > .02 or c.reindex(PANIERE).isna().any(): rifai_seduta(x, g, dettagli)
        c = x["Close"].loc[t]
        if c.reindex(PANIERE).isna().any() or c[vivi].isna().mean() > .05:
            raise DatiNonPronti(f"seduta {g}: mancano {int(c[vivi].isna().sum())} titoli su {int(vivi.sum())}")
    return in_matrici(x, fine, 30)
