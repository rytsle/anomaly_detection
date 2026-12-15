# Kodėl nepersidengiančių langų AUROC didesnis: tas pats DAE mokytas keturiais būdais (žr. ataskaitos 4.5 poskyrį). ~20 min CPU.
import sys; from pathlib import Path; sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import *

OUT = Path(__file__).resolve().parent
tr_all = window_index(train, "session", W); v = np.isin(train.session.to_numpy()[tr_all], list(VAL_SESS))
TR, VA, TE = tr_all[~v], tr_all[v], window_index(test, "session", W)
get = lambda d, s: windows(d, IMU, s, W)
f = get(train, TR).reshape(-1, 6); m_, s_ = f.mean(0), f.std(0) + 1e-6
Xva = (get(train, VA) - m_) / s_; Xte = (get(test, TE) - m_) / s_
pos = pd.Series(np.arange(len(TE)), index=TE + W - 1).reindex(CORE).to_numpy().astype(int)
Y, A = ROW_Y[CORE], IN_A[CORE]
def thin(offset):
    run_id = np.r_[0, np.cumsum(np.diff(TR) != 1)]
    return np.concatenate([TR[run_id == r][offset::W] for r in np.unique(run_id)])
def go(starts, seed, epochs=60, patience=10):
    torch.manual_seed(seed); np.random.seed(seed); m = SeqAE(6, 16, 8, 0.5)
    hist, _, _ = fit(m, (get(train, starts) - m_) / s_, Xva, epochs=epochs, patience=patience, seed=seed)
    c = window_scores(m, Xte)[pos]
    return dict(AUROC=roc_auc_score(Y, c), B=roc_auc_score(Y[~A], c[~A]), epochs=len(hist), steps=len(hist) * int(np.ceil(len(starts) / 64)))
rows = []
for name, mk, kw in [
    ("A overlapping, 60 epochs (team)", lambda o: TR, {}),
    ("B overlapping, 7 epochs (same number of steps as non-overlap)", lambda o: TR, dict(epochs=7)),
    ("C non-overlap, 60 epochs", thin, {}),
    ("D non-overlap, up to 600 epochs", thin, dict(epochs=600)),
]:
    for off in (range(0, 9, 4) if name[0] == "C" or name[0] == "D" else [0]):
        for seed in (0, 1, 2):
            r = go(mk(off), seed, **kw); rows.append(dict(setup=name, offset=off, seed=seed, **r)); print(rows[-1], flush=True)
T = pd.DataFrame(rows); T.to_csv(OUT / "nonoverlap_why.csv", index=False)
g = T.groupby("setup")[["AUROC", "B", "epochs", "steps"]].agg(["mean"]).round(3); print(g)
print(T.groupby(["setup", "offset"]).AUROC.mean().round(3))
print("sd over all runs in each setup:\n", T.groupby("setup").AUROC.std().round(4))
