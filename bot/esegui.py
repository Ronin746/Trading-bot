#!/usr/bin/env python3
"""Il giro di ogni giorno, dopo la chiusura di New York. Soldi finti: qui dentro non c'e' nessun collegamento a un broker.

    python3 esegui.py            porta tutti i conti (bot e ombre) all'ultima seduta chiusa
    python3 esegui.py --stato    solo il riepilogo, senza scaricare niente

Uscite: 0 fatto (o gia' fatto), 2 dati non pronti: nessun file cambiato, si riprova piu' tardi, 1 errore.
"""
import csv, fcntl, json, subprocess, sys, warnings
from datetime import date
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parent))
warnings.filterwarnings("ignore")
import calendario as K
import conto as X
from nucleo import completa
CASA = Path(__file__).resolve().parent.parent; STATO = CASA / "stato"; REG = CASA / "registro"


def leggi(p, altro=None): return json.loads(Path(p).read_text()) if Path(p).exists() else altro
def conti(): return leggi(STATO / "conti.json", {"campione": "campione", "ombre": []})
def cfg_di(nome): return completa(leggi(STATO / nome / "config.json"))
def reg_di(nome): return REG if nome == "campione" else REG / "ombre" / nome


def riepilogo(nome="campione"):
    st = leggi(STATO / nome / "conto.json")
    if not st or not st["ultima"]: return "Il conto simulato non e' ancora partito."
    E = st["capitale"]; r = [f"Conto simulato {'del bot' if nome == 'campione' else nome}, chiusura del {st['ultima']}: {E:,.0f} $ ({(E / st['capitale_iniziale'] - 1) * 100:+.2f}%), SPY {(st['spy'] / st['capitale_iniziale'] - 1) * 100:+.2f}%, "
         f"dal massimo {(E / st['massimo'] - 1) * 100:.1f}%, cassa {st['cassa'] / E * 100:.0f}%, configurazione {st['versione']}."]
    for n in ("regime", "trend", "rimbalzi", "momentum", "rotture", "gap", "rimbalzi_etf", "cassa"):
        pp = [p for p in st["posizioni"].values() if p["parte"] == n]
        if pp: r.append(f"- {n}: " + ", ".join(f"{p['simbolo']} {(p['ultimo'] / p['pm'] - 1) * 100:+.1f}%" for p in sorted(pp, key=lambda p: -p["q"] * p["ultimo"])))
    if st["ordini"]: r.append("- ordini simulati per la prossima apertura: " + ", ".join(f"{'chiude' if o['tipo'] == 'chiudi' else 'porta a %.0f $' % o['usd']} {o['simbolo']} ({o['parte']})" for o in st["ordini"]))
    return "\n".join(r)


def main():
    if "--stato" in sys.argv: print(riepilogo()); return 0
    STATO.mkdir(exist_ok=True)
    with open(STATO / ".giro.lock", "w") as lk:
        try: fcntl.flock(lk, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except OSError: print("Un altro giro e' in corso."); return 0
        esito = giro()
    if esito == 0: sys.stdout.flush(); osservati()
    return esito


def osservati(minuti=9):
    """I conti osservati girano dopo, in un processo a parte e con un tempo massimo: qualunque cosa facciano, l'esito del bot resta quello."""
    try: r = subprocess.run([sys.executable, str(Path(__file__).resolve().parent / "osservati.py")], capture_output=True, text=True, timeout=minuti * 60); print(r.stdout.strip() or f"conti osservati: nessuna risposta (uscita {r.returncode}) {r.stderr.strip()[-300:]}")
    except Exception as e: print(f"conti osservati fermi oggi ({type(e).__name__}); il bot non c'entra, riprovano al prossimo giro")


def giro():
    fine = K.ultima_chiusa(); c = conti(); nomi = ["campione"] + c["ombre"]; st = {n: leggi(STATO / n / "conto.json") for n in nomi}
    da = [n for n in nomi if not st[n]["ultima"] or st[n]["ultima"] < fine.isoformat()]
    if not da: print(f"Gia' fatto per la seduta del {fine}.\n" + riepilogo()); return 0
    from dati import giornalieri, DatiNonPronti
    tenuti = {p["simbolo"] for n in da for p in st[n]["posizioni"].values()} | {o["simbolo"] for n in da for o in st[n]["ordini"]}
    try: d = giornalieri(fine, sorted(tenuti))
    except DatiNonPronti as e: print(f"DATI NON PRONTI: {e}. Nessun file cambiato."); return 2
    if str(d.date[-1]) != fine.isoformat(): print(f"DATI NON PRONTI: ultima seduta {d.date[-1]}, attesa {fine}."); return 2
    novita = []
    for n in da:
        m = X.Conto(st[n], cfg_di(n)).prepara(d); prima = st[n]["massimo"] and st[n]["capitale"] / st[n]["massimo"] - 1
        t = len(d.date) - 1 if not st[n]["ultima"] else int(np.searchsorted(d.date, np.datetime64(st[n]["ultima"]))) + 1
        for k in range(t, len(d.date)): m.seduta(k)
        # prima i registri, poi lo stato: se si ferma in mezzo il giro dopo rifa' la seduta e i doppioni si scartano
        X.accoda(reg_di(n) / "operazioni.csv", X.COL_OPER, m.oper, "id"); X.accoda(reg_di(n) / "capitale.csv", X.COL_CAP, m.cap, "data"); X.scrivi_json(STATO / n / "conto.json", m.s)
        if n == "campione":
            ap = [o for o in m.oper if o["azione"] == "APRE"]; ch = [o for o in m.oper if o["azione"] == "CHIUDE"]
            if ap: novita.append(f"{len(ap)} posizioni aperte: " + ", ".join(o["simbolo"] for o in ap))
            if ch: novita.append(f"{len(ch)} posizioni chiuse: " + ", ".join(f"{o['simbolo']} {o['risultato_pct']:+.1f}%" for o in ch))
            dopo = m.s["capitale"] / m.s["massimo"] - 1
            for s in (-.05, -.10, -.15):
                if dopo <= s < prima: novita.append(f"ATTENZIONE: il conto e' {dopo * 100:.1f}% sotto il massimo")
            novita += m.avvisi
    testo = riepilogo(); (STATO / "oggi.md").write_text(testo + "\n"); print(testo)
    for x in novita: print("NOVITA':", x)
    for n in c["ombre"]: print(riepilogo(n).split("\n")[0])
    return 0


if __name__ == "__main__": sys.exit(main())
