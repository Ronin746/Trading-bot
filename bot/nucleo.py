"""Regole del bot, uguali per lo storico e per le operazioni simulate di ogni giorno.

Tre parti, ognuna con la sua quota di capitale:
  regime     azioni USA (QQQ e SPY): quanto stare investiti lo decidono quattro voti (prezzo, ampiezza, VIX, credito)
  trend      16 ETF di azioni, obbligazioni, oro, materie prime, dollaro: si tiene solo chi sale, pesi inversi alla volatilita'
  rimbalzi   azioni molto liquide in trend rialzista dopo un calo breve ed estremo (RSI a 2 giorni)
In piu', parti spente (quota 0) che il ciclo di miglioramento puo' provare: momentum, rotture, gap.

I segnali usano solo dati fino alla chiusura del giorno t; gli ordini si eseguono all'apertura di t+1.
"""
from __future__ import annotations
import copy, json, math
import numpy as np, pandas as pd
try:
    from numba import njit
except ImportError:                       # senza numba funziona lo stesso, piu' lento
    def njit(*a, **k):
        return a[0] if a and callable(a[0]) else (lambda f: f)

PANIERE = ["SPY", "QQQ", "IWM", "EFA", "EEM", "VNQ", "TLT", "IEF", "LQD", "HYG", "TIP", "GLD", "SLV", "DBC", "USO", "UUP"]
CONTESTO = ["^VIX", "^VIX3M", "^IRX", "^TNX"]
BASE = {
    "versione": 1,
    "quote": {"regime": 0.40, "trend": 0.40, "rimbalzi": 0.20, "momentum": 0.0, "rotture": 0.0, "gap": 0.0, "rimbalzi_etf": 0.0},
    "regime": {"strumenti": {"QQQ": 0.5, "SPY": 0.5}, "voti": ["prezzo", "ampiezza", "vix", "credito"], "media": 200,
               "amp_soglia": 0.5, "amp_media": 50, "vix_soglia": 1.0, "cred_media": 50},
    "trend": {"paniere": PANIERE, "lenta": 200, "veloce": 50, "vol": 0.20, "tetto": 0.35, "ogni": "mese"},
    "rimbalzi": {"top": 200, "soglia": 2.0, "uscita": 10, "max_pos": 10, "max_giorni": 10, "media": 200, "filtro": True, "peso": "uguale"},
    "rimbalzi_etf": {"soglia": 10.0, "uscita": 5, "max_pos": 4, "max_giorni": 10, "media": 200, "peso": "uguale"},
    "momentum": {"top": 500, "n": 20, "da": 126, "salta": 21, "filtro": True},
    "rotture": {"top": 500, "massimo": 55, "volume": 1.5, "atr": 8.0, "max_pos": 20, "filtro": True},
    "gap": {"top": 500, "gap": 0.06, "volume": 3.0, "max_pos": 20, "max_giorni": 60, "filtro": False},
    "cassa": {"attiva": False, "titolo": "IEF", "pendenza": 0.5},
    "costi": {"etf": 0.0003, "azioni": 0.0010},
}


# ------------------------------------------------------------------ dati in matrici
class Dati:
    """Matrici giorni x titoli. O H L C rettificati (dividendi e frazionamenti), DV = dollari scambiati (mediana 50 sedute)."""
    def __init__(s, date, sim, etf, O, H, L, C, A, V):
        s.date = np.asarray(date, "datetime64[D]"); s.sim = [str(x) for x in sim]; s.etf = np.asarray(etf, bool)
        s.ix = {x: i for i, x in enumerate(s.sim)}
        C = np.asarray(C, float); f = np.asarray(A, float) / C
        s.fatt = f; s.grezzo = C
        O, H, L, A = [np.array(x, float) for x in (np.asarray(O) * f, np.asarray(H) * f, np.asarray(L) * f, A)]
        male = ~((O > 0) & (H > 0) & (L > 0) & (A > 0))
        for X in (O, H, L, A): X[male] = np.nan
        H = np.fmax(H, np.fmax(O, A)); L = np.fmin(L, np.fmin(O, A))
        r = np.vstack([np.full((1, A.shape[1]), np.nan), A[1:] / A[:-1]]); dopo = np.vstack([r[1:], np.full((1, A.shape[1]), np.nan)])
        falsi = ((r > 3) & (dopo < .4)) | ((r < .33) & (dopo > 2.5))          # prezzo assurdo che rientra il giorno dopo
        for X in (O, H, L, A): X[falsi] = np.nan
        s.O, s.H, s.L, s.C, s.V = O, H, L, A, np.asarray(V, float)
        s.T, s.N = s.C.shape
        s.DV = _med(s.grezzo * s.V, 50)
        q = np.where(~s.etf & ~np.array([x.startswith("^") for x in s.sim]), s.DV, np.nan)
        s.rango = pd.DataFrame(-q).rank(axis=1).to_numpy()
        s.prima = np.vstack([np.full((1, s.N), np.nan), s.C[:-1]])
        irx = pd.Series(s.grezzo[:, s.ix["^IRX"]]).ffill().bfill().clip(lower=0).to_numpy() / 100
        s.tasso = np.r_[0, irx[:-1]] / 252                                     # interesse della cassa: T-bill a 13 settimane
        s._m = {}

    def med(s, n):   return s._memo(("med", n), lambda: _media(s.C, n))
    def vol(s, n):   return s._memo(("vol", n), lambda: pd.DataFrame(s.C / s.prima - 1).rolling(n, min_periods=int(n * .8)).std().to_numpy())
    def atr(s):      return s._memo("atr", lambda: _media(np.fmax(s.H, s.prima) - np.fmin(s.L, s.prima), 20) / s.C)
    def rsi2(s):     return s._memo("rsi2", lambda: _rsi(s.C, 2))
    def rv(s):       return s._memo("rv", lambda: s.V / _media(s.V, 50))
    def _memo(s, k, f):
        if k not in s._m: s._m[k] = f()
        return s._m[k]


def _media(X, n): return pd.DataFrame(X).rolling(n, min_periods=max(2, int(n * .8))).mean().to_numpy()
def _med(X, n):   return pd.DataFrame(X).rolling(n, min_periods=int(n * .8)).median().to_numpy()
def _sposta(X, k):
    Y = np.full_like(X, np.nan); Y[k:] = X[:-k]; return Y
def _rsi(C, n):
    d = pd.DataFrame(C).diff(); u = d.clip(lower=0).ewm(alpha=1 / n, adjust=False, min_periods=n).mean()
    g = (-d.clip(upper=0)).ewm(alpha=1 / n, adjust=False, min_periods=n).mean()
    return (100 - 100 / (1 + u / g.replace(0, 1e-12))).to_numpy()


# ------------------------------------------------------------------ segnali
def spy_sopra(d: Dati, n=200):
    i = d.ix["SPY"]; return d.C[:, i] > d.med(n)[:, i]


def voti(d: Dati, p: dict) -> dict[str, np.ndarray]:
    """I voti del regime: 1 investiti, 0 fuori, nan se il dato non c'era ancora."""
    out = {}
    q = [d.ix[k] for k in p["strumenti"]]
    if "prezzo" in p["voti"]:
        m = d.med(p["media"])[:, q]; out["prezzo"] = np.where(np.isfinite(m), d.C[:, q] > m, np.nan).mean(1)
    if "ampiezza" in p["voti"]:
        m = d.med(p["amp_media"]); u = (d.rango <= 500) & np.isfinite(m) & np.isfinite(d.C)
        a = ((d.C > m) & u).sum(1) / np.maximum(u.sum(1), 1); a = pd.Series(np.where(u.sum(1) > 50, a, np.nan)).ewm(span=5).mean().to_numpy()
        out["ampiezza"] = np.where(np.isfinite(a), a > p["amp_soglia"], np.nan)
    if "vix" in p["voti"]:
        v = pd.DataFrame(d.C[:, [d.ix["^VIX"], d.ix["^VIX3M"]]]).ffill().ewm(span=3, adjust=False, min_periods=3).mean().to_numpy()
        x = v[:, 0] / v[:, 1]; out["vix"] = np.where(np.isfinite(x), x < p["vix_soglia"], np.nan)
    if "credito" in p["voti"]:
        x = pd.Series(d.C[:, d.ix["HYG"]] / d.C[:, d.ix["IEF"]]); m = x.rolling(p["cred_media"]).mean()
        out["credito"] = np.where(np.isfinite(m), x > m, np.nan)
    if "piccole" in p["voti"]:                 # forza delle piccole capitalizzazioni
        x = pd.Series(d.C[:, d.ix["IWM"]] / d.C[:, d.ix["SPY"]]); m = x.rolling(50).mean(); out["piccole"] = np.where(np.isfinite(m), x > m, np.nan)
    if "anno" in p["voti"]:                    # SPY meglio della cassa negli ultimi 12 mesi
        c = d.C[:, d.ix["SPY"]]; a = c / _sposta(c[:, None], 252)[:, 0] - 1; k = pd.Series(d.tasso).rolling(252).sum().to_numpy(); out["anno"] = np.where(np.isfinite(a), a > np.nan_to_num(k), np.nan)
    return out


def inizio_settimana(d: Dati):
    w = (d.date.astype("datetime64[D]").astype(int) + 3) // 7; fine = np.r_[w[1:] != w[:-1], False]
    from calendario import prossima_seduta
    u = d.date[-1].astype(object); fine[-1] = prossima_seduta(u).isocalendar()[1] != u.isocalendar()[1]
    return fine


def inizio_mese(d: Dati):
    """Vero all'ultima seduta del mese: l'ordine parte alla prima apertura del mese nuovo. L'ultima riga (oggi) la decide il calendario."""
    m = d.date.astype("datetime64[M]"); fine = np.r_[m[1:] != m[:-1], False]
    from calendario import prossima_seduta
    u = d.date[-1].astype(object); fine[-1] = prossima_seduta(u).month != u.month
    return fine


def _media_voti(v):
    x = np.stack(list(v.values())); k = np.isfinite(x).sum(0); return np.where(k > 0, np.nansum(x, 0) / np.maximum(k, 1), np.nan)


def pesi_regime(d, p):
    v = np.nan_to_num(_media_voti(voti(d, p))); W = np.zeros((d.T, d.N))
    for k, q in p["strumenti"].items(): W[:, d.ix[k]] = np.nan_to_num(v) * q
    s = W.sum(1); return W, np.r_[True, np.abs(np.diff(s)) > 1e-9] | inizio_mese(d)


def pesi_trend(d, p):
    M = np.zeros(d.N, bool); M[[d.ix[k] for k in p["paniere"]]] = True
    ok = M & np.isfinite(d.vol(60)) & np.isfinite(d.med(p["lenta"]))
    v = np.fmax(d.vol(60), d.vol(20)) * 252 ** .5
    W = np.where(ok & (d.C > d.med(p["lenta"])) & (d.med(p["veloce"]) > d.med(p["lenta"])), p["vol"] / v, 0.0)
    W = np.nan_to_num(W) / np.maximum(ok.sum(1, keepdims=True), 1)
    W = np.minimum(W, p["tetto"]); return W / np.maximum(W.sum(1, keepdims=True), 1), inizio_mese(d) if p["ogni"] == "mese" else inizio_settimana(d)


def pesi_momentum(d, p):
    m = _sposta(d.C, p["salta"]) / _sposta(d.C, p["da"]) - 1; m = np.where(d.rango <= p["top"], m, np.nan)
    r = pd.DataFrame(-m).rank(axis=1).to_numpy(); S = (r <= p["n"]) & (m > 0)
    W = np.nan_to_num(S / d.vol(60)); W = W / np.maximum(W.sum(1, keepdims=True), 1e-9) * S.sum(1, keepdims=True) / p["n"]
    rb = inizio_mese(d)
    if p["filtro"]: g = spy_sopra(d); W = W * g[:, None]; rb = rb | np.r_[False, g[1:] != g[:-1]]
    return W, rb


def segnali_rimbalzi(d, p):
    s = (d.rango <= p["top"]) & (d.C > d.med(p["media"])) & (d.rsi2() < p["soglia"])
    if p["filtro"]: s = s & spy_sopra(d)[:, None]
    return np.where(s, -d.rsi2() + d.vol(60), np.nan), d.C > d.med(p["uscita"]), None, None, p["max_giorni"]


def segnali_rimbalzi_etf(d, p):
    s = d.etf[None, :] & (d.DV > 1e7) & (d.C > d.med(p["media"])) & (d.rsi2() < p["soglia"])
    return np.where(s, -d.rsi2(), np.nan), d.C > d.med(p["uscita"]), None, None, p["max_giorni"]


def taglie(d, p):
    """Quota della parte per ogni posizione: uguale per tutte, oppure piu' piccola per i titoli piu' mossi (2% al giorno = taglia piena)."""
    if p.get("peso", "uguale") == "uguale": return np.full((d.T, d.N), 1.0 / p["max_pos"])
    return np.nan_to_num(np.fmin(0.02 / d.vol(60), 1.0)) / p["max_pos"]


def segnali_rotture(d, p):
    mx = pd.DataFrame(d.C).rolling(p["massimo"]).max().to_numpy()
    s = (d.rango <= p["top"]) & (d.C >= mx) & (d.C > d.med(50)) & (d.med(50) > d.med(200)) & (d.rv() > p["volume"])
    if p["filtro"]: s = s & spy_sopra(d)[:, None]
    return np.where(s, (d.C / _sposta(d.C, 126) - 1) / d.vol(60), np.nan), None, np.fmin(3 * d.atr(), .25), np.fmin(p["atr"] * d.atr(), .4), 9999


def segnali_gap(d, p):
    g = d.O / d.prima - 1; pos = (d.C - d.L) / (d.H - d.L + 1e-12)
    s = (d.rango <= p["top"]) & (g > p["gap"]) & (d.rv() > p["volume"]) & (pos > .5) & (d.C >= d.O) & (d.C > d.med(200))
    if p["filtro"]: s = s & spy_sopra(d)[:, None]
    return np.where(s, d.rv(), np.nan), None, np.fmin(2.5 * d.atr(), .2), None, p["max_giorni"]


def pesi_cassa(d, cfg):
    """La cassa che le altre parti lasciano ferma va in Treasury a 7-10 anni, se la curva e' in salita (10 anni meno 3 mesi oltre `pendenza`).
    La quota delle parti a eventi resta sempre libera, cosi' i loro acquisti non mancano mai di soldi."""
    p = cfg["cassa"]; usati = np.zeros(d.T)
    for n, q in cfg["quote"].items():
        if q > 0:
            if n in PESI: W, rb = PESI[n](d, cfg[n]); usati += q * pd.DataFrame(np.where(rb[:, None], W, np.nan)).ffill().fillna(0).to_numpy().sum(1)
            else: usati += q
    if "^TNX" not in d.ix: return np.zeros((d.T, d.N)), np.zeros(d.T, bool)
    x = pd.DataFrame(d.C[:, [d.ix["^TNX"], d.ix["^IRX"]]]).ffill().to_numpy(); si = x[:, 0] - x[:, 1] > p["pendenza"]
    W = np.zeros((d.T, d.N)); W[:, d.ix[p["titolo"]]] = np.clip(1 - usati, 0, 1) * si; return W, inizio_settimana(d) | inizio_mese(d)


PESI = {"regime": pesi_regime, "trend": pesi_trend, "momentum": pesi_momentum}
EVENTI = {"rimbalzi": segnali_rimbalzi, "rotture": segnali_rotture, "gap": segnali_gap, "rimbalzi_etf": segnali_rimbalzi_etf}


# ------------------------------------------------------------------ simulazione veloce di una parte (per la ricerca)
@njit(cache=False)
def _ribilancia(O, C, W, rb, costo, t0, tasso):
    T, N = C.shape; eq = np.ones(T); q = np.zeros(N); up = np.zeros(N); cassa = 1.0; giro = 0.0; E = 1.0
    for t in range(t0, T):
        cassa += max(cassa, 0.0) * tasso[t]
        if t > t0 and rb[t - 1]:
            E = cassa
            for i in range(N):
                if q[i] != 0: E += q[i] * (O[t, i] if np.isfinite(O[t, i]) else up[i])
            for i in range(N):
                w = W[t - 1, i]
                if q[i] == 0 and not (w > 0): continue
                p = O[t, i]
                if not np.isfinite(p):
                    if q[i] != 0 and not (w > 0): cassa += q[i] * up[i]; q[i] = 0
                    continue
                v = (w * E / p if w > 0 else 0.0) - q[i]
                if abs(v) * p < 0.005 * E and w > 0: continue
                cassa -= v * p + abs(v) * p * costo[i]; giro += abs(v) * p / E; q[i] += v; up[i] = p
        E = cassa
        for i in range(N):
            if q[i] != 0:
                if np.isfinite(C[t, i]): up[i] = C[t, i]
                E += q[i] * up[i]
        eq[t] = E
    return eq, giro


@njit(cache=False)
def _eventi(O, H, L, C, punti, w0, uscita, stop, scia, mg, mp, costo, t0, tasso):
    T, N = C.shape; eq = np.ones(T); cassa = 1.0; E = 1.0; giro = 0.0
    pi = -np.ones(mp, np.int64); q = np.zeros(mp); pe = np.zeros(mp); st = np.zeros(mp); mx = np.zeros(mp); te = np.zeros(mp, np.int64); up = np.zeros(mp); xq = np.zeros(mp, np.bool_)
    op = []
    for t in range(t0, T):
        cassa += max(cassa, 0.0) * tasso[t]
        for k in range(mp):
            i = pi[k]
            if i >= 0 and xq[k] and np.isfinite(O[t, i]):
                f = O[t, i] * (1 - costo); cassa += q[k] * f; giro += q[k] * f / E
                op.append((float(i), float(te[k]), float(t), f / pe[k] - 1)); pi[k] = -1; xq[k] = False
        if t > t0:
            liberi = 0
            for k in range(mp): liberi += pi[k] < 0
            if liberi > 0:
                idx = np.where(np.isfinite(punti[t - 1]))[0]
                if len(idx):
                    idx = idx[np.argsort(-punti[t - 1][idx])]
                    for i in idx:
                        if liberi == 0: break
                        gia = False
                        for k in range(mp): gia = gia or pi[k] == i
                        if gia or not np.isfinite(O[t, i]): continue
                        w = min(w0[t - 1, i], max(cassa, 0.0) / E)
                        if w < 0.2 * w0[t - 1, i] or w <= 0: break
                        k = 0
                        while pi[k] >= 0: k += 1
                        f = O[t, i] * (1 + costo); q[k] = w * E / f; cassa -= w * E; giro += w
                        pi[k] = i; pe[k] = f; te[k] = t; up[k] = O[t, i]; mx[k] = O[t, i]; xq[k] = False
                        st[k] = f * (1 - stop[t - 1, i]) if np.isfinite(stop[t - 1, i]) else 0.0; liberi -= 1
        for k in range(mp):
            i = pi[k]
            if i < 0: continue
            if not np.isfinite(C[t, i]):
                if t - te[k] > 5 and not np.isfinite(C[t - 1, i]) and not np.isfinite(C[t - 4, i]):
                    f = up[k] * (1 - costo); cassa += q[k] * f; op.append((float(i), float(te[k]), float(t), f / pe[k] - 1)); pi[k] = -1
                continue
            if L[t, i] <= st[k]:
                f = (min(O[t, i], st[k]) if te[k] < t else st[k]) * (1 - costo); cassa += q[k] * f; giro += q[k] * f / E
                op.append((float(i), float(te[k]), float(t), f / pe[k] - 1)); pi[k] = -1; continue
            up[k] = C[t, i]; mx[k] = max(mx[k], C[t, i])
            if np.isfinite(scia[t, i]): st[k] = max(st[k], mx[k] * (1 - scia[t, i]))
            if uscita[t, i] or t - te[k] + 1 >= mg: xq[k] = True
        E = cassa
        for k in range(mp):
            if pi[k] >= 0: E += q[k] * up[k]
        eq[t] = E
    return eq, giro, op


def parte(d: Dati, cfg: dict, nome: str, t0: int, molt_costi=1.0):
    """(rendimenti giornalieri, giro d'affari annuo, operazioni) di una parte usata da sola con tutto il suo capitale."""
    if nome == "cassa":
        W, rb = pesi_cassa(d, cfg); c = np.where(d.etf, cfg["costi"]["etf"], cfg["costi"]["azioni"]) * molt_costi
        eq, giro = _ribilancia(d.O, d.C, W, rb, c, t0, d.tasso); return np.r_[0, eq[1:] / eq[:-1] - 1], giro / ((d.T - t0) / 252), None
    p = cfg[nome]; c = np.where(d.etf, cfg["costi"]["etf"], cfg["costi"]["azioni"]) * molt_costi; op = None
    if nome in PESI:
        W, rb = PESI[nome](d, p); eq, giro = _ribilancia(d.O, d.C, W, rb, c, t0, d.tasso)
    else:
        punti, usc, stop, scia, mg = EVENTI[nome](d, p); nn = np.full((d.T, d.N), np.nan)
        eq, giro, op = _eventi(d.O, d.H, d.L, d.C, punti, taglie(d, p), np.zeros((d.T, d.N), bool) if usc is None else usc, nn if stop is None else stop,
                               nn if scia is None else scia, mg, p["max_pos"], cfg["costi"]["etf" if nome == "rimbalzi_etf" else "azioni"] * molt_costi, t0, d.tasso)
    return np.r_[0, eq[1:] / eq[:-1] - 1], giro / ((d.T - t0) / 252), op


def insieme(d: Dati, cfg: dict, t0: int, molt_costi=1.0, memo: dict | None = None):
    """Rendimenti del bot intero: le parti pesate con le quote; il resto e' cassa al tasso dei T-bill."""
    tot = np.zeros(d.T); libera = 1.0; parti = {}
    for n, q in cfg["quote"].items():
        if q <= 0: continue
        k = json.dumps([n, cfg[n], cfg["costi"], molt_costi], sort_keys=True)
        r = memo[k] if memo is not None and k in memo else parte(d, cfg, n, t0, molt_costi)
        if memo is not None: memo[k] = r
        parti[n] = r; tot += q * r[0]; libera -= q
    if cfg.get("cassa", {}).get("attiva"):
        k = json.dumps(["cassa", cfg, molt_costi], sort_keys=True); r = memo[k] if memo is not None and k in memo else parte(d, cfg, "cassa", t0, molt_costi)
        if memo is not None: memo[k] = r
        parti["cassa"] = r; tot += np.r_[np.zeros(t0), (r[0] - d.tasso)[t0:]]
    return tot + max(libera, 0) * d.tasso, parti


# ------------------------------------------------------------------ misure
def misure(r, tasso, bench=None):
    e = np.cumprod(1 + r); n = len(r); x = r - tasso
    o = dict(annuo=(e[-1] ** (252 / n) - 1) * 100, vol=r.std() * 252 ** .5 * 100, sharpe=x.mean() / x.std() * 252 ** .5 if x.std() > 0 else 0.0,
             perdita_max=(e / np.maximum.accumulate(np.r_[1, e])[1:] - 1).min() * 100, totale=(e[-1] - 1) * 100)
    if bench is not None:
        b = bench - tasso; X = np.c_[np.ones(n), b]; c = np.linalg.lstsq(X, x, rcond=None)[0]; z = x - X @ c
        o.update(beta=c[1], alfa=c[0] * 252 * 100, t_alfa=c[0] / np.sqrt(z.var(ddof=2) * np.linalg.inv(X.T @ X)[0, 0]))
    return {k: round(float(v), 2) for k, v in o.items()}


def cambia(cfg: dict, mod: dict) -> dict:
    """Una copia della configurazione con le modifiche {'parte.parametro': valore}."""
    c = copy.deepcopy(cfg)
    for k, v in mod.items():
        x = c; *a, b = k.split(".")
        for y in a: x = x[y]
        x[b] = v
    return c


def completa(cfg: dict, base: dict = BASE) -> dict:
    """Aggiunge a una configurazione salvata i parametri nati dopo, col loro valore di partenza."""
    out = copy.deepcopy(cfg)
    for k, v in base.items():
        if k not in out: out[k] = copy.deepcopy(v)
        elif isinstance(v, dict) and isinstance(out[k], dict) and k != "strumenti": out[k] = completa(out[k], v)
    return out
