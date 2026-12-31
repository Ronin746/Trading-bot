#!/usr/bin/env python3
"""Conti osservati: un sistema diverso per ogni conto, accanto al bot, coi soldi finti. Servono a vedere dal vivo come vanno; il bot non li guarda e nessuno
entra nel bot senza le porte di migliora.py. Li lancia esegui.py dopo il giro del bot, in un processo separato: se qui qualcosa si rompe il bot non se ne accorge.

    python3 osservati.py              porta ogni conto all'ultima seduta chiusa; un conto che fallisce non ferma gli altri e riprova il giorno dopo
    python3 osservati.py --stato      riepilogo senza scaricare niente
    python3 osservati.py --solo X,Y   solo quei conti

Ogni seduta: prima si eseguono gli ordini decisi la seduta prima, poi si scrivono le decisioni nuove in registro/osservati/NOME/decisioni.csv, con l'ora in cui sono state scritte.
Regole congelate il 30/12/2026, esito dei test in ricerca/STUDI.md e README.md."""
import contextlib, csv, fcntl, io, json, sys, time, traceback, warnings
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
import numpy as np, pandas as pd
sys.path.insert(0, str(Path(__file__).resolve().parent)); warnings.filterwarnings("ignore")
import calendario as K
from conto import accoda, scrivi_json
CASA = Path(__file__).resolve().parent.parent; STATO = CASA / "stato/osservati"; REG = CASA / "registro/osservati"; INIZIO = 100_000.0
OPER = ["id", "seduta", "simbolo", "azione", "prezzo", "usd", "costo", "motivo", "risultato_pct"]; CAP = ["data", "capitale", "rendimento_pct", "tasso_pct", "esposizione_lunga", "esposizione_corta", "posizioni", "spy_pct"]
DEC = ["id", "decisa_dopo", "scritta_utc", "simbolo", "ordine", "livello", "stop", "perche"]
FONDI = """PDI PTY PCN PFL PFN PHK PKO RCS PCM PMF PML PCQ PCK PNF PYN PZC PNI GAB GDV GGZ GGT GUT GLU GRX GNT GGN UTF RQI RNP RFI PSF LDP FOF UTG BTO BDJ BOE BME BST BGR BCX BGY CII HYT BIT BTZ BKT BLW BHK BGT FRA DSU MUI MYI MQY MYD MUJ MVF MHD MUE BLE BKN BFK BYM BTA MIY MPA MYN NEA NVG NZF NAD NUV NXP NIM NMZ NKX NAC NRK NAN NMI NMT NQP NUM NXJ NXC NXN NBB JPC JPI JPS JQC JFR JRI JRS JGH NFJ NCV NCZ NIE ACV AGD AOD AWP IGR ETV ETW ETY ETG ETO ETB ETJ EXG EOS EOI EVT EVV EVG EFT EFR EVN EIM EOT ENX EVM TDF TWN KF MXF IIF CEE GF SWZ JOF CAF CHN IFN TEI EDD EMF ASA CEF USA ZTR PEO CRF CLM SPE TY SOR BIF RVT RMT RGT FAX FCO IAF AEF HQH HQL THQ DNP DPG VGI FFC FLC PFD PFO DFP HPI HPF HPS PDT HTD BTT KYN NML SRV TYG NTG FEN FMO GOF GBAB AVK CHI CHY CSQ CHW CGO CCD EHI HIX HIO HYI WEA WIA WIW SBI MMU MHF MNP GDO PAI KTF KSM VKQ VMO VGM VKI VTN VPV VCV VBF VVR OIA IIM IQI PPT PIM PMM PMO MCR MFM MIN CIF MMT CXE CXH DHY CIK DHF DSM DMF DMB LEO FT FTF FMN FPF FFA FAM FCT FIF FHY FEO MGU MFD MCI MPV EAD ERC ERH ARDC ACP AFT AIF GHY ISD SCD SPXX QQQX DIAX BXMX IGA IGD IGI IAE IDE IHD""".split()
# fondi chiusi NON municipali: prenderli in prestito costa circa il 2% l'anno, i municipali il 10% e oltre (commissioni vere di fine 2026)
PRESTABILI = """PDI PTY PCN PFL PFN PHK PKO RCS PCM GAB GDV GGZ GGT GUT GLU GRX GNT GGN UTF RQI RNP RFI PSF LDP FOF UTG BTO BDJ BOE BME BST BGR BCX BGY CII HYT BIT BTZ BKT BLW BHK BGT FRA DSU NBB JPC JPI JPS JQC JFR JRI JRS JGH NFJ NCV NCZ NIE ACV AGD AOD AWP IGR ETV ETW ETY ETG ETO ETB ETJ EXG EOS EOI EVT EVV EVG EFT EFR TDF TWN KF MXF IIF CEE GF SWZ JOF CAF CHN IFN TEI EDD EMF ASA CEF USA ZTR PEO CRF CLM SPE TY SOR BIF RVT RMT RGT FAX FCO IAF AEF HQH HQL THQ DNP DPG VGI FFC FLC PFD PFO DFP HPI HPF HPS PDT HTD KYN NML SRV TYG NTG FEN FMO GOF GBAB AVK CHI CHY CSQ CHW CGO CCD EHI HIX HIO HYI WEA WIA WIW GDO PAI VBF VVR PPT PIM MCR MIN CIF MMT DHY CIK DHF FT FTF FPF FFA FAM FCT FIF FHY FEO MGU MFD MCI MPV EAD ERC ERH ARDC ACP AFT AIF GHY ISD SCD SPXX QQQX DIAX BXMX IGA IGD IGI IAE IDE IHD ECF EDF EEA EMO FMY GLO GLQ GLV JLS MGF MXE MSD NHS NRO PCF RSF VLT""".split()
MINIMI = "SPY QQQ IWM EFA EEM GLD TLT".split()
MERCATI = "SPY QQQ IWM EFA EEM EWJ FXI TLT IEF GLD SLV USO UNG DBA DBB FXE FXY FXB FXA FXC".split(); CARI = set("SLV USO UNG DBA DBB FXB FXA FXC FXY FXE EEM FXI".split())
QUADRO = MERCATI + ["VIXY", "WTPI", "^VIX", "^VIX3M", "^IRX", "LQD"]
COSA = {"minimi": ("compra gli indici che chiudono sui minimi del giorno", "osservato"), "gap": ("azioni esplose su una notizia", "osservato"), "pullback": ("azioni forti che tornano alla media a 21", "osservato"),
        "fondi": ("fondi chiusi: compra i piu' a sconto, vende i piu' cari", "in prova: porta 2 superata di misura"), "fondi_lenti": ("come fondi, ma cambia solo quando serve", "in prova: porta 1 superata, porta 2 in parte"), "bitcoin": ("Bitcoin solo quando sale", "osservato"), "trend": ("trend su 20 mercati, lungo e corto, come CFD", "osservato"),
        "put": ("vende put sull'indice (ETF WTPI) sopra la media a 200", "osservato"), "volatilita": ("corto sul VIX quando la curva e' in salita", "osservato"), "giornata": ("day trading: contro i gap esagerati, chiude in giornata", "osservato"),
        "pullback_sera": ("come pullback, ma compra alle 15:30 con stop a un'escursione", "osservato"),
        "ribilanciamenti": ("anticipa i fondi 60/40 che riportano i pesi a posto: S&P 500 contro Treasury a 10 anni", "osservato: porta 1 si, porta 2 no"), "finemese": ("Treasury a 10 anni negli ultimi 3 giorni del mese", "osservato: porta 1 si, porta 2 no"),
        "nucleo": ("meta' rischio S&P 500, meta' i tre sistemi che passano la porta 1", "osservato"), "mezzora": ("ultima mezz'ora contro la direzione della giornata, tre indici", "osservato: idea nata dai dati 2024-26, smentita sul 2016-21"),
        "rotazione": ("i 5 migliori di 20 ETF per forza, trend, volatilita' e correlazione; un quarto si rifa' ogni settimana", "osservato: porta 1 non superata"), "rotazione_haa": ("rotazione di Keller e Keuning (HAA, 2023), una volta al mese", "osservato: porta 1 non superata"),
        "azioni_notizie": ("rotazione su 15 azioni: le reazioni piu' forti a una notizia negli ultimi tre mesi", "osservato: porta 1 non superata"), "azioni_graduali": ("rotazione su 15 azioni: salite in un anno a piccoli passi", "osservato: porta 1 non superata"),
        "fondi_scelti": ("fondi chiusi non municipali: 15 a sconto comprati, 15 cari venduti, prestito titoli stimato fondo per fondo", "in prova: porte 1 e 2 superate"), "ribilanciamenti4": ("come ribilanciamenti, media di quattro mercati (SPY e EFA contro IEF, LQD, TLT)", "in prova: porta 1 superata"),
        "nucleo2": ("meta' rischio S&P 500, meta' fondi_scelti, ribilanciamenti4 e finemese", "in prova: porte 1 e 2 superate"),
        "colpi": ("trading: tre tipi di operazione su indici e Treasury, con entrata, stop e uscita decisi prima; 2% di rischio l'una", "in prova: porta 1 superata, porta 2 superata con riserva"),
        "colpi2": ("trading: i colpi su indici e Treasury (1,4% di rischio) piu' sei fondi chiusi comprati e sei venduti uno per uno (8,5% l'uno, stop -15%)", "in prova: porte 1 e 2 superate"),
        "colpi3": ("come colpi2, ma sugli indici vende solo meta' al segnale e lascia correre il resto finche' sta sopra la media a 10 sedute", "in confronto con colpi2: in passato poco meglio, differenza non provata"),
        "paura": ("trading: compra S&P 500 e Nasdaq quando il VIX chiude sopra 30 e l'indice scende da 3 sedute; meta' esce dopo 5 sedute, meta' dopo 20, stop 3 escursioni", "osservato: regge dal 1990, ma pochi episodi (circa uno l'anno)"),
        "tendenza_colpi": ("trading: come colpi, ma sugli indici compra solo sopra la media a 200, vende meta' al segnale e lascia l'altra a uno stop a 2 escursioni che sale coi prezzi; 0,5% di rischio l'una", "in confronto con colpi: sul 2004-20 un po' meglio, sul 2021-26 un po' peggio, differenza non provata"),
        "stretta": ("trading: azioni forti in pausa stretta vicino ai massimi, comprate alla svolta in giornata; stop al minimo del giorno, 0,75% di rischio l'una (gira a parte, bot/stretta.py)", "osservato: porta 1 non superata"),
        "insieme": ("i primi otto messi insieme a parita' di rischio", "osservato")}
PRIMI = ["minimi", "gap", "pullback", "fondi", "bitcoin", "trend", "put", "volatilita"]


class NonPronti(RuntimeError): pass
def adesso(): return datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M")
def leggi(p, altro=None): return json.loads(Path(p).read_text()) if Path(p).exists() else altro
def leggi_o(p):
    try: return leggi(p) or {}
    except Exception: return {}


class Quadro:
    """Prezzi rettificati in DataFrame, stesse date. F: prezzo a cui si eseguono gli ordini (di norma l'apertura)."""
    def __init__(s, x, cal):
        g = lambda c: x[c].reindex(cal).astype(float); f = g("Adj Close") / g("Close"); s.gC, s.V, s.f = g("Close"), g("Volume"), f; s.O, s.H, s.L, s.C = g("Open") * f, g("High") * f, g("Low") * f, g("Adj Close")
        male = ~((s.O > 0) & (s.H > 0) & (s.L > 0) & (s.C > 0)); s.O, s.H, s.L, s.C = [z.mask(male) for z in (s.O, s.H, s.L, s.C)]; s.H = s.H.where(s.H >= s.C, s.C).where(s.H >= s.O, s.O.where(s.O > s.C, s.C)); s.L = s.L.where(s.L <= s.C, s.C).where(s.L <= s.O, s.O.where(s.O < s.C, s.C)); s.cal = cal; s.F = s.O


# ------------------------------------------------------------------ conti a pesi: ETF, fondi, Bitcoin, CFD
class Pesi:
    """Il conto tiene per ogni titolo i dollari investiti (negativi se corto) e li muove coi rendimenti totali: dividendi e frazionamenti sono gia' dentro."""
    def __init__(s, nome, st, costo, presto=.03, fin_leva=.015, fin_tutto=0., margine=.5, anno=252):
        s.nome, s.s, s.costo, s.presto, s.fin_leva, s.fin_tutto, s.margine, s.anno = nome, st, costo, presto, fin_leva, fin_tutto, margine, anno; s.oper, s.cap, s.dec = [], [], []
    def seduta(s, q, g, tasso, spy=None, tgt="attesa", F=None, moltc=1.0, motivo=""):
        st = s.s; v = st["valori"]; E0 = st["capitale"]; F = q.F if F is None else F; ieri = pd.Timestamp(st["ultima"]); tgt = st.get("attesa") if isinstance(tgt, str) else tgt
        def rap(a, b):
            """Un salto oltre il +90% o il -55% in un giorno, su ETF e fondi, e' un frazionamento che Yahoo non ha ancora segnato: si ignora."""
            if not (np.isfinite(a) and np.isfinite(b) and b > 0): return 1.0
            return float(a / b) if .45 < a / b < 1.9 else 1.0
        cassa = E0 - sum(v.values()); costo = 0.0; corti = sum(-x for x in v.values() if x < 0); lordo = sum(abs(x) for x in v.values())
        inter = max(cassa, 0) * tasso - max(-cassa, 0) * (tasso + s.fin_leva / s.anno) - sum(-x * (s.presto(k) if callable(s.presto) else s.presto) for k, x in v.items() if x < 0) / s.anno - lordo * s.fin_tutto / s.anno + getattr(s, "extra", 0.0) * E0
        cp = {k: q.C[k].loc[:ieri].dropna().iloc[-1] if q.C[k].loc[:ieri].notna().any() else np.nan for k in set(v) | set(tgt or {}) if k in q.C}
        fp = {k: (F.at[g, k] if k in F and np.isfinite(F.at[g, k]) else np.nan) for k in cp}; ch = {k: q.C.at[g, k] for k in cp}
        def muovi(k, x):
            v[k] *= x; st["base"][k] = st["base"].get(k, 1.0) * x                    # base: quanto e' cresciuto il titolo dall'ingresso, dividendi compresi
        for k in v: muovi(k, rap(fp.get(k, np.nan), cp.get(k, np.nan)) if np.isfinite(fp.get(k, np.nan)) else 1.0)
        E = cassa + sum(v.values()) + inter
        if tgt is not None:
            for k in sorted(set(v) | set(tgt)):
                if not np.isfinite(fp.get(k, np.nan)): continue
                if k in tgt and tgt[k] is None: continue                                 # si tiene com'e'
                w = tgt.get(k, 0.0) * E; prima = v.get(k, 0.0); d = w - prima
                if abs(d) < max(25.0, .02 * abs(w)) and w != 0: continue
                if d == 0: continue
                c = abs(d) * s.costo(k) * moltc; costo += c; v[k] = w
                az = ("CHIUDE" if w == 0 else "APRE" if prima == 0 else "GIRA" if prima * w < 0 else "AGGIUNGE" if abs(w) > abs(prima) else "RIDUCE") + (" CORTO" if (w or prima) < 0 else "")
                base = st["base"].get(k); ris = None
                if prima != 0 and (w == 0 or prima * w < 0) and base: ris = round((base - 1) * 100 * np.sign(prima), 2)
                if w != 0 and (prima == 0 or prima * w < 0): st["base"][k] = 1.0
                if w == 0: v.pop(k); st["base"].pop(k, None)
                s.oper.append(dict(id=f"{g.date()}|{k}|{az}", seduta=str(g.date()), simbolo=k, azione=az, prezzo=round(float(fp[k]), 4), usd=round(d, 2), costo=round(c, 2), motivo=motivo or st.get("perche", {}).get(k, "") or "la regola dice di uscire", risultato_pct=ris))
        lor2 = sum(v.values())
        for k in v: muovi(k, rap(ch.get(k, np.nan), fp[k]) if np.isfinite(fp.get(k, np.nan)) else rap(ch.get(k, np.nan), cp.get(k, np.nan)))
        E = E - costo + sum(v.values()) - lor2; lordo = sum(abs(x) for x in v.values())
        if lordo > 0 and E < s.margine * s.margine_min(lordo):                       # chiamata di margine: si chiude tutto alla chiusura
            E -= sum(abs(x) * s.costo(k) for k, x in v.items()); s.oper.append(dict(id=f"{g.date()}|TUTTO|MARGINE", seduta=str(g.date()), simbolo="TUTTO", azione="CHIUSURA FORZATA", prezzo="", usd=round(-lordo, 2), costo="", motivo="capitale sotto meta' del margine richiesto", risultato_pct=None)); v.clear(); st["base"].clear()
        E = max(E, 0.0); st["capitale"] = E; st["massimo"] = max(st["massimo"], E); st["ultima"] = str(g.date()); st["attesa"] = None
        s.cap.append(riga_cap(g, E, E0, tasso, v, spy))
    def margine_min(s, lordo): return .10 * lordo if s.fin_tutto else .25 * lordo
    def decidi(s, g, tgt, perche):
        s.s["attesa"] = {k: None if w is None else round(float(w), 5) for k, w in tgt.items() if w is None or abs(w) > 1e-4} if tgt is not None else None; s.s["perche"] = {k: (perche if isinstance(perche, str) else perche.get(k, "")) for k in (tgt or {})}
        if tgt is None: return
        for k in sorted(set(s.s["valori"]) - set(s.s["attesa"])): s.dec.append(dict(id=f"{g.date()}|{k}|esce", decisa_dopo=str(g.date()), scritta_utc=adesso(), simbolo=k, ordine="chiude", livello="", stop="", perche="la regola dice di uscire"))
        for k, w in sorted((k, w) for k, w in s.s["attesa"].items() if w is not None): s.dec.append(dict(id=f"{g.date()}|{k}", decisa_dopo=str(g.date()), scritta_utc=adesso(), simbolo=k, ordine=f"porta a {w * 100:+.1f}% del capitale", livello="", stop="", perche=s.s["perche"].get(k, "")))
        if not s.s["attesa"]: s.dec.append(dict(id=f"{g.date()}|cassa", decisa_dopo=str(g.date()), scritta_utc=adesso(), simbolo="-", ordine="tutto in cassa", livello="", stop="", perche="la regola non e' soddisfatta" + (f": {perche}" if isinstance(perche, str) else "")))


def riga_cap(g, E, E0, tasso, v, spy):
    L = sum(x for x in v.values() if x > 0); S = -sum(x for x in v.values() if x < 0); p = lambda x: round(x / E * 100, 1) if E > 0 else 0
    return dict(data=str(g.date()), capitale=round(E, 2), rendimento_pct=round((E / E0 - 1) * 100, 4) if E0 > 0 else 0, tasso_pct=round(tasso * 100, 5), esposizione_lunga=p(L), esposizione_corta=p(S), posizioni=len(v), spy_pct="" if spy is None or not np.isfinite(spy) else round(spy * 100, 4))
def nuovo(ieri): return dict(capitale=INIZIO, massimo=INIZIO, ultima=str(ieri), partito_dopo=str(ieri), valori={}, base={}, attesa=None, posizioni={}, ordini=[])


# regole a pesi: danno la tabella dei pesi voluti a ogni chiusura, con soli dati fino a quella chiusura
def canale(C, H, L, n, m, corto):
    h, l, h2, l2 = [z.to_numpy() for z in (H.rolling(n).max().shift(1), L.rolling(n).min().shift(1), H.rolling(m).max().shift(1), L.rolling(m).min().shift(1))]; c = C.to_numpy(); s = np.zeros(c.shape[1]); P = np.zeros(c.shape)
    for t in range(1, len(c)):
        s = np.where((s > 0) & (c[t] < l2[t]), 0, s); s = np.where((s < 0) & (c[t] > h2[t]), 0, s); s = np.where(c[t] > h[t], 1, s); s = np.where(c[t] < l[t], -1 if corto else 0, s); P[t] = s
    return pd.DataFrame(P, C.index, C.columns)
def pesi_trend(q):
    C = q.C[MERCATI]; P = canale(C, q.H[MERCATI], q.L[MERCATI], 100, 50, True); vol = C.pct_change(fill_method=None).rolling(40, min_periods=30).std() * 15.875; return (P * .03 / vol.clip(lower=.03)).clip(-1, 1).fillna(0)
def pesi_bitcoin(q):
    C = q.C[["BTC-USD"]]; h = C >= C.rolling(20).max(); l = C <= C.rolling(10).min(); P = pd.DataFrame(np.where(h, 1., np.where(l, 0., np.nan)), C.index, C.columns).ffill().fillna(0); return P * (.4 / (C.pct_change(fill_method=None).rolling(30).std() * 19.1)).clip(upper=1).fillna(0)
def pesi_fondi(q, nav):
    ok = [t for t in FONDI if t in q.gC and f"X{t}X" in nav]; P = q.gC[ok]; N = nav[[f"X{t}X" for t in ok]].copy(); N.columns = ok; D = P / N - 1; D = D.where(D.abs() < .6); dv = (P * q.V[ok]).rolling(20).median()
    z = ((D - D.rolling(120, min_periods=84).mean()) / D.rolling(120, min_periods=84).std()).where((dv > 3e5) & (P > 3)).shift(1); n = 20; return (z.rank(axis=1) <= n) / n - (z.rank(axis=1, ascending=False) <= n) / n * 1.0, D
def punti_fondi(q, nav):
    """Scarto dello sconto dal suo solito, media su 60, 120 e 250 giorni, come posizione in graduatoria da 0 (piu' a sconto) a 1. Con i dati del giorno prima."""
    ok = [t for t in FONDI if t in q.gC and f"X{t}X" in nav]; P = q.gC[ok]; N = nav[[f"X{t}X" for t in ok]].copy(); N.columns = ok; D = P / N - 1; D = D.where(D.abs() < .6); dv = (P * q.V[ok]).rolling(20).median()
    z = sum((D - D.rolling(w, min_periods=int(w * .7)).mean()) / D.rolling(w, min_periods=int(w * .7)).std() for w in (60, 120, 250)) / 3; return z.where((dv > 3e5) & (P > 3)).shift(1).rank(axis=1, pct=True)
def fine_settimana(cal, g): return g.isocalendar()[:2] != K_prossima(g).isocalendar()[:2]
def K_prossima(g):
    d = pd.Timestamp(g).date() + timedelta(1)
    while not K.seduta(d): d += timedelta(1)
    return pd.Timestamp(d)


# ------------------------------------------------------------------ azioni: ingresso, stop, parziale, scia; un giorno alla volta
class Azioni:
    def __init__(s, nome, st, par): s.nome, s.s, s.p = nome, st, par; s.oper, s.cap, s.dec = [], [], []
    def riallinea(s, d, t):
        """I prezzi rettificati cambiano a ogni dividendo o frazionamento: ingressi, stop e livelli si riportano alla scala di oggi."""
        for x in list(s.s["posizioni"].values()) + s.s["ordini"]:
            i = d.ix.get(x["simbolo"]); c = d.C[t, i] if i is not None else np.nan
            if np.isfinite(c) and x["rif"] > 0:
                k = c / x["rif"]
                if abs(k - 1) > 1e-9:
                    for z in ("pe", "stop", "r0", "up", "trig", "atrp_"): 
                        if x.get(z) is not None: x[z] *= k
                    for z in ("q", "q0"): 
                        if z in x: x[z] /= k
                x["rif"] = float(c)
    def _op(s, d, g, x, az, prezzo, q, costo, motivo, ris=None): s.oper.append(dict(id=f"{g}|{x}|{az}", seduta=str(g), simbolo=x, azione=az, prezzo=round(float(prezzo), 4), usd=round(q * prezzo, 2), costo=round(costo, 2), motivo=motivo, risultato_pct=None if ris is None else round(ris * 100, 2)))
    def seduta(s, d, t, scia, sera=None):
        """sera: se c'e', {simbolo: prezzo delle 15:30} e si compra li' con stop a un'escursione media; lo stop vale dal giorno dopo"""
        st, p = s.s, s.p; g = d.date[t]; pos = st["posizioni"]; E0 = st["capitale"]; rf = d.tasso[t]; c0 = .0010; usato = sum(x["q"] * x["up"] for x in pos.values()); cassa = st.get("cassa", E0); lib = E0 - usato
        cassa += max(lib, 0) * rf - max(-lib, 0) * (rf + .025 / 252)
        for k in [k for k, x in pos.items() if x["esci"]]:
            x = pos[k]; i = d.ix[k]
            if np.isfinite(d.O[t, i]): f = d.O[t, i] * (1 - c0); cassa += x["q"] * f; x["ris"] += x["q"] * (f - x["pe"]); s._op(d, g, k, "CHIUDE", d.O[t, i], x["q"], x["q"] * d.O[t, i] * c0, x["esci"], x["ris"] / (x["q0"] * x["pe"])); del pos[k]
        us = sum(x["q"] * x["up"] for x in pos.values())
        for o in st["ordini"]:
            if len(pos) >= p["mp"]: break
            k = o["simbolo"]; i = d.ix.get(k)
            if i is None or k in pos or not np.isfinite(d.O[t, i]) or not np.isfinite(d.L[t, i]): continue
            ap = d.O[t, i]; intra = False
            if sera is not None:
                if not np.isfinite(sera.get(k, np.nan)): continue
                ap = sera[k]; o = o | dict(trig=None, stop=ap * (1 - o["adr"]))
            if o["trig"] is not None:
                if d.H[t, i] < o["trig"]: continue
                pr = max(ap, o["trig"]); intra = o["trig"] > ap
            else: pr = ap
            if pr <= o["stop"]: continue
            dd = max((pr - o["stop"]) / pr, .3 * o["adr"])
            if dd > p["maxstop"] * o["adr"]: continue
            pieno = min(p["rischio"] / dd, p["tetto"]); w = min(pieno, o["lordo"] - us / E0)
            if w < .25 * pieno: continue
            f = pr * (1 + c0); q = w * E0 / f; cassa -= q * f; x = pos[k] = dict(simbolo=k, q=q, q0=q, pe=f, r0=dd * pr, stop=pr * (1 - dd), dal=str(g), n=0, up=pr, esci="", fp=False, ris=0.0, rif=None); us += w * E0
            x["salta"] = sera is not None or bool(intra and d.L[t, i] <= x["stop"] and not (d.C[t, i] <= x["stop"] or d.C[t, i] < pr)); s._op(d, g, k, "APRE", pr, q, q * pr * c0, o["perche"])
        for k in list(pos):
            x = pos[k]; i = d.ix.get(k); c = d.C[t, i] if i is not None else np.nan; salta = x.pop("salta", False); x["n"] += 1; nuova = x["dal"] == str(g)
            if not np.isfinite(c):
                x["senza"] = x.get("senza", 0) + 1
                if x["senza"] > 5: cassa += x["q"] * x["up"]; s._op(d, g, k, "CHIUDE", x["up"], x["q"], 0, "titolo senza prezzi da piu' di 5 sedute", (x["ris"] + x["q"] * (x["up"] - x["pe"])) / (x["q0"] * x["pe"])); del pos[k]
                continue
            x["senza"] = 0
            if not salta and d.L[t, i] <= x["stop"]:
                pr = x["stop"] if nuova else min(d.O[t, i], x["stop"]); f = pr * (1 - c0); cassa += x["q"] * f; x["ris"] += x["q"] * (f - x["pe"]); s._op(d, g, k, "STOP", pr, x["q"], x["q"] * pr * c0, "preso lo stop", x["ris"] / (x["q0"] * x["pe"])); del pos[k]; continue
            if p["pq"] and not x["fp"]:
                ob = x["pe"] + p["pR"] * x["r0"]
                if not nuova and d.H[t, i] >= ob: pr = max(d.O[t, i], ob); f = pr * (1 - c0); v = x["q"] * p["pq"]; cassa += v * f; x["ris"] += v * (f - x["pe"]); x["q"] -= v; x["fp"] = True; x["stop"] = max(x["stop"], x["pe"]); s._op(d, g, k, "RIDUCE", pr, v, v * pr * c0, f"guadagno arrivato a {p['pR']:.0f} volte il rischio")
            x["up"] = float(c); x["rif"] = float(c)
            if x["n"] >= p["mg"]: x["esci"] = f"dopo {p['mg']} sedute"
            elif np.isfinite(scia[t, i]) and c < scia[t, i] and not nuova: x["esci"] = "chiusura sotto la media a 50"
        E = cassa + sum(x["q"] * x["up"] for x in pos.values()); st["cassa"] = cassa; st["capitale"] = E; st["massimo"] = max(st["massimo"], E); st["ultima"] = str(g); st["ordini"] = []
        j = d.ix["SPY"]; s.cap.append(riga_cap(pd.Timestamp(g), E, E0, rf, {k: x["q"] * x["up"] for k, x in pos.items()}, d.C[t, j] / d.prima[t, j] - 1))
    def decidi(s, d, t, lista, lordo):
        """lista: (simbolo, trig o None, stop, adr, perche') gia' in ordine di preferenza"""
        g = str(d.date[t]); s.s["ordini"] = [dict(simbolo=k, trig=None if a is None else float(a), stop=float(b), adr=float(c), lordo=float(lordo), perche=e, rif=float(d.C[t, d.ix[k]])) for k, a, b, c, e in lista if k not in s.s["posizioni"] or s.s["posizioni"][k]["esci"]] if lordo > 0 else []
        for o in s.s["ordini"][:40]: s.dec.append(dict(id=f"{g}|{o['simbolo']}", decisa_dopo=g, scritta_utc=adesso(), simbolo=o["simbolo"], ordine="compra se c'e' posto", livello=s.p.get("ora") or ("apertura" if o["trig"] is None else round(o["trig"], 4)), stop="un'escursione media sotto" if s.p.get("ora") else round(o["stop"], 4), perche=o["perche"]))
        for k, x in s.s["posizioni"].items():
            if x["esci"]: s.dec.append(dict(id=f"{g}|{k}|esce", decisa_dopo=g, scritta_utc=adesso(), simbolo=k, ordine="chiude", livello="apertura", stop="", perche=x["esci"]))


class Segnali:
    """Liste di ingresso dei due sistemi su azioni, calcolate una volta su tutta la tabella (ogni riga usa solo dati fino a quel giorno)."""
    def __init__(s, d):
        df = pd.DataFrame; C, O, H, L = d.C, d.O, d.H, d.L; ema = lambda n: df(C).ewm(span=n, adjust=False, min_periods=n).mean().to_numpy(); sh = lambda X, k: np.vstack([np.full((k, d.N), np.nan), X[:-k]]); s.adr = df(H / L - 1).rolling(20, min_periods=16).mean().to_numpy()
        hh60 = df(H).rolling(60, min_periods=48).max().to_numpy(); az = ~d.etf & ~np.array([x.startswith("^") for x in d.sim]); liq = d.rango <= 1000; s.e50 = ema(50); e21 = ema(21); m200 = d.med(200); spy = d.ix["SPY"]; s.gap = O / d.prima - 1; rv = d.rv(); su = C[:, spy] > m200[:, spy]
        pos = (C - L) / (H - L + 1e-12); s.eGap = liq & az & (s.gap > .10) & (rv > 2) & (pos > .5) & (C >= O * .99); s.stGap = np.fmax(L * .998, C * (1 - 2 * s.adr)); s.lGap = su.astype(float); s.rv = rv
        pr = lambda k: df(np.where(liq, C / sh(C, k) - 1, np.nan)).rank(axis=1, pct=True).to_numpy(); p63 = pr(63); forte = np.fmax(np.fmax(pr(21), p63), pr(126)); amp = ((C > s.e50) & (d.rango <= 500)).sum(1) / np.maximum(((d.rango <= 500) & np.isfinite(C)).sum(1), 1)
        s.ePul = liq & az & (forte >= .97) & (s.adr > .02) & (C > s.e50) & (s.e50 > m200) & (e21 > s.e50) & (L <= e21 * (1 + .3 * s.adr)) & (C > e21 * .98) & (e21 > sh(e21, 5)) & (hh60 / C < 1.25); s.stPul = L * .999; s.trPul = H * 1.001; s.lPul = ((amp > .5) & su).astype(float); s.prPul = np.nan_to_num(p63); s.amp = amp
    def gap_(s, d, t):
        i = [j for j in np.where(s.eGap[t])[0] if np.isfinite(s.stGap[t, j])]; i.sort(key=lambda j: -s.gap[t, j]); return [(d.sim[j], None, s.stGap[t, j], s.adr[t, j], f"gap {s.gap[t, j] * 100:+.0f}% con volume {s.rv[t, j]:.1f} volte il normale") for j in i]
    def pull(s, d, t):
        i = [j for j in np.where(s.ePul[t])[0] if np.isfinite(s.stPul[t, j])]; i.sort(key=lambda j: -s.prPul[t, j]); return [(d.sim[j], s.trPul[t, j], s.stPul[t, j], s.adr[t, j], "tra le azioni piu' forti, tornata alla media a 21 giorni") for j in i]
P_GAP = dict(rischio=.0075, tetto=.15, mp=20, mg=60, maxstop=2.5, pq=0, pR=0); P_PUL = dict(rischio=.005, tetto=.15, mp=20, mg=9999, maxstop=1.5, pq=.33, pR=3.0)


# ------------------------------------------------------------------ dati
def prendi(sim, fine, giorni, cal=None, rifai=True):
    import dati as D
    with contextlib.redirect_stdout(io.StringIO()): x = D.scarica(sim, (fine - timedelta(giorni)).isoformat(), fine, pausa=.3)
    if rifai:
        g = fine; n = 0
        while n < 8:
            if K.seduta(g):
                n += 1; t = pd.Timestamp(g); c = x["Close"].loc[t] if t in x["Close"].index else pd.Series(np.nan, x["Close"].columns); vivi = x["Close"].iloc[-30:].notna().any()
                if c[vivi].isna().mean() > .02 or c.reindex([s for s in ("SPY", "QQQ") if s in sim]).isna().any():
                    with contextlib.redirect_stdout(io.StringIO()): D.rifai_seduta(x, g)
            g -= timedelta(1)
    return x
def _nav(fine, lista=None):
    """Valore patrimoniale dei fondi: Yahoo lo da' come titolo XnomeX, una seduta in ritardo."""
    import yfinance as yf
    sim = [f"X{t}X" for t in lista or FONDI]; p = []
    for i in range(0, len(sim), 120):
        for prova in range(3):
            x = yf.download(sim[i:i + 120], start=(fine - timedelta(420)).isoformat(), end=(fine + timedelta(1)).isoformat(), auto_adjust=False, progress=False, threads=8)
            if len(x) and x["Close"].notna().any().sum() > 60: break
            time.sleep(8)
        p.append(x["Close"])
    x = pd.concat(p, axis=1); x.index = pd.DatetimeIndex(x.index.date); return x
def _giorni_btc(x, o, oggi):
    """I giorni che Yahoo non ha ancora nelle barre daily si rifanno dalle barre orarie, se ci sono quasi tutte."""
    for g, b in o.groupby(o.index.date):
        t = pd.Timestamp(g)
        if t < oggi and t not in x.index and len(b) >= 22 and b.index[-1].hour == 23: x.loc[t, ["Open", "High", "Low", "Close", "Adj Close", "Volume"]] = [b.Open.iloc[0], b.High.max(), b.Low.min(), b.Close.iloc[-1], b.Close.iloc[-1], b.Volume.sum()]
    return x.sort_index()
def cinque(sim, g):
    """Barre a 5 minuti della seduta g, prezzi grezzi, ora di New York. Yahoo le tiene circa 60 giorni."""
    import yfinance as yf
    try: x = yf.download(list(sim), start=g.date().isoformat(), end=(g.date() + timedelta(1)).isoformat(), interval="5m", auto_adjust=False, prepost=False, progress=False, group_by="ticker", threads=8)
    except Exception: return {}
    out = {}
    for s in sim:
        try: b = x[s].dropna(subset=["Close"])
        except KeyError: continue
        if len(b): b.index = b.index.tz_convert("America/New_York"); out[s] = b[b.index.date == g.date()]
    return out
def sedute(ultima, fine):
    g = date.fromisoformat(ultima) + timedelta(1); o = []
    while g <= fine:
        if K.seduta(g): o.append(pd.Timestamp(g))
        g += timedelta(1)
    return o


class Dati_:
    """Ogni gruppo di prezzi si scarica una volta sola e solo se serve."""
    def __init__(s, fine): s.fine = fine; s.m = {}
    def _(s, k, f):
        if k not in s.m:
            try: s.m[k] = f()
            except Exception as e: s.m[k] = e
        if isinstance(s.m[k], Exception): raise s.m[k]
        return s.m[k]
    def quadro(s): return s._("quadro", lambda: (lambda x: Quadro(x, x["Close"]["SPY"].dropna().index))(prendi(QUADRO, s.fine, 1100)))
    def tasso(s):
        q = s.quadro(); return (q.gC["^IRX"].ffill().bfill().clip(lower=0) / 100).shift(1).bfill()
    def spy(s): return s.quadro().C["SPY"].pct_change(fill_method=None)
    def fondi(s):
        def f(): x = prendi(FONDI, s.fine, 420); n = _nav(s.fine); cal = s.quadro().cal; cal = cal[cal >= x["Close"].index[0]]; q = Quadro(x, cal); q.F = (q.H + q.L + q.C) / 3; return q, n.reindex(cal)      # prezzo medio del giorno, non l'apertura: coi prezzi orari veri l'apertura e' ottimista di 7-9 punti base
        return s._("fondi", f)
    def prestabili(s):
        def f(): x = prendi(PRESTABILI, s.fine, 420); n = _nav(s.fine, PRESTABILI); cal = s.quadro().cal; cal = cal[cal >= x["Close"].index[0]]; q = Quadro(x, cal); q.F = q.C; return q, n.reindex(cal)      # si esegue alla chiusura, il caso severo usato nelle prove
        return s._("prestabili", f)
    def azioni(s):
        def f():
            import dati as D
            u = D.universo(); tenuti = {k for n in ("gap", "pullback", "pullback_sera") for k in (leggi_o(STATO / f"{n}.json").get("posizioni") or {})} | {k for n in ("azioni_notizie", "azioni_graduali") for c in ("valori", "attesa") for k in (leggi_o(STATO / f"{n}.json").get(c) or {})}; x = prendi(["SPY", "QQQ", "^IRX"] + sorted(set(u["storico"]) | set(u["giornaliero"]) | tenuti), s.fine, 560); d = D.in_matrici(x, s.fine, 30); return d, Segnali(d)
        return s._("azioni", f)
    def rotazione(s): return s._("rotazione", lambda: (lambda x: Quadro(x, x["Close"]["SPY"].dropna().index))(prendi(ROTA + ["SHY"], s.fine, 640)))
    def bitcoin(s):
        def f():
            import yfinance as yf
            x = yf.download("BTC-USD", period="2y", auto_adjust=False, progress=False, multi_level_index=False); x.index = pd.DatetimeIndex(x.index.date); oggi = pd.Timestamp(datetime.now(timezone.utc).date()); x = x[(x.index < oggi) & x["Close"].notna()]
            o = yf.download("BTC-USD", period="60d", interval="60m", auto_adjust=False, progress=False, multi_level_index=False); o.index = o.index.tz_convert("UTC"); x = _giorni_btc(x, o, oggi); q = Quadro({c: x[[c]].rename(columns={c: "BTC-USD"}) for c in ("Open", "High", "Low", "Close", "Adj Close", "Volume")}, x.index)
            m = o[o.index.hour == 12]["Open"]; m.index = pd.DatetimeIndex(m.index.date); q.F = pd.DataFrame({"BTC-USD": m.reindex(x.index)}); return q
        return s._("bitcoin", f)


# ------------------------------------------------------------------ un conto alla volta
def conto_pesi(nome, st, da, q, tab, costo, perche, ribil, giorni=None, **k):
    """tab: pesi voluti a ogni chiusura. ribil(g): se quel giorno si rimettono a posto i pesi. Il primo giorno di vita si decide soltanto."""
    m = Pesi(nome, st, costo, **k); tas, spy = da.tasso(), da.spy(); an = m.anno
    def decidi(g, primo=False):
        r = tab.loc[g]; r = r[r != 0]; ora = {x: (1 if v > 0 else -1) for x, v in st["valori"].items()}; vuole = {x: (1 if v > 0 else -1) for x, v in r.items()}
        m.decidi(g, {x: float(v) for x, v in r.items()} if primo or ribil(g, ora, vuole) else None, perche)
    lista = sedute(st["ultima"], da.fine) if giorni is None else giorni
    if st.get("nuovo"): decidi(pd.Timestamp(st["ultima"]), primo=True); st.pop("nuovo")
    for g in lista:
        serve = list(set(st["valori"]) | set(st.get("attesa") or {})); 
        if g not in q.cal: raise NonPronti(f"manca la seduta {g.date()}")
        if serve and q.C.loc[g, [x for x in serve if x in q.C]].isna().mean() > .1: raise NonPronti(f"{g.date()}: mancano troppi prezzi")
        m.seduta(q, g, float(tas.reindex([g], method="ffill").iloc[0]) / an, spy=float(spy.get(g, np.nan))); decidi(g)
    return m
sempre = lambda g, ora, vuole: True
cambio = lambda g, ora, vuole: ora != vuole


def c_trend(st, da): q = da.quadro(); return conto_pesi("trend", st, da, q, pesi_trend(q), lambda k: .0003 if k in CARI else .00015, "canale a 100 giorni, uscita a 50", lambda g, o, v: fine_settimana(q.cal, g), presto=0., fin_leva=0., fin_tutto=.025)
def c_put(st, da):
    q = da.quadro(); w = pd.DataFrame({"WTPI": (q.C["SPY"] > q.C["SPY"].rolling(200).mean()).astype(float)}); return conto_pesi("put", st, da, q, w, lambda k: .0010, "SPY sopra la media a 200 giorni", cambio)
def c_vol(st, da):
    q = da.quadro(); r = q.gC["^VIX"] / q.gC["^VIX3M"]; w = pd.DataFrame({"VIXY": -.3 * (r < .9)}); return conto_pesi("volatilita", st, da, q, w, lambda k: .0010, "VIX sotto il 90% di quello a 3 mesi", lambda g, o, v: o != v or (bool(o) and abs(st["valori"]["VIXY"] / st["capitale"] + .3) > .03), presto=.04)
def c_btc(st, da):
    q = da.bitcoin()
    if st.get("nuovo"): st["ultima"] = st["partito_dopo"] = str(q.cal[-1].date())
    if pd.Timestamp(st["ultima"]) not in q.cal: raise NonPronti("manca la barra di partenza")
    g = [x for x in q.cal if x > pd.Timestamp(st["ultima"])]; ok = []
    for x in g:
        if not np.isfinite(q.F.at[x, "BTC-USD"]): break
        ok.append(x)
    w = pesi_bitcoin(q); return conto_pesi("bitcoin", st, da, q, w, lambda k: .0025, "massimo a 20 giorni, uscita al minimo a 10", lambda g, o, v: o != v or (bool(o) and abs(st["valori"]["BTC-USD"] / st["capitale"] - w.at[g, "BTC-USD"]) > .10), giorni=ok, anno=365)
def c_fondi(st, da):
    q, nav = da.fondi(); W, D = pesi_fondi(q, nav); fine = pd.Timestamp(da.fine)
    if nav.iloc[-6:].notna().any().sum() < 100: raise NonPronti("mancano i valori patrimoniali dei fondi")
    return conto_pesi("fondi", st, da, q, W, lambda k: .0020, "sconto sul patrimonio lontano dai suoi ultimi 120 giorni", lambda g, o, v: fine_settimana(q.cal, g))


def c_fondi_lenti(st, da, n=20, esce=.5):
    """Entra tra i primi 20 per lato, resta finche' il fondo non passa la meta' della graduatoria; chi resta non si tocca, salvo pesi lontani oltre il 40% dal giusto."""
    q, nav = da.fondi(); G = punti_fondi(q, nav); m = Pesi("fondi_lenti", st, lambda k: .0020); tas, spy = da.tasso(), da.spy()
    if nav.iloc[-6:].notna().any().sum() < 100: raise NonPronti("mancano i valori patrimoniali dei fondi")
    def decidi(g):
        r = G.loc[g].dropna().sort_values(kind="stable"); v = st["valori"]; E = st["capitale"]
        if len(r) < 60: return m.decidi(g, None, "")
        L = {k for k, x in v.items() if x > 0 and r.get(k, 9) <= esce}; S = {k for k, x in v.items() if x < 0 and r.get(k, -9) >= 1 - esce}; nuovi = {}
        for k in r.index:
            if len(L) >= n: break
            if k not in S and k not in L: L.add(k); nuovi[k] = 1
        for k in r.index[::-1]:
            if len(S) >= n: break
            if k not in L and k not in S: S.add(k); nuovi[k] = -1
        if not nuovi and L | S == set(v) and all(.6 < abs(v[k]) / E * n < 1.4 for k in v): return m.decidi(g, None, "")
        t = {k: (None if k not in nuovi and v.get(k, 0) * (1 if k in L else -1) > 0 and .6 < abs(v[k]) / E * n < 1.4 else (1 if k in L else -1) / n) for k in L | S}
        m.decidi(g, t, {k: ("tra i 20 piu' a sconto rispetto al solito" if k in L else "tra i 20 piu' cari rispetto al solito") for k in t})
    if st.pop("nuovo", None): decidi(pd.Timestamp(st["ultima"]))
    for g in sedute(st["ultima"], da.fine):
        serve = [x for x in set(st["valori"]) | set(st.get("attesa") or {}) if x in q.C]
        if g not in q.cal or (serve and q.C.loc[g, serve].isna().mean() > .1): raise NonPronti(f"{g.date()}: mancano troppi prezzi")
        m.seduta(q, g, float(tas.at[g]) / 252, spy=float(spy.at[g])); decidi(g)
    return m


def commissione(dv):
    """Prestito titoli stimato, % l'anno, dagli scambi del giorno in milioni: formula su 32 commissioni vere di fine 2026, compreso lo scarto medio. Mai sotto lo 0,3%."""
    return max(3.53 * max(float(dv) if np.isfinite(dv) else .3, .05) ** -.64, .3) / 100
def c_fondi_scelti(st, da, n=15, esce=.35):
    """Come fondi_lenti, senza municipali. Decide la mattina col patrimonio della sera prima (serve il dato dell'ultima seduta) ed esegue alla chiusura. Si vendono solo fondi con almeno un milione al giorno di scambi."""
    q, nav = da.prestabili(); ok = [t for t in PRESTABILI if t in q.gC and f"X{t}X" in nav]; P = q.gC[ok]; N = nav[[f"X{t}X" for t in ok]].copy(); N.columns = ok; D = P / N - 1; D = D.where(D.abs() < .6); dv = (P * q.V[ok]).rolling(20).median(); tas, spy = da.tasso(), da.spy()
    if N.loc[pd.Timestamp(da.fine)].notna().sum() < 100: raise NonPronti("manca il patrimonio dei fondi dell'ultima seduta")
    Z = (sum((D - D.rolling(w, min_periods=int(w * .7)).mean()) / D.rolling(w, min_periods=int(w * .7)).std() for w in (60, 120, 250)) / 3).where((dv > 3e5) & (P > 3)); com = {}; m = Pesi("fondi_scelti", st, lambda k: .0020, presto=lambda k: com.get(k, .05), fin_leva=.005)
    def decidi(g):
        s = Z.loc[g].dropna().sort_values(kind="stable"); v = st["valori"]; E = st["capitale"]; r = pd.Series(np.arange(len(s)) / max(len(s), 1), s.index); com.update({k: commissione(x / 1e6) for k, x in dv.loc[g].items()})
        if len(r) < 40: return m.decidi(g, None, "")
        L = {k for k, x in v.items() if x > 0 and r.get(k, 9) <= esce}; S = {k for k, x in v.items() if x < 0 and r.get(k, -9) >= 1 - esce}; nuovi = {}
        for k in r.index:
            if len(L) >= n: break
            if k not in S and k not in L: L.add(k); nuovi[k] = 1
        for k in r.index[::-1]:
            if len(S) >= n or r[k] < 1 - esce: break
            if k not in L and k not in S and dv.at[g, k] >= 1e6: S.add(k); nuovi[k] = -1
        giusto = lambda k: .6 < abs(v[k]) / E * n < 1.4
        if not nuovi and L | S == set(v) and all(giusto(k) for k in v): return m.decidi(g, None, "")
        t = {k: (None if k not in nuovi and k in v and giusto(k) else (1 if k in L else -1) / n) for k in L | S}
        m.decidi(g, t, {k: (f"tra i {n} piu' a sconto rispetto al solito" if k in L else f"tra i {n} piu' cari rispetto al solito, prestito stimato {com[k] * 100:.1f}%") for k in t})
    if st.pop("nuovo", None): decidi(pd.Timestamp(st["ultima"]))
    com.update({k: commissione(x / 1e6) for k, x in dv.loc[pd.Timestamp(st["ultima"])].items()})
    for g in sedute(st["ultima"], da.fine):
        serve = [x for x in set(st["valori"]) | set(st.get("attesa") or {}) if x in q.C]
        if g not in q.cal or (serve and q.C.loc[g, serve].isna().mean() > .1): raise NonPronti(f"{g.date()}: mancano troppi prezzi")
        m.seduta(q, g, float(tas.at[g]) / 252, spy=float(spy.at[g])); decidi(g)
    return m


def c_minimi(st, da):
    """Decide alle 15:50 di New York con le barre a 5 minuti e compra alla barra dopo. Senza quelle barre usa la chiusura ufficiale, a costo doppio."""
    q = da.quadro(); m = Pesi("minimi", st, lambda k: .0002); tas, spy = da.tasso(), da.spy()
    for g in sedute(st["ultima"], da.fine):
        if g not in q.cal or q.C.loc[g, MINIMI].isna().any(): raise NonPronti(f"{g.date()}: mancano prezzi")
        ieri = q.cal[q.cal.get_loc(g) - 1]; ch = K.chiusura(g.date()); lim = pd.Timestamp(ch).tz_convert("America/New_York") - pd.Timedelta(minutes=10); b = cinque(MINIMI, g); F = q.C.copy(); vero = {}; tg = {}; per = {}; mano = set(st["valori"])
        for k in MINIMI:
            r = q.f.at[g, k]; z = b.get(k); prima = z[z.index < lim] if z is not None else None; dopo = z[z.index >= lim] if z is not None else None
            if prima is not None and len(prima) >= 30 and len(dopo): h, l, c, f = prima.High.max() * r, prima.Low.min() * r, prima.Close.iloc[-1] * r, dopo.Open.iloc[0] * r; vero[k] = True
            else: h, l, c, f = q.H.at[g, k], q.L.at[g, k], q.C.at[g, k], q.C.at[g, k]
            F.at[g, k] = f; st.setdefault("giorni", {}); st["giorni"][k] = st["giorni"].get(k, 0) + 1 if k in mano else 0; esce = c > q.H.at[ieri, k] or st["giorni"][k] >= 10
            if (k in mano and not esce) or (k not in mano and (c - l) / (h - l + 1e-12) < .1): tg[k] = 1; per[k] = "vicino al minimo del giorno"
            elif k in mano: per[k] = "sopra il massimo di ieri" if c > q.H.at[ieri, k] else "dopo 10 sedute"
        n = max(len(tg), 4); tg = {k: 1 / n for k in tg}; st["perche"] = per; uguale = set(tg) == mano; ora = f"{lim:%Y-%m-%d %H:%M} NY" if len(vero) == 7 else "chiusura ufficiale, costo doppio"
        m.seduta(q, g, float(tas.at[g]) / 252, spy=float(spy.at[g]), tgt=None if uguale else tg, F=F, moltc=1.0 if len(vero) == 7 else 2.0)
        for k, w in tg.items():
            if k not in mano: m.dec.append(dict(id=f"{g.date()}|{k}", decisa_dopo=ora, scritta_utc=adesso(), simbolo=k, ordine=f"compra, {w * 100:.0f}% del capitale", livello="barra dopo", stop="", perche=per[k]))
        for k in mano - set(tg): m.dec.append(dict(id=f"{g.date()}|{k}|esce", decisa_dopo=ora, scritta_utc=adesso(), simbolo=k, ordine="chiude", livello="barra dopo", stop="", perche=per.get(k, "")))
    st.pop("nuovo", None); return m


def alle_1530(d, t, sim, fine):
    """Prezzo delle 15:30 di New York (mezz'ora prima della chiusura nelle sedute corte), nella scala rettificata della tabella. Oltre 55 giorni fa, dove le barre non ci sono piu', la chiusura."""
    if not sim: return {}
    g = pd.Timestamp(d.date[t]); vecchia = (fine - g.date()).days > 55; b = {} if vecchia else cinque(sim, g); lim = pd.Timestamp(K.chiusura(g.date())).tz_convert("America/New_York") - pd.Timedelta(minutes=30); out = {}
    if not vecchia and len(b) < .5 * len(sim): raise NonPronti(f"{g.date()}: niente barre a 5 minuti")
    for k in sim:
        i = d.ix.get(k); z = b.get(k)
        if i is None or not np.isfinite(d.C[t, i]): continue
        if z is None: out[k] = d.C[t, i] if vecchia else np.nan; continue
        z = z[z.index >= lim]
        if len(z) >= 3: out[k] = float(z.Open.iloc[0]) * d.C[t, i] / float(z.Close.iloc[-1])                    # la chiusura fa da ponte tra prezzo grezzo e rettificato
    return out


def c_azioni(nome):
    def f(st, da):
        d, s = da.azioni(); sera = nome == "pullback_sera"; m = Azioni(nome, st, P_GAP if nome == "gap" else P_PUL | (dict(ora="15:30 di New York") if sera else {})); lista, lordo = (s.gap_, s.lGap) if nome == "gap" else (s.pull, s.lPul)
        t0 = int(np.searchsorted(d.date, np.datetime64(st["ultima"])));
        if str(d.date[-1]) != da.fine.isoformat(): raise NonPronti(f"ultima seduta {d.date[-1]}")
        if np.isfinite(d.C[-1]).mean() < .9: raise NonPronti("mancano troppi prezzi dell'ultima seduta")
        m.riallinea(d, t0)
        if st.pop("nuovo", None): m.decidi(d, t0, lista(d, t0), lordo[t0])
        for t in range(t0 + 1, d.T): m.seduta(d, t, s.e50, alle_1530(d, t, [o["simbolo"] for o in st["ordini"]], da.fine) if sera else None); m.decidi(d, t, lista(d, t), lordo[t])
        return m
    return f


def c_giornata(st, da):
    """Alle 9:35 va contro i dieci gap piu' esagerati (oltre un'escursione media), stop a mezza escursione, chiude alle 15:55. Solo barre a 5 minuti vere: senza barre non fa niente."""
    d, s = da.azioni(); spy = da.spy(); az = ~d.etf & ~np.array([x.startswith("^") for x in d.sim])
    class M: oper, cap, dec = [], [], []
    m = M(); m.oper, m.cap, m.dec = [], [], []
    if str(d.date[-1]) != da.fine.isoformat(): raise NonPronti(f"ultima seduta {d.date[-1]}")
    for g in sedute(st["ultima"], da.fine):
        t = int(np.searchsorted(d.date, np.datetime64(g.date()))); gA = s.gap[t] / s.adr[t - 1]; ok = (d.rango[t - 1] <= 1000) & az & (np.abs(gA) > 1) & (np.abs(s.gap[t]) < .4); i = sorted(np.where(ok)[0], key=lambda j: -abs(gA[j]))[:10]; E0 = st["capitale"]; tot = 0.0; b = cinque([d.sim[j] for j in i], g) if i else {}; n = 0
        if i and not b and (da.fine - g.date()).days < 5: raise NonPronti(f"{g.date()}: niente barre a 5 minuti")
        for j in i:
            k = d.sim[j]; z = b.get(k)
            if z is None or len(z) < 20: continue
            z = z[z.index.time >= datetime.strptime("09:35", "%H:%M").time()]; lato = -1 if gA[j] > 0 else 1; e = float(z.Open.iloc[0]); dist = .5 * s.adr[t - 1, j]; stop = e * (1 - lato * dist); fuori = None
            for _, r in z.iterrows():
                if (r.Low <= stop) if lato > 0 else (r.High >= stop): fuori = (min(r.Open, stop) if lato > 0 else max(r.Open, stop)); perche = "preso lo stop"; break
            if fuori is None: fuori = float(z.Open.iloc[-1]); perche = "fine giornata"
            r = lato * (fuori / e - 1); usd = E0 / 10; c = usd * .0010 * 2; tot += usd * r - c; n += 1; lt = "" if lato > 0 else " CORTO"
            m.oper.append(dict(id=f"{g.date()}|{k}|APRE{lt}", seduta=str(g.date()), simbolo=k, azione="APRE" + lt, prezzo=round(e, 4), usd=round(lato * usd, 2), costo=round(c / 2, 2), motivo=f"gap {s.gap[t, j] * 100:+.1f}%, {abs(gA[j]):.1f} volte l'escursione media", risultato_pct=None)); m.oper.append(dict(id=f"{g.date()}|{k}|CHIUDE{lt}", seduta=str(g.date()), simbolo=k, azione="CHIUDE" + lt, prezzo=round(float(fuori), 4), usd=round(-lato * usd * (1 + r), 2), costo=round(c / 2, 2), motivo=perche, risultato_pct=round(r * 100, 2)))
            m.dec.append(dict(id=f"{g.date()}|{k}", decisa_dopo=f"{g.date()} 09:35 NY", scritta_utc=adesso(), simbolo=k, ordine="vende" if lato < 0 else "compra", livello="09:35", stop=round(stop, 4), perche=f"gap {s.gap[t, j] * 100:+.1f}%"))
        E = max(E0 + tot + E0 * d.tasso[t], 0); st.update(capitale=E, massimo=max(st["massimo"], E), ultima=str(g.date())); m.cap.append(riga_cap(g, E, E0, d.tasso[t], {}, float(spy.get(g, np.nan))) | dict(posizioni=n))
    st.pop("nuovo", None); return m


def _fine(g):
    """Quante sedute mancano alla fine del mese dopo g: 0 l'ultimo giorno."""
    d = g.date() + timedelta(1); n = 0
    while d.month == g.month: n += K.seduta(d); d += timedelta(1)
    return n
def alla_chiusura(nome, st, da, pesi, costo, perche, soglia=.02, scarto=None):
    """Decide alla chiusura e compra alla stessa chiusura: vale per i future, che trattano anche dopo le 16. pesi: tabella data x titolo. scarto: per data, quanto vale sul capitale essere usciti a uno stop in giornata invece che alla chiusura."""
    q = da.quadro(); m = Pesi(nome, st, costo, presto=0., fin_leva=0.); tas, spy = da.tasso(), da.spy(); prova = st.pop("nuovo", None)
    for g in sedute(st["ultima"], da.fine):
        if g not in q.cal or q.C.loc[g, list(pesi)].isna().any(): raise NonPronti(f"{g.date()}: mancano prezzi")
        w = {k: float(x) for k, x in pesi.loc[g].items() if abs(x) > 1e-4}; ora = {k: v / st["capitale"] for k, v in st["valori"].items()}; uguale = set(w) == set(ora) and all(abs(w[k] - ora[k]) < soglia for k in w); st["perche"] = {k: perche for k in set(w) | set(ora)}
        m.extra = (scarto or {}).get(str(g.date()), 0.0)
        m.seduta(q, g, float(tas.at[g]) / 252, spy=float(spy.at[g]), tgt=None if uguale else w, F=q.C)
        if not uguale:
            for k in sorted(set(w) | set(ora)): m.dec.append(dict(id=f"{g.date()}|{k}", decisa_dopo=f"{g.date()} chiusura", scritta_utc=adesso(), simbolo=k, ordine=f"porta a {w.get(k, 0) * 100:+.1f}% del capitale", livello="chiusura", stop="", perche=perche))
    return m
def pesi_ribil(q, az="SPY", ob="IEF", c1=.004558, c2=.02086, c3=.007152):
    """Harvey, Mazzoleni, Melone 2025. Il peso azionario di un 60/40 si sposta coi rendimenti; piu' e' sopra 60%, piu' vendite sono in arrivo. Costanti misurate fino al 28/12/2026 e congelate."""
    s, b = [q.C[k].pct_change(fill_method=None).fillna(0).to_numpy() for k in (az, ob)]; ds = np.arange(0, .02501, .001); w = np.full(len(ds), .6); wc = .6; n = len(s); T = np.zeros(n); D = np.zeros(n); fine = [_fine(g) for g in q.cal]
    for t in range(n):
        g = w * (1 + s[t]); w = g / (g + (1 - w) * (1 + b[t])); T[t] = (w - .6).mean(); w = np.where(np.abs(w - .6) >= ds, .6, w); g = wc * (1 + s[t]); wc = g / (g + (1 - wc) * (1 + b[t])); D[t] = wc - .6; wc = .6 if fine[t] == 0 else wc
    so = -np.clip(T / c1, -4, 4); me = np.array([-np.sign(D[t]) if 1 <= fine[t] <= 5 else np.sign(D[t - 4]) if fine[t] == 0 and t >= 4 else 0. for t in range(n)]); p = np.clip((so / c2 + me / c3) / 2 * .0058, -3, 3); return pd.DataFrame({az: p, ob: -p}, q.cal)
def c_ribil(st, da): return alla_chiusura("ribilanciamenti", st, da, pesi_ribil(da.quadro()), lambda k: .0002, "peso azionario di un 60/40 lontano dal 60%, e fine mese")
def c_ribil4(st, da):
    """Lo stesso segnale su quattro mercati, un quarto l'uno; le gambe uguali si sommano. Costanti misurate fino al 28/12/2026 e congelate."""
    q = da.quadro(); W = sum(pesi_ribil(q, *x).reindex(columns=["SPY", "EFA", "IEF", "LQD", "TLT"]).fillna(0) for x in (("SPY", "IEF"), ("SPY", "LQD", .004175, .01738, .006423), ("SPY", "TLT", .005261, .02618, .008807), ("EFA", "IEF", .004813, .02266, .007661))) / 4
    return alla_chiusura("ribilanciamenti4", st, da, W, lambda k: .0002, "pesi azionari dei fondi misti lontani dal 60%, e fine mese")
def c_finemese(st, da): q = da.quadro(); return alla_chiusura("finemese", st, da, pd.DataFrame({"IEF": [float(1 <= _fine(g) <= 3) for g in q.cal]}, q.cal), lambda k: .0002, "ultimi tre giorni del mese", soglia=.05)
def libro_colpi(q, dal=None, rischio=.02, resto=False):
    """Le operazioni del conto `colpi`, in ordine di entrata. Si entra e si esce alla chiusura (coi micro future, che trattano anche dopo le 16); lo stop si guarda alla chiusura.
    minimi: SPY o QQQ chiude nel 10% basso della giornata -> compra; esce sopra il massimo del giorno prima; stop 3 escursioni medie; 10 sedute.
    ribilanciamento: a 4 sedute da fine mese, se nel mese SPY e TLT si sono staccati di oltre il 2%, contro chi ha corso (SPY contro mezzo TLT) fino a fine mese; stop 2,5.
    fine_mese: compra IEF a 3 sedute da fine mese, esce l'ultimo giorno; stop 2,5.
    resto=True (conto colpi3): sui minimi, al segnale d'uscita vende solo meta'; il resto esce sotto la media a 10 sedute, allo stop o dopo 40 sedute."""
    C, H, L = q.C, q.H, q.L; pv = C.shift(1); esc = (np.fmax(H, pv) - np.fmin(L, pv)).rolling(20, min_periods=15).mean() / C; ibs = (C - L) / (H - L + 1e-12); R = C.pct_change(fill_method=None).fillna(0); cal = q.cal; mese = cal.to_period("M"); da_fine = [_fine(g) for g in cal]; T = len(cal); falso = np.zeros(T, bool)
    fm = np.array([k == 0 for k in da_fine]); base = pd.DataFrame({k: C[k].where(pd.Series(fm, cal)).ffill().shift(1) for k in ("SPY", "TLT")}); st_ = (C.SPY / base.SPY - C.TLT / base.TLT).to_numpy(); segno = np.where((np.array(da_fine) == 4) & (np.abs(np.nan_to_num(st_)) > .02), -np.sign(np.nan_to_num(st_)), 0)
    G = [("minimi " + k, {k: 1.0}, (ibs[k] < .1).to_numpy() * 1.0, (C[k] > H[k].shift(1)).to_numpy(), 3.0) for k in ("SPY", "QQQ")] + [("ribilanciamento", {"SPY": 1.0, "TLT": -.5}, segno, fm, 2.5), ("fine_mese", {"IEF": 1.0}, (np.array(da_fine) == 3) * 1.0, fm, 2.5)]; out = []
    for nome, gambe, ent, usc, stop in G:
        r = sum(p * R[k] for k, p in gambe.items()).to_numpy(); v = sum(abs(p) * esc[k] for k, p in gambe.items()).to_numpy(); x = None
        if resto and nome.startswith("minimi"): out += meta_e_resto(nome, next(iter(gambe)), C, r, v, ent, usc, stop, cal, dal, rischio); continue
        for t in range(1, T):
            if x is not None:
                x["cum"] += x["segno"] * r[t]; n = t - x["t0"]; m = "stop" if x["cum"] < -stop * x["v"] else "obiettivo o data raggiunta" if usc[t] else "dopo 10 sedute" if n >= 10 else None
                if m: x.update(t1=t, uscita=str(cal[t].date()), perche_esce=m); out.append(x); x = None
            if x is None and ent[t] and np.isfinite(v[t]) and v[t] > 0 and (dal is None or cal[t] > pd.Timestamp(dal)):
                w = rischio / (stop * v[t]); x = dict(tipo=nome, segno=float(ent[t]), t0=t, t1=T, v=v[t], stop=stop, cum=0.0, entrata=str(cal[t].date()), uscita="", perche_esce="aperta", pesi={k: ent[t] * p * w for k, p in gambe.items()}, rischio=rischio)
        if x is not None: out.append(x)
    return sorted(out, key=lambda x: (x["t0"], x["tipo"]))
def meta_e_resto(nome, k, C, r, v, ent, usc, stop, cal, dal, rischio):
    """Due meta' della stessa operazione: la prima esce al segnale, la seconda alla prima chiusura sotto la media a 10 sedute. Finche' il resto e' aperto non si rientra."""
    sotto = (C[k] < C[k].rolling(10).mean()).to_numpy(); out = []; due = None; T = len(cal)
    for t in range(1, T):
        if due:
            for x in due:
                if x["t1"] == T: x["cum"] += r[t]
            a, b = due; n = t - b["t0"]; fuori = a["t1"] < T; m = "stop" if b["cum"] < -stop * b["v"] else ("sotto la media a 10" if sotto[t] else "dopo 40 sedute" if n >= 40 else None) if fuori else None if usc[t] else "dopo 10 sedute" if n >= 10 else None
            if not fuori and (m or usc[t]): a.update(t1=t, uscita=str(cal[t].date()), perche_esce=m or "obiettivo raggiunto, meta'")
            if m: b.update(t1=t, uscita=str(cal[t].date()), perche_esce=m); due = None
        if due is None and ent[t] and np.isfinite(v[t]) and v[t] > 0 and (dal is None or cal[t] > pd.Timestamp(dal)):
            w = rischio / (stop * v[t]) / 2; due = [dict(tipo=nome + c, segno=1.0, t0=t, t1=T, v=v[t], stop=stop, cum=0.0, entrata=str(cal[t].date()), uscita="", perche_esce="aperta", pesi={k: w}, rischio=rischio / 2) for c in ("", ", resto")]; out += due
    return out
LIBRO = ["entrata", "tipo", "cosa", "prezzo_entrata", "stop_pct", "uscita", "perche_esce", "risultato_pct_capitale", "R"]
def righe_colpi(q, lib):
    righe = []
    for x in lib:
        lordo = sum(abs(w) for w in x["pesi"].values()); quota = lordo / (1.5 if x["tipo"] == "ribilanciamento" else 1); g = q.cal[x["t0"]]; k0 = next(iter(x["pesi"])); ris = x["cum"] * quota - .0004 * lordo
        righe.append(dict(entrata=x["entrata"], tipo=x["tipo"], cosa=" ".join(f"{k} {w * 100:+.0f}%" for k, w in x["pesi"].items()), prezzo_entrata=round(float(q.gC.at[g, k0]), 2), stop_pct=round(-x["stop"] * x["v"] * 100, 2), uscita=x["uscita"], perche_esce=x["perche_esce"], risultato_pct_capitale=round(ris * 100, 3), R=round(ris / x["rischio"], 2)))
    return righe
def scrivi_libro(nome, righe):
    """Le operazioni chiuse non si riscrivono piu'."""
    (REG / nome).mkdir(parents=True, exist_ok=True); p = REG / nome / "libro.csv"; vec = pd.read_csv(p, dtype=str, keep_default_na=False).to_dict("records") if p.exists() else []; ch = lambda r: (r["entrata"], r["tipo"], r["cosa"].split()[0]); chiuse = {ch(r) for r in vec if r["perche_esce"] != "aperta"}
    d = {ch(r): r for r in vec} | {ch(r): r for r in righe if ch(r) not in chiuse}; pd.DataFrame([d[k] for k in sorted(d)], columns=LIBRO).to_csv(p, index=False)
def c_colpi(st, da):
    q = da.quadro(); lib = libro_colpi(q, st["partito_dopo"]); W = pesi_colpi(q, lib); m = alla_chiusura("colpi", st, da, W, lambda k: .0002, "vedi libro.csv", soglia=.08); scrivi_libro("colpi", righe_colpi(q, lib)); return m
def libro_paura(q, dal=None, rischio=.02):
    """VIX sopra 30 in chiusura e indice sotto la chiusura di 3 sedute prima: compra SPY e QQQ alla chiusura. Meta' esce dopo 5 sedute, meta' dopo 20, tutto a -3 escursioni medie. rischio: per i due indici insieme. Ogni meta' rientra per conto suo finche' la condizione vale."""
    C, H, L = q.C, q.H, q.L; pv = C.shift(1); esc = (np.fmax(H, pv) - np.fmin(L, pv)).rolling(20, min_periods=15).mean() / C; R = C.pct_change(fill_method=None).fillna(0); cal = q.cal; T = len(cal); alto = (C["^VIX"].reindex(cal).ffill() > 30).to_numpy(); out = []
    for k in ("SPY", "QQQ"):
        r, v, giu = R[k].to_numpy(), esc[k].to_numpy(), (C[k] < C[k].shift(3)).to_numpy()
        for h in (5, 20):
            x = None
            for t in range(1, T):
                if x:
                    x["cum"] += r[t]; m = "stop" if x["cum"] < -3 * x["v"] else f"dopo {h} sedute" if t - x["t0"] >= h else None
                    if m: x.update(t1=t, uscita=str(cal[t].date()), perche_esce=m); out.append(x); x = None
                if x is None and alto[t] and giu[t] and v[t] > 0 and (dal is None or cal[t] > pd.Timestamp(dal)): x = dict(tipo=f"paura {k}, {h} sedute", segno=1.0, t0=t, t1=T, v=v[t], stop=3.0, cum=0.0, entrata=str(cal[t].date()), uscita="", perche_esce="aperta", pesi={k: rischio / 4 / (3 * v[t])}, rischio=rischio / 4)
            if x: out.append(x)
    return sorted(out, key=lambda x: (x["t0"], x["tipo"]))
def c_paura(st, da):
    q = da.quadro(); lib = libro_paura(q, st["partito_dopo"]); m = alla_chiusura("paura", st, da, pesi_colpi(q, lib), lambda k: .0002, "vedi libro.csv", soglia=.05); scrivi_libro("paura", righe_colpi(q, lib)); return m
def libro_tendenza(q, dal=None, rischio=.005, stop=2.0, media=200, mx=60):
    """Minimi di SPY e QQQ solo sopra la media a 200, meta' venduta sopra il massimo del giorno prima e meta' lasciata correre. Lo stop e' un ordine in giornata: parte a 2 escursioni dall'ingresso e sale con la chiusura migliore; se il mercato apre sotto, si esce all'apertura.
    Ribilanciamento e fine mese come in `colpi`. Torna le operazioni e, per data, lo scarto tra il prezzo dello stop e la chiusura, in quota di capitale."""
    O, C, H, L = q.O, q.C, q.H, q.L; pv = C.shift(1); esc = (np.fmax(H, pv) - np.fmin(L, pv)).rolling(20, min_periods=15).mean() / C; cal = q.cal; T = len(cal); out = [x for x in libro_colpi(q, dal, rischio) if not x["tipo"].startswith("minimi")]; scarto = {}
    for k in ("SPY", "QQQ"):
        o, h, l, c, v = (z[k].to_numpy() for z in (O, H, L, C, esc)); ent = ((C[k] - L[k]) / (H[k] - L[k] + 1e-12) < .1).to_numpy() & (C[k] > C[k].rolling(media).mean()).to_numpy(); due = None
        for t in range(1, T):
            if due:
                a, b = due; vive = [x for x in due if x["t1"] == T]; r = c[t] / c[t - 1] - 1; m = None
                if l[t] <= b["liv"]:
                    f = min(o[t], b["liv"]) * .9998; m = "stop"; scarto[str(cal[t].date())] = scarto.get(str(cal[t].date()), 0.0) + sum(x["pesi"][k] for x in vive) * (f - c[t]) / c[t - 1]; r = f / c[t - 1] - 1
                for x in vive: x["cum"] += r
                if not m:
                    b["liv"] = max(b["liv"], c[t] * (1 - stop * b["v"])); m = f"dopo {mx} sedute" if t - b["t0"] >= mx else None
                    if not m and a["t1"] == T and c[t] > h[t - 1]: a.update(t1=t, uscita=str(cal[t].date()), perche_esce="obiettivo raggiunto, meta'")
                if m:
                    for x in due:
                        if x["t1"] == T: x.update(t1=t, uscita=str(cal[t].date()), perche_esce=m)
                    due = None
            if due is None and ent[t] and np.isfinite(v[t]) and v[t] > 0 and (dal is None or cal[t] > pd.Timestamp(dal)):
                w = rischio / (stop * v[t]) / 2; due = [dict(tipo="minimi " + k + z, segno=1.0, t0=t, t1=T, v=v[t], stop=stop, liv=c[t] * (1 - stop * v[t]), cum=0.0, entrata=str(cal[t].date()), uscita="", perche_esce="aperta", pesi={k: w}, rischio=rischio / 2) for z in ("", ", resto")]; out += due
    return sorted(out, key=lambda x: (x["t0"], x["tipo"])), scarto
def c_tendenza(st, da):
    q = da.quadro(); lib, scarto = libro_tendenza(q, st["partito_dopo"]); m = alla_chiusura("tendenza_colpi", st, da, pesi_colpi(q, lib), lambda k: .0002, "vedi libro.csv", scarto=scarto); scrivi_libro("tendenza_colpi", righe_colpi(q, lib)); return m
def pesi_colpi(q, lib):
    W = pd.DataFrame(0.0, q.cal, ["SPY", "QQQ", "TLT", "IEF"])
    for x in lib:
        for k, w in x["pesi"].items(): W.iloc[x["t0"]:x["t1"], W.columns.get_loc(k)] += w                          # dalla chiusura di entrata a quella di uscita esclusa
    return W
def c_colpi2(st, da, n=6, zona=.35, quota=.085, stop=.15, pausa=20, nome="colpi2", resto=False):
    """Le operazioni di `colpi` con l'1,4% di rischio, piu' fondi chiusi non municipali: entra tra i sei piu' lontani dal loro sconto abituale per lato, esce fuori dal 35% estremo o a -15%. I fondi si decidono la sera col patrimonio del giorno e si eseguono alla chiusura dopo."""
    q = da.quadro(); p, nav = da.prestabili(); ok = [t for t in PRESTABILI if t in p.gC and f"X{t}X" in nav]; P = p.gC[ok]; N = nav[[f"X{t}X" for t in ok]].copy(); N.columns = ok; D = P / N - 1; D = D.where(D.abs() < .6); dv = (P * p.V[ok]).rolling(20).median(); tas, spy = da.tasso(), da.spy()
    if N.loc[pd.Timestamp(da.fine)].notna().sum() < 100: raise NonPronti("manca il patrimonio dei fondi dell'ultima seduta")
    Z = (sum((D - D.rolling(w, min_periods=int(w * .7)).mean()) / D.rolling(w, min_periods=int(w * .7)).std() for w in (60, 120, 250)) / 3).where((dv > 3e5) & (P > 3)); com = {}; idx = ["SPY", "QQQ", "TLT", "IEF"]; lib = libro_colpi(q, st["partito_dopo"], rischio=.014, resto=resto); W = pesi_colpi(q, lib)
    class U: pass
    u = U(); u.C = pd.concat([q.C[idx].reindex(p.cal), p.C[ok]], axis=1); u.F = u.C; u.cal = p.cal; m = Pesi(nome, st, lambda k: .0002 if k in idx else .0020, presto=lambda k: 0. if k in idx else com.get(k, .05), fin_leva=.005); F = st.setdefault("fondi", {}); fermi = st.setdefault("fermi", {}); fatti = st.setdefault("fatti", [])
    def decidi(g):
        """ordini sui fondi per la chiusura della seduta dopo"""
        x = Z.loc[g].dropna().sort_values(kind="stable"); r = pd.Series(np.arange(len(x)) / max(len(x), 1), x.index); com.update({k: commissione(v / 1e6) for k, v in dv.loc[g].items()}); esce, entra = {}, {}
        if len(r) >= 40:
            for k, f in F.items():
                perso = f["segno"] * (st["base"].get(k, 1.0) - 1) - f["prestito"]; dentro = r.get(k, 9) <= zona if f["segno"] > 0 else 1 - zona <= r.get(k, -9) <= 1
                if perso <= -stop: esce[k] = "stop"
                elif not dentro: esce[k] = "sconto tornato vicino al normale"
            for s, ord_ in ((1, r.index), (-1, r.index[::-1])):
                posti = n - sum(f["segno"] == s and k not in esce for k, f in F.items())
                for k in ord_:
                    if posti <= 0 or (r[k] > zona if s > 0 else r[k] < 1 - zona): break
                    if k in F or k in entra or (k in fermi and (u.cal > pd.Timestamp(fermi[k])).sum() - (u.cal > g).sum() < pausa) or (s < 0 and not dv.at[g, k] >= 1e6): continue
                    entra[k] = s; posti -= 1
        st["ordini_fondi"] = dict(entra=entra, esce=esce)
        for k, s in entra.items(): m.dec.append(dict(id=f"{g.date()}|{k}", decisa_dopo=str(g.date()), scritta_utc=adesso(), simbolo=k, ordine=f"{'compra' if s > 0 else 'vende allo scoperto'} {quota * 100:.1f}% del capitale", livello="chiusura dopo", stop=f"-{stop * 100:.0f}%", perche="tra i sei piu' a sconto rispetto al solito" if s > 0 else f"tra i sei piu' cari rispetto al solito, prestito stimato {com[k] * 100:.1f}%"))
        for k, w in esce.items(): m.dec.append(dict(id=f"{g.date()}|{k}|esce", decisa_dopo=str(g.date()), scritta_utc=adesso(), simbolo=k, ordine="chiude", livello="chiusura dopo", stop="", perche=w))
    if st.pop("nuovo", None): decidi(pd.Timestamp(st["ultima"]))
    com.update({k: commissione(v / 1e6) for k, v in dv.loc[pd.Timestamp(st["ultima"])].items()})
    for g in sedute(st["ultima"], da.fine):
        o = st.get("ordini_fondi") or dict(entra={}, esce={}); serve = [k for k in set(F) | set(o["entra"]) if k in u.C]
        if g not in u.cal or u.C.loc[g, idx].isna().any() or (serve and u.C.loc[g, serve].isna().mean() > .1): raise NonPronti(f"{g.date()}: mancano troppi prezzi")
        entra = {k: s for k, s in o["entra"].items() if np.isfinite(u.C.at[g, k])}; esce = {k: w for k, w in o["esce"].items() if k in F and np.isfinite(u.C.at[g, k])}; w = {k: float(x) for k, x in W.loc[g].items() if abs(x) > 1e-4}; ora = {k: st["valori"][k] / st["capitale"] for k in idx if k in st["valori"]}
        tg = {k: None for k in F if k not in esce} | {k: s * quota for k, s in entra.items()} | {k: (None if k in ora and abs(x - ora[k]) < .08 else x) for k, x in w.items()}; st["perche"] = {k: "vedi libro.csv" for k in tg} | esce
        for k, f in F.items(): f["prestito"] += com.get(k, .05) / 252 if f["segno"] < 0 else 0.
        prima = dict(st["base"]); m.seduta(u, g, float(tas.at[g]) / 252, spy=float(spy.at[g]), tgt=tg, F=u.C, motivo="")
        for k, w_ in esce.items():
            f = F.pop(k); ieri = u.C[k].loc[:g].dropna(); b = prima.get(k, 1.0) * (float(ieri.iloc[-1] / ieri.iloc[-2]) if len(ieri) > 1 else 1.0); ris = f["segno"] * (b - 1) - f["prestito"] - .004; fatti.append(dict(entrata=f["entrata"], tipo="fondo " + ("comprato" if f["segno"] > 0 else "venduto"), cosa=f"{k} {f['segno'] * quota * 100:+.1f}%", prezzo_entrata=f["prezzo"], stop_pct=-stop * 100, uscita=str(g.date()), perche_esce=w_, risultato_pct_capitale=round(ris * quota * 100, 3), R=round(ris / stop, 2)))
            if w_ == "stop": fermi[k] = str(g.date())
        for k, s in entra.items(): F[k] = dict(segno=s, entrata=str(g.date()), prezzo=round(float(p.gC.at[g, k]), 2), prestito=0.0)
        decidi(g)
    aperte = [dict(entrata=f["entrata"], tipo="fondo " + ("comprato" if f["segno"] > 0 else "venduto"), cosa=f"{k} {f['segno'] * quota * 100:+.1f}%", prezzo_entrata=f["prezzo"], stop_pct=-stop * 100, uscita="", perche_esce="aperta", risultato_pct_capitale=round((f["segno"] * (st["base"].get(k, 1) - 1) - f["prestito"]) * quota * 100, 3), R=round((f["segno"] * (st["base"].get(k, 1) - 1) - f["prestito"]) / stop, 2)) for k, f in F.items()]
    scrivi_libro(nome, righe_colpi(q, lib) + fatti + aperte); st["fatti"] = fatti[-30:]; return m
def c_nucleo(st, da, tetto=4.0, storia="storia_nucleo.csv"):
    """Meta' del rischio all'S&P 500 e meta' a fondi_lenti, ribilanciamenti e finemese (pesi inversi alla volatilita' a 120 sedute), rischio totale come l'S&P 500, esposizione lorda dei pezzi al massimo 4 volte. Leva finanziata a tasso + 0,5%."""
    sem = pd.read_csv(CASA / "stato/osservati" / storia, index_col=0, parse_dates=True); tas = da.tasso() / 252; spy = da.spy(); cal = da.quadro().cal; dal = pd.Timestamp(st["partito_dopo"]); nuovi = cal[cal > dal]; V = pd.DataFrame({"spy": spy.reindex(nuovi)}); S = list(sem.columns[1:])
    for n in S:
        p = REG / n / "capitale.csv"
        if len(nuovi) == 0: V[n] = []; continue
        if not p.exists(): raise NonPronti(f"manca il conto {n}")
        x = pd.read_csv(p, index_col="data", parse_dates=True)["capitale"]; x.loc[dal] = float(x.loc[dal]) if dal in x.index else INIZIO; x = x.sort_index()
        if x.index[-1] < cal[-1]: raise NonPronti(f"il conto {n} e' indietro")
        V[n] = x.pct_change().reindex(nuovi)
    X = pd.concat([sem, V.sub(tas.reindex(nuovi), axis=0)]); X = X[~X.index.duplicated()]; vol = lambda z: z.rolling(120, min_periods=60).std().shift(1) * 15.875
    w = 1 / vol(X[S]).clip(lower=.02); w = w.div(w.sum(axis=1), axis=0); r = (w * X[S].fillna(0)).sum(axis=1); z = (.5 * X.spy / vol(X.spy) + .5 * r / vol(r)).fillna(0); k = vol(X.spy) / vol(z).replace(0, np.nan); P = w.mul(k * .5 / vol(r), axis=0); P.insert(0, "SPY", k * .5 / vol(X.spy)); P = P.mul((tetto / P.sum(axis=1)).clip(upper=1), axis=0).fillna(0); tot = (P.to_numpy() * X[["spy"] + S].fillna(0).to_numpy()).sum(axis=1) - .005 / 252 * (P.sum(axis=1) - 1).clip(lower=0); tot = pd.Series(tot, X.index)
    class M: pass
    m = M(); m.oper, m.cap, m.dec = [], [], []
    for g in sedute(st["ultima"], da.fine): E0 = st["capitale"]; E = max(E0 * (1 + float(tot.at[g]) + float(tas.at[g])), 0); st.update(capitale=E, massimo=max(st["massimo"], E), ultima=str(g.date())); m.cap.append(riga_cap(g, E, E0, float(tas.at[g]), {a: float(b) * E for a, b in P.loc[g].items()}, float(spy.at[g])))
    g = pd.Timestamp(st["ultima"]); st["quote"] = {a: round(float(b), 3) for a, b in P.iloc[-1].items()}
    for a, b in st["quote"].items(): m.dec.append(dict(id=f"{g.date()}|{a}", decisa_dopo=str(g.date()), scritta_utc=adesso(), simbolo=a, ordine=f"pesa {b * 100:.0f}% del capitale", livello="", stop="", perche="stessa parte di rischio"))
    st.pop("nuovo", None); return m
ROTA = "SPY QQQ IWM EFA EEM EWJ VNQ XLK XLF XLE XLV XLP XLU IEF TLT LQD HYG TIP GLD DBC".split()
def _numero(g):
    """Sedute dal 2 giugno 2003: decide quale quarto del portafoglio tocca rifare."""
    d = pd.Timestamp("2003-06-02").date(); return sum(K.seduta(d + timedelta(i)) for i in range((g.date() - d).days))
def pesi_rotazione(q):
    c = q.C[ROTA]; R = c.pct_change(fill_method=None); F = sum(c / c.shift(n) - 1 for n in (21, 63, 126, 252)) / 4; V = R.rolling(63).std(); T = c > c.rolling(200).mean(); n0 = _numero(q.cal[0]); fatti = {}
    def scelta(t):
        f = F.iloc[t]; ok = [k for k in ROTA if np.isfinite(f[k]) and T.iloc[t][k]]; w = {}
        if ok:
            pf, pv, Q = f[ok].rank(pct=True), V.iloc[t][ok].rank(ascending=False, pct=True), R[ok].iloc[t - 125:t + 1].corr(); presi = []
            while len(presi) < min(5, len(ok)):
                r = [k for k in ok if k not in presi]; z = pf[r] + pv[r]
                if presi: z = z + Q.loc[r, presi].mean(axis=1).rank(ascending=False, pct=True)
                presi.append(z.idxmax())
            w = {k: .2 for k in presi}
        vuoti = 1 - sum(w.values())
        if vuoti > 1e-9 and T.iloc[t]["IEF"]: w["IEF"] = w.get("IEF", 0) + vuoti
        return w
    W = pd.DataFrame(0., q.cal, ROTA); ora = {}
    for t in range(253, len(q.cal)):
        if (n0 + t) % 5 == 0: ora[((n0 + t) // 5) % 4] = scelta(t)
        for w in ora.values():
            for k, x in w.items(): W.iat[t, ROTA.index(k)] += x / 4
    return W
def c_rotazione(st, da): q = da.rotazione(); n0 = _numero(q.cal[0]); return conto_pesi("rotazione", st, da, q, pesi_rotazione(q), lambda k: .0005, "tra i 5 migliori su forza, volatilita' e correlazione, sopra la media a 200", lambda g, o, v: (n0 + q.cal.get_loc(g)) % 5 == 0)
def c_haa(st, da):
    """Forza = media dei rendimenti a 1, 3, 6 e 12 mesi. Se TIP e' negativo tutto nel meglio tra IEF e cassa (SHY); se no i 4 migliori di 8, e chi e' negativo lascia il posto alla difesa."""
    q = da.rotazione(); fini = [g for g in q.cal if _fine(g) == 0]; M = q.C.loc[fini]; F = sum(M / M.shift(n) - 1 for n in (1, 3, 6, 12)) / 4; W = {}
    for g in fini[12:]:
        f = F.loc[g]; dif = "IEF" if f["IEF"] > f["SHY"] else "SHY"; w = {}
        for k in sorted("SPY IWM EFA EEM VNQ DBC IEF TLT".split(), key=lambda k: -f[k])[:4]: k = k if f["TIP"] > 0 and f[k] > 0 else dif; w[k] = w.get(k, 0) + .25
        W[g] = w
    tab = pd.DataFrame.from_dict(W, orient="index").reindex(columns=ROTA + ["SHY"]).fillna(0).reindex(q.cal).ffill().fillna(0); return conto_pesi("rotazione_haa", st, da, q, tab, lambda k: .0005, "tra i 4 piu' forti a fine mese, o difesa se TIP scende", lambda g, o, v: _fine(g) == 0)
def voto_notizie(d, t):
    """Reazione: rendimento, tolto quello di SPY, del giorno piu' mosso tra quelli con volume almeno doppio nelle ultime 63 sedute."""
    r = d.C[t - 62:t + 1] / d.C[t - 63:t] - 1; r = np.where(np.isfinite(r) & (np.abs(r) < .8), r, 0); e = np.where(d.rv()[t - 62:t + 1] > 2, r - r[:, [d.ix["SPY"]]], 0.0); v = e[np.abs(e).argmax(0), np.arange(d.N)]; return np.where((v != 0) & (d.C[t] > d.med(200)[t]), v, np.nan)
def voto_graduali(d, t):
    """Tra le 100 piu' salite in un anno, saltando l'ultimo mese, quelle con piu' giorni positivi che negativi."""
    r = d.C[t - 251:t - 20] / d.C[t - 252:t - 21] - 1; m = d.C[t - 21] / d.C[t - 252] - 1; m = np.where(d.lista[t], m, np.nan); p = np.where(np.isfinite(r), np.sign(r), np.nan); g = np.where(np.isfinite(p).mean(0) > .8, np.nanmean(p, 0), np.nan); o = np.where(np.isfinite(m) & np.isfinite(g))[0]; o = o[np.argsort(-m[o], kind="stable")][:100]; v = np.full(d.N, np.nan); v[o] = g[o]; return v
def c_rot_azioni(nome, voto, n=15):
    """Al massimo n azioni tra le 500 piu' scambiate. Controllo ogni 5 sedute: esce chi scende sotto il posto 3n, il posto va al primo che non c'e' con 1/n del capitale; chi supera 2/n si riporta li'. In cassa se SPY e' sotto la media a 200."""
    def f(st, da):
        d, _ = da.azioni(); tas, spy = da.tasso(), da.spy(); cal = pd.DatetimeIndex(d.date); q = Quadro.__new__(Quadro); q.C, q.O = pd.DataFrame(d.C, cal, d.sim), pd.DataFrame(d.O, cal, d.sim); q.cal, q.F = cal, q.O; m = Pesi(nome, st, lambda k: .0010); j = d.ix["SPY"]; m200 = d.med(200); n0 = _numero(cal[0])
        if str(d.date[-1]) != da.fine.isoformat() or np.isfinite(d.C[-1]).mean() < .9: raise NonPronti("mancano prezzi dell'ultima seduta")
        d.lista = (d.rango <= 500) & ~np.array(d.etf, bool)[None, :] & ~np.array([x.startswith("^") for x in d.sim])[None, :] & np.isfinite(np.vstack([np.full((252, d.N), np.nan), d.C[:-252]]))
        def decidi(g, primo=False):
            t = cal.get_loc(g); ha = dict(st["valori"]); E = st["capitale"]
            if not primo and (n0 + t) % 5: return m.decidi(g, None, "")
            if not d.C[t, j] > m200[t, j]: return m.decidi(g, {} if ha else None, "SPY sotto la media a 200")
            v = np.where(d.lista[t], voto(d, t), np.nan); o = np.where(np.isfinite(v))[0]; o = [d.sim[i] for i in o[np.argsort(-v[o], kind="stable")]]; buoni = set(o[:3 * n]); resta = [k for k in ha if k in buoni]; entra = [k for k in o if k not in resta][:n - len(resta)]
            if not entra and len(resta) == len(ha): return m.decidi(g, None, "")
            w = {k: (None if ha[k] / E <= 2 / n else 2 / n) for k in resta}; lib = 1 - sum(min(ha[k] / E, 2 / n) for k in resta)
            for k in entra: w[k] = max(min(1 / n, lib), 0); lib -= w[k]
            m.decidi(g, w, {k: COSA[nome][0].split(": ")[1] + f", posto {o.index(k) + 1}" for k in w})
        if st.pop("nuovo", None): decidi(pd.Timestamp(st["ultima"]), True)
        for g in sedute(st["ultima"], da.fine):
            if g not in cal: raise NonPronti(f"manca la seduta {g.date()}")
            m.seduta(q, g, float(tas.reindex([g], method="ffill").iloc[0]) / 252, spy=float(spy.get(g, np.nan))); decidi(g)
        return m
    return f
def c_mezzora(st, da):
    """Alle 15:30 di New York va contro il rendimento da ieri in chiusura, su SPY, QQQ e IWM (un terzo l'uno, costo da micro future), e chiude alle 16. Le sedute corte si saltano."""
    q = da.quadro(); S = ["SPY", "QQQ", "IWM"]; spy, tas = da.spy(), da.tasso() / 252
    class M: pass
    m = M(); m.oper, m.cap, m.dec = [], [], []
    for g in sedute(st["ultima"], da.fine):
        E0 = st["capitale"]; tot = 0.0; n = 0; ch = pd.Timestamp(K.chiusura(g.date())).tz_convert("America/New_York"); b = {} if ch.hour < 16 else cinque(S, g)
        if ch.hour == 16 and len(b) < 3 and (da.fine - g.date()).days < 50: raise NonPronti(f"{g.date()}: mancano le barre a 5 minuti")
        ieri = q.cal[q.cal.get_loc(g) - 1]
        for k, z in b.items():
            z = z[z.index >= ch - pd.Timedelta(minutes=30)]
            if len(z) < 5: continue
            e, u = float(z.Open.iloc[0]), float(z.Close.iloc[-1]); rif = float(q.gC.at[g, k] * q.C.at[ieri, k] / q.C.at[g, k]); lato = -1 if e > rif else 1; r = lato * (u / e - 1); usd = E0 / 3; c = usd * .0001; tot += usd * r - c; n += 1; lt = "" if lato > 0 else " CORTO"
            for az, p, x, ris in (("APRE" + lt, e, lato * usd, None), ("CHIUDE" + lt, u, -lato * usd * (1 + r), round(r * 100, 3))): m.oper.append(dict(id=f"{g.date()}|{k}|{az}", seduta=str(g.date()), simbolo=k, azione=az, prezzo=round(p, 4), usd=round(x, 2), costo=round(c / 2, 2), motivo=f"giornata {(e / rif - 1) * 100:+.2f}% alle 15:30", risultato_pct=ris))
        E = max(E0 * (1 + float(tas.at[g])) + tot, 0); st.update(capitale=E, massimo=max(st["massimo"], E), ultima=str(g.date())); m.cap.append(riga_cap(g, E, E0, float(tas.at[g]), {}, float(spy.at[g])) | dict(posizioni=n))
    st.pop("nuovo", None); return m


def unisci(E, rf, tv=.12, lmax=3.0):
    """E: rendimenti sopra la cassa dei pezzi. Pesi inversi alla volatilita' a 120 sedute, poi volatilita' obiettivo sul totale; tutto deciso il giorno prima."""
    v = E.rolling(120, min_periods=60).std().shift(1) * 15.875; w = (1 / v.clip(lower=.02)).where(E.notna()); w = w.div(w.sum(axis=1), axis=0); r = (w * E.fillna(0)).sum(axis=1); s = (tv / (r.rolling(120, min_periods=60).std().shift(1) * 15.875)).clip(upper=lmax).fillna(0); return r * s - .005 / 252 * (s - 1).clip(lower=0) + rf, w.mul(s, axis=0)
def c_insieme(st, da):
    """Rendimento di oggi = media pesata dei conti. I primi mesi la volatilita' si misura anche sulla storia ricostruita in storia_insieme.csv."""
    sem = pd.read_csv(CASA / "stato/osservati/storia_insieme.csv", index_col=0, parse_dates=True); viv = {}; tas = da.tasso() / 252; spy = da.spy(); cal = da.quadro().cal; dal = pd.Timestamp(st["partito_dopo"]); nuovi = cal[cal > dal]
    for n in PRIMI:
        p = REG / n / "capitale.csv"
        if not p.exists(): continue
        x = pd.read_csv(p, index_col="data", parse_dates=True)["capitale"]; x.loc[pd.Timestamp(dal)] = INIZIO; x = x.sort_index()
        if n != "bitcoin" and len(nuovi) and x.index[-1] < cal[-1]: continue                                                      # conto rimasto indietro: oggi non conta
        viv[n] = x.reindex(cal[cal >= dal], method="ffill").pct_change().reindex(nuovi)
    class M: pass
    m = M(); m.oper, m.cap, m.dec = [], [], []
    if len(viv) < 5 and len(nuovi): raise NonPronti("troppi conti rimasti indietro")
    V = pd.DataFrame(viv, index=nuovi).reindex(columns=PRIMI); X = pd.concat([sem[PRIMI], V.sub(tas.reindex(nuovi), axis=0)]); X = X[~X.index.duplicated()]; r, w = unisci(X, tas.reindex(X.index).fillna(0))
    for g in sedute(st["ultima"], da.fine):
        E0 = st["capitale"]; E = max(E0 * (1 + float(r.at[g])), 0); st.update(capitale=E, massimo=max(st["massimo"], E), ultima=str(g.date())); m.cap.append(riga_cap(g, E, E0, float(tas.at[g]), {k: float(x) * E for k, x in w.loc[g].dropna().items()}, float(spy.at[g])))
    v = X.rolling(120, min_periods=60).std().iloc[-1] * 15.875; q = 1 / v.clip(lower=.02); q = (q / q.sum()).dropna(); st["quote"] = {k: round(float(z), 3) for k, z in q.items()}; g = pd.Timestamp(st["ultima"])
    for k, z in q.items(): m.dec.append(dict(id=f"{g.date()}|{k}", decisa_dopo=str(g.date()), scritta_utc=adesso(), simbolo=k, ordine=f"pesa {z * 100:.0f}% del rischio", livello="", stop="", perche="peso inverso alla volatilita'"))
    st.pop("nuovo", None); return m


CONTI = {"minimi": c_minimi, "gap": c_azioni("gap"), "pullback": c_azioni("pullback"), "fondi": c_fondi, "fondi_lenti": c_fondi_lenti, "bitcoin": c_btc, "trend": c_trend, "put": c_put, "volatilita": c_vol, "giornata": c_giornata, "pullback_sera": c_azioni("pullback_sera"), "ribilanciamenti": c_ribil, "finemese": c_finemese, "mezzora": c_mezzora, "nucleo": c_nucleo, "fondi_scelti": c_fondi_scelti, "ribilanciamenti4": c_ribil4, "nucleo2": lambda st, da: c_nucleo(st, da, storia="storia_nucleo2.csv"), "colpi3": lambda st, da: c_colpi2(st, da, nome="colpi3", resto=True), "paura": c_paura, "tendenza_colpi": c_tendenza, "rotazione": c_rotazione, "rotazione_haa": c_haa, "azioni_notizie": c_rot_azioni("azioni_notizie", voto_notizie), "azioni_graduali": c_rot_azioni("azioni_graduali", voto_graduali), "colpi": c_colpi, "colpi2": c_colpi2, "insieme": c_insieme}


def riga_stato(n):
    try: return _riga(n)
    except Exception as e: return f"{n}: stato illeggibile ({type(e).__name__})"
def _riga(n):
    st = leggi(STATO / f"{n}.json")
    if not st: return f"{n}: non ancora partito"
    p = REG / n / "capitale.csv"; spy = 1.0; k = 0
    if p.exists():
        x = pd.read_csv(p); k = len(x); spy = float((1 + pd.to_numeric(x["spy_pct"], errors="coerce").fillna(0) / 100).prod())
    return f"{n} [{COSA[n][1]}]: {st['capitale']:,.0f} $ ({(st['capitale'] / INIZIO - 1) * 100:+.2f}%, SPY {(spy - 1) * 100:+.2f}%), {k} sedute, ultima {st['ultima']} | {COSA[n][0]}"


def main():
    solo = sys.argv[sys.argv.index("--solo") + 1].split(",") if "--solo" in sys.argv else list(CONTI)
    if "--stato" in sys.argv: print("\n".join(riga_stato(n) for n in [*CONTI, "stretta"])); return 0
    STATO.mkdir(parents=True, exist_ok=True); lk = open(STATO / ".lock", "w")
    try: fcntl.flock(lk, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except OSError: print("Conti osservati: un altro giro e' in corso."); return 0
    fine = K.ultima_chiusa(); da = Dati_(fine); rotti = 0
    for n in [n for n in solo if n in CONTI]:
        a = time.time()
        try:
            st = leggi(STATO / f"{n}.json")
            if st is None: st = nuovo(fine if n != "bitcoin" else (datetime.now(timezone.utc).date() - timedelta(1))); st["nuovo"] = True
            if n != "bitcoin" and st["ultima"] >= fine.isoformat() and not st.get("nuovo"): continue
            m = CONTI[n](st, da); R = REG / n                                       # prima i registri, poi lo stato: se si ferma in mezzo si rifa' e i doppioni si scartano
            accoda(R / "decisioni.csv", DEC, m.dec, "id"); accoda(R / "operazioni.csv", OPER, m.oper, "id"); accoda(R / "capitale.csv", CAP, m.cap, "data"); scrivi_json(STATO / f"{n}.json", st); (STATO / f"errore_{n}.txt").unlink(missing_ok=True)
        except NonPronti as e: print(f"conto osservato {n}: dati non pronti ({e}), riprova al prossimo giro")
        except Exception as e:
            rotti += 1; print(f"conto osservato {n}: ERRORE {type(e).__name__}: {e}"); (STATO / f"errore_{n}.txt").write_text(f"{adesso()}\n{traceback.format_exc()}")
        if "--tempi" in sys.argv: print(n, round(time.time() - a, 1), "s")
    print("Conti osservati (soldi finti, fuori dal bot):"); print("\n".join("- " + riga_stato(n) for n in [*CONTI, "stretta"]))
    if rotti: print(f"NOVITA': {rotti} conti osservati fermi per errore; il bot non c'entra. Dettagli in stato/osservati/errore_*.txt")
    return 0


if __name__ == "__main__": sys.exit(main())
