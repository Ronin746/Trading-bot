#!/usr/bin/env python3
"""Prova completa senza toccare niente: copia il bot in una cartella a parte, fa ripartire tutti i conti da N sedute fa e li porta a oggi con i dati veri.
    python3 bot/prova_giro.py [N]      N sedute, di norma 5. Uscita diversa da 0 se un conto resta indietro o va in errore."""
import json, shutil, subprocess, sys, tempfile
from datetime import timedelta
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent)); import calendario as K
CASA = Path(__file__).resolve().parent.parent; n = int(sys.argv[1]) if len(sys.argv) > 1 else 5; D = Path(tempfile.mkdtemp()) / "bot"
for a in ("bot", "dati", "stato"): shutil.copytree(CASA / a, D / a)
g = fine = K.ultima_chiusa()
for _ in range(n):
    g -= timedelta(1)
    while not K.seduta(g): g -= timedelta(1)
shutil.rmtree(D / "stato/campione"); (D / "stato/conti.json").unlink(); conti = [p for p in (D / "stato/osservati").glob("*.json")]
for p in conti: p.write_text(json.dumps(dict(capitale=1e5, massimo=1e5, ultima=str(g), partito_dopo=str(g), valori={}, base={}, attesa=None, posizioni={}, ordini=[], nuovo=True)))
subprocess.run([sys.executable, str(D / "bot/avvia.py")], check=True); u = subprocess.run([sys.executable, str(D / "bot/esegui.py")]).returncode
if u: print("esegui.py: uscita", u); sys.exit(u)
male = [p.stem for p in conti if json.loads(p.read_text())["ultima"] < str(fine)] + [p.stem for p in (D / "stato/osservati").glob("errore_*")]
print("PROVA", "RIUSCITA" if not male else f"NON RIUSCITA: {male}"); sys.exit(1 if male else 0)
