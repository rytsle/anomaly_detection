# Nauji bandymai. Fiksuotas sąrašas; choose on half A, check on half B. Event counts at an equal share of flagged windows.
from common import *
from sklearn.ensemble import IsolationForest
st, et = test.t.to_numpy()[starts["te"]], test.t.to_numpy()[END["te"]]
HIT = np.array([match_index(pd.Timestamp(x), pd.Timestamp(y)) for x, y in zip(st, et)])
def ev(f):
    return len(set(HIT[f & (HIT >= 0)])), int((f & (HIT < 0) & ~np.r_[False, f[:-1]]).sum())
pos = pd.Series(np.arange(len(END["te"])), index=END["te"]).reindex(CORE).to_numpy().astype(int)
Y, A, S = ROW_Y[CORE], IN_A[CORE], test.session.to_numpy()[CORE]
z = lambda x, va: (x - va.mean()) / va.std()                      # scale by validation statistics

def train_dae(window, stride=1, seed=0):
    """DAE on windows of given length; stride = step between TRAINING windows. Returns scores on the common windows."""
    def get(d, s): return windows(d, IMU, s, window)
    tr = window_index(train, "session", window); v = np.isin(train.session.to_numpy()[tr], list(VAL_SESS))
    tr, va = tr[~v], tr[v]; te = window_index(test, "session", window)
    f = get(train, tr).reshape(-1, 6); m_, s_ = f.mean(0), f.std(0) + 1e-6
    if stride > 1:
        run_id = np.r_[0, np.cumsum(np.diff(tr) != 1)]
        tr = np.concatenate([tr[run_id == r][::stride] for r in np.unique(run_id)])
    torch.manual_seed(seed); np.random.seed(seed); m = SeqAE(6, 16, 8, 0.5)
    fit(m, (get(train, tr) - m_) / s_, (get(train, va) - m_) / s_, seed=seed)
    sv = window_scores(m, (get(train, va) - m_) / s_); st_ = window_scores(m, (get(test, te) - m_) / s_)
    out = {}
    for k, ends, sc in (("va", va + window - 1, sv), ("te", te + window - 1, st_)):
        # align to the windows of the main model by the row the window ends at
        out[k] = pd.Series(sc, index=ends).reindex(END[k]).to_numpy()
    return out, len(tr)

def stats(W):
    spec = (np.abs(np.fft.rfft(W - W.mean(1, keepdims=True), axis=1)) ** 2)[:, 1:].sum(1) / W.shape[1]
    return np.hstack([W.mean(1), W.std(1), W.max(1) - W.min(1), np.abs(np.diff(W, axis=1)).mean(1), spec])

def tilt(d, hist=30):
    """angle between this row's acceleration and the median direction of the previous rows of the session (past only)"""
    a = d[ACC]
    ref = a.groupby(d.session).transform(lambda c: c.shift().rolling(hist, min_periods=1).median()).fillna(a).to_numpy()
    x = a.to_numpy(); cos = (x * ref).sum(1) / (np.linalg.norm(x, axis=1) * np.linalg.norm(ref, axis=1) + 1e-9)
    return np.degrees(np.arccos(np.clip(cos, -1, 1)))
TL = {"te": np.log1p(tilt(test)), "va": np.log1p(tilt(train))}
def win_max(k, row): return np.array([row[e - W + 1:e + 1].max() for e in END[k]])
tiltw = {k: win_max(k, TL[k]) for k in ("va", "te")}

res = {}
def add(name, per_seed): res[name] = per_seed
mse = []
# per-channel errors need the models again
CH, IF, L5, NO = [], [], [], []
for i in range(3):
    torch.manual_seed(i); np.random.seed(i); m = SeqAE(6, 16, 8, 0.5); fit(m, X["tr"], X["va"], seed=i)
    with torch.no_grad():
        m.eval(); c = {k: ((m(torch.as_tensor(X[k], dtype=torch.float32)).numpy() - X[k]) ** 2).mean(1) for k in ("va", "te")}
    mse.append({k: c[k].mean(1) for k in ("va", "te")})
    base_ch = c["va"].mean(0)
    CH.append(c | {"base": base_ch})
    F = {k: stats(raw[k]) for k in raw}; mu_, sd_ = F["tr"].mean(0), F["tr"].std(0) + 1e-9
    iso = IsolationForest(n_estimators=200, random_state=i).fit((F["tr"] - mu_) / sd_)
    IF.append({k: -iso.score_samples((F[k] - mu_) / sd_) for k in ("va", "te")})
    L5.append(train_dae(5, seed=i)[0])
    o, n_no = train_dae(W, stride=W, seed=i); NO.append(o)
add("team: DAE", mse)
add("each channel scaled, mean", [{k: (CH[i][k] / CH[i]["base"]).mean(1) for k in ("va", "te")} for i in range(3)])
add("each channel scaled, worst channel", [{k: (CH[i][k] / CH[i]["base"]).max(1) for k in ("va", "te")} for i in range(3)])
add("DAE + Isolation Forest", [{k: z(mse[i][k], mse[i]["va"]) / 3 + z(IF[i][k], IF[i]["va"]) for k in ("va", "te")} for i in range(3)])
add("DAE + tilt from session's past", [{k: z(np.log(mse[i][k]), np.log(mse[i]["va"])) + z(tiltw[k], tiltw["va"]) for k in ("va", "te")} for i in range(3)])
add("tilt only (no network)", [tiltw] * 3)
def fill(x, main): return np.where(np.isnan(x), main, x)
add("DAE L=9 + DAE L=5", [{k: z(mse[i][k], mse[i]["va"]) + z(fill(L5[i][k], np.nanmedian(L5[i][k])), L5[i]["va"][~np.isnan(L5[i]["va"])]) for k in ("va", "te")} for i in range(3)])
add("DAE trained on NON-overlapping windows", NO)
print("non-overlapping training windows:", n_no, "| overlapping:", len(starts["tr"]))

rows = []
for name, L_ in res.items():
    r = []
    for s in L_:
        c = s["te"][pos]; tp, fp = ev(s["te"] > np.quantile(s["va"], .95))
        r.append(dict(AUROC=roc_auc_score(Y, c), A=roc_auc_score(Y[A], c[A]), B=roc_auc_score(Y[~A], c[~A]), TP_q95=tp, FP_q95=fp))
    ens = {k: np.mean([s[k] for s in L_], 0) for k in ("va", "te")}
    f = ens["te"] > np.sort(ens["te"])[::-1][int(.36 * len(ens["te"]))]
    tp, fp = ev(f)
    rows.append(dict(method=name, **pd.DataFrame(r).mean().to_dict(), TP_36pct=tp, FP_36pct=fp))
T = pd.DataFrame(rows).round(3); T.to_csv(HERE / "naujos_idejos.csv", index=False)
pd.set_option("display.width", 200); print(T.to_string(index=False))
rng = np.random.default_rng(0)
g = [np.flatnonzero((S == s) & ~A) for s in np.unique(S[~A])]
boots = [np.concatenate([g[j] for j in rng.integers(len(g), size=len(g))]) for _ in range(1500)]
boots = [b for b in boots if 0 < Y[b].sum() < len(b)][:800]
auc = lambda n, b: np.mean([roc_auc_score(Y[b], s["te"][pos][b]) for s in res[n]])
best = T.sort_values("A", ascending=False).method.iloc[0]
if best != "team: DAE":
    d = [auc(best, b) - auc("team: DAE", b) for b in boots]
    print(f"chosen on A: '{best}'; half B gain 95% CI", np.percentile(d, [2.5, 97.5]).round(3))
else:
    print("chosen on A: the team's DAE")
