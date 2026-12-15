"""Bendra paruošiamoji dalis: komandos `improved_gru.ipynb` 2 celė (duomenys, sesijos, langai, vertinimas, modelis)
ir rekomenduojamo modelio langai (DAE, 6 IMU, L = 9). Repozitorijos failų nekeičia."""
import json, os
from pathlib import Path
import numpy as np, pandas as pd
HERE = Path(__file__).resolve().parent
os.chdir(HERE.parent)                                   # repozitorijos šaknis, kad rastųsi original/
exec("".join(json.load(open("improved_gru.ipynb", encoding="utf-8"))["cells"][2]["source"]))
LOG_CSV = str(HERE / "runs_sensors.csv")                    # `run()` rašo čia, ne į komandos CSV (naudoja tik sensors.py)
W = 9
tr_all = window_index(train, "session", W); v = np.isin(train.session.to_numpy()[tr_all], list(VAL_SESS))
starts = {"tr": tr_all[~v], "va": tr_all[v], "te": window_index(test, "session", W)}
raw = {k: windows(train if k != "te" else test, IMU, s, W) for k, s in starts.items()}
flat = raw["tr"].reshape(-1, 6); mu, sd = flat.mean(0), flat.std(0) + 1e-6
X = {k: (x - mu) / sd for k, x in raw.items()}
frame = {"tr": train, "va": train, "te": test}
END = {k: s + W - 1 for k, s in starts.items()}
