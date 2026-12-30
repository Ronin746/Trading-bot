#!/usr/bin/env python3
"""Scarica da Alpaca le barre per i test sulle azioni. Solo lettura: non tocca conti, ordini o altro.
Chiavi: variabili d'ambiente APCA_API_KEY_ID e APCA_API_SECRET_KEY. Non vengono mai stampate ne' scritte.
  python scarica_alpaca.py assaggio CARTELLA     # 20 titoli, pochi minuti: stampa solo conteggi e date
  python scarica_alpaca.py giornaliere CARTELLA  # elenco titoli e barre di un giorno, tutti
  python scarica_alpaca.py scelte CARTELLA       # sceglie i titoli di ogni giorno con regole che non guardano avanti
  python scarica_alpaca.py minuti CARTELLA [aperti|chiusi] barre a 1 minuto solo per le scelte
Le barre restano nella cartella indicata, che deve stare fuori dal repo: il repo e' pubblico. Si puo' interrompere e rilanciare: riparte da dove era. Servono numpy e pandas."""
import gzip, json, os, sys, time, urllib.error, urllib.parse, urllib.request
from pathlib import Path
DATI = os.environ.get("ALPACA_DATI", "https://data.alpaca.markets"); CONTO = os.environ.get("ALPACA_CONTO", "https://paper-api.alpaca.markets")
INIZIO, FINE, CHIUSI = "2016-01-04", "2026-12-29", 2022        # dal 2022 i dati vanno in `chiusi/` e non si aprono
AL_MINUTO = int(os.environ.get("ALPACA_AL_MINUTO", "180")); _ult = [0.0]
def chiedi(base, via, **q):
    if (base, via) not in ((DATI, "/v2/stocks/bars"), (DATI, "/v2/stocks/quotes"), (DATI, "/v1beta1/news"), (CONTO, "/v2/assets")): raise PermissionError("solo barre, quotazioni, notizie ed elenco dei titoli")      # niente ordini, niente conto
    u = f"{base}{via}?" + urllib.parse.urlencode({k: v for k, v in q.items() if v is not None})
    for n in range(8):
        a = _ult[0] + 60 / AL_MINUTO - time.time()
        if a > 0: time.sleep(a)
        _ult[0] = time.time()
        try:
            r = urllib.request.Request(u, headers={"APCA-API-KEY-ID": os.environ["APCA_API_KEY_ID"], "APCA-API-SECRET-KEY": os.environ["APCA_API_SECRET_KEY"], "Accept-Encoding": "gzip"})
            with urllib.request.urlopen(r, timeout=60) as f: b = f.read(); return json.loads(gzip.decompress(b) if f.headers.get("Content-Encoding") == "gzip" else b)
        except urllib.error.HTTPError as e:
            if e.code in (401, 403): sys.exit(f"Alpaca rifiuta l'accesso ({e.code}): controllare le chiavi o il piano.")
            if e.code in (400, 404, 422): return {"errore": e.code, "bars": {}}
            time.sleep(min(60, 2 ** n * 2))
        except (urllib.error.URLError, TimeoutError, ConnectionError, EOFError): time.sleep(min(60, 2 ** n * 2))
    raise RuntimeError("troppi errori di rete di fila: rilanciare, riparte da qui")
def barre(sim, da, a, tf, adj="raw", asof=None, feed="sip"):
    tok = None
    while True:
        j = chiedi(DATI, "/v2/stocks/bars", symbols=",".join(sim), timeframe=tf, start=da, end=a, adjustment=adj, feed=feed, limit=10000, asof=asof, page_token=tok)
        if j.get("errore"): raise ValueError(j["errore"])
        for s, bb in (j.get("bars") or {}).items():
            for b in bb: yield s, b
        tok = j.get("next_page_token")
        if not tok: return
def sicure(sim, *a, **k):
    """un simbolo non valido fa fallire tutto il gruppo: in quel caso si divide a meta'"""
    try: return list(barre(sim, *a, **k)), []
    except ValueError:
        if len(sim) == 1: return [], list(sim)
        m = len(sim) // 2; x, e1 = sicure(sim[:m], *a, **k); y, e2 = sicure(sim[m:], *a, **k); return x + y, e1 + e2
RIGA = "simbolo,t_utc,o,h,l,c,v,n,vw"
def scrivi(p, righe, testa=RIGA):
    p.parent.mkdir(parents=True, exist_ok=True); t = p.with_suffix(".parte")
    with gzip.open(t, "wt", compresslevel=6) as f: f.write(testa + "\n" + "".join(r + "\n" for r in righe))
    os.replace(t, p)
riga = lambda s, b: ",".join(map(str, (s, b["t"], b["o"], b["h"], b["l"], b["c"], b["v"], b.get("n", ""), b.get("vw", ""))))

VIVI = "AAPL SPY TSLA GME XYZ META".split()                      # XYZ era SQ, META era FB: rinomine
MORTI = {"TWTR": "2022-10-27", "ATVI": "2023-10-12", "SIVB": "2023-03-09", "FRC": "2023-04-28", "BBBY": "2023-04-28", "SHLD": "2018-10-12", "CELG": "2019-11-19", "TWX": "2018-06-13", "WFM": "2017-08-25", "JCP": "2020-05-15", "XLNX": "2022-02-11", "VMW": "2023-11-20", "LK": "2020-06-26", "RAD": "2023-10-13"}   # circa l'ultimo giorno in borsa
def assaggio(C):
    """Risponde ai due dubbi. Scrive e stampa solo conteggi, date e si'/no: nessun prezzo e nessuna barra, perche' registri e file del repo sono pubblici."""
    vol = {f: sum(b["v"] for _, b in barre(["AAPL"], "2023-09-29", "2023-09-29", "1Day", feed=f)) for f in ("sip", "iex")}
    out = {"tutte le borse": abs(vol["sip"] / 51861083 - 1) < .02, "volume sip diviso iex": round(vol["sip"] / max(vol["iex"], 1)), "titoli": {}}
    for s in VIVI + list(MORTI):
        fine = MORTI.get(s); r = {}
        for nome, asof in [("nome di oggi", None), ("senza legame", "-")] + ([("nome di allora", fine)] if fine else []):
            x, _ = sicure([s], INIZIO, FINE, "1Day", asof=asof); r[nome] = dict(sedute=len(x), prima=x[0][1]["t"][:10] if x else None, ultima=x[-1][1]["t"][:10] if x else None)
        g = fine or "2023-09-29"; x, _ = sicure([s], f"{g[:7]}-01T08:00:00Z", f"{g}T23:59:00Z", "1Min", asof=g); r["minuti nell'ultimo mese"] = len(x)
        if fine: r["trovato"] = bool(x) and any(v["ultima"] and v["ultima"] >= str(int(fine[:4])) and v["sedute"] >= 200 and v["ultima"][:7] >= fine[:7] for v in r.values() if isinstance(v, dict))
        out["titoli"][s] = r
    att = [chiedi(CONTO, "/v2/assets", status=st, asset_class="us_equity") for st in ("active", "inactive")]
    if all(isinstance(a, list) for a in att): out["elenco"] = {"attivi": len(att[0]), "inattivi": len(att[1]), "usciti nell'elenco col loro simbolo": [s for s in MORTI if any(a["symbol"] == s for a in att[1])], "numerici": sum(a["symbol"][:1].isdigit() for a in att[1])}
    out["usciti trovati"] = sum(out["titoli"][s]["trovato"] for s in MORTI); out["si va avanti"] = bool(out["tutte le borse"] and out["usciti trovati"] >= 11)
    (C / "risultati").mkdir(parents=True, exist_ok=True); (C / "risultati/assaggio.json").write_text(json.dumps(out, indent=1)); print(json.dumps(out, indent=1))
def elenco(C):
    """L'elenco di Alpaca non ha quasi nessun titolo uscito dal listino. Percio' si chiedono le barre annuali di tutte le sigle possibili fino a 4 lettere,
    senza legami tra nomi vecchi e nuovi (asof=-): chi ha barre in un anno, quell'anno era in borsa. Le sigle piu' lunghe vengono dall'elenco."""
    p = C / "elenco.json"
    if p.exists(): return json.loads(p.read_text())
    from itertools import product; from string import ascii_uppercase as Z
    noti = {x["symbol"] for st in ("active", "inactive") for x in chiedi(CONTO, "/v2/assets", status=st, asset_class="us_equity")}; buoni = lambda s: s and s[0].isalpha() and all(c.isalnum() or c == "." for c in s) and s.isupper() and s.isascii()
    sig = sorted({"".join(x) for n in (1, 2, 3, 4) for x in product(Z, repeat=n)} | {s for s in noti if buoni(s) and len(s) < 8}, key=lambda s: (s not in ("SPY", "QQQ"), s)); sig = sig[:int(os.environ.get("ALPACA_SIGLE", 10 ** 9))]; anni, male, n = {}, [], 800
    for i in range(0, len(sig), n):
        x, e = sicure(sig[i:i + n], "2015-12-01", FINE, "12Month", asof="-"); male += e          # la barra del 2016 porta la data del 1 gennaio
        for s, b in x: anni.setdefault(s, set()).add(int(b["t"][:4]))
        if i == 0 and len(e) > 200: sys.exit("Alpaca rifiuta le sigle sconosciute: serve un altro modo per l'elenco")
        if i // n % 100 == 0: print("sigle", i, "trovate", len(anni), flush=True)
    r = {s: sorted(a) for s, a in anni.items()}; p.parent.mkdir(parents=True, exist_ok=True); p.write_text(json.dumps(r)); (C / "risultati").mkdir(exist_ok=True)
    (C / "risultati/elenco.json").write_text(json.dumps(dict(sigle_provate=len(sig), con_barre=len(r), rifiutate=len(male), non_nell_elenco_di_alpaca=len(set(r) - noti), usciti_di_prova_trovati=sum(s in r for s in MORTI), per_anno={y: sum(y in a for a in anni.values()) for y in range(2016, 2027)}), indent=1)); return r
def giornaliere(C, quali="aperti", dal=None):
    sim = elenco(C); print("titoli con barre", len(sim), flush=True); male = []
    for y in range(dal or int(INIZIO[:4]), int(FINE[:4]) + 1 if quali == "chiusi" else CHIUSI):
        d = C / ("chiusi" if y >= CHIUSI else "aperti") / "giornaliere"; q_ = [s for s, a in sorted(sim.items()) if y in a or y - 1 in a]
        if len(q_) < 1000 and "ALPACA_SIGLE" not in os.environ: sys.exit(f"solo {len(q_)} titoli nel {y}: elenco sbagliato")
        for i in range(0, len(q_), 1000):
            p = d / f"{y}_{i // 1000:02d}.csv.gz"
            if p.exists(): continue
            r = []
            for k in range(i, min(i + 1000, len(q_)), 200):
                g = q_[k:k + 200]; a, e = sicure(g, f"{y}-01-01", min(f"{y}-12-31", FINE), "1Day", asof="-"); male += e; s, _ = sicure([z for z in g if z not in e], f"{y}-01-01", min(f"{y}-12-31", FINE), "1Day", adj="split", asof="-") if a else ([], [])
                q = {(z, b["t"]): b["c"] for z, b in s}; r += [riga(z, b) + f",{q.get((z, b['t']), '')}" for z, b in a]
            scrivi(p, r, RIGA + ",c_split")
        print(y, "fatto", flush=True)
def tabella(C, y):
    import pandas as pd
    z = [pd.read_csv(p, dtype={"simbolo": str}, keep_default_na=False, na_values=[""]) for p in sorted((C / ("chiusi" if y >= CHIUSI else "aperti") / "giornaliere").glob(f"{y}_*.csv.gz"))]; x = pd.concat(z); x["d"] = x.t_utc.str[:10]; return x.drop_duplicates(["simbolo", "d"])
def eta(K):
    """Sedute di fila da quando la serie e' una sola: riparte da zero dopo piu' di 3 sedute mancanti o un salto oltre il 60% (sigla passata a un'altra azienda)."""
    import numpy as np
    k = K.to_numpy(); n = np.zeros(k.shape[1]); buco = np.full(k.shape[1], 99); ult = np.full(k.shape[1], np.nan); out = np.zeros(k.shape)
    for t in range(len(k)):
        c = np.isfinite(k[t]); salto = c & (np.abs(np.log(np.where(c, k[t], 1) / np.where(np.isfinite(ult), ult, np.nan))) > np.log(2.5)); n = np.where(c, np.where((buco > 3) | salto, 1, n + 1), n); buco = np.where(c, 0, buco + 1); ult = np.where(c, k[t], ult); out[t] = np.where(buco > 3, 0, n)
    return type(K)(out, K.index, K.columns)
def scelte(C, quali="aperti"):
    """Per ogni seduta t: filtri e graduatorie con dati fino alla chiusura di t-1; l'unica cosa di t che si usa e' il prezzo di apertura."""
    import numpy as np, pandas as pd
    ann = range(int(INIZIO[:4]), int(FINE[:4]) + 1 if quali == "chiusi" else CHIUSI); prima = None; rg = np.random.default_rng(20261230)
    for y in ann:
        x = tabella(C, y); y0 = x; x = pd.concat([prima, x]) if prima is not None else x; prima = y0
        P = lambda c: x.pivot(index="d", columns="simbolo", values=c).astype(float); O, H, L, G, V, CS = map(P, ("o", "h", "l", "c", "v", "c_split")); f = CS / G; O, H, L, K = O * f, H * f, L * f, G * f       # corretti per i frazionamenti
        med = (G * V).rolling(20, min_periods=15).median().shift(1); k1 = K.shift(1); esc = (H / L - 1).rolling(20, min_periods=15).mean().shift(1); ok = (med >= 2e7) & (G.shift(1) >= 5) & O.notna() & (eta(K).shift(1) >= 65); gap = (O / k1 - 1).where(ok); forza = gap.abs() / esc
        r63 = (K / K.shift(63) - 1).shift(1).where(ok); e21 = K.ewm(span=21, min_periods=21).mean().shift(1); m50 = K.rolling(50, min_periods=40).mean().shift(1); mx = H.rolling(10, min_periods=8).max().shift(1); giu = (k1 / mx - 1) / esc
        pull = r63.where((r63.rank(axis=1, pct=True) > .85) & (k1 > m50) & (k1 / e21 - 1).abs().lt(esc) & (giu < -1.5)); ieri = (forza.shift(1).where(gap.shift(1).abs() > .04)).where(ok); out = []
        for d in O.index[O.index.str[:4] == str(y)]:
            pre = {}
            def aggiungi(tipo, s): [pre.setdefault(k, tipo) for k in s if k not in pre]
            z = forza.loc[d][(gap.loc[d].abs() >= .04) & (gap.loc[d].abs() < .6)].dropna(); aggiungi("notizia", z.nlargest(8).index); aggiungi("giorno2", ieri.loc[d].dropna().nlargest(3).index); aggiungi("pullback", pull.loc[d].dropna().nlargest(5).index); u = [k for k in ok.columns[ok.loc[d]] if k not in pre]; aggiungi("caso", rg.choice(u, min(2, len(u)), replace=False) if u else [])
            out += [f"{d},{k},{t}" for k, t in pre.items()]
        scrivi(C / ("chiusi" if y >= CHIUSI else "aperti") / f"scelte_{y}.csv.gz", out, "giorno,simbolo,tipo"); print(y, len(out), "titoli-giorno", flush=True)
def minuti(C, quali="aperti"):
    """1 minuto dalle 9:30 alle 16:01 di New York (il minuto delle 16:00 contiene l'asta di chiusura) per il giorno scelto, piu' SPY e QQQ ogni giorno. Prezzi grezzi. Un file ogni 25 sedute."""
    import pandas as pd; from datetime import datetime; from zoneinfo import ZoneInfo
    ny = ZoneInfo("America/New_York"); utc = lambda d, h, m: datetime.fromisoformat(f"{d}T{h:02d}:{m:02d}:00").replace(tzinfo=ny).astimezone(ZoneInfo("UTC")).strftime("%Y-%m-%dT%H:%M:%SZ")
    for y in range(int(INIZIO[:4]), int(FINE[:4]) + 1):
        if (y >= CHIUSI) != (quali == "chiusi"): continue
        base = C / ("chiusi" if y >= CHIUSI else "aperti"); x = pd.read_csv(base / f"scelte_{y}.csv.gz", dtype=str, keep_default_na=False); gg = sorted(x.giorno.unique()); per = {g: set(s) for g, s in x.groupby("giorno").simbolo}
        for i in range(0, len(gg), 25):
            p = base / "minuti" / f"{gg[i]}.csv.gz"
            if p.exists(): continue
            r = []; mancano = json.loads((C / 'risultati/senza_minuti.json').read_text()) if (C / 'risultati/senza_minuti.json').exists() else {}; z = mancano.setdefault(str(y), dict(scelte=0, senza_minuti=0, meno_di_200=0))
            for j in range(i, min(i + 25, len(gg))):
                s = sorted(per[gg[j]] | {"SPY", "QQQ"}); a, _ = sicure(s, utc(gg[j], 9, 30), utc(gg[j], 16, 1), "1Min", asof="-"); r += [riga(k, b) for k, b in a]; n = {}
                for k, _ in a: n[k] = n.get(k, 0) + 1
                z["scelte"] += len(per[gg[j]]); z["senza_minuti"] += sum(k not in n for k in per[gg[j]]); z["meno_di_200"] += sum(0 < n.get(k, 0) < 200 for k in per[gg[j]])
            scrivi(p, r); (C / "risultati").mkdir(exist_ok=True); (C / "risultati/senza_minuti.json").write_text(json.dumps(mancano, indent=1))
        print(y, "minuti fatti", flush=True)
if __name__ == "__main__":
    if len(sys.argv) not in (3, 4) or sys.argv[1] not in ("assaggio", "giornaliere", "scelte", "minuti"): sys.exit(__doc__)
    globals()[sys.argv[1]](Path(sys.argv[2]), *sys.argv[3:])
