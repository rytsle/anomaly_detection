"""Figures for slides/final.pptx, drawn from the project CSVs in the user's palette (see PALETTE below), only
the colours come from the user's palette (see PALETTE below). Also draws fig_anomaly.png again from the raw data
and recolours the old fig_timeline.png (its GRU-AE scores are not saved, so it is not redrawn).

    uv run --no-project --with pandas --with matplotlib python slides/make_final_figs.py

Every number goes through report/data.py and report/content.py, so the slides show exactly what the report
shows (means and SD over the per-seed rows; synthetic-anomaly means from unconventional_display()). Numbers that
exist only in notebook outputs or deep_dive/*_output.txt are typed in below, with their source next to them.
Nothing is trained here and no CSV is written. Output: slides/final_figs/*.png.
"""

import re
import sys
from pathlib import Path

sys.dont_write_bytecode = True  # do not leave new .pyc files in report/
HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(ROOT / "report"))

import matplotlib  # noqa: E402

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from matplotlib import font_manager  # noqa: E402
from matplotlib.ticker import FuncFormatter, MultipleLocator  # noqa: E402

import content as C  # noqa: E402
import data as D  # noqa: E402

OUT = HERE / "final_figs"
OUT.mkdir(exist_ok=True)

# ---------------------------------------------------------------- style (deck theme, palette version)
# PALETTE = ["#251f1b", "#f6f6f6", "#4e4d4c", "#ffffff", "#f9c25c", "#f28d5a", "#eb5757", "#b85f73", "#bc7488", "#bf889d"]
# The names are the roles of the original script, so every call below is unchanged:
#   TEAL   = what worked / our result      -> mauve  #b85f73
#   ORANGE = anomalies / what failed       -> red    #eb5757
#   INK, DK2 = text, "our" neutral series  -> #251f1b
#   MID    = axes, baselines, classic      -> #4e4d4c
#   GREY   = light comparison series (paper, training data, half B, other sessions) -> yellow #f9c25c (never text)
#   BLUE   = half A                         -> #4e4d4c (dark against the yellow half B)
#   VAL    = validation-sessions step       -> #bf889d (a light tint of "worked")
#   LIGHT  = connector lines and SD bands   -> #4e4d4c at low alpha; plot area #f6f6f6 with a white grid
INK, DK2, TEAL, ORANGE = "#251f1b", "#251f1b", "#b85f73", "#eb5757"
GREY, MID, BLUE, YELLOW = "#f9c25c", "#4e4d4c", "#4e4d4c", "#f9c25c"
VAL, PANEL, WHITE = "#bf889d", "#f6f6f6", "#ffffff"
LIGHT = (0x4E / 255, 0x4D / 255, 0x4C / 255, 0.28)  # #4e4d4c, 28 % opaque over the #f6f6f6 plot area

_cal = Path("/Applications/Microsoft PowerPoint.app/Contents/Resources/DFonts")
for f in ("Calibri.ttf", "Calibrib.ttf", "Calibrii.ttf"):
    if (_cal / f).exists():
        font_manager.fontManager.addfont(str(_cal / f))
FONT = "Calibri" if (_cal / "Calibri.ttf").exists() else "DejaVu Sans"
plt.rcParams.update({
    "font.family": FONT, "font.size": 15, "axes.titlesize": 16, "axes.labelsize": 15, "xtick.labelsize": 14,
    "ytick.labelsize": 14, "legend.fontsize": 14, "axes.edgecolor": MID, "axes.labelcolor": INK, "xtick.color": INK,
    "ytick.color": INK, "text.color": INK, "axes.spines.top": False, "axes.spines.right": False,
    "axes.facecolor": PANEL, "axes.grid": True, "grid.color": WHITE, "grid.linewidth": 1.2, "axes.axisbelow": True,
    "axes.titleweight": "bold", "axes.titlelocation": "left", "axes.titlepad": 10, "legend.frameon": False,
    "savefig.dpi": 220, "axes.formatter.use_locale": False,
})


def c3(x: float) -> str:
    return D.f3(x)


def c2(x: float) -> str:
    return f"{x:.2f}".replace(".", ",")


def comma(nd: int):
    return FuncFormatter(lambda v, _: f"{v:.{nd}f}".replace(".", ",").replace("-", "−"))


def save(fig, name: str) -> None:
    from PIL import Image

    fig.savefig(OUT / name, facecolor=WHITE)
    plt.close(fig)
    Image.open(OUT / name).convert("RGB").save(OUT / name)  # no alpha channel: pure white in the PDF
    print("saved", OUT / name)


AN, AT, IM, UD, UN = C.AN, C.AT, C.IM, C.UD, C.UN
REC = C.REC


# ---------------------------------------------------------------- raw data (logic copied from improved_gru.ipynb setup)
DATA = ROOT / "original"
IMU = ["ACC_x_RMS", "ACC_y_RMS", "ACC_z_RMS", "MAG_x_RMS", "MAG_y_RMS", "MAG_z_RMS"]
ACC, MAG = IMU[:3], IMU[3:]
GAP_S = 300
L = 10


def parse_ts(s):
    """The files mix 'YYYY-MM-DD hh:mm:ss', 'DD-MM-YY hh:mm' and '20DD-03-21 hh:mm:ss' (= DD March 2021)."""
    s = s.strip()
    if m := re.fullmatch(r"(\d\d)-(\d\d)-(\d\d) (\d{1,2}:\d\d(?::\d\d)?)", s):
        return pd.Timestamp(f"20{m[3]}-{m[2]}-{m[1]} {m[4]}")
    if m := re.fullmatch(r"20(\d\d)-03-21 (.*)", s):
        return pd.Timestamp(f"2021-03-{m[1]} {m[2]}")
    return pd.Timestamp(s)


def load(name):
    d = pd.read_csv(DATA / name)
    d["t"] = d.timestamp.map(parse_ts)
    d["nofix"] = ((d.GPS_lat == 0) & (d.GPS_lon == 0)) | (d.GPS_alt < 0)
    d["oversampled"] = (d.MAG_samples > 10000) | (d.ACC_samples > 10000)
    d["bad_paper"] = d.nofix | d.oversampled
    dt = d.t.diff().dt.total_seconds().fillna(np.inf)
    d["session"] = ((dt > GAP_S) | (dt < 0)).cumsum() - 1
    d["acc_norm"] = np.linalg.norm(d[ACC].to_numpy(float), axis=1)
    d["mag_norm"] = np.linalg.norm(d[MAG].to_numpy(float), axis=1)
    return d


train, test = load("training.csv"), load("test.csv")
ANOM = pd.DatetimeIndex([parse_ts(x) for x in (DATA / "anomalies.timestamps").read_text().splitlines() if x.strip()])


def window_index(d, prep, L=L):
    bad = (d.bad_paper if prep == "paper" else d.oversampled).to_numpy()
    t = d.t.to_numpy()
    i = np.arange(len(d) - L + 1)
    nbad = np.concatenate([[0], np.cumsum(bad)])
    ok = nbad[i + L] - nbad[i] == 0
    if prep == "session":
        s = d.session.to_numpy()
        ok &= s[i] == s[i + L - 1]
    else:
        span = (t[i + L - 1] - t[i]) / np.timedelta64(1, "s")
        ok &= (span >= 0) & (span <= 3600)
    return i[ok]


def match_index(st, et):
    s = st.floor("min")
    s = s - pd.Timedelta("1min") if s.minute > 0 else s
    e = et.floor("min") + pd.Timedelta("59s")
    e = e + pd.Timedelta("1min") if et.minute < 59 else e
    hit = np.flatnonzero((ANOM >= s) & (ANOM <= e))
    return int(hit[0]) if len(hit) else -1


ROW_MATCH = np.array([match_index(x, x) for x in test.t])
ROW_Y = ROW_MATCH >= 0
_end = {p: set(window_index(test, p) + L - 1) for p in ("paper", "keepgps", "session")}
CORE = np.array(sorted(set.intersection(*_end.values())))
_ts = test.groupby("session").t.min().sort_values().index.to_numpy()
_has = test.groupby("session").apply(lambda g: ROW_Y[g.index].any())
_anom_s, _norm_s = [s for s in _ts if _has[s]], [s for s in _ts if not _has[s]]
HALF_A = set(_anom_s[0::2] + _norm_s[0::2])
IN_A = test.session.isin(HALF_A).to_numpy()

# checks against the numbers in the report / notebook outputs
assert len(train) == 12678 and len(test) == 1571 and len(ANOM) == 39
assert train.session.nunique() == 84 and test.session.nunique() == 21
assert train.nofix.sum() == 932 and test.nofix.sum() == 191
assert len(CORE) == 1210 and IN_A[CORE].sum() == 647 and (~IN_A[CORE]).sum() == 563
assert round(100 * ROW_Y[CORE].mean()) == 38


# ================================================================= figures
# ---- EDA: |a|, |B| per session, gravity axis (train vs test) ----
def fig_eda():
    fig, ax = plt.subplots(1, 3, figsize=(12.13, 3.55), gridspec_kw=dict(width_ratios=[1, 1.35, 0.8]))
    for d, c, lab in [(train, GREY, "mokymo"), (test, TEAL, "testo")]:
        ax[0].hist(d.acc_norm, bins=np.linspace(9, 11, 61), density=True, alpha=0.8, color=c, label=lab)
    ax[0].axvline(9.81, color=INK, ls="--", lw=1.3)
    ax[0].text(9.86, ax[0].get_ylim()[1] * 0.9, "g = 9,81", fontsize=14)
    ax[0].set_xlabel("|a|, m/s²")
    ax[0].set_ylabel("tankis")
    ax[0].set_title("Pagreičio modulis")
    ax[0].xaxis.set_major_formatter(comma(1))
    ax[0].yaxis.set_major_locator(MultipleLocator(2))
    ax[0].legend(loc="center right", handlelength=1)

    d = pd.concat([train.assign(split="tr"), test.assign(split="te")], ignore_index=True)
    g = d.groupby(["split", "session"]).filter(lambda x: len(x) >= 30)
    keys = g.groupby(["split", "session"]).mag_norm.median().sort_values().index
    for i, k in enumerate(keys):
        v = g[(g.split == k[0]) & (g.session == k[1])].mag_norm
        ax[1].boxplot(v, positions=[i], widths=0.7, showfliers=False, patch_artist=True,
                      medianprops=dict(color=INK, lw=1), whiskerprops=dict(color=MID, lw=0.8),
                      capprops=dict(color=MID, lw=0.8),
                      boxprops=dict(facecolor=TEAL if k[0] == "te" else GREY, edgecolor=MID, lw=0.6))
    ax[1].set_xticks([])
    ax[1].set_xlabel("sesijos (≥ 30 eilučių), surikiuotos pagal medianą")
    ax[1].set_ylabel("|B|, µT")
    ax[1].set_title("Magnetinio lauko modulis pagal sesiją")
    ax[1].grid(axis="x", visible=False)

    share = lambda d: [(d[ACC].to_numpy().argmax(1) == i).mean() * 100 for i in range(3)]  # noqa: E731
    w = 0.38
    ax[2].bar(np.arange(3) - w / 2, share(train), w, color=GREY, label="mokymo")
    ax[2].bar(np.arange(3) + w / 2, share(test), w, color=TEAL, label="testo")
    ax[2].set_xticks(range(3))
    ax[2].set_xticklabels(["x", "y", "z"])
    ax[2].set_xlabel("ašis su didžiausiu pagreičiu")
    ax[2].set_ylabel("eilučių dalis, %")
    ax[2].set_title("Gravitacijos ašis")
    ax[2].grid(axis="x", visible=False)
    fig.tight_layout(w_pad=1.5)
    save(fig, "fig_eda.png")


# ---- reproduction: event F1, ours vs paper ----
def fig_repro():
    rows = [
        ("Straipsnis: ADM-EDGE-1, 11 stulp.", 0.693, "paper"),
        ("Visiškai sujungtas AE, 11 stulp.", AN.loc["dense-1HL paper11", "f1"], "hl"),
        ("Visiškai sujungtas AE, 6 IMU", AN.loc["dense-1HL imu6", "f1"], "ours"),
        ("GRU-AE, 6 IMU, L = 5", AN.loc["GRU-AE imu6 L=5", "f1"], "ours"),
        ("GRU-AE, 6 IMU, L = 10", AN.loc["GRU-AE imu6 L=10", "f1"], "hl"),
        ("GRU-AE, 6 IMU, L = 20", AN.loc["GRU-AE imu6 L=20", "f1"], "ours"),
        ("LSTM-AE, 6 IMU, L = 10", AN.loc["LSTM-AE imu6 L=10", "f1"], "ours"),
        ("GRU-AE, 11 stulp., L = 10", AN.loc["GRU-AE paper11 L=10", "f1"], "ours"),
        ("Straipsnis: ADM-FOG be GPS koord., L = 17", 0.821, "paper"),
        ("Straipsnis: ADM-FOG su GPS koord., L = 18", 0.836, "paper"),
    ]
    col = {"paper": GREY, "ours": DK2, "hl": TEAL}
    fig, ax = plt.subplots(figsize=(7.3, 5.2))
    y = np.arange(len(rows))[::-1]
    for yi, (lab, v, k) in zip(y, rows):
        ax.plot([0.6, v], [yi, yi], color=LIGHT, lw=2, zorder=1)
        ax.scatter(v, yi, s=110 if k == "hl" else 80, color=col[k], zorder=3,
                   marker="D" if k == "paper" else "o")
        ax.text(v + 0.006, yi, c3(v), va="center", fontsize=14, color=col[k] if k != "paper" else MID,
                fontweight="bold" if k == "hl" else "normal")
    ax.set_yticks(y)
    ax.set_yticklabels([r[0] for r in rows])
    for t, (_, _, k) in zip(ax.get_yticklabels(), rows):
        t.set_color(MID if k == "paper" else INK)
    ax.set_xlim(0.6, 0.875)
    ax.xaxis.set_major_formatter(comma(2))
    ax.set_xlabel("įvykių F1 (slenkstis q95 mokymo klaidų)")
    ax.grid(axis="y", visible=False)
    h = [plt.Line2D([], [], marker="o", ls="", color=DK2, ms=9, label="mūsų modeliai"),
         plt.Line2D([], [], marker="D", ls="", color=GREY, ms=8, label="straipsnis (Savic ir kt., 2021)")]
    fig.legend(handles=h, loc="upper left", bbox_to_anchor=(0.01, 1.0), ncol=2, fontsize=13)
    fig.tight_layout(rect=(0, 0, 1, 0.93))
    save(fig, "fig_repro.png")


# ---- evaluation: halves A/B over the test sessions ----
def fig_eval():
    fig, ax = plt.subplots(figsize=(12.13, 3.6))
    core = pd.Series(False, index=test.index)
    core.iloc[CORE] = True
    sess = test.groupby("session").agg(t0=("t", "min"))
    sess["n_core"] = test[core.to_numpy()].groupby("session").size().reindex(sess.index, fill_value=0)
    sess["labels"] = [len(set(ROW_MATCH[g.index][ROW_MATCH[g.index] >= 0])) for _, g in test.groupby("session")]
    sess["A"] = [s in HALF_A for s in sess.index]
    sess = sess.sort_values("t0")
    assert sess.labels.sum() == 39
    x = np.arange(len(sess))
    ax.bar(x, sess.n_core, color=[BLUE if a else GREY for a in sess.A], width=0.72)
    for xi, (n, lab) in enumerate(zip(sess.n_core, sess.labels)):
        if lab:
            ax.text(xi, n + 4, str(lab), ha="center", va="bottom", fontsize=14, color=ORANGE, fontweight="bold")
    ax.set_xticks(x)
    ax.set_xticklabels([f"{s}" for s in sess.index])
    ax.set_xlabel("testo sesija laiko tvarka (0–2: 2021 m. sausis, 3–20: kovas)")
    ax.set_ylabel("eilučių")
    ax.set_ylim(0, sess.n_core.max() * 1.25)
    ax.set_xlim(-0.6, len(sess) - 0.4)
    ax.grid(axis="x", visible=False)
    h = [plt.Rectangle((0, 0), 1, 1, color=BLUE, label="pusė A (647 eilutės): sprendimams"),
         plt.Rectangle((0, 0), 1, 1, color=GREY, label="pusė B (563 eilutės): patikrai"),
         plt.Line2D([], [], ls="", marker="$3$", color=ORANGE, ms=10, label="žymų sesijoje")]
    ax.legend(handles=h, loc="upper left", ncol=3, fontsize=14, handlelength=1.2, columnspacing=1.6)
    fig.tight_layout()
    save(fig, "fig_eval.png")


# ---- attention variants (window AUROC ± sd, AUPRC) ----
def fig_attention():
    names = [lt for lt, _ in C.ATT_NAMES]
    keys = [k for _, k in C.ATT_NAMES]
    fig, ax = plt.subplots(1, 2, figsize=(12.13, 4.6), gridspec_kw=dict(width_ratios=[1.3, 1]), sharey=True)
    y = np.arange(len(keys))[::-1]
    b = AT.loc["Baseline"]
    ax[0].axvspan(b.auroc - b.auroc_sd, b.auroc + b.auroc_sd, color=MID, alpha=0.14, lw=0)
    ax[0].axvline(b.auroc, color=MID, lw=1.2, ls="--")
    for yi, k in zip(y, keys):
        r = AT.loc[k]
        c = MID if k == "Baseline" else DK2
        ax[0].errorbar(r.auroc, yi, xerr=r.auroc_sd, fmt="o", color=c, ms=9, capsize=4, lw=1.5)
        ax[0].text(1.02, yi, f"{c3(r.auroc)} ± {c3(r.auroc_sd)}", va="center", fontsize=13, color=c,
                   transform=ax[0].get_yaxis_transform(), clip_on=False)
    ax[0].set_xlim(0.833, 0.862)
    ax[0].xaxis.set_major_formatter(comma(2))
    ax[0].xaxis.set_major_locator(MultipleLocator(0.01))
    ax[0].set_yticks(y)
    ax[0].set_yticklabels([f"{n}" for n in names])
    ax[0].set_xlabel("lango AUROC (3 paleidimai, vidurkis ± SD)")
    ax[0].grid(axis="y", visible=False)
    ax[0].text(b.auroc - b.auroc_sd - 0.0004, y[-1] - 0.75, "bazinio ± SD", fontsize=12, color=MID, ha="right",
               va="center")
    ax[0].set_ylim(-1.1, len(keys) - 0.4)
    for yi, k in zip(y, keys):
        v = AT.loc[k, "auprc"]
        c = ORANGE if k.startswith("E") else (MID if k == "Baseline" else DK2)
        ax[1].barh(yi, v, color=c, height=0.6)
        ax[1].text(v + 0.002, yi, c3(v), va="center", fontsize=13, color=c)
    ax[1].set_xlim(0.78, 0.865)
    ax[1].xaxis.set_major_locator(MultipleLocator(0.02))
    ax[1].xaxis.set_major_formatter(comma(2))
    ax[1].set_xlabel("AUPRC (3 paleidimų vidurkis)")
    ax[1].grid(axis="y", visible=False)
    fig.tight_layout(w_pad=7.5)
    save(fig, "fig_attention.png")


# ---- improved pipeline: row AUROC ± sd and share of flagged windows with TP / FP ----
def fig_pipeline():
    rows = [("Bazinis GRU-AE, L = 10\n(straipsnio paruošimas)", C.BASE, "base"),
            ("+ eilutės su neteisingu GPS", "GRU imu6 | keep no-GPS rows", "step"),
            ("+ langai tik sesijos viduje", C.SESS, "step"),
            ("+ validacijos sesijos", C.VAL, "val"),
            ("GRU-AE, L = 9", "GRU imu6 L=9", "step"),
            ("DAE σ = 0,5, L = 9", REC, "rec")]
    col = {"base": MID, "step": DK2, "val": VAL, "rec": TEAL}
    fig, ax = plt.subplots(1, 2, figsize=(12.13, 4.6), sharey=True, gridspec_kw=dict(width_ratios=[1, 1.05]))
    y = np.arange(len(rows))[::-1]
    for yi, (lab, k, kind) in zip(y, rows):
        r = IM.loc[k]
        ax[0].errorbar(r.auroc, yi, xerr=r.auroc_sd, fmt="o", color=col[kind], ms=9, capsize=4, lw=1.5)
        tc = MID if kind == "val" else col[kind]  # the light validation tint is too pale for text
        ax[0].text(r.auroc, yi + 0.28, c3(r.auroc), ha="center", fontsize=13, color=tc)
        ax[1].barh(yi, r.flagged_pct, color=col[kind], height=0.6)
        ax[1].text(r.flagged_pct + 0.8, yi, f"{D.pct(r.flagged_pct)} %  (TP {D.n1(r.tp)}, FP {D.n1(r.fp)})", va="center",
                   fontsize=13, color=tc)
    ax[0].set_yticks(y)
    ax[0].set_yticklabels([r[0] for r in rows])
    ax[0].set_xlim(0.805, 0.855)
    ax[0].set_ylim(-0.5, len(rows) - 0.35)
    ax[0].xaxis.set_major_formatter(comma(2))
    ax[0].xaxis.set_major_locator(MultipleLocator(0.01))
    ax[0].set_xlabel("eilučių AUROC (vidurkis ± SD)")
    ax[0].grid(axis="y", visible=False)
    ax[1].set_xlim(0, 78)
    ax[1].set_xlabel("aliarmą sukėlusių testo langų dalis, % (slenkstis q95)")
    ax[1].grid(axis="y", visible=False)
    fig.tight_layout(w_pad=1.5)
    save(fig, "fig_pipeline.png")


# ---- engineered features (half A vs half B) and window length (with labels reachable) ----
def fig_features():
    feats = [("6 IMU", C.VAL), ("+ |a|, |B|", C.NORM), ("+ |a|, |B|, pasisukimo kampas", "GRU imu6+norm+turn | session+val"),
             ("+ |a|, |B|, pokyčiai", "GRU imu6+norm+delta | session+val"),
             ("+ |a|, |B|, kampas, pokyčiai", "GRU imu6+norm+turn+delta | session+val"),
             ("+ |a|, |B|, MAG be lango vidurkio", "GRU imu6+norm + demean MAG | session+val")]
    fig, ax = plt.subplots(1, 2, figsize=(12.13, 4.6), gridspec_kw=dict(width_ratios=[1.25, 1]))
    y = np.arange(len(feats))[::-1]
    for yi, (lab, k) in zip(y, feats):
        r = IM.loc[k]
        ax[0].plot([r.auroc_A, r.auroc_B], [yi, yi], color=LIGHT, lw=3, zorder=1)
        ax[0].scatter(r.auroc_A, yi, s=85, color=BLUE, zorder=3)
        ax[0].scatter(r.auroc_B, yi, s=85, color=GREY, zorder=3)
    for yi, (lab, k) in zip(y[:2], feats[:2]):
        r = IM.loc[k]
        ax[0].text(r.auroc_A, yi + 0.3, c3(r.auroc_A), ha="center", fontsize=13, color=BLUE)
        ax[0].text(r.auroc_B, yi + 0.3, c3(r.auroc_B), ha="center", fontsize=13, color=MID)
    ax[0].set_yticks(y)
    ax[0].set_yticklabels([f[0] for f in feats])
    ax[0].set_ylim(-0.5, len(feats) - 0.2)
    ax[0].set_xlim(0.745, 0.862)
    ax[0].xaxis.set_major_formatter(comma(2))
    ax[0].set_xlabel("eilučių AUROC (GRU-AE, L = 10)")
    ax[0].set_title("Požymiai")
    ax[0].grid(axis="y", visible=False)
    h = [plt.Line2D([], [], marker="o", ls="", color=BLUE, ms=9, label="pusė A"),
         plt.Line2D([], [], marker="o", ls="", color=GREY, ms=9, label="pusė B")]
    ax[0].legend(handles=h, loc="upper left", fontsize=13)

    Ls = list(range(5, 11))
    m = np.array([C.win[k].auroc for k in Ls])
    s = np.array([C.win[k].auroc_sd for k in Ls])
    cov = [int(C.win[k].coverage) for k in Ls]
    ax[1].fill_between(Ls, m - s, m + s, color=MID, alpha=0.14, lw=0)
    ax[1].plot(Ls, m, "o-", color=DK2, ms=8, lw=2)
    ax[1].scatter([9], [C.win[9].auroc], s=150, facecolor="none", edgecolor=TEAL, lw=2.2, zorder=4)
    for L_, v, cv in zip(Ls, m, cov):
        ax[1].text(L_, v + 0.0042, c3(v), ha="center", fontsize=12.5, color=DK2)
        ax[1].text(L_, 0.7865, f"{cv}", ha="center", fontsize=14, color=ORANGE if cv == 39 else MID,
                   fontweight="bold")
    ax[1].text(7.5, 0.7915, "pasiekiamų žymų (iš 39)", ha="center", fontsize=12.5, color=MID)
    ax[1].set_xlim(4.5, 10.5)
    ax[1].set_ylim(0.783, 0.833)
    ax[1].set_xticks(Ls)
    ax[1].set_yticks([0.80, 0.81, 0.82, 0.83])
    ax[1].yaxis.set_major_formatter(comma(2))
    ax[1].set_xlabel("lango ilgis L (eilutės)")
    ax[1].set_ylabel("eilučių AUROC")
    ax[1].set_title("Lango ilgis (6 IMU + |a|, |B|)")
    ax[1].grid(axis="x", visible=False)
    fig.tight_layout(w_pad=2.5)
    save(fig, "fig_features.png")


# ---- denoising: sigma sweep with sd band (6 IMU + |a|, |B|, L = 9) ----
def fig_sigma():
    sig = [0.0, 0.05, 0.1, 0.2, 0.3, 0.5, 0.7, 1.0]
    keys = ["GRU imu6+norm | L=9"] + [f"DAE σ={s} imu6+norm L=9" for s in ["0.05", "0.1", "0.2", "0.3", "0.5", "0.7", "1.0"]]
    r = IM.loc[keys]
    fig, ax = plt.subplots(figsize=(7.2, 5.0))
    m, s = r.auroc.to_numpy(), r.auroc_sd.to_numpy()
    ax.fill_between(sig, m - s, m + s, color=TEAL, alpha=0.18, lw=0)
    ax.plot(sig, m, "o-", color=TEAL, lw=2.4, ms=8, label="6 IMU + |a|, |B|: 1210 eilučių (± SD)")
    ax.plot(sig, r.auroc_B, "s--", color=GREY, lw=1.8, ms=7, label="pusė B")
    ax.plot(sig, r.auroc_A, "^--", color=BLUE, lw=1.8, ms=7, label="pusė A")
    for x_, v in zip(sig, m):
        if x_ in (0.0, 0.5, 1.0):
            dx, dy, ha = {0.0: (0, -0.0065, "center"), 0.5: (0.04, 0.0035, "left"), 1.0: (0, 0.0042, "center")}[x_]
            ax.text(x_ + dx, v + dy, c3(v), ha=ha, fontsize=14, color=TEAL, fontweight="bold")
    imu = IM.loc[["GRU imu6 L=9", REC]]
    ax.errorbar([0.0, 0.5], imu.auroc, yerr=imu.auroc_sd, fmt="D", color=INK, ms=9, capsize=4, lw=1.4, zorder=5,
                label="6 IMU (rekomenduojamas modelis)")
    for x_, v in zip([0.0, 0.5], imu.auroc):
        ax.text(x_ + 0.035, v, c3(v), va="center", fontsize=14, color=INK, fontweight="bold")
    ax.set_xlabel("triukšmo σ (z įverčio vienetais), 0 = be triukšmo")
    ax.set_ylabel("eilučių AUROC")
    ax.xaxis.set_major_formatter(comma(1))
    ax.yaxis.set_major_formatter(comma(2))
    ax.yaxis.set_major_locator(MultipleLocator(0.01))
    ax.set_ylim(0.795, 0.857)
    ax.legend(loc="lower right", fontsize=12.5)
    ax.set_title("DAE, L = 9: linijos 6 IMU + |a|, |B|, rombai 6 IMU", fontsize=15)
    fig.tight_layout()
    save(fig, "fig_sigma.png")


# ---- false alarms: TP and FP per alarm rule (q95 of validation) ----
def fig_alarms():
    rows = [(lt, k) for lt, k in C.T4_ROWS]
    failed = ("post c1)", "post d)")  # ratio to the session level and the GBM threshold model
    colors = [MID if k == "post a) raw error" else ORANGE if k.startswith(failed) else TEAL if "ens" in k else DK2
              for _, k in rows]
    fig, ax = plt.subplots(1, 2, figsize=(8.0, 5.2), sharey=True, gridspec_kw=dict(width_ratios=[1, 1]))
    y = np.arange(len(rows))[::-1]
    for yi, (lt, k), c in zip(y, rows, colors):
        r = IM.loc[k]
        ax[0].barh(yi, r.tp, color=c, height=0.62)
        ax[0].text(r.tp - 0.8, yi, D.n1(r.tp), va="center", ha="right", fontsize=13, color=WHITE, fontweight="bold")
        ax[1].barh(yi, r.fp, color=c, height=0.62)
        ax[1].text(r.fp + 0.3, yi, D.n1(r.fp), va="center", fontsize=13, color=c)
    ax[0].axvline(36, color=INK, ls=":", lw=1.2)
    ax[0].text(35.3, len(rows) - 0.45, "36 pasiekiamos", ha="right", fontsize=12, color=INK)
    ax[0].set_yticks(y)
    ax[0].set_yticklabels([lt for lt, _ in rows])
    ax[0].set_xlim(0, 44)
    ax[0].set_ylim(-0.6, len(rows) - 0.15)
    ax[0].set_xlabel("aptiktos žymos (TP)")
    ax[1].set_xlim(0, 18.5)
    ax[1].set_xlabel("klaidingi aliarmai (FP)")
    for a in ax:
        a.grid(axis="y", visible=False)
    fig.tight_layout(w_pad=1.2)
    save(fig, "fig_alarms.png")


# ---- other scores (row AUROC ± sd), same trained DAE ----
def fig_scores():
    rows = [("MSE (rekomenduojamas DAE)", "score MSE (reference = a) raw error)", TEAL),
            ("EWMA MSE, α = 0,5", "score EWMA of MSE, α=0.5", DK2),
            ("dvikryptis DAE", "BiDAE σ=0.5 imu6 L=9", DK2),
            ("Mahalanobio atstumas, eilutėms", "score Mahalanobis, per row (6), averaged over window", DK2),
            ("Mahalanobio atstumas, langui", "score Mahalanobis, whole window (54)", DK2),
            ("be tinklo: Isolation Forest", C.IF_STATS, MID),
            ("be tinklo: ECOD (1 paleidimas)", "score no network: window stats → ECOD", MID),
            ("latentinis vektorius: Isolation Forest", "score latent → Isolation Forest", ORANGE),
            ("latentinis vektorius: vienos klasės SVM", "score latent → One-Class SVM", ORANGE),
            ("latentinis vektorius: ECOD", "score latent → ECOD", ORANGE)]
    fig, ax = plt.subplots(figsize=(7.6, 5.2))
    y = np.arange(len(rows))[::-1]
    for yi, (lab, k, c) in zip(y, rows):
        r = IM.loc[k]
        sd = r.auroc_sd if r.n > 1 else None
        ax.errorbar(r.auroc, yi, xerr=sd, fmt="o", color=c, ms=9, capsize=4, lw=1.5)
        ax.text(r.auroc + (sd or 0) + 0.006, yi, c3(r.auroc), va="center", fontsize=13, color=c)
    ax.set_yticks(y)
    ax.set_yticklabels([r[0] for r in rows])
    ax.set_xlim(0.62, 0.885)
    ax.xaxis.set_major_formatter(comma(2))
    ax.set_xlabel("eilučių AUROC (vidurkis ± SD)")
    ax.grid(axis="y", visible=False)
    fig.tight_layout()
    save(fig, "fig_scores.png")


# ---- session starts: L = 6 fallback ----
def fig_starts():
    rows = [("tik L = 9\n(rekomenduojamas)", REC),
            ("+ L = 6 sesijų pradžiose,\nbendras slenkstis", "start L=9 + L=6 at session starts"),
            ("+ L = 6 sesijų pradžiose,\natskiras slenkstis", "start L=9 + L=6 at starts, own threshold for start rows")]
    fig, ax = plt.subplots(figsize=(7.3, 4.9))
    x = np.arange(len(rows))
    w = 0.26
    for j, (col, name, c) in enumerate([("coverage", "pasiekiamos žymos", GREY), ("tp", "TP", TEAL), ("fp", "FP", ORANGE)]):
        v = [IM.loc[k, col] for _, k in rows]
        ax.bar(x + (j - 1) * w, v, w, color=c, label=name)
        for xi, vi in zip(x, v):
            ax.text(xi + (j - 1) * w, vi + 0.6, D.n1(vi), ha="center", fontsize=14, color=INK)
    ax.set_xticks(x)
    ax.set_xticklabels([r[0] for r in rows], fontsize=13.5)
    ax.set_ylim(0, 46)
    ax.set_ylabel("skaičius (3 paleidimų vidurkis)")
    ax.legend(loc="upper center", ncol=3, fontsize=13, bbox_to_anchor=(0.5, 1.08))
    ax.grid(axis="x", visible=False)
    fig.tight_layout()
    save(fig, "fig_starts.png")


# ---- test sessions 11 and 12: |a| without labels ----
def fig_sessions_1112():
    sess = []
    for s_, g in test.groupby("session"):
        sess.append(dict(session=s_, t0=g.t.min(), rows=len(g), labels=len(set(ROW_MATCH[g.index][ROW_MATCH[g.index] >= 0])),
                         amax=g.acc_norm.max(), n105=int((g.acc_norm > 10.5).sum())))
    S = pd.DataFrame(sess).set_index("session")
    assert S.loc[11, "rows"] == 121 and S.loc[11, "t0"] == pd.Timestamp("2021-03-20 18:12")
    assert S.loc[12, "rows"] == 65 and S.loc[12, "t0"] == pd.Timestamp("2021-03-21 10:57")
    assert round(S.loc[11, "amax"], 1) == 11.6 and round(S.loc[12, "amax"], 1) == 11.0
    assert S.loc[11, "n105"] == 7 and S.loc[12, "n105"] == 3
    show = [11, 12, int(S[S.t0.dt.month == 3].labels.idxmax())]
    assert show[2] == 18

    fig = plt.figure(figsize=(12.13, 4.6))
    gs = fig.add_gridspec(2, 3, height_ratios=[1.35, 1], hspace=0.75, wspace=0.08)
    top = [fig.add_subplot(gs[0, j]) for j in range(3)]
    for j, s_ in enumerate(show):
        a = top[j]
        g = test[test.session == s_]
        # March stamps are cut to the minute (5-6 rows share one): spread those rows evenly inside their minute
        k = g.groupby("t").cumcount().to_numpy()
        n = g.groupby("t").t.transform("size").to_numpy()
        x = (g.t - g.t.iloc[0]).dt.total_seconds().to_numpy() / 60 + k / n
        a.axhline(9.81, color=MID, ls=":", lw=1)
        a.axhline(10.5, color=INK, ls="--", lw=0.9, alpha=0.6)
        for k in sorted(set(ROW_MATCH[g.index][ROW_MATCH[g.index] >= 0])):
            a.axvline((ANOM[k] - g.t.iloc[0]).total_seconds() / 60, color=ORANGE, lw=1.5, alpha=0.8)
        a.plot(x, g.acc_norm, color=DK2 if S.loc[s_, "labels"] == 0 else TEAL, lw=1.3)
        nl = S.loc[s_, "labels"]
        a.set_title(f"sesija {s_}: {g.t.iloc[0]:%Y-%m-%d %H:%M}, {'žymų nėra' if nl == 0 else f'{nl} žymų'}",
                    fontsize=14.5)
        a.set_ylim(9.2, 12.4)
        a.yaxis.set_major_formatter(comma(1))
        a.xaxis.set_major_locator(MultipleLocator(5))
        a.set_xlabel("min nuo sesijos pradžios", fontsize=13)
        if j:
            a.set_yticklabels([])
        else:
            a.set_ylabel("|a|, m/s²")
    top[2].text(1, 10.6, "10,5", fontsize=12, color=INK, alpha=0.8)

    bot = fig.add_subplot(gs[1, :])
    S = S.sort_values("t0")
    xs = np.arange(len(S))
    colors = [ORANGE if lab else (DK2 if s_ in (11, 12) else GREY) for s_, lab in zip(S.index, S.labels)]
    bot.bar(xs, S.n105, color=colors, width=0.7)
    for xi, (s_, v) in enumerate(zip(S.index, S.n105)):
        bot.text(xi, v + 0.6, str(v), ha="center", fontsize=12.5, color=INK)
    bot.set_xticks(xs)
    bot.set_xticklabels(S.index, fontsize=12.5)
    bot.set_xlabel("testo sesija")
    bot.set_ylabel("eil. su |a| > 10,5", fontsize=13)
    bot.set_ylim(0, S.n105.max() * 1.3)
    bot.grid(axis="x", visible=False)
    h = [plt.Rectangle((0, 0), 1, 1, color=ORANGE, label="sesija su žymomis"),
         plt.Rectangle((0, 0), 1, 1, color=DK2, label="sesijos 11 ir 12"),
         plt.Rectangle((0, 0), 1, 1, color=GREY, label="kitos sesijos be žymų")]
    bot.legend(handles=h, loc="upper left", fontsize=12.5, ncol=3)
    fig.subplots_adjust(left=0.07, right=0.99, top=0.93, bottom=0.12)
    save(fig, "fig_sessions_1112.png")


# ---- synthetic anomalies: synthetic vs real AUROC per classifier ----
def fig_synth():
    rows = [("MLP, neapdorotas\nlangas", C.MLP_RAW, True), ("MLP, langas\nkaip vaizdai", C.MLP_IMG, True),
            ("ROCKET + ridge", C.ROCKET, False), ("Gradientinis\nstiprinimas", C.GBM, False),
            ("Logistinė regresija", C.LOGREG, False)]
    fig, ax = plt.subplots(figsize=(7.7, 5.0))
    y = np.arange(len(rows))[::-1]
    for yi, (lab, k, nn) in zip(y, rows):
        d = UD[(k, "base")]
        sd = UN.loc[k].auroc_sd
        ax.plot([d["auroc"], d["syn"]], [yi, yi], color=LIGHT, lw=3, zorder=1)
        ax.scatter(d["syn"], yi, s=95, color=DK2, zorder=3, marker="s")
        ax.errorbar(d["auroc"], yi, xerr=sd, fmt="o", color=ORANGE, ms=10, capsize=4, lw=1.5, zorder=3)
        ax.text(d["syn"], yi + 0.27, c3(d["syn"]), ha="center", fontsize=13, color=DK2)
        ax.text(d["auroc"], yi + 0.27, c3(d["auroc"]), ha="center", fontsize=13, color=ORANGE)
    rec = IM.loc[REC, "auroc"]
    ax.axvline(rec, color=TEAL, lw=1.8, ls="--")
    ax.text(rec - 0.005, y[-1] - 0.62, f"DAE {c3(rec)}", fontsize=13, color=TEAL, fontweight="bold", ha="right")
    ax.set_yticks(y)
    ax.set_yticklabels([r[0] for r in rows])
    for t, r in zip(ax.get_yticklabels(), rows):
        t.set_fontweight("bold" if r[2] else "normal")
    ax.set_ylim(-0.95, len(rows) - 0.35)
    ax.set_xlim(0.58, 1.02)
    ax.xaxis.set_major_locator(MultipleLocator(0.1))
    ax.xaxis.set_major_formatter(comma(1))
    ax.set_xlabel("AUROC (3 paleidimų vidurkis)")
    ax.grid(axis="y", visible=False)
    h = [plt.Line2D([], [], marker="s", ls="", color=DK2, ms=9, label="sintetiniai įvykiai validacijoje"),
         plt.Line2D([], [], marker="o", ls="", color=ORANGE, ms=9, label="tikros žymos (eilučių AUROC ± SD)")]
    ax.legend(handles=h, loc="lower left", fontsize=12.5, bbox_to_anchor=(0, 1.0), ncol=1)
    fig.tight_layout()
    save(fig, "fig_synth.png")


# ---- injection variants: half-A gain (raw-window MLP) and the half-B check per run ----
def fig_variants():
    s = pd.read_csv(ROOT / "study_all_variants.csv")
    s["variant"] = s.variant.where(~s.variant.str.startswith("COMBINED"), "combined")
    mlp = s[s.classifier == C.MLP_RAW]
    # half-A gains as printed by unconventional.ipynb (cell 14, from unrounded scores); the CSV only holds
    # per-seed values rounded to 4 decimals, which can flip the last printed digit
    import data as RD
    t = RD._html_tables(ROOT / "unconventional.ipynb", (14,))[0]
    gain = pd.Series({r[0]: float(r[1]) for r in t[1:] if len(r) == 2}).sort_values()
    # chosen on half A by the notebook's rule (unconventional.ipynb cell 14 output), not re-derived here
    chosen = {"only turn+shake", "box put on another face", "abrupt turn (no mixed row)", "clean normal class",
              "fewer anomalies (1 per 4 windows)"}
    lt = {"only turn+shake": "tik apvertimas su purtymu", "abrupt turn (no mixed row)": "staigus apvertimas",
          "box put on another face": "ant kito šono (90/180/270°)", "only turn": "tik apvertimas",
          "large turns 90-180°": "dideli posūkiai 90–180°", "small turns 20-60°": "maži posūkiai 20–60°",
          "clean normal class": "normali klasė be pasisukimų", "fewer anomalies (1 per 4 windows)": "mažiau anomalijų (1 iš 4)",
          "hard negatives (mild handling = normal)": "švelnūs judesiai kaip normalūs", "only shake": "tik purtymas"}
    fig, ax = plt.subplots(1, 2, figsize=(12.13, 4.6), gridspec_kw=dict(width_ratios=[1.45, 1]))
    yy = np.arange(len(gain))
    cols = [TEAL if v in chosen else (ORANGE if gain[v] < 0 else GREY) for v in gain.index]
    ax[0].barh(yy, gain.to_numpy(), color=cols, height=0.65)
    for yi, (v, g) in zip(yy, gain.items()):
        ax[0].text(g + (0.004 if g >= 0 else -0.004), yi, f"{g:+.4f}".replace(".", ",").replace("-", "−"),
                   va="center", ha="left" if g >= 0 else "right", fontsize=12.5, color=INK)
    ax[0].set_yticks(yy)
    ax[0].set_yticklabels([lt[v] for v in gain.index], fontsize=13)
    ax[0].axvline(0, color=INK, lw=0.8)
    ax[0].axvline(0.02, color=MID, lw=1, ls=":")
    ax[0].set_xlim(-0.26, 0.1)
    ax[0].set_ylim(-0.6, len(gain) - 0.1)
    ax[0].xaxis.set_major_formatter(comma(2))
    ax[0].set_xlabel("MLP AUROC pokytis pusėje A")
    ax[0].set_title("Vienas pakeitimas (MLP, neapdorotas langas)")
    ax[0].grid(axis="y", visible=False)
    ax[0].text(0.021, len(gain) - 0.45, "0,02", fontsize=12, color=MID)
    h = [plt.Rectangle((0, 0), 1, 1, color=TEAL, label="atrinktas į derinį"),
         plt.Rectangle((0, 0), 1, 1, color=GREY, label="neatrinktas (iš įvykio tipų ir\nposūkio kampų imtas geriausias)")]
    ax[0].legend(handles=h, loc="upper left", fontsize=12)

    u = pd.read_csv(ROOT / "experiments_unconventional.csv")
    base = u[u.name == C.MLP_RAW].sort_values("seed").auroc.to_numpy()
    comb = u[u.name == f"{C.MLP_RAW} | combined"].sort_values("seed").auroc.to_numpy()
    assert len(base) == 3 and len(comb) == 3
    best_single = mlp.groupby("variant").auroc.mean().drop(["base", "combined"]).max()
    for b_, c_ in zip(base, comb):
        ax[1].plot([0, 1], [b_, c_], color=LIGHT, lw=1.5, zorder=1)
    ax[1].scatter(np.zeros(3), base, s=90, color=GREY, zorder=3)
    ax[1].scatter(np.ones(3), comb, s=90, color=TEAL, zorder=3)
    mb, mc = UD[(C.MLP_RAW, "base")]["auroc"], UD[(C.MLP_RAW, "combined")]["auroc"]
    ax[1].hlines(mb, -0.15, 0.15, color=MID, lw=2.5)
    ax[1].hlines(mc, 0.85, 1.15, color=TEAL, lw=2.5)
    ax[1].text(-0.2, mb, f"vidurkis\n{c3(mb)}", ha="right", va="center", fontsize=13, color=MID)
    ax[1].text(1.2, mc - 0.014, f"vidurkis\n{c3(mc)}", ha="left", va="center", fontsize=13, color=TEAL)
    ax[1].axhline(best_single, color=INK, lw=1, ls=":")
    ax[1].legend(handles=[plt.Line2D([], [], color=INK, lw=1, ls=":", label=f"geriausias pavienis\npakeitimas {c3(best_single)}")],
                 loc="upper left", fontsize=12.5, handlelength=1.6)
    lo = base.argmin()
    ax[1].scatter([0], [base[lo]], s=90, color=ORANGE, zorder=4)
    ax[1].text(0.13, base[lo], f"nepavykęs\npaleidimas {c3(base[lo])}", fontsize=13, color=ORANGE, va="center")
    ax[1].set_xticks([0, 1])
    ax[1].set_xticklabels(["bazinis\nįterpimas", "pakeitimų\nderinys"])
    ax[1].set_xlim(-1.1, 1.75)
    ax[1].set_ylim(0.655, 0.832)
    ax[1].yaxis.set_major_locator(MultipleLocator(0.04))
    ax[1].yaxis.set_major_formatter(comma(2))
    ax[1].set_ylabel("MLP eilučių AUROC")
    ax[1].set_title("Kiekvienas paleidimas")
    ax[1].grid(axis="x", visible=False)
    fig.tight_layout(w_pad=2.5)
    save(fig, "fig_variants.png")


# ---- overall comparison: row AUROC on the same 1210 rows (content.FIG2, as in the report) ----
def fig_overall():
    colors = {"ae": TEAL, "classic": MID, "syn": ORANGE}
    names = {"ae": "GRU autoenkoderiai", "classic": "be neuroninio tinklo", "syn": "mokyti iš sintetinių anomalijų"}
    rows = sorted(C.FIG2, key=lambda r: r[2])
    fig, ax = plt.subplots(figsize=(12.13, 4.75))
    for i, (label, fam, m, s) in enumerate(rows):
        ax.errorbar(m, i, xerr=s if s is not None else None, fmt="o" if s is not None else "D", color=colors[fam],
                    ms=9 if s is not None else 8, capsize=4, lw=1.5)
        ax.text(m + (s or 0) + 0.004, i, c3(m), va="center", fontsize=13, color=colors[fam])
    ax.set_yticks(range(len(rows)))
    ax.set_yticklabels([r[0] for r in rows], fontsize=13.5)
    ax.set_xlim(0.655, 0.87)
    ax.xaxis.set_major_locator(MultipleLocator(0.05))
    ax.xaxis.set_major_formatter(comma(2))
    ax.set_xlabel("eilučių AUROC tose pačiose 1210 testo eilučių (vidurkis ± SD; rombas: 3 modelių vidurkio balas)")
    ax.grid(axis="y", visible=False)
    h = [plt.Line2D([], [], marker="o", ls="", color=colors[k], ms=9, label=names[k]) for k in colors]
    ax.legend(handles=h, loc="upper left", fontsize=13)
    fig.tight_layout()
    save(fig, "fig_overall.png")


# ---- the two older slides/ figures ----
def fig_anomaly():
    """slides/fig_anomaly.png (make_figs.py) drawn again: test data 2021-01-21 15:00-15:20, IMU per axis, labels."""
    from matplotlib.dates import DateFormatter

    w = test[(test.t >= "2021-01-21 15:00") & (test.t <= "2021-01-21 15:20")]
    a = ANOM[(ANOM >= w.t.min()) & (ANOM <= w.t.max())]
    rc = {"font.family": "DejaVu Sans", "font.size": 12, "axes.labelsize": 12, "xtick.labelsize": 12,
          "ytick.labelsize": 12, "legend.fontsize": 11, "axes.edgecolor": MID, "grid.linewidth": 1.0}
    with plt.rc_context(rc):
        fig, ax = plt.subplots(2, 1, figsize=(6.3, 4.2), sharex=True)
        cols = {"x": DK2, "y": GREY, "z": TEAL}
        for axis, c in cols.items():
            ax[0].plot(w.t, w[f"ACC_{axis}_RMS"], color=c, lw=1.8, label=f"{axis} ašis")
            ax[1].plot(w.t, w[f"MAG_{axis}_RMS"], color=c, lw=1.8)
        for x in ax:
            x.set_axisbelow(True)
            for t_ in a:
                x.axvline(t_, color=ORANGE, lw=1.6)
        ax[0].set_ylabel("pagreitis (m/s²)")
        ax[1].set_ylabel("magnetinis laukas (µT)")
        h_, l_ = ax[0].get_legend_handles_labels()
        fig.legend(h_, l_, ncol=3, loc="upper center", frameon=False, fontsize=11)
        ax[1].xaxis.set_major_formatter(DateFormatter("%H:%M"))
        ax[1].set_xlabel("laikas, 2021-01-21")
        fig.tight_layout(rect=(0, 0, 1, 0.95))
        fig.set_dpi(200)
        fig.savefig(OUT / "fig_anomaly.png", dpi=200, facecolor=WHITE)
        plt.close(fig)
    from PIL import Image

    Image.open(OUT / "fig_anomaly.png").convert("RGB").save(OUT / "fig_anomaly.png")
    print("saved", OUT / "fig_anomaly.png")


def fig_timeline():
    """slides/fig_timeline.png recoloured, not redrawn: its GRU-AE errors come from a retrain in make_figs.py that
    was not saved. Every pixel is read as one source colour blended with white (antialiasing, alpha 0.3 label
    lines) and blended again with the new colour over the new background (#f6f6f6 inside the axes, white outside)."""
    from PIL import Image

    src = Image.open(HERE / "fig_timeline.png").convert("RGBA")
    rgba = np.asarray(src, float) / 255
    p = rgba[..., :3] * rgba[..., 3:] + (1 - rgba[..., 3:])  # flatten on white
    hx = lambda c: np.array([int(c[i:i + 2], 16) for i in (1, 3, 5)], float) / 255  # noqa: E731
    old = ["#1B998B", "#E4572E", "#1F2933", "#6B7280", "#E5E7EB"]  # teal, orange, ink, axes grey, grid
    new = [TEAL, ORANGE, INK, MID, WHITE]
    K, K2 = np.stack([hx(c) for c in old]), np.stack([hx(c) for c in new])
    d = 1 - p  # distance from white
    best_a, best_r, best_k = None, None, None
    for k in range(len(old)):
        v = 1 - K[k]
        a = np.clip((d @ v) / (v @ v), 0, 1)
        r = np.linalg.norm(d - a[..., None] * v, axis=-1)
        if best_r is None:
            best_a, best_r, best_k = a, r, np.zeros(a.shape, int)
        else:
            m = r < best_r
            best_a, best_r, best_k = np.where(m, a, best_a), np.where(m, r, best_r), np.where(m, k, best_k)
    # axes area: right of the left spine, above the bottom spine, below the top of the grid lines
    is_grid = (np.abs(p - hx("#E5E7EB")).max(-1) < 0.01)
    is_spine = (np.abs(p - hx("#6B7280")).max(-1) < 0.01)
    rows, cols_ = np.nonzero(is_grid)
    left = int(np.argmax(is_spine.sum(0)))  # the left spine is the longest axes-grey column
    bottom = int(np.argmax(is_spine.sum(1)))  # the bottom spine is the longest axes-grey row
    top, right = int(rows.min()), int(cols_.max())
    assert 150 < left < 220 and 620 < bottom < 680 and top < 60 and right > 2350, (left, bottom, top, right)
    bg = np.ones_like(p)
    bg[top:bottom + 1, left:right + 1] = hx(PANEL)
    out = bg - best_a[..., None] * (bg - K2[best_k])
    Image.fromarray(np.round(out * 255).astype(np.uint8), "RGB").save(OUT / "fig_timeline.png")
    print("saved", OUT / "fig_timeline.png", "(recoloured)")


if __name__ == "__main__":
    fig_anomaly()
    fig_timeline()
    for f in (fig_eda, fig_repro, fig_eval, fig_attention, fig_pipeline, fig_features, fig_sigma, fig_alarms,
              fig_scores, fig_starts, fig_sessions_1112, fig_synth, fig_variants, fig_overall):
        f()
