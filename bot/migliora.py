#!/usr/bin/env python3
"""Il ciclo di miglioramento, una volta a settimana. Una modifica alla volta, provata contro la configurazione in uso.

    python3 migliora.py              rilegge il log, prova 8 idee, aggiorna i conti ombra, adotta o scarta, scrive la revisione
    python3 migliora.py --idee 12    quante idee provare
    python3 migliora.py --universo   prima rinnova l'elenco dei titoli piu' scambiati (circa 4 minuti; una volta al mese)

Tre porte, e servono tutte:
  1 scelta     2004-2020: meglio del bot in uso a parita' di rischio, nei due periodi, con costi doppi e coi valori vicini. La soglia del t
               sale col numero di prove fatte in tutto (`soglia1`): deve superare quello che la migliore di N idee inutili fa per caso
  2 conferma   dal 2021: dati mai usati per scegliere; la soglia sale a ogni apertura (10% di errore in tutto, diviso per le aperture)
  3 ombra      almeno 60 sedute vere dopo la proposta, con un conto finto a parte: si adotta solo se fa meglio del bot a parita' di rischio
Dopo un'adozione la configurazione di prima resta in ombra 60 sedute: se fa meglio si torna indietro.
Un conto "osservata" segue un'idea che non ha passato le porte, solo per raccogliere dati veri: non viene mai adottata.
    python3 migliora.py --osserva '{"parte.parametro": valore}' --perche "motivo"

Uscite: 0 fatto, 2 dati non pronti, 1 errore.
"""
import argparse, csv, json, math, sys, tempfile, time, warnings
from datetime import date, datetime, timedelta
from pathlib import Path
from statistics import NormalDist
import numpy as np, pandas as pd
sys.path.insert(0, str(Path(__file__).resolve().parent)); warnings.filterwarnings("ignore")
import calendario as K, conto as X, dati as DD
from esegui import leggi, conti, cfg_di, reg_di, CASA, STATO, REG
from nucleo import PANIERE, CONTESTO, insieme, misure, cambia
RIC = CASA / "ricerca"; ESP = RIC / "esperimenti.jsonl"; IDEE = RIC / "idee.json"
SCELTA = [("2004-01-02", "2014-12-31"), ("2015-01-01", "2020-12-31")]; CONFERMA = "2021-01-01"
ERRORE = 0.10; SEDUTE_OMBRA = 60; MAX_OMBRE = 3; PERDITA = 1.25


def esperimenti(): return [json.loads(r) for r in ESP.read_text().splitlines() if r.strip()] if ESP.exists() else []
def registra(x):
    x = dict(x); x["quando"] = datetime.now().isoformat(timespec="seconds")
    with open(ESP, "a") as f: f.write(json.dumps(x, ensure_ascii=False, default=float) + "\n")
    return x


def prove_fatte():
    """Tutte le varianti provate finora: quelle dei giri di ricerca (ricerca/conteggio.json) e quelle di questo ciclo."""
    return sum(g["varianti"] for g in leggi(RIC / "conteggio.json", {"giri": []})["giri"]) + sum(e.get("tipo") == "prova" and not e.get("nel_conteggio") for e in esperimenti())


def soglia1(n):
    """Il t che la migliore di n idee inutili supera una volta su due. Le varianti si somigliano: valgono come n^0,84 prove indipendenti,
    misura presa il 29/12/2026 rimescolando a blocchi i rendimenti di 1.898 varianti (prova del 29/12/2026)."""
    return max(1.64, NormalDist().inv_cdf(0.5 ** (1 / max(n, 1) ** 0.84)))


def storico(fine):
    p = Path(tempfile.gettempdir()) / f"tb_storico_{fine}.pkl"          # solo per rifare il giro nella stessa giornata
    u = DD.universo(); sim = PANIERE + CONTESTO + DD.ETF_ALTRI + sorted(set(u["storico"]) | set(u["giornaliero"]))
    if p.exists(): x = pd.read_pickle(p)
    else: x = DD.scarica(sim, "2002-06-01", fine); pd.to_pickle(x, p)
    pieni = x["Close"].notna().any().mean()
    if pieni < .9 or x["Close"]["SPY"].dropna().index[-1].date() != fine: raise DD.DatiNonPronti(f"storico incompleto: {pieni:.0%} dei titoli")
    return DD.in_matrici(x, fine, 30)


def scarto(a, b, tasso):
    """Vantaggio annuo di a su b, portati allo stesso rischio, e il suo t (Newey-West, 10 ritardi)."""
    x, y = a - tasso, b - tasso; z = x * (y.std() / x.std()) - y; n = len(z); m = z.mean(); e = z - m; v = (e @ e) / n
    for k in range(1, min(11, n)): v += 2 * (1 - k / 11) * (e[k:] @ e[:-k]) / n
    return m * 252 * 100, m / math.sqrt(max(v, 1e-18) / n)


def perdita(r): e = np.cumprod(1 + r); return (e / np.maximum.accumulate(np.r_[1, e])[1:] - 1).min()


def vicini(cfg, mod):
    """La stessa modifica con il valore poco sotto e poco sopra: un vantaggio che c'e' in un punto solo e' un caso."""
    if len(mod) != 1: return []
    (k, v), = mod.items(); out = []
    if isinstance(v, bool) or not isinstance(v, (int, float)) or v == 0: return []
    for f in (.8, 1.25):
        w = max(1, round(v * f)) if isinstance(v, int) else round(v * f, 4)
        if k.startswith("quote."): w = min(w, 1.0)
        if w != v: out.append({k: w})
    return out


def quote_ok(cfg):
    """Quando si accende o si allarga una parte, le altre si stringono in proporzione: il totale non passa mai il 100%."""
    q = cfg["quote"]; s = sum(q.values())
    if s > 1: cfg["quote"] = {k: round(v / s, 4) for k, v in q.items()}
    return cfg


class Banco:
    def __init__(s, d, cfg):
        s.d = d; s.cfg = cfg; s.memo = {}; s.t0 = int(np.searchsorted(d.date, np.datetime64("2004-01-01"))); s.base = {c: s.r(cfg, c) for c in (1, 2)}
    def r(s, cfg, costi=1): return insieme(s.d, quote_ok(cfg), s.t0, costi, s.memo)[0]
    def m(s, a, b="2100-01-01"): return (s.d.date >= np.datetime64(a)) & (s.d.date <= np.datetime64(b))

    def porta1(s, mod):
        r = s.r(cambia(s.cfg, mod)); d = s.d; tutto = s.m(SCELTA[0][0], SCELTA[1][1]); v, t = scarto(r[tutto], s.base[1][tutto], d.tasso[tutto])
        due = [scarto(r[s.m(*p)], s.base[1][s.m(*p)], d.tasso[s.m(*p)])[0] for p in SCELTA]; pm = perdita(r[tutto]) / perdita(s.base[1][tutto])
        o = dict(vantaggio=round(v, 2), t=round(t, 2), periodi=[round(x, 2) for x in due], perdita_rel=round(pm, 2)); no = []
        z = soglia1(prove_fatte() + 1); o["soglia"] = round(z, 2)
        if t < z: no.append(f"vantaggio non distinguibile dal caso (t {t:.2f}, soglia {z:.2f})")
        if min(due) <= 0: no.append("non regge in tutti e due i periodi")
        if pm > PERDITA: no.append("perdita massima troppo piu' grande")
        if not no:
            c2 = scarto(s.r(cambia(s.cfg, mod), 2)[tutto], s.base[2][tutto], d.tasso[tutto])[0]; o["costi_doppi"] = round(c2, 2)
            if c2 <= 0: no.append("sparisce con costi doppi")
            vic = [scarto(s.r(cambia(s.cfg, x))[tutto], s.base[1][tutto], d.tasso[tutto])[0] for x in vicini(s.cfg, mod)]
            if vic: o["vicini"] = [round(x, 2) for x in vic]
            if vic and np.mean(vic) <= 0: no.append("i valori vicini non migliorano")
        return o, no

    def porta2(s, mod, aperture):
        r = s.r(cambia(s.cfg, mod)); m = s.m(CONFERMA); v, t = scarto(r[m], s.base[1][m], s.d.tasso[m]); z = NormalDist().inv_cdf(1 - ERRORE / aperture); pm = perdita(r[m]) / perdita(s.base[1][m])
        o = dict(vantaggio=round(v, 2), t=round(t, 2), soglia=round(z, 2), apertura=aperture, perdita_rel=round(pm, 2)); no = []
        if t < z: no.append(f"non confermata dal 2021 (t {t:.2f}, soglia {z:.2f})")
        if pm > PERDITA: no.append("perdita massima troppo piu' grande dal 2021")
        return o, no


# ------------------------------------------------------------------ il log
def dal_vivo(b: Banco):
    """Come va il conto simulato rispetto a quello che lo storico faceva aspettare; e quale parte va peggio."""
    p = REG / "capitale.csv"
    if not p.exists(): return dict(sedute=0), []
    c = pd.read_csv(p); n = len(c) - 1; o = dict(sedute=n)
    if n < 1: return o, []
    r = c.rend_pct.to_numpy()[1:] / 100; tot = np.prod(1 + r) - 1; o.update(rendimento=round(tot * 100, 2), spy=round((np.prod(1 + c.spy_pct.to_numpy()[1:] / 100) - 1) * 100, 2), perdita_max=round(perdita(r) * 100, 2))
    h = b.base[1][b.t0 + 1:]; g = np.random.default_rng(7); L = 20; k = math.ceil(n / L); i = g.integers(0, len(h) - L, (4000, k)); s = np.prod(1 + h[(i[:, :, None] + np.arange(L)).reshape(4000, -1)[:, :n]], 1) - 1
    o["percentile"] = round(float((s < tot).mean() * 100), 1); o["attesa_90"] = [round(float(x) * 100, 1) for x in np.quantile(s, [.05, .95])]
    giorni = np.searchsorted(b.d.date, c.data.to_numpy()[1:].astype("datetime64[D]")); giorni = np.minimum(giorni, b.d.T - 1); o["scarto_dal_modello"] = round(float((tot - (np.prod(1 + b.base[1][giorni]) - 1)) * 100), 2)
    peggiori = []; q = REG / "operazioni.csv"
    if q.exists():
        x = pd.read_csv(q); x["ris"] = pd.to_numeric(x.risultato_usd, errors="coerce")
        chi = x[x.azione.isin(["CHIUDE", "RIDUCE"])]; o["chiuse"] = int((x.azione == "CHIUDE").sum()); o["costi_usd"] = round(float(x.costo_usd.sum()), 2)
        if len(chi): g = chi.groupby("parte").ris; o["per_parte_usd"] = g.sum().round(0).to_dict(); o["vinti_pct"] = round(float((chi.ris > 0).mean() * 100)); peggiori = list(g.mean().sort_values().index)
    return o, peggiori


def scegli_idee(cfg, n, peggiori, fatti):
    """Prima le idee sulla parte che nel log va peggio, poi le altre in ordine. Niente modifiche a caso: ogni prova in piu' alza la soglia."""
    prov = {json.dumps(e["mod"], sort_keys=True) for e in fatti if "mod" in e}
    def uguale(mod): return cambia(cfg, mod) == cfg
    cat = [i for i in json.loads(IDEE.read_text()) if not any(k.startswith(("costi", "versione")) for k in i["mod"]) and json.dumps(i["mod"], sort_keys=True) not in prov and not uguale(i["mod"])]
    if peggiori: cat.sort(key=lambda i: 0 if any(k.split(".")[0] == peggiori[0] or k == f"quote.{peggiori[0]}" for k in i["mod"]) else 1)
    return cat[:n]


# ------------------------------------------------------------------ ombre
def valuta_ombre(cfg, righe):
    c = conti(); camp = pd.read_csv(REG / "capitale.csv").set_index("data") if (REG / "capitale.csv").exists() else None
    for n in list(c["ombre"]):
        info = leggi(STATO / n / "info.json"); p = reg_di(n) / "capitale.csv"
        if not p.exists() or camp is None: righe.append(f"- {n}: appena partita."); continue
        o = pd.read_csv(p).set_index("data"); g = o.index[1:].intersection(camp.index); k = len(g)
        if k < SEDUTE_OMBRA: righe.append(f"- {n}: {k} sedute su {SEDUTE_OMBRA}, {(o.capitale.iloc[-1] / o.capitale.iloc[0] - 1) * 100:+.2f}%."); continue
        a, b = o.rend_pct[g].to_numpy() / 100, camp.rend_pct[g].to_numpy() / 100; v, t = scarto(a, b, np.zeros(k)); ok = v > 0 and perdita(a) >= PERDITA * perdita(b) - .005
        
        if info["genere"] == "osservata": righe.append(f"- {n}, solo osservata: {v:+.1f} punti l'anno a parita' di rischio in {k} sedute (t {t:.1f})."); continue
        esito = dict(tipo="ombra", nome=n, mod=info["mod"], sedute=k, vantaggio=round(v, 2), t=round(t, 2)); c["ombre"].remove(n)
        if ok:
            st = leggi(STATO / "campione/conto.json"); vecchia = st["versione"]; nuova = max([e.get("versione", 1) for e in esperimenti()] + [vecchia]) + 1; nc = leggi(STATO / n / "config.json"); nc["versione"] = nuova
            X.scrivi_json(STATO / f"versioni/v{vecchia}.json", cfg); X.scrivi_json(STATO / f"versioni/v{nuova}.json", nc); X.scrivi_json(STATO / "campione/config.json", nc)
            st["versione"] = nuova; st["avviato"] = False; X.scrivi_json(STATO / "campione/conto.json", st); esito.update(esito="ADOTTATA", versione=nuova); righe.append(f"- {n}: **adottata** (configurazione {nuova}), {v:+.1f} punti l'anno a parita' di rischio in {k} sedute.")
            if info["genere"] == "sfidante": c["ombre"] = [m for m in c["ombre"] if leggi(STATO / m / "info.json")["genere"] != "precedente"]; crea_ombra(c, cfg, info["mod"], "precedente", f"config_{vecchia}")
            X.scrivi_json(STATO / "conti.json", c); registra(esito); return True
        esito.update(esito="SCARTATA"); registra(esito); righe.append(f"- {n}: scartata dopo {k} sedute vere, {v:+.1f} punti l'anno a parita' di rischio.")
    X.scrivi_json(STATO / "conti.json", c); return False


def crea_ombra(c, cfg, mod, genere, nome):
    st = X.nuovo(100000.0, nome); X.scrivi_json(STATO / nome / "conto.json", st); X.scrivi_json(STATO / nome / "config.json", cfg); X.scrivi_json(STATO / nome / "info.json", dict(mod=mod, genere=genere, da=str(date.today()))); c["ombre"].append(nome)


def rinnova_universo(fine):
    """I titoli piu' scambiati adesso. Chi esce dal listino resta nell'elenco storico."""
    import universo
    n = universo.rifai(); return "elenco dei titoli non rinnovato: Yahoo ha risposto solo in parte" if n is None else f"elenco dei titoli rinnovato: {n} nuovi"


def main():
    a = argparse.ArgumentParser(); a.add_argument("--idee", type=int, default=8); a.add_argument("--universo", action="store_true"); a.add_argument("--osserva"); a.add_argument("--perche", default=""); a = a.parse_args()
    if a.osserva:
        mod = json.loads(a.osserva); c = conti(); cfg = cfg_di("campione"); nome = "osservata_" + datetime.now().strftime("%y%m%d_%H%M"); nc = quote_ok(cambia(cfg, mod)); nc["versione"] = nome
        if any(leggi(STATO / m / "info.json")["mod"] == mod for m in c["ombre"]): print("Gia' seguita."); return 0
        crea_ombra(c, nc, mod, "osservata", nome); X.scrivi_json(STATO / "conti.json", c); registra(dict(tipo="osservata", nome=nome, mod=mod, perche=a.perche)); print(f"Conto {nome} creato: solo osservazione, non sara' adottato."); return 0
    fine = K.ultima_chiusa(); ini = time.time(); righe = []; RIC.mkdir(exist_ok=True)
    if not (STATO / "campione/conto.json").exists(): print("Prima serve bot/avvia.py"); return 1
    try:
        nota = rinnova_universo(fine) if a.universo else ""; d = storico(fine)
    except DD.DatiNonPronti as e: print(f"DATI NON PRONTI: {e}. Nessun file cambiato."); return 2
    cfg = cfg_di("campione"); ombre = []; cambiato = valuta_ombre(cfg, ombre); cfg = cfg_di("campione"); b = Banco(d, cfg); fatti = esperimenti(); vivo, peg = dal_vivo(b)
    spy = np.nan_to_num(d.C[:, d.ix["SPY"]] / d.prima[:, d.ix["SPY"]] - 1); c = conti(); esiti = []
    for i in scegli_idee(cfg, a.idee, peg, fatti):
        o, no = b.porta1(i["mod"]); e = dict(tipo="prova", mod=i["mod"], perche=i["perche"], contro=cfg["versione"], scelta=o, dati_fino=str(fine))
        if no: e.update(esito="SCARTATA", porta=1, motivo="; ".join(no))
        else:
            ap = 1 + sum(1 for x in esperimenti() if x.get("tipo") == "apertura" or "conferma" in x); o2, no2 = b.porta2(i["mod"], ap); e["conferma"] = o2
            if no2: e.update(esito="SCARTATA", porta=2, motivo="; ".join(no2))
            elif sum(1 for m in c["ombre"] if leggi(STATO / m / "info.json")["genere"] == "sfidante") >= MAX_OMBRE: e.update(esito="IN ATTESA", porta=3, motivo="gia' tre conti ombra aperti")
            else:
                nome = "ombra_" + datetime.now().strftime("%y%m%d") + f"_{len(esiti) + 1}"; nc = quote_ok(cambia(cfg, i["mod"])); nc["versione"] = nome; crea_ombra(c, nc, i["mod"], "sfidante", nome); X.scrivi_json(STATO / "conti.json", c); e.update(esito="IN OMBRA", porta=3, nome=nome, motivo=f"promossa: ora {SEDUTE_OMBRA} sedute vere")
        esiti.append(registra(e))
    # revisione leggibile
    def riga(e): return f"- {', '.join(f'{k} = {v}' for k, v in e['mod'].items())}: **{e['esito'].lower()}**, {e['motivo']}. ({e['perche']})"
    tot = esperimenti(); pr = [e for e in tot if e["tipo"] == "prova"]; m1, m2 = b.m(SCELTA[0][0], SCELTA[1][1]), b.m(CONFERMA)
    T = [f"# Revisione del {date.today()}", "", f"Configurazione in uso: {cfg['versione']}. {nota}", "", "## Conto simulato", ""]
    T.append("Nessuna seduta ancora registrata." if vivo["sedute"] < 1 else f"{vivo['sedute']} sedute, {vivo['rendimento']:+.2f}% contro SPY {vivo['spy']:+.2f}%. Percentile {vivo['percentile']:.0f} di quello che lo storico faceva aspettare (90% dei casi tra {vivo['attesa_90'][0]}% e {vivo['attesa_90'][1]}%). Chiuse {vivo.get('chiuse', 0)}, costi {vivo.get('costi_usd', 0)} $.")
    if vivo.get("per_parte_usd"): T.append("Risultato chiuso per parte, in dollari: " + ", ".join(f"{k} {v:+.0f}" for k, v in vivo["per_parte_usd"].items()) + ".")
    T.append(f"Prove fatte in tutto, giri di ricerca compresi: {prove_fatte()}. Soglia della prima porta: t {soglia1(prove_fatte()):.2f}.")
    T += ["", "## Conti ombra", ""] + (ombre or ["Nessuno aperto."]) + ["", f"## Idee provate oggi ({len(esiti)})", ""] + [riga(e) for e in esiti]
    T += ["", "## La configurazione in uso sullo storico", "", f"- 2004-2020: {json.dumps(misure(b.base[1][m1], d.tasso[m1], spy[m1]))}", f"- dal 2021: {json.dumps(misure(b.base[1][m2], d.tasso[m2], spy[m2]))}", f"- SPY dal 2021: {json.dumps(misure(spy[m2], d.tasso[m2]))}",
          "", f"In tutto: {len(pr)} idee provate, {sum(e['esito'] == 'SCARTATA' for e in pr)} scartate, {sum(1 for e in tot if e.get('esito') == 'ADOTTATA')} adottate, dati dal 2021 aperti {sum(1 for x in tot if x.get('tipo') == 'apertura' or 'conferma' in x)} volte."]
    f = CASA / "risultati" / f"revisione_{date.today()}.md"; f.parent.mkdir(exist_ok=True); f.write_text("\n".join(T) + "\n"); print("\n".join(T)); print(f"\n({time.time() - ini:.0f} s, scritta in {f.name})")
    if vivo["sedute"] >= 20 and vivo["percentile"] < 2.5: print("NOVITA': ATTENZIONE, il conto va peggio del 97,5% di quello che lo storico faceva aspettare")
    if cambiato: print("NOVITA': configurazione cambiata")
    for e in esiti:
        if e["esito"] == "IN OMBRA": print(f"NOVITA': una modifica ha passato le prove sullo storico ed e' ora in ombra: {e['mod']}")
    return 0


if __name__ == "__main__": sys.exit(main())
