#!/usr/bin/env python3
"""Prove da passare dopo ogni modifica al codice del bot (non serve dopo un cambio di configurazione):
 1 il motore veloce della ricerca e il conto simulato danno lo stesso risultato sul 2004-2020
 2 la configurazione 1 da' ancora i numeri registrati in ricerca/riferimento.json
 3 nessun segnale cambia se si toglie il futuro (niente dati di domani nelle decisioni di oggi)
"""
import copy, json, sys; from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np, calendario as K, conto as X, migliora as M
from nucleo import BASE, PESI, EVENTI, insieme, misure
d = M.storico(K.ultima_chiusa()); t0, t1 = (int(np.searchsorted(d.date, np.datetime64(x))) for x in ("2004-01-01", "2021-01-01")); s = slice(t0, t1)
r, _ = insieme(d, BASE, t0); c = X.Conto(X.nuovo(100000.0, 1), BASE).prepara(d)
for t in range(t0, t1): c.seduta(t)
q = np.array([x["capitale"] for x in c.cap]); rc = np.r_[0, q[1:] / q[:-1] - 1]; a, b = misure(r[s], d.tasso[s]), misure(rc, d.tasso[s]); co = np.corrcoef(rc, r[s])[0, 1]
ok = [co > .99 and abs(a["annuo"] - b["annuo"]) < .4]; print("1 motori:", "bene" if ok[0] else "MALE", f"correlazione {co:.4f}, {a['annuo']}% e {b['annuo']}% l'anno")
f = M.RIC / "riferimento.json"
if not f.exists(): X.scrivi_json(f, a)
z = json.loads(f.read_text()); ok.append(abs(z["annuo"] - a["annuo"]) < .5 and abs(z["sharpe"] - a["sharpe"]) < .07); print("2 riferimento:", "bene" if ok[1] else "MALE", a, "atteso", z)
k = d.T - 300; e = copy.copy(d); e._m = {}; e.T = k
for n in ("date", "fatt", "grezzo", "O", "H", "L", "C", "V", "DV", "rango", "prima", "tasso"): setattr(e, n, getattr(d, n)[:k])
no = []
for n in BASE["quote"]:
    if n in PESI: u, v = PESI[n](d, BASE[n]), PESI[n](e, BASE[n]); g = np.allclose(u[0][k - 40:k], v[0][-40:], atol=1e-9) and (u[1][k - 40:k] == v[1][-40:]).all()
    else: u, v = EVENTI[n](d, BASE[n])[0], EVENTI[n](e, BASE[n])[0]; g = np.allclose(u[k - 40:k], v[-40:], atol=1e-9, equal_nan=True)
    if not g: no.append(n)
ok.append(not no); print("3 senza futuro:", "bene" if not no else f"MALE: {no}"); sys.exit(0 if all(ok) else 1)
