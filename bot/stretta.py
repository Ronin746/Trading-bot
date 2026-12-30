#!/usr/bin/env python3
"""Conto osservato `stretta`: base stretta vicino ai massimi, svolta in giornata. Soldi finti, nessun ordine. Regole e prove in ricerca/giornata/BASE_STRETTA.md.
Non ha passato le porte: serve a vedere come va su sedute mai viste. Dati Alpaca, che restano in memoria: nel repo vanno solo le operazioni del conto.
  python bot/stretta.py               porta il conto all'ultima seduta chiusa
  python bot/stretta.py prova CARTELLA stessa macchina sul 2016-21 (dopo scarica_alpaca.py giornaliere), solo statistiche"""
import json, os, sys; from datetime import date, datetime, timedelta, timezone; from pathlib import Path; import numpy as np, pandas as pd
CASA = Path(__file__).resolve().parent.parent; os.chdir(CASA); sys.path[:0] = [str(CASA / "bot"), "ricerca/giornata", "ricerca/alpaca"]
import scarica_alpaca as s, libro as lb, base_stretta as bs
RISCHIO, TETTO, MAXP, INIZIO, GIORNI = .0075, .15, 15, 100_000.0, 20

class Dati:
    """K, O, H, L corretti per i frazionamenti; G chiusura vera; V volume nella scala di K"""
    def __init__(s_, O, H, L, K, G, V):
        ro = lambda a, n, q: getattr(a.rolling(n, min_periods=int(n * .8)), q)(); med = (K * V).rolling(20, min_periods=15).median().shift(1); e20 = ro(H / L - 1, 20, "mean").shift(1); e5 = ro(H / L - 1, 5, "mean").shift(1); eta = s.eta(K).shift(1); k1 = K.shift(1); m50, m200 = ro(K, 50, "mean"), ro(K, 200, "mean")
        ok = (med >= 5e7) & (G.shift(1) >= 5) & O.notna() & (eta >= 65) & (e20 >= .04); fz = (k1 / K.shift(64) - 1).where((med >= 5e7) & (eta >= 65)).rank(axis=1, pct=True)
        S = ok & (fz > .8) & (k1 > m50.shift(1)) & (k1 > m200.shift(1)) & (eta >= 200) & (k1 / H.rolling(252, min_periods=200).max().shift(1) > .85) & (e5 < .75 * e20) & ((k1 / m50.shift(1) - 1) / e20 < 4)
        s_.S, s_.fz, s_.e20, s_.k1, s_.med, s_.o, s_.h, s_.l, s_.k, s_.f, s_.m20 = [x.to_numpy() for x in (S, fz, e20, k1, med, O, H, L, K, K / G, ro(K, 20, "mean"))]; s_.g = list(O.index); s_.nomi = np.array(O.columns); s_.i = {n: j for j, n in enumerate(s_.nomi)}

def nuovo(ultima): return dict(capitale=INIZIO, cassa=INIZIO, massimo=INIZIO, ultima=ultima, partito_dopo=ultima, posizioni={}, visti={})
def seduta(st, d, t, barre):
    """una seduta intera: gli ingressi coi soldi di ieri sera, poi le posizioni gia' aperte sulle barre del giorno. Rende le righe del libro e quella del capitale"""
    g = d.g[t]; righe = []; P = st["posizioni"]; E0 = st["capitale"]
    def esce(n, px, perche):
        p = P.pop(n); q = p["pezzi"]; st["cassa"] += q * px * (1 - p["costo"]); tot = p["incassato"] + q * px * (1 - p["costo"]) - p["pezzi0"] * p["prezzo"] * (1 + p["costo"]); base = p["pezzi0"] * p["prezzo"]
        righe.append(dict(id=f"{p['entrata']}|{n}", entrata=p["entrata"], ora=p["ora"], simbolo=n, prezzo_entrata=round(p["prezzo"], 4), stop_pct=round(-p["ris"] * 100, 2), quota_pct=round(p["quota"] * 100, 2), uscita=g, prezzo_uscita=round(px, 4), venduto_un_terzo=int(p["terzo"]), perche_esce=perche, sedute=p["h"], R=round(tot / base / p["ris"], 3), risultato_pct_capitale=round(tot / p["cap0"] * 100, 3)))
    def terzo(p, px): q = p["pezzi0"] / 3; p["pezzi"] -= q; p["terzo"] = True; x = q * px * (1 - p["costo"]); p["incassato"] += x; st["cassa"] += x
    vecchie = list(P)        # gli ingressi vengono prima: le uscite in chiusura non devono liberare posto per la mattina
    j = np.flatnonzero(d.S[t]); j = j[[d.g[t] and (n not in P and _dista(d, st["visti"].get(n), t) > 5) for n in d.nomi[j]]] if len(j) else j; ent = 0
    if len(j):
        X = barre(g, list(d.nomi[j]))
        if np.isfinite(X[3, -1]).mean() >= .5:                                      # mezza giornata: niente
            fa = d.f[t, j]; i, sp, q = bs.ingresso(X, d.e20[t, j], d.k1[t, j] / fa, np.full(len(j), np.nan)); e, S_, us, ch = lb.dentro(q, i, sp)
            for a in sorted(np.flatnonzero(np.isfinite(e)), key=lambda a: (i[a], -d.fz[t, j[a]])):
                n = str(d.nomi[j[a]]); z = j[a]; st["visti"][n] = g
                if len(P) >= MAXP: continue
                val = st["cassa"] + sum(p["pezzi"] * p["ultimo"] for p in P.values()); quota = min(RISCHIO / sp[a], TETTO, st["cassa"] / val - .002)
                if quota < .02: continue
                px = e[a] * fa[a]; co = .0005 if d.med[t, z] >= 2e8 else .0008; pz = quota * val / px; ora = 570 + 5 * (int(i[a]) + 1); st["cassa"] -= pz * px * (1 + co); ent += 1
                p = P[n] = dict(entrata=g, ora=f"{ora // 60}:{ora % 60:02d}", prezzo=px, ris=float(sp[a]), stop=S_[a] * fa[a], obiettivo=px * (1 + 3 * sp[a]), pezzi=pz, pezzi0=pz, quota=float(quota), costo=co, cap0=val, incassato=0., terzo=False, h=0, ultimo=ch[a] * fa[a], chiusura0=d.k[t, z])
                if np.isfinite(us[a]): esce(n, us[a] * fa[a], "stop in giornata")
                elif np.nanmax(q[1][int(i[a]) + 1:, a]) * fa[a] >= p["obiettivo"]: terzo(p, p["obiettivo"])
    for n in vecchie:
        p = P[n]; z = d.i.get(n); p["h"] += 1
        if z is None or not np.isfinite(d.k[t, z]):
            p["manca"] = p.get("manca", 0) + 1
            if p["manca"] >= 5: esce(n, p["ultimo"], "non piu' scambiato")
            continue
        p["manca"] = 0; e = d.g.index(p["entrata"]) if p["entrata"] in d.g else None        # frazionamento dopo l'ingresso: la serie di oggi ha un'altra scala
        if e is not None and np.isfinite(d.k[e, z]) and abs(d.k[e, z] / p["chiusura0"] - 1) > .02:
            r = d.k[e, z] / p["chiusura0"]
            for c in ("prezzo", "stop", "obiettivo", "chiusura0", "ultimo"): p[c] *= r
            for c in ("pezzi", "pezzi0"): p[c] /= r
        o, h, l, k = d.o[t, z], d.h[t, z], d.l[t, z], d.k[t, z]
        if o <= p["stop"]: esce(n, o, "stop in apertura"); continue
        if l <= p["stop"]: esce(n, p["stop"], "stop"); continue
        if not p["terzo"] and h >= p["obiettivo"]: terzo(p, max(p["obiettivo"], o))
        p["ultimo"] = k
        if k < d.m20[t, z]: esce(n, k, "chiude sotto la media a 20")
        elif p["h"] >= GIORNI: esce(n, k, "venti sedute")
    E = st["cassa"] + sum(p["pezzi"] * p["ultimo"] for p in P.values()); st.update(capitale=E, massimo=max(st["massimo"], E), ultima=g); st["visti"] = {n: x for n, x in st["visti"].items() if _dista(d, x, t) <= 6}; y = d.i.get("SPY"); spy = d.k[t, y] / d.k[t - 1, y] - 1 if y is not None else np.nan
    return righe, dict(data=g, capitale=round(E, 2), rendimento_pct=round((E / E0 - 1) * 100, 4), tasso_pct=0, esposizione_lunga=round((1 - st["cassa"] / E) * 100, 1), esposizione_corta=0, posizioni=len(P), spy_pct="" if not np.isfinite(spy) else round(float(spy) * 100, 4)), len(j), ent
def _dista(d, x, t): return 99 if not x or x not in d.g else t - d.g.index(x)

def scarica(fine, sedute=290):
    """barre giornaliere di tutte le sigle attive, una pagina alla volta, in memoria"""
    att = s.chiedi(s.CONTO, "/v2/assets", status="active", asset_class="us_equity"); sim = sorted({a["symbol"] for a in att if a["symbol"].isalpha() and len(a["symbol"]) < 6 and a.get("exchange") != "OTC"}); da = str(date.fromisoformat(fine) - timedelta(int(sedute * 1.46)))
    if len(sim) < 3000: raise RuntimeError(f"solo {len(sim)} sigle attive")
    rec = str(date.fromisoformat(fine) - timedelta(25)); v = {}                       # prima gli ultimi giorni: bastano a scartare chi scambia poco
    for a in range(0, len(sim), 200):
        for n, b in s.sicure(sim[a:a + 200], rec, fine, "1Day", asof="-")[0]: v.setdefault(n, []).append(b["c"] * b["v"])
    vive = sorted({n for n, x in v.items() if np.median(x) >= 2e7} | {"SPY"}); R = []
    for a in range(0, len(vive), 200):
        for n, b in s.sicure(vive[a:a + 200], da, fine, "1Day", adj="split", asof="-")[0]: R.append((n, b["t"][:10], b["o"], b["h"], b["l"], b["c"], b["v"]))
    x = pd.DataFrame(R, columns=["n", "d", "o", "h", "l", "c", "v"]).drop_duplicates(["n", "d"]); Q = [x.pivot(index="d", columns="n", values=c).astype(float) for c in "ohlcv"]; print(len(sim), "sigle attive,", len(vive), "abbastanza scambiate,", len(Q[0]), "sedute fino al", Q[0].index[-1]); return Q
def vero(K, fine):      # chiusura vera dei giorni nuovi: serve solo a rimettere in scala i minuti
    G = K.copy(); da = str(date.fromisoformat(fine) - timedelta(12)); n = list(K.columns)
    for a in range(0, len(n), 200):
        for k, b in s.sicure(n[a:a + 200], da, fine, "1Day", asof="-")[0]:
            if b["t"][:10] in G.index: G.at[b["t"][:10], k] = b["c"]
    return G
def dal_vivo():
    import calendario as K_, osservati as o; fine = str(K_.ultima_chiusa()); ps = o.STATO / "stretta.json"; st = o.leggi(ps); R = o.REG / "stretta"
    if st is None: st = nuovo(fine); o.scrivi_json(ps, st); print("conto stretta aperto dopo il", fine); return 0
    if st["ultima"] >= fine: print("stretta: gia' aggiornato al", fine); return 0
    O, H, L, K, V = scarica(fine)
    if K.index[-1] < fine or K.loc[fine].notna().mean() < .8: print("stretta: dati non pronti"); return 2
    d = Dati(O, H, L, K, vero(K, fine), V); LIB, CAP = [], []
    for t in range(1, len(d.g)):
        if d.g[t] <= st["ultima"]: continue
        r, c, cand, ent = seduta(st, d, t, lb.giorno); LIB += r; CAP.append(c); print(d.g[t], cand, "candidati,", ent, "ingressi,", len(r), "uscite, capitale", c["capitale"])
    if LIB: o.accoda(R / "libro.csv", list(LIB[0]), LIB, "id")
    if CAP: o.accoda(R / "capitale.csv", list(CAP[0]), CAP, "data")
    o.scrivi_json(ps, st); return 0
def prova(C, barre=lb.giorno, Q=None, da="2016-10-15"):
    import basi_lunghe as bl; d = Dati(*(Q or bl.carica(C))); st = nuovo(da); LIB, CAP = [], []
    for t in range(1, len(d.g)):
        if d.g[t] < da: continue
        r, c, _, _ = seduta(st, d, t, barre); LIB += r; CAP.append(c)
        if d.g[t][:4] != d.g[t - 1][:4]: print(d.g[t], len(LIB), flush=True)
    x, c = pd.DataFrame(LIB), pd.DataFrame(CAP).set_index("data"); r = c.rendimento_pct / 100; b = pd.to_numeric(c.spy_pct, errors="coerce").fillna(0) / 100; w = (1 + r).cumprod(); y = np.column_stack([np.ones(len(r)), b]); q = np.linalg.lstsq(y, r, rcond=None)[0]; e = (r - y @ q).to_numpy(); u = e.std(ddof=2)
    ris = dict(regola="conto intero, un terzo a 3 volte e media a 20", n=len(x), vinti=round(float((x.R > 0).mean() * 100), 1), R=round(float(x.R.mean()), 3), anno=round(float((w.iloc[-1] ** (252 / len(w)) - 1) * 100), 1), volatilita=round(float(r.std() * 252 ** .5 * 100), 1), sharpe=round(float(r.mean() / r.std() * 252 ** .5), 2), calo=round(float((w / w.cummax() - 1).min() * 100), 1), beta=round(float(q[1]), 2), t_extra=round(float(q[0] / u * len(r) ** .5), 2), spy_anno=round(float(((1 + b).prod() ** (252 / len(b)) - 1) * 100), 1), esposizione=round(float(c.esposizione_lunga.mean()), 1), posizioni=round(float(c.posizioni.mean()), 1), per_anno={a: round(float((1 + z).prod() - 1) * 100, 1) for a, z in r.groupby(r.index.str[:4])}); print(json.dumps(ris)); return ris
if __name__ == "__main__":
    if len(sys.argv) > 2: D = Path(sys.argv[2]); s.giornaliere(D, "aperti"); os.makedirs(D / "risultati", exist_ok=True); json.dump(dict(fonte="Alpaca; solo statistiche", risultati=[prova(D)]), open(D / "risultati/conto_stretta.json", "w"), indent=1)
    else: sys.exit(dal_vivo())
