#!/usr/bin/env python3
"""Scarica da Alpaca le barre per i test sulle azioni. Solo lettura: non tocca conti, ordini o altro.
Chiavi: variabili d'ambiente APCA_API_KEY_ID e APCA_API_SECRET_KEY. Non vengono mai stampate ne' scritte.
  python scarica_alpaca.py assaggio CARTELLA     # 20 titoli, pochi minuti: stampa solo conteggi e date
  python scarica_alpaca.py giornaliere CARTELLA  # elenco titoli e barre di un giorno, tutti
  python scarica_alpaca.py scelte CARTELLA       # sceglie i titoli di ogni giorno con regole che non guardano avanti
  python scarica_alpaca.py minuti CARTELLA [aperti|chiusi]  # barre a 1 minuto solo per le scelte
Le barre restano nella cartella indicata, che deve stare fuori dal repo: il repo e' pubblico. Si puo' interrompere e rilanciare: riparte da dove era. Servono numpy e pandas."""
import gzip, json, os, sys, time, urllib.error, urllib.parse, urllib.request
from pathlib import Path
DATI = os.environ.get("ALPACA_DATI", "https://data.alpaca.markets"); CONTO = os.environ.get("ALPACA_CONTO", "https://paper-api.alpaca.markets")
INIZIO, FINE, CHIUSI = "2016-01-04", "2026-12-29", 2022        # dal 2022 i dati vanno in `chiusi/` e non si aprono
AL_MINUTO = int(os.environ.get("ALPACA_AL_MINUTO", "180")); _ult = [0.0]
def chiedi(base, via, **q):
    if (base, via) not in ((DATI, "/v2/stocks/bars"), (CONTO, "/v2/assets")): raise PermissionError("solo barre ed elenco dei titoli")      # niente ordini, niente conto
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
    p = C / "elenco.csv.gz"
    if not p.exists():
        a = [x for st in ("active", "inactive") for x in chiedi(CONTO, "/v2/assets", status=st, asset_class="us_equity")]; scrivi(p, ["|".join((str(x["symbol"]), str(x["status"]), str(x["exchange"]), str(x.get("name", "")).replace("|", " "))) for x in a], "simbolo|stato|borsa|nome")
    import pandas as pd
    x = pd.read_csv(p, sep="|", dtype=str, keep_default_na=False); return sorted({s for s in x.simbolo if s and not s[0].isdigit() and all(c.isalnum() or c == "." for c in s)} | {k for k in MORTI} | {"FB", "SQ"})
def giornaliere(C):
    sim = elenco(C); print("simboli", len(sim)); male = []
    for y in range(int(INIZIO[:4]), int(FINE[:4]) + 1):
        d = C / ("chiusi" if y >= CHIUSI else "aperti") / "giornaliere"
        for i in range(0, len(sim), 1000):
            p = d / f"{y}_{i // 1000:02d}.csv.gz"
            if p.exists(): continue
            r = []
            for k in range(i, min(i + 1000, len(sim)), 200):
                g = sim[k:k + 200]; a, e = sicure(g, f"{y}-01-01", min(f"{y}-12-31", FINE), "1Day", asof=min(f"{y}-12-31", FINE)); male += e; s, _ = sicure([z for z in g if z not in e], f"{y}-01-01", min(f"{y}-12-31", FINE), "1Day", adj="split", asof=min(f"{y}-12-31", FINE)) if a else ([], [])
                q = {(z, b["t"]): b["c"] for z, b in s}; r += [riga(z, b) + f",{q.get((z, b['t']), '')}" for z, b in a]
            scrivi(p, r, RIGA + ",c_split")
        print(y, "fatto", flush=True)
    if male: (C / "rifiutati.txt").write_text("\n".join(sorted(set(male))))
def tabella(C, y):
    import pandas as pd
    z = [pd.read_csv(p, dtype={"simbolo": str}, keep_default_na=False, na_values=[""]) for p in sorted((C / ("chiusi" if y >= CHIUSI else "aperti") / "giornaliere").glob(f"{y}_*.csv.gz"))]; x = pd.concat(z); x["d"] = x.t_utc.str[:10]; return x.drop_duplicates(["simbolo", "d"])
def scelte(C):
    """Per ogni seduta t: filtri e graduatorie con dati fino alla chiusura di t-1; l'unica cosa di t che si usa e' il prezzo di apertura."""
    import numpy as np, pandas as pd
    ann = range(int(INIZIO[:4]), int(FINE[:4]) + 1); prima = None; rg = np.random.default_rng(20261230)
    for y in ann:
        x = tabella(C, y); y0 = x; x = pd.concat([prima, x]) if prima is not None else x; prima = y0
        P = lambda c: x.pivot(index="d", columns="simbolo", values=c).astype(float); O, H, L, G, V, CS = map(P, ("o", "h", "l", "c", "v", "c_split")); f = CS / G; O, H, L, K = O * f, H * f, L * f, G * f       # corretti per i frazionamenti
        med = (G * V).rolling(20, min_periods=15).median().shift(1); k1 = K.ffill(limit=3).shift(1); esc = (H / L - 1).rolling(20, min_periods=15).mean().shift(1); ok = (med >= 2e7) & (G.shift(1) >= 5) & O.notna(); gap = (O / k1 - 1).where(ok); forza = gap.abs() / esc
        r63 = (K / K.shift(63) - 1).shift(1).where(ok); e21 = K.ewm(span=21, min_periods=21).mean().shift(1); m50 = K.rolling(50, min_periods=40).mean().shift(1); mx = H.rolling(10, min_periods=8).max().shift(1); giu = (k1 / mx - 1) / esc
        pull = r63.where((r63.rank(axis=1, pct=True) > .85) & (k1 > m50) & (k1 / e21 - 1).abs().lt(esc) & (giu < -1.5)); ieri = (forza.shift(1).where(gap.shift(1).abs() > .04)).where(ok); out = []
        for d in O.index[O.index.str[:4] == str(y)]:
            pre = {}
            def aggiungi(tipo, s): [pre.setdefault(k, tipo) for k in s if k not in pre]
            z = forza.loc[d][(gap.loc[d].abs() >= .04) & (gap.loc[d].abs() < .6)].dropna(); aggiungi("notizia", z.nlargest(8).index); aggiungi("giorno2", ieri.loc[d].dropna().nlargest(3).index); aggiungi("pullback", pull.loc[d].dropna().nlargest(5).index); u = [k for k in ok.columns[ok.loc[d]] if k not in pre]; aggiungi("caso", rg.choice(u, min(2, len(u)), replace=False) if u else [])
            out += [f"{d},{k},{t}" for k, t in pre.items()]
        scrivi(C / ("chiusi" if y >= CHIUSI else "aperti") / f"scelte_{y}.csv.gz", out, "giorno,simbolo,tipo"); print(y, len(out), "titoli-giorno", flush=True)
def minuti(C, quali="aperti"):
    """1 minuto dalle 9:30 alle 16:01 di New York (il minuto delle 16:00 contiene l'asta di chiusura) per il giorno scelto; per notizia e pullback anche la seduta dopo; piu' SPY e QQQ ogni giorno. Prezzi grezzi. Un file ogni 25 sedute."""
    import pandas as pd; from datetime import datetime; from zoneinfo import ZoneInfo
    ny = ZoneInfo("America/New_York"); utc = lambda d, h, m: datetime.fromisoformat(f"{d}T{h:02d}:{m:02d}:00").replace(tzinfo=ny).astimezone(ZoneInfo("UTC")).strftime("%Y-%m-%dT%H:%M:%SZ")
    for y in range(int(INIZIO[:4]), int(FINE[:4]) + 1):
        if (y >= CHIUSI) != (quali == "chiusi"): continue
        base = C / ("chiusi" if y >= CHIUSI else "aperti"); x = pd.read_csv(base / f"scelte_{y}.csv.gz", dtype=str, keep_default_na=False); gg = sorted(x.giorno.unique()); per = {g: set(s) for g, s in x.groupby("giorno").simbolo}; dopo = {g: set(s) for g, s in x[x.tipo.isin(["notizia", "pullback"])].groupby("giorno").simbolo}
        for i in range(0, len(gg), 25):
            p = base / "minuti" / f"{gg[i]}.csv.gz"
            if p.exists(): continue
            r = []
            for j in range(i, min(i + 25, len(gg))):
                s = sorted(per[gg[j]] | (dopo.get(gg[j - 1], set()) if j else set()) | {"SPY", "QQQ"}); a, _ = sicure(s, utc(gg[j], 9, 30), utc(gg[j], 16, 1), "1Min", asof=gg[j]); r += [riga(k, b) for k, b in a]
            scrivi(p, r)
        print(y, "minuti fatti", flush=True)
if __name__ == "__main__":
    if len(sys.argv) not in (3, 4) or sys.argv[1] not in ("assaggio", "giornaliere", "scelte", "minuti"): sys.exit(__doc__)
    globals()[sys.argv[1]](Path(sys.argv[2]), *sys.argv[3:])
