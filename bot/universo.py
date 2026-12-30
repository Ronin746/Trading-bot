#!/usr/bin/env python3
"""Elenco dei titoli, dal filtro pubblico di Yahoo Finance (yfinance.screen): azioni quotate a New York e Nasdaq, prezzo sopra 3 dollari, almeno 300.000 pezzi al giorno,
in ordine di controvalore medio a 3 mesi. Sono solo titoli ancora quotati: lo storico e' gonfiato da chi manca.
    python3 bot/universo.py      rifa' dati/universo.json"""
import json, sys, time
from datetime import date
from pathlib import Path
CASA = Path(__file__).resolve().parent.parent; FILE = CASA / "dati/universo.json"


def elenco():
    """[simbolo] dal piu' scambiato in giu', o lista vuota se Yahoo risponde solo in parte"""
    import yfinance as yf; from yfinance import EquityQuery as Q
    q = Q("and", [Q("is-in", ["exchange", "NMS", "NYQ", "ASE", "NGM", "NCM"]), Q("gt", ["avgdailyvol3m", 300000]), Q("gt", ["intradayprice", 3])]); out = {}; tot = None
    for da in range(0, 10000, 250):
        for prova in range(4):
            try: r = yf.screen(q, sortField="avgdailyvol3m", sortAsc=False, size=250, offset=da); break
            except Exception: r = None; time.sleep(10 * (prova + 1))
        if not r: return []
        tot = r["total"]
        for z in r["quotes"]:
            v, p = z.get("averageDailyVolume3Month"), z.get("regularMarketPrice")
            if z.get("quoteType") == "EQUITY" and v and p and "." not in z["symbol"]: out[z["symbol"]] = v * p
        if da + 250 >= tot or not r["quotes"]: break
        time.sleep(1)
    return sorted(out, key=lambda k: -out[k]) if tot and len(out) > .85 * tot else []


def rifai(storico=1700, giornaliero=650):
    e = elenco()
    if len(e) < 1500: return None
    u = json.loads(FILE.read_text()) if FILE.exists() else dict(storico=[]); vecchi = set(u["storico"]); nuovi = [s for s in e[:600] if s not in vecchi]
    u = dict(fonte="filtro azioni di Yahoo Finance, vedi bot/universo.py", aggiornato=str(date.today()), giornaliero=e[:giornaliero], storico=sorted(vecchi | set(nuovi)) if vecchi else sorted(e[:storico])); FILE.parent.mkdir(exist_ok=True); FILE.write_text(json.dumps(u)); return len(nuovi)


if __name__ == "__main__": n = rifai(); print("elenco non rinnovato: Yahoo ha risposto solo in parte" if n is None else f"elenco rinnovato, {n} nuovi"); sys.exit(2 if n is None else 0)
