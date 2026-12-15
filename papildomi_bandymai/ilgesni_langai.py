"""DAE (σ = 0,5, 6 IMU) su skirtingais langų ilgiais L = 9, 12, 15, 20. Visi ilgiai lyginami TOSE PAČIOSE eilutėse
(tose, kurias gali įvertinti ir 20 eilučių langas), nes ilgesnis langas nepasiekia sesijos pradžios. Hiperparametrai
tokie patys kaip komandos (h 16, latent 8, 60 epochų, validacijos sesijos), nekeisti pagal L."""
from common import *
LENGTHS, SEEDS_ = (9, 12, 15, 20), (0, 1, 2)

def train_L(Lw, seed):
    tr = window_index(train, "session", Lw); v = np.isin(train.session.to_numpy()[tr], list(VAL_SESS))
    tr, va, te = tr[~v], tr[v], window_index(test, "session", Lw)
    get = lambda d, s: windows(d, IMU, s, Lw)
    f = get(train, tr).reshape(-1, 6); m_, s_ = f.mean(0), f.std(0) + 1e-6
    torch.manual_seed(seed); np.random.seed(seed); m = SeqAE(6, 16, 8, 0.5)
    fit(m, (get(train, tr) - m_) / s_, (get(train, va) - m_) / s_, seed=seed)
    return pd.Series(window_scores(m, (get(test, te) - m_) / s_), index=te + Lw - 1), len(tr)

S_ = {}
for Lw in LENGTHS:
    for sd_ in SEEDS_:
        S_[Lw, sd_], n = train_L(Lw, sd_); print(f"L={Lw} seed {sd_} trained on {n} windows", flush=True)

common_rows = np.array(sorted(set.intersection(*[set(s.index) for s in S_.values()]) & set(CORE)))
Y, A = ROW_Y[common_rows], IN_A[common_rows]
reach = len(set(ROW_MATCH[common_rows][ROW_MATCH[common_rows] >= 0]))
print(f"\nbendros eilutės: {len(common_rows)} (CORE {len(CORE)}), teigiamų {Y.mean():.0%}, pusė A {A.sum()} / B {(~A).sum()}, "
      f"pasiekiamos žymos {reach}/39")
rows = []
for Lw in LENGTHS:
    r = []
    for sd_ in SEEDS_:
        c = S_[Lw, sd_].reindex(common_rows).to_numpy()
        r.append(dict(AUROC=roc_auc_score(Y, c), A=roc_auc_score(Y[A], c[A]), B=roc_auc_score(Y[~A], c[~A]), AUPRC=average_precision_score(Y, c)))
    d = pd.DataFrame(r); full = len(set(ROW_MATCH[np.array(sorted(S_[Lw, 0].index))][ROW_MATCH[np.array(sorted(S_[Lw, 0].index))] >= 0]))
    rows.append(dict(L=Lw, **d.mean().round(3).to_dict(), AUROC_sd=round(d.AUROC.std(ddof=1), 3), labels_reachable_any_row=full))
T = pd.DataFrame(rows); T.to_csv(HERE / "ilgesni_langai.csv", index=False)
pd.set_option("display.width", 200); print(T.to_string(index=False))

# paired bootstrap over whole test sessions, all common rows and half B only: gain over L = 9
rng = np.random.default_rng(0); Sess = test.session.to_numpy()[common_rows]
def boot(mask, n=800):
    g = [np.flatnonzero((Sess == s) & mask) for s in np.unique(Sess[mask])]
    out = []
    for _ in range(3 * n):
        b = np.concatenate([g[j] for j in rng.integers(len(g), size=len(g))])
        if 0 < Y[b].sum() < len(b): out.append(b)
        if len(out) == n: break
    return out
sc = {Lw: [S_[Lw, s].reindex(common_rows).to_numpy() for s in SEEDS_] for Lw in LENGTHS}
for tag, mask in (("visos bendros eilutės", np.ones(len(Y), bool)), ("tik pusė B", ~A)):
    bs = boot(mask); base = np.array([np.mean([roc_auc_score(Y[b], c[b]) for c in sc[9]]) for b in bs])
    for Lw in LENGTHS[1:]:
        d = np.array([np.mean([roc_auc_score(Y[b], c[b]) for c in sc[Lw]]) for b in bs]) - base
        print(f"L={Lw} minus L=9, {tag}: 95% CI", np.percentile(d, [2.5, 97.5]).round(3))
