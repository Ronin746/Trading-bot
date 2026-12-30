"""Crea il conto simulato la prima volta. Non tocca un conto che c'e' gia'."""
import sys; from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from nucleo import BASE; import conto as X
S = Path(__file__).resolve().parent.parent / "stato"
if (S / "campione/conto.json").exists(): sys.exit("Il conto c'e' gia'.")
X.scrivi_json(S / "campione/config.json", BASE); X.scrivi_json(S / "campione/conto.json", X.nuovo(100000.0, 1)); X.scrivi_json(S / "conti.json", {"campione": "campione", "ombre": []}); print("Conto simulato creato: 100.000 $ finti.")
