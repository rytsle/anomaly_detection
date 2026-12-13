"""Every number in the report comes from here: the experiment CSVs in the project folder.

Means and standard deviations are taken over the per-seed rows (pandas std, ddof = 1), never from
already rounded summaries. Formatting uses Lithuanian decimal commas.
"""

from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent


def f3(x: float) -> str:
    return f"{x:.3f}".replace(".", ",")


def pm(m: float, s: float) -> str:
    return f"{f3(m)} ± {f3(s)}"


def n1(x: float) -> str:
    """Counts averaged over seeds: integer if whole, else one decimal."""
    return f"{x:.0f}" if abs(x - round(x)) < 1e-9 else f"{x:.1f}".replace(".", ",")


def pct(x: float) -> str:
    return f"{x:.0f}"


def _stats(df: pd.DataFrame, key: str, cols: list[str]) -> pd.DataFrame:
    g = df.groupby(key, sort=False)
    out = g[cols].mean()
    out["auroc_sd"] = g["auroc"].std() if "auroc" in cols else float("nan")
    out["n"] = g.size()
    return out


def paper_repro() -> pd.DataFrame:
    """Entry 2: event F1 at q95 of training errors, window match (experiments_anomaly.csv)."""
    a = pd.read_csv(ROOT / "experiments_anomaly.csv")
    a = a[(a.threshold == "q95") & (a.match == "window")].copy()
    a["cfg"] = a.name.str.replace(r" s\d$", "", regex=True)
    g = a.groupby("cfg", sort=False)
    out = g[["f1", "tp", "fp", "params"]].mean()
    out["n"] = g.size()
    return out


def max_threshold_f1() -> float:
    a = pd.read_csv(ROOT / "experiments_anomaly.csv")
    m = a[(a.threshold == "max") & (a.match == "window") & a.name.str.startswith("GRU-AE imu6 L=10")]
    assert len(m) == 3
    return m.f1.mean()


def attention() -> pd.DataFrame:
    d = pd.read_csv(ROOT / "experiments_attention_v3.csv")
    return _stats(d, "name", ["auroc", "auprc", "f1", "tp", "fp", "params", "flagged_pct"])


def improved() -> pd.DataFrame:
    d = pd.read_csv(ROOT / "experiments_improved.csv")
    return _stats(d, "name", ["auroc", "auroc_A", "auroc_B", "auprc", "tp", "fp", "f1", "flagged_pct", "coverage"])


def unconventional() -> pd.DataFrame:
    d = pd.read_csv(ROOT / "experiments_unconventional.csv")
    return _stats(d, "name", ["auroc", "auroc_A", "auroc_B", "auprc", "tp", "fp", "f1", "flagged_pct"])


def synthetic_auroc() -> pd.Series:
    """Synthetic-task AUROC (new injected events in the validation sessions), mean of 3 seeds.

    study_all_variants.csv holds it for the three classifiers of the variant study; ROCKET and logistic
    regression were only run in the main experiment, whose table is printed in unconventional.ipynb.
    """
    s = pd.read_csv(ROOT / "study_all_variants.csv")
    s["variant"] = s.variant.where(~s.variant.str.startswith("COMBINED"), "combined")
    out = s.groupby(["variant", "classifier"])["synthetic AUROC"].mean()
    return out


def synthetic_auroc_main_table() -> dict[str, float]:
    """Read the main-experiment synthetic AUROC table from the executed notebook output."""
    import json
    import re

    nb = json.load(open(ROOT / "unconventional.ipynb"))
    for c in nb["cells"]:
        for o in c.get("outputs", []):
            html = "".join(o.get("data", {}).get("text/html", ""))
            if "synthetic AUROC" in html and "ROCKET" in html and "LogReg" in html:
                rows = re.findall(r"<th>([^<]+)</th>\s*<td>([0-9.]+)</td>", html)
                return {k: float(v) for k, v in rows}
    raise ValueError("synthetic AUROC table not found in unconventional.ipynb")


def variant_study() -> pd.DataFrame:
    s = pd.read_csv(ROOT / "study_all_variants.csv")
    s["variant"] = s.variant.where(~s.variant.str.startswith("COMBINED"), "combined")
    return s.groupby(["variant", "classifier"], sort=False)[["auroc", "auroc_A", "auroc_B", "fp"]].mean()


def _html_tables(nb_path: Path, cells: tuple[int, ...]) -> list[list[list[str]]]:
    import json
    import re

    nb = json.load(open(nb_path))
    out = []
    for ci in cells:
        for o in nb["cells"][ci].get("outputs", []):
            h = "".join(o.get("data", {}).get("text/html", ""))
            if "<table" not in h:
                continue
            rows = []
            for r in re.findall(r"<tr>(.*?)</tr>", h, re.S):
                rows.append([re.sub("<[^>]+>", "", c).strip() for c in re.findall(r"<t[hd][^>]*>(.*?)</t[hd]>", r, re.S)])
            out.append(rows)
    return out


def unconventional_display() -> dict[tuple[str, str], dict[str, float]]:
    """Synthetic-anomaly results as unconventional.ipynb printed them (3 decimals, computed from unrounded
    scores). The CSV logs store per-seed values rounded to 4 decimals, and averaging those can flip the third
    decimal, so the table means are taken from the notebook output instead."""
    t = _html_tables(ROOT / "unconventional.ipynb", (9, 14, 16))
    out = {}
    # cell 9, second table: method | seeds | AUROC | sd | A | B | AUPRC | TP | FP | F1 | flagged
    syn = {r[0]: float(r[1]) for r in t[0][1:] if len(r) > 2}
    for r in t[1][1:]:
        if len(r) < 10:
            continue
        out[(r[0], "base")] = dict(syn=syn[r[0]], auroc=float(r[2]), sd=float(r[3]), A=float(r[4]), B=float(r[5]),
                                   tp=float(r[7]), fp=float(r[8]))
    # cell 14, base vs combined: classifier | variant | synthetic | AUROC | A | B | AUPRC | TP | FP | F1
    for r in t[3][1:]:
        if len(r) < 10 or not r[1].startswith("COMBINED"):
            continue
        out[(r[0], "combined")] = dict(syn=float(r[2]), auroc=float(r[3]), A=float(r[4]), B=float(r[5]),
                                       tp=float(r[7]), fp=float(r[8]))
    # cell 16, 3-seed average: "classifier | combined, 3-seed average" | seeds | AUROC | sd | A | B | AUPRC | TP |
    # FP | F1 | flagged
    for r in t[4][1:]:
        if len(r) < 11 or "3-seed average" not in r[0]:
            continue
        out[(r[0].split(" | ")[0], "ensemble")] = dict(auroc=float(r[2]), A=float(r[4]), B=float(r[5]),
                                                       tp=float(r[7]), fp=float(r[8]))
    return out


if __name__ == "__main__":
    pd.set_option("display.width", 250)
    print(paper_repro().round(3))
    print("max-threshold F1, GRU L=10:", round(max_threshold_f1(), 3))
    print(attention().round(4))
    print(improved().round(4))
    print(unconventional().round(4))
    print(synthetic_auroc().round(3))
    print(synthetic_auroc_main_table())
    for k, v in unconventional_display().items():
        print(k, v)
