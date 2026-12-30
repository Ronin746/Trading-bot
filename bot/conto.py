"""Il conto simulato: niente ordini veri, nessun broker. Stesso codice per il bot e per i conti ombra del ciclo di miglioramento."""
import csv, json, os
from pathlib import Path
import numpy as np
from nucleo import PESI, EVENTI, taglie, pesi_cassa

COL_OPER = ["id", "decisa", "eseguita", "parte", "azione", "simbolo", "quantita", "prezzo_apertura", "prezzo", "costo_usd", "valore_usd",
            "motivo", "ingresso", "giorni", "risultato_usd", "risultato_pct", "cassa_dopo", "versione"]
COL_CAP = ["data", "capitale", "cassa", "investito_pct", "posizioni", "rend_pct", "spy_pct", "capitale_spy", "perdita_dal_max_pct", "versione"]


def nuovo(capitale, versione): return dict(capitale=capitale, cassa=capitale, posizioni={}, ordini=[], ultima=None, capitale_iniziale=capitale, spy=capitale, massimo=capitale, versione=versione)


class Conto:
    def __init__(s, stato, cfg): s.s = stato; s.cfg = cfg; s.oper = []; s.cap = []; s.avvisi = []

    # ---- segnali di tutte le parti attive, una volta per blocco di dati
    def prepara(s, d):
        s.d = d; s.W = {}; s.E = {}
        for n, q in s.cfg["quote"].items():
            if q <= 0: continue
            if n in PESI: s.W[n] = PESI[n](d, s.cfg[n])
            else: s.E[n] = EVENTI[n](d, s.cfg[n]) + (taglie(d, s.cfg[n]),)
        if s.cfg.get("cassa", {}).get("attiva"): s.W["cassa"] = pesi_cassa(d, s.cfg)
        return s

    def _costo(s, i): return s.cfg["costi"]["etf"] if s.d.etf[i] else s.cfg["costi"]["azioni"]

    def _scrivi(s, t, o, azione, q, ap, pr, costo, pos=None, ris=None):
        d = s.d; data = str(d.date[t])
        q, ap, pr, costo = float(q), float(ap), float(pr), float(costo)
        s.oper.append(dict(id=f"{data}|{o['parte']}|{o['simbolo']}|{azione}", decisa=o.get("decisa", data), eseguita=data, parte=o["parte"], azione=azione, simbolo=o["simbolo"],
            quantita=round(q, 4), prezzo_apertura=round(ap, 4), prezzo=round(pr, 4), costo_usd=round(costo, 2), valore_usd=round(q * pr, 2), motivo=o["motivo"],
            ingresso=pos["data"] if pos else "", giorni=int(np.busday_count(pos["data"], data)) if pos else "", risultato_usd="" if ris is None else round(float(ris[0]), 2),
            risultato_pct="" if ris is None else round(float(ris[1]) * 100, 2), cassa_dopo=round(float(s.s["cassa"]), 2), versione=s.s["versione"]))

    def _vendi(s, t, k, q, ap, motivo, decisa=None, pr=None):
        p = s.s["posizioni"][k]; i = s.d.ix[p["simbolo"]]; pr = (pr or ap) * (1 - s._costo(i)); q = min(q, p["q"])
        ris = (q * (pr - p["pm"]), pr / p["pm"] - 1); s.s["cassa"] += q * pr; tutto = q >= p["q"] * .9999
        s._scrivi(t, dict(parte=p["parte"], simbolo=p["simbolo"], motivo=motivo, decisa=decisa or str(s.d.date[t])), "CHIUDE" if tutto else "RIDUCE", q, ap, pr, q * (ap - pr) if ap > pr else q * ap * s._costo(i), p, ris)
        if tutto: del s.s["posizioni"][k]
        else: p["q"] -= q

    def _compra(s, t, o, q, ap):
        i = s.d.ix[o["simbolo"]]; pr = ap * (1 + s._costo(i)); k = f"{o['parte']}|{o['simbolo']}"; s.s["cassa"] -= q * pr; p = s.s["posizioni"].get(k)
        if p: p["pm"] = (p["pm"] * p["q"] + pr * q) / (p["q"] + q); p["q"] += q; az = "AUMENTA"
        else:
            s.s["posizioni"][k] = dict(parte=o["parte"], simbolo=o["simbolo"], q=q, pm=pr, data=str(s.d.date[t]), sedute=0, ultimo=ap, max=ap, stop=pr * (1 - o["stop"]) if o.get("stop") else 0.0, esci=None); az = "APRE"
        s._scrivi(t, o, az, q, ap, pr, q * (pr - ap))

    # ---- una seduta: esegue gli ordini all'apertura, valuta alla chiusura, decide gli ordini per la seduta dopo
    def seduta(s, t):
        d = s.d; st = s.s; data = str(d.date[t]); grz = lambda X, i: X[t, i] / d.fatt[t, i] * d.dopo[t, i]   # prezzo di quel giorno, senza i frazionamenti venuti dopo
        if st["ultima"] and data <= st["ultima"]: return
        prima = st["capitale"]
        if st["ultima"]: st["cassa"] += max(st["cassa"], 0) * float(d.tasso[t])
        # dividendi e frazionamenti delle posizioni aperte da ieri
        for k, p in st["posizioni"].items():
            i = d.ix.get(p["simbolo"])
            if i is None: continue
            f = d.fraz[t, i]
            if f and f > 0 and f != 1:
                p["q"] *= f
                for c in ("pm", "ultimo", "max", "stop"): p[c] /= f
                s.avvisi.append(f"{data} {p['simbolo']}: frazionamento {f:g}")
            if d.div[t, i] > 0:
                dv = float(d.div[t, i] * d.dopo[t, i]); inc = p["q"] * dv; st["cassa"] += inc
                s._scrivi(t, dict(parte=p["parte"], simbolo=p["simbolo"], motivo=f"dividendo lordo {dv:.4g} per azione"), "DIVIDENDO", p["q"], dv, dv, 0)
        # ordini: prima le vendite
        resta = []; acq = []
        for o in st["ordini"]:
            i = d.ix.get(o["simbolo"]); ap = grz(d.O, i) if i is not None else np.nan; k = f"{o['parte']}|{o['simbolo']}"; p = st["posizioni"].get(k)
            if not np.isfinite(ap):
                o["attesa"] = o.get("attesa", 0) + 1
                if o["tipo"] == "chiudi" and p and o["attesa"] >= 5:
                    s._vendi(t, k, p["q"], p["ultimo"], "titolo senza prezzi da 5 sedute, chiuso all'ultimo prezzo", o["decisa"])
                elif o["attesa"] < 5 and (o["tipo"] == "chiudi" and p): resta.append(o)
                else: s.avvisi.append(f"{data} {o['simbolo']}: ordine annullato, nessun prezzo di apertura")
                continue
            if o["tipo"] == "chiudi":
                if p: s._vendi(t, k, p["q"], ap, o["motivo"], o["decisa"])
            else:                                                     # porta il valore a o["usd"]
                q = o["usd"] / ap - (p["q"] if p else 0)
                if q < 0: s._vendi(t, k, -q, ap, o["motivo"], o["decisa"])
                elif q > 0: acq.append((o, q, ap))
        st["ordini"] = resta
        serve = sum(q * ap * 1.001 for _, q, ap in acq); f = min(1.0, max(st["cassa"], 0) / serve) if serve > 0 else 1.0
        for o, q, ap in acq:
            if q * f * ap >= 20: s._compra(t, o, q * f, ap)
        # stop intraday e valutazione alla chiusura
        for k, p in list(st["posizioni"].items()):
            i = d.ix.get(p["simbolo"]); c = grz(d.C, i) if i is not None else np.nan; p["sedute"] += 1
            if not np.isfinite(c):
                p["senza"] = p.get("senza", 0) + 1
                if p["senza"] >= 5: s._vendi(t, k, p["q"], p["ultimo"], "titolo senza prezzi da 5 sedute, chiuso all'ultimo prezzo")
                continue
            p["senza"] = 0
            if p["stop"] and grz(d.L, i) <= p["stop"]:
                s._vendi(t, k, p["q"], min(grz(d.O, i), p["stop"]) if p["sedute"] > 1 else p["stop"], "stop"); continue
            p["ultimo"] = c; p["max"] = max(p["max"], c)
        val = sum(p["q"] * p["ultimo"] for p in st["posizioni"].values()); E = st["cassa"] + val; st["capitale"] = E; st["massimo"] = max(st["massimo"], E)
        j = d.ix["SPY"]; rs = d.C[t, j] / d.prima[t, j] - 1 if st["ultima"] else 0.0; st["spy"] *= 1 + rs
        s.cap.append({k: round(float(v), 3) for k, v in dict(capitale=E, cassa=st["cassa"], investito_pct=val / E * 100, rend_pct=(E / prima - 1) * 100, spy_pct=rs * 100, capitale_spy=st["spy"],
                                                          perdita_dal_max_pct=(E / st["massimo"] - 1) * 100).items()} | dict(data=data, posizioni=len(st["posizioni"]), versione=st["versione"]))
        st["ultima"] = data; s._decidi(t, E)

    def _decidi(s, t, E):
        d = s.d; st = s.s; data = str(d.date[t]); quote = dict(s.cfg["quote"]); quote["cassa"] = 1.0 if s.cfg.get("cassa", {}).get("attiva") else 0.0; gia = {(o["parte"], o["simbolo"]) for o in st["ordini"]}
        def ordine(parte, sim, tipo, motivo, **k):
            if (parte, sim) not in gia: st["ordini"].append(dict(parte=parte, simbolo=sim, tipo=tipo, motivo=motivo, decisa=data, **k)); gia.add((parte, sim))
        primo = not st.get("avviato"); 
        for k, p in st["posizioni"].items():
            if quote.get(p["parte"], 0) <= 0: ordine(p["parte"], p["simbolo"], "chiudi", "parte spenta")
        for n, (W, rb) in s.W.items():
            if not (rb[t] or primo): continue
            tieni = {d.sim[i]: W[t, i] for i in np.where(W[t] > 0)[0]}
            mot = {"regime": f"regime: investito {W[t].sum() * 100:.0f}%", "trend": "trend: sopra le medie, peso inverso alla volatilita'", "momentum": "momentum: tra i piu' forti", "cassa": "cassa ferma in Treasury, curva in salita"}[n]
            for k, p in list(st["posizioni"].items()):
                if p["parte"] == n and p["simbolo"] not in tieni: ordine(n, p["simbolo"], "chiudi", {"regime": mot, "trend": "trend: sotto le medie", "momentum": "momentum: fuori dai piu' forti", "cassa": "cassa: curva piatta o soldi serviti ad altre parti"}[n])
            for sim, w in tieni.items():
                p = st["posizioni"].get(f"{n}|{sim}"); ora = p["q"] * p["ultimo"] if p else 0; usd = quote[n] * w * E
                if abs(usd - ora) >= .005 * quote[n] * E: ordine(n, sim, "porta", mot, usd=usd)
        for n, (punti, usc, stop, scia, mg, tg) in s.E.items():
            c = s.cfg[n]; aperte = {p["simbolo"]: p for p in st["posizioni"].values() if p["parte"] == n}
            for sim, p in aperte.items():
                i = d.ix.get(sim)
                if i is None: continue
                if scia is not None and np.isfinite(scia[t, i]): p["stop"] = max(p["stop"], p["max"] * (1 - scia[t, i]))
                if usc is not None and usc[t, i]: ordine(n, sim, "chiudi", f"{n}: rimbalzo fatto, chiusura sopra la media a {c.get('uscita')} giorni")
                elif p["sedute"] >= mg: ordine(n, sim, "chiudi", f"{n}: {mg} sedute, tempo scaduto")
            esce = {o["simbolo"] for o in st["ordini"] if o["parte"] == n and o["tipo"] == "chiudi"}
            liberi = c["max_pos"] - len(aperte) + len(esce & set(aperte)); usato = sum(p["q"] * p["ultimo"] for x, p in aperte.items() if x not in esce)
            idx = np.where(np.isfinite(punti[t]))[0]
            for i in idx[np.argsort(-punti[t][idx], kind="stable")]:
                if liberi <= 0: break
                sim = d.sim[i]
                if sim in aperte: continue
                taglia = quote[n] * E * tg[t, i]; usd = min(taglia, quote[n] * E - usato)
                if usd < .2 * taglia: break
                mot = {"rimbalzi_etf": f"rimbalzi ETF: RSI2 {d.rsi2()[t, i]:.1f}", "rimbalzi": f"rimbalzi: RSI2 {d.rsi2()[t, i]:.1f}, sopra la media a {c.get('media')} giorni", "rotture": f"rotture: massimo a {c.get('massimo')} sedute", "gap": f"gap: apertura +{(d.O[t, i] / d.prima[t, i] - 1) * 100:.0f}% con volume"}[n]
                ordine(n, sim, "porta", mot, usd=usd, **({"stop": float(stop[t, i])} if stop is not None and np.isfinite(stop[t, i]) else {})); usato += usd; liberi -= 1
        st["avviato"] = True


# ------------------------------------------------------------------ file
def scrivi_json(p, x):
    p = Path(p); p.parent.mkdir(parents=True, exist_ok=True); tmp = p.with_name(f".{p.name}.{os.getpid()}.tmp"); tmp.write_text(json.dumps(x, indent=1, ensure_ascii=False, default=float)); os.replace(tmp, p)


def accoda(p, col, righe, chiave):
    """Aggiunge righe a un CSV senza doppioni: se un giro si ferma a meta', quello dopo non riscrive le stesse operazioni."""
    p = Path(p); p.parent.mkdir(parents=True, exist_ok=True); viste = set()
    if p.exists():
        with open(p, newline="") as f: viste = {r[chiave] for r in csv.DictReader(f)}
    righe = [r for r in righe if r[chiave] not in viste]
    with open(p, "a", newline="") as f:
        w = csv.DictWriter(f, col)
        if not viste and f.tell() == 0: w.writeheader()
        w.writerows(righe)
    return len(righe)
