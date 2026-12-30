#!/usr/bin/env python3
"""Prova le catene di REGOLE.md sulle barre a 1 minuto. Scrive solo statistiche (nessuna singola operazione, nessun prezzo).
  python prova_catene.py CARTELLA [aperti|chiusi]"""
import json, sys; from pathlib import Path
import numpy as np, pandas as pd
sys.path.insert(0, str(Path(__file__).resolve().parent)); import scarica_alpaca as S
FINE_G, PRANZO, MEZZA = 385, 270, 30                         # 15:55, 14:00, 10:00 in minuti dalle 9:30
def giornaliere(C, quali):
    x = pd.concat([S.tabella(C, y) for y in range(int(S.INIZIO[:4]), (S.CHIUSI if quali == "aperti" else int(S.FINE[:4]) + 1))]).drop_duplicates(["simbolo", "d"])
    usati = pd.concat([pd.read_csv(p, dtype=str, keep_default_na=False) for p in sorted((C / quali).glob("scelte_*.csv.gz"))]); x = x[x.simbolo.isin(set(usati.simbolo) | {"SPY", "QQQ"})]; P = lambda c: x.pivot(index="d", columns="simbolo", values=c).astype(float); O, H, L, G, V, A = map(P, ("o", "h", "l", "c", "v", "c_split")); f = A / G; K = G * f; O, H, L = O * f, H * f, L * f
    ult = K.where(S.eta(K) >= 2); e = {"pc": ult.shift(1), "ph": H.shift(1), "pl": L.shift(1), "po": O.shift(1), "ppc": ult.shift(2), "esc": (H / L - 1).rolling(20, min_periods=15).mean().where(S.eta(K) >= 21).shift(1), "vm": (V / f).rolling(20, min_periods=15).mean().shift(1), "dv": (G * V).rolling(20, min_periods=15).median().shift(1), "mx": H.rolling(10, min_periods=8).max().shift(1), "r10": (K / K.shift(10) - 1).where(S.eta(K) > 11).shift(1), "f": f, "O": O, "H": H, "L": L, "K": K}
    g = {k: v.to_numpy() for k, v in e.items()}; g.update(giorni=list(K.index), id={d: i for i, d in enumerate(K.index)}, col={s: j for j, s in enumerate(K.columns)}, ultimo={s: K[s].last_valid_index() for s in K.columns}); return g, usati
def costo(prezzo, dv): return max(.005 / prezzo, .0003) + (.0002 if dv > 2e8 else .0005 if dv > 5e7 else .0010)
class Giorno:
    """un titolo in un giorno, prezzi nella scala corretta per i frazionamenti; specchio=True rovescia tutto attorno alla chiusura di ieri per provare il lato corto con lo stesso codice"""
    def __init__(s, z, D, t, j, tipo, specchio=False):
        n = 391; f = D["f"][t, j]; i = z.minuto.to_numpy(); b = np.full((n, 4), np.nan); v = np.zeros(n); b[i] = z[["o", "h", "l", "c"]].to_numpy(float) * f; v[i] = z.v.to_numpy(float) / f; c = pd.Series(b[:, 3]).ffill().to_numpy(); c = np.where(np.isfinite(c), c, b[np.isfinite(b[:, 0])][0, 0]); vuoti = ~np.isfinite(b[:, 0]); b[vuoti] = c[vuoti, None]
        g = lambda k: D[k][t, j]; s.pc, s.ph, s.pl, s.po, s.ppc, s.mx, s.r10 = map(g, ("pc", "ph", "pl", "po", "ppc", "mx", "r10")); s.esc, s.vm, s.dv, s.tipo, s.t, s.j, s.lato = g("esc"), g("vm"), g("dv"), tipo, t, j, 1; s.o, s.h, s.l, s.c, s.v = b[:, 0], b[:, 1], b[:, 2], b[:, 3], v
        if specchio: r = 2 * s.pc; s.o, s.h, s.l, s.c, s.lato = r - s.o, r - s.l, r - s.h, r - s.c, -1; s.ph, s.pl, s.po, s.ppc, s.r10 = r - s.pl, r - s.ph, r - s.po, r - s.ppc, -s.r10
        s.gap = s.o[0] / s.pc - 1; s.vw = np.cumsum((s.h + s.l + s.c) / 3 * v) / np.maximum(np.cumsum(v), 1); s.v5 = v[:5].sum() / max(s.vm, 1); s.mh = np.maximum.accumulate(s.h); s.ml = np.minimum.accumulate(s.l)
        s.lati_ok = s.lato > 0 or (s.dv > 5e7 and D["pc"][t, j] / D["ppc"][t, j] - 1 > -.10)
def limita(x, e, st, k=1.0): return max(st, e * (1 - k * x.esc))
# ---- ingressi: (minuto del segnale, stop) oppure None. senza: anelli tolti
def in_A(x, D, senza):
    if "notizia" not in senza and not (x.gap >= .04 and x.gap >= x.esc): return
    if "volume" not in senza and x.v5 < .10: return
    piano = x.pc * (1 + max(x.gap, 0) / 2); M = None; top = 0
    if "tenuta" in senza:
        for t in range(MEZZA, PRANZO):
            if x.c[t] > x.mh[MEZZA - 1] and x.c[t] > x.vw[t]: return t, x.ml[MEZZA - 1]
        return
    for t in range(1, PRANZO):
        if x.l[t] < piano: return
        if M is None:
            if x.h[t] > x.h[top]: top = t
            k = min(t, MEZZA - 1)
            if 5 <= t <= 90 and x.h[top] - x.l[t] >= .25 * (x.mh[k] - x.ml[k]) and t > top: M = x.h[top]
            elif t > 90: return
        if M is not None and t >= MEZZA:
            st = x.l[top:t + 1].min()
            if "rottura" in senza: return t, st
            if x.c[t] > M and x.c[t] > x.vw[t]: return t, st
def in_B(x, D, senza):
    ieri = D["O"][x.t - 1, x.j] / D["K"][x.t - 2, x.j] - 1 if x.t > 1 else np.nan
    if "notizia" not in senza and not (ieri >= .04 and (x.pc - x.pl) / (x.ph - x.pl + 1e-12) >= .667): return
    if "calma" not in senza and not -.01 <= x.gap <= .02: return
    if "tenuta" not in senza and x.ml[MEZZA - 1] < (x.ph + x.pl) / 2: return
    if "rottura" in senza: return MEZZA, x.ml[MEZZA]
    for t in range(MEZZA, PRANZO):
        if x.c[t] > x.ph: return t, x.ml[t]
def in_C(x, D, senza):
    if x.tipo != ("caso" if "forte" in senza else "pullback"): return
    spy = D["spy"]; mercato = lambda t: "mercato" in senza or (spy is not None and spy.c[t] > spy.pl)
    if "stop_ieri" in senza: return (MEZZA, x.ml[MEZZA]) if x.ml[MEZZA] >= x.pl and mercato(MEZZA) else None
    rotto = False
    for t in range(360):
        rotto = rotto or x.l[t] < x.pl
        if rotto and "ripresa" in senza: return (t, x.pl * (1 - x.esc)) if mercato(t) else None
        if rotto and t % 5 == 4 and x.c[t] > x.pl and mercato(t): return t, x.ml[t]
def in_D(x, D, senza): # x e' gia' specchiato: si vende. Nello specchio la corsa e' in giu'
    if "corsa" not in senza and not x.r10 <= -3 * x.esc: return
    if "salto" not in senza and not x.gap <= -.04: return
    if "rottura" in senza: return MEZZA, x.ml[MEZZA]
    for t in range(MEZZA, PRANZO):
        if x.c[t] > x.mh[MEZZA - 1] and x.c[t] > x.vw[t]: return t, x.ml[t]
def in_E(x, D, senza):
    if not x.c[4] > x.o[0]: return
    for t in range(5, FINE_G - 5):
        if x.h[t] > x.mh[4]: return t - 1, -1.0                  # stop al 10% dell'escursione, messo dopo l'ingresso
def in_F(x, D, senza):
    if x.tipo != ("caso" if "forte" in senza else "pullback"): return
    if "paura" not in senza and not D["spy_giu"][x.t - 1]: return
    if "tenuta" not in senza and x.ml[MEZZA - 1] < x.pl: return
    if "rottura" in senza: return MEZZA, x.ml[MEZZA]
    for t in range(MEZZA, PRANZO):
        if x.c[t] > x.mh[MEZZA - 1]: return t, x.ml[t]
def segui(x, D, t, st, uscita, mult=1.0):
    """ingresso all'apertura del minuto dopo. Ritorna (giorni, rendimenti in frazione della quota, R) coi costi"""
    e = x.o[t + 1] if uscita["tipo"] != "E" else max(x.mh[4], x.o[t + 1]); st = e * (1 - .10 * x.esc) if st < 0 else limita(x, e, st, uscita.get("k", 1.0))
    if not (np.isfinite(e) and e > 0 and 0 < st < e): return
    if (e - st) / e < .001: st = e * .999
    vero = lambda p: p if x.lato > 0 else 2 * x.pc - p; c = costo(vero(e), x.dv) * mult; px = None; sciv = .0005 * mult; base = vero(e); rend = lambda p: x.lato * (vero(p) / base - 1)
    for k in range(t + 1, FINE_G + 1):
        if x.l[k] <= st and (k > t + 1 or x.o[k] > st): px = min(st, x.o[k]) * (1 - sciv) if k > t + 1 else st * (1 - sciv); break
        if uscita.get("mx") and x.h[k] >= x.mx > e: px = x.mx; break
    gg, rr = [x.t], []
    if px is not None: rr = [rend(px) - 2 * c]; return gg, rr, rr[0] / ((e - st) / e)
    p = x.c[FINE_G]; tiene = {"giorno": False, "E": False, "forte": p > e and (p - x.ml[FINE_G]) / (x.mh[FINE_G] - x.ml[FINE_G] + 1e-12) >= .75, "sempre": True}[uscita["notte"]]
    if not tiene: rr = [rend(p) - 2 * c]; return gg, rr, rr[0] / ((e - st) / e)
    rif = lambda M, t: M[t, x.j] if x.lato > 0 else 2 * x.pc - M[t, x.j]; H, L = ("H", "L") if x.lato > 0 else ("L", "H"); cum = rend(rif(D["K"], x.t)); rr = [cum - c]; liv = max(st, rif(D[L], x.t)) if not uscita.get("fissa") else st
    for n in range(1, uscita["max"] + 1):
        d = x.t + n
        if d >= len(D["giorni"]) or not np.isfinite(D["K"][d, x.j]): rr[-1] -= c; break                 # uscito dal listino: ultimo prezzo visto
        o, h, l, k = rif(D["O"], d), rif(D[H], d), rif(D[L], d), rif(D["K"], d); px = min(liv, o) * (1 - sciv) if l <= liv else x.mx if uscita.get("mx") and h >= x.mx > e else k if n == uscita["max"] or (uscita.get("spy") and D["spy_su"][d]) else None
        nuovo = rend(px if px is not None else k); gg.append(d); rr.append(nuovo - cum - (c if px is not None else 0) - (.03 / 252 if x.lato < 0 else 0)); cum = nuovo
        if px is not None: break
        if not uscita.get("fissa"): liv = max(liv, l)
    else: pass
    return gg, rr, sum(rr) / ((e - st) / e)
forte5 = dict(tipo="", notte="forte", max=5); gio = dict(tipo="", notte="giorno", max=0); semp5 = dict(tipo="", notte="sempre", max=5); cc = dict(tipo="", notte="sempre", max=10, mx=True); ff = dict(tipo="", notte="sempre", max=5, spy=True, fissa=True)
PROVE = [("A intera", in_A, (), forte5, 1), ("A senza notizia", in_A, ("notizia",), forte5, 1), ("A senza volume", in_A, ("volume",), forte5, 1), ("A senza tenuta", in_A, ("tenuta",), forte5, 1), ("A senza rottura", in_A, ("rottura",), forte5, 1), ("A senza chiusura forte (tiene sempre)", in_A, (), semp5, 1), ("A variante: chiude sempre alle 15:55", in_A, (), gio, 1),
    ("A al ribasso", in_A, (), forte5, -1), ("A al ribasso senza volume", in_A, ("volume",), forte5, -1), ("A al ribasso senza tenuta", in_A, ("tenuta",), forte5, -1), ("A al ribasso senza rottura", in_A, ("rottura",), forte5, -1),
    ("B intera", in_B, (), forte5, 1), ("B senza notizia", in_B, ("notizia",), forte5, 1), ("B senza calma", in_B, ("calma",), forte5, 1), ("B senza tenuta", in_B, ("tenuta",), forte5, 1), ("B senza rottura", in_B, ("rottura",), forte5, 1), ("B variante: chiude sempre alle 15:55", in_B, (), gio, 1),
    ("C intera", in_C, (), cc, 1), ("C su titoli a caso", in_C, ("forte",), cc, 1), ("C senza stop di ieri", in_C, ("stop_ieri",), cc, 1), ("C senza ripresa", in_C, ("ripresa",), cc, 1), ("C senza mercato", in_C, ("mercato",), cc, 1), ("C variante: esce alla chiusura dopo", in_C, (), dict(tipo="", notte="sempre", max=1), 1),
    ("D intera", in_D, (), gio, -1), ("D senza corsa", in_D, ("corsa",), gio, -1), ("D senza salto", in_D, ("salto",), gio, -1), ("D senza rottura", in_D, ("rottura",), gio, -1), ("D variante: stop a mezza escursione", in_D, (), dict(tipo="", notte="giorno", max=0, k=.5), -1),
    ("E studio Zarattini", in_E, (), dict(tipo="E", notte="E", max=0), 0), ("E variante: solo lungo", in_E, (), dict(tipo="E", notte="E", max=0), 1),
    ("F intera", in_F, (), ff, 1), ("F senza paura", in_F, ("paura",), ff, 1), ("F su titoli a caso", in_F, ("forte",), ff, 1), ("F senza tenuta", in_F, ("tenuta",), ff, 1), ("F senza rottura", in_F, ("rottura",), ff, 1), ("F variante: stop largo due escursioni", in_F, (), ff | dict(k=2.0), 1)]
def nw(x, l=5):
    e = x - x.mean(); v = (e @ e + 2 * sum((1 - g / (l + 1)) * (e[g:] @ e[:-g]) for g in range(1, l + 1))) / len(x); return float(x.mean() / np.sqrt(v / len(x))) if v > 0 else 0.0
def conto(op, D, spy):
    """0,5% di rischio, quota massima 20%, 10 posizioni, 5 nuove al giorno, prima le notizie piu' forti"""
    T = len(D["giorni"]); r = np.zeros(T); aperte = np.zeros(T, int); nuove = np.zeros(T, int); prese = []
    for k in sorted(range(len(op)), key=lambda k: (op[k]["gg"][0], op[k]["min"], -op[k]["forza"])):
        x = op[k]; d = x["gg"][0]
        if nuove[d] >= 5 or aperte[d] >= 10: continue
        nuove[d] += 1; q = min(.20, .005 / x["rischio"]); prese.append(k)
        for g, z in zip(x["gg"], x["rr"]): r[g] += q * z; aperte[g] += 1
    return r, prese
def riassunto(nome, op, D, caso, doppi, vivi):
    if len(op) < 30: return dict(prova=nome, operazioni=len(op))
    dd = [D["giorni"][x["gg"][0]] for x in op]; anni = sorted({z[:4] for z in dd}); m = anni[len(anni) // 2]; tot = np.array([sum(x["rr"]) for x in op]); R = np.array([x["R"] for x in op]); pri = np.array([z[:4] < m for z in dd]); spy = D["spy_r"]; r, prese = conto(op, D, spy); i0 = D["id"][min(dd)]; y, s = r[i0:], spy[i0:]; b = np.cov(y, s)[0, 1] / s.var(); a = y - b * s; eq = np.cumprod(1 + y); media = lambda z: round(float(np.mean(z) * 1e4), 1) if len(z) else None
    return dict(prova=nome, operazioni=len(op), al_mese=round(len(op) / (len(y) / 21), 1), punti_base=media(tot), prima_meta=media(tot[pri]), seconda_meta=media(tot[~pri]), R=round(float(R.mean()), 3), vinte=round(float((tot > 0).mean() * 100)), fattore=round(float(tot[tot > 0].sum() / max(-tot[tot < 0].sum(), 1e-9)), 2), durata=round(float(np.mean([len(x["gg"]) for x in op])), 1), costi_doppi=media(doppi), ingresso_a_caso=media(caso), senza_usciti=media(tot[np.array(vivi)]),
        conto_annuo=round(float(y.mean() * 25200), 1), volatilita=round(float(y.std() * 1587), 1), calo=round(float((eq / np.maximum.accumulate(eq) - 1).min() * 100), 1), beta=round(float(b), 2), t_alfa=round(nw(a), 2), anni={k: round(float(sum(r[i] for i, g in enumerate(D["giorni"]) if g[:4] == k) * 100), 1) for k in anni})
def main(C, quali="aperti"):
    D, scelte = giornaliere(C, quali); j = D["col"]["SPY"]; K, H, L = D["K"][:, j], D["H"][:, j], D["L"][:, j]; D["spy_giu"] = (K - L) / (H - L + 1e-12) < .1; D["spy_su"] = np.r_[False, K[1:] > H[:-1]]; D["spy_r"] = np.nan_to_num(np.r_[0, K[1:] / K[:-1] - 1]); tipi = {g: dict(zip(z.simbolo, z.tipo)) for g, z in scelte.groupby("giorno")}
    op = {p[0]: [] for p in PROVE}; due = {p[0]: [] for p in PROVE}; cas = {p[0]: [] for p in PROVE}; rg = np.random.default_rng(7); fine = D["giorni"][-10]; letti = 0
    for f in sorted((C / quali / "minuti").glob("*.csv.gz")):
        z = pd.read_csv(f, dtype={"simbolo": str}, keep_default_na=False, na_values=[""]); h = pd.to_datetime(z.t_utc, utc=True).dt.tz_convert("America/New_York"); z["d"] = h.dt.strftime("%Y-%m-%d"); z["minuto"] = h.dt.hour * 60 + h.dt.minute - 570; z = z[(z.minuto >= 0) & (z.minuto <= 390)].drop_duplicates(["simbolo", "d", "minuto"])
        for d, w in z.groupby("d"):
            if d not in D["id"] or d not in tipi: continue
            t = D["id"][d]; gr = dict(list(w.groupby("simbolo"))); prendi = lambda s, tipo, sp: Giorno(gr[s], D, t, D["col"][s], tipo, sp); D["spy"] = prendi("SPY", "", False) if "SPY" in gr and len(gr["SPY"]) > 200 else None; lista = []
            for s, tipo in tipi[d].items():
                if s not in gr or s not in D["col"] or len(gr[s]) < 200 or gr[s].minuto.min() > 5 or not np.isfinite([D[k][t, D["col"][s]] for k in ("pc", "ph", "pl", "ppc", "esc", "vm", "dv", "mx", "f", "K")]).all(): continue
                lista.append((prendi(s, tipo, False), prendi(s, tipo, True), s)); letti += 1
            piu = {id(x) for x in sorted((q for q, _, _ in lista), key=lambda q: -q.v5)[:5]}
            for nome, fn, senza, usc, lato in PROVE:
                for su, giu, s in lista:
                    if fn is in_E and id(su) not in piu: continue
                    for x in ([su] if lato > 0 else [giu] if lato < 0 else [su, giu]):
                        if not x.lati_ok: continue
                        a = fn(x, D, senza)
                        if a is None or a[0] >= FINE_G - 5: continue
                        q = segui(x, D, a[0], a[1], usc)
                        if q is None: continue
                        e = x.o[a[0] + 1]; dist = .10 * x.esc if a[1] < 0 else max((e - limita(x, e, a[1], usc.get("k", 1.0))) / e, .001); op[nome].append(dict(gg=q[0], rr=q[1], R=q[2], rischio=dist, min=a[0], forza=abs(x.gap) / x.esc, vivo=D["ultimo"][s] >= fine)); w2 = segui(x, D, a[0], a[1], usc, 2.0); due[nome].append(sum(w2[1]))
                        k = int(rg.integers(MEZZA, PRANZO)); w3 = segui(x, D, k, x.o[k + 1] * (1 - dist), usc | dict(tipo="", k=99.0)); cas[nome] += [sum(w3[1])] if w3 else []
    ris = [riassunto(n, op[n], D, cas[n], due[n], [x["vivo"] for x in op[n]]) for n in op]; usciti = len({s for s in set(scelte.simbolo) if D["ultimo"].get(s) and D["ultimo"][s] < fine}); testa = dict(periodo=quali, giorni=[D["giorni"][0], D["giorni"][-1]], titoli_giorno=letti, titoli=int(scelte.simbolo.nunique()), titoli_usciti_dal_listino=usciti, prove=len(PROVE))
    (C / "risultati").mkdir(parents=True, exist_ok=True); (C / f"risultati/catene_{quali}.json").write_text(json.dumps(dict(testa=testa, prove=ris), indent=1, ensure_ascii=False)); print(json.dumps(testa, ensure_ascii=False)); pd.set_option("display.width", 250); pd.set_option("display.max_columns", 40); print(pd.DataFrame(ris).drop(columns=["anni"], errors="ignore").to_string(index=False))
if __name__ == "__main__": main(Path(sys.argv[1]), *sys.argv[2:])
