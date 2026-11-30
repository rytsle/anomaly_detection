# Experiment ledger: ECMI 2026 anomaly detection

One entry per finding, newest at the bottom. Each entry says what we asked, what we ran, the numbers, what we
concluded and where the evidence is. Raw rows live in the CSVs; this file is the story for the final presentation.

**Data and task.** Savic et al. (2021), NB-IoT tracker on a logistics box. `original/training.csv` (12,678 rows,
no labels), `original/test.csv` (1,571 rows), 39 labelled anomalies (deliberate shaking / turning the box over),
each a single timestamp. One row ≈ one 10 s GNSS interval with RMS of accelerometer and magnetometer samples.

**Metrics used throughout.**
- *Event F1 (paper's metric):* TP = labelled anomalies with a flagged window within ±1 min; FP = runs of flagged
  windows that hit no label. Very insensitive: flagging everything scores F1 0.947 (entry 3).
- *AUROC / AUPRC:* threshold-free ranking quality. Two versions exist:
  - *window AUROC* (entries 3–4): a window is positive if [start − 1 min, end + 1 min] contains a label.
    Grows with window length, so it can't compare different L.
  - *row AUROC on CORE rows* (entry 5 on): each test row gets the error of the window ending at it; positive if
    the row is within ±1 min of a label; all variants compared on the same 1,210 rows.
- *Halves A / B* (entry 5 on): test sessions split in two (anomalous sessions alternate). Choose on A, check on B.
- Seeds: 3 per configuration (0, 1, 2); seed-to-seed sd ≈ 0.002–0.01 AUROC, so smaller differences mean nothing.

---

## 1. EDA (2026-11-16) · `eda.ipynb`

**Findings that shaped everything later:**
- Three timestamp formats; March stamps cut to whole minutes (5–6 rows share one); `training.csv` not in time order.
- March GPS speed is always 0 (missing, not parked).
- 924 train / 190 test rows have no GPS fix (lat = lon = 0); the authors' loader drops them.
- |B| level depends on the session (where the box sits), not on events.
- Anomalies line up with the gravity axis switching (box turned over); training data has such switches too.
- Labels are coarse: with ±1 min tolerance ~30 % of test rows are "near an anomaly".

## 2. Reproduce the paper, first GRU autoencoder (2026-11-16) · `baseline_gru.ipynb`, `experiments_anomaly.csv`

**Question.** Does our evaluation code reproduce the paper, and what does a simple sequence model give?

| Model (event F1 @ q95 of training errors) | F1 | Note |
|---|---|---|
| Dense AE, 1 hidden layer, 11 columns (paper's ADM-EDGE) | 0.700 (3 seeds) | paper: 0.693 → evaluation reproduced |
| Dense AE, 6 IMU columns | 0.645 | |
| **GRU-AE, 6 IMU, window 10** | **0.818** (TP 36, FP 13, all 3 seeds) | paper's best models: 0.82–0.84 |
| GRU-AE, window 5 / window 20 | 0.745 / 0.816 | |
| LSTM-AE, window 10 | 0.818 | same as GRU |
| GRU-AE with the paper's 11 columns | 0.786 | GPS columns hurt |

**Threshold:** the paper's text says "max training error", the authors' code uses q95. Max gives F1 ≈ 0.63; q99 ≈ q95.

**Conclusion.** A 10-row GRU-AE on the 6 IMU columns matches the paper. This is the baseline for everything below.

## 3. Why F1 is stuck at 0.818 (2026-11-17) · `deep_dive/metric_check.py`, `deep_dive/context_check.py`

- q95 of training errors flags ~48 % of test windows (test data moves more than training data).
- "Flag everything" scores event F1 0.947; random flags with the same count score ~0.30.
- So F1 barely reacts to model changes → switched to AUROC / AUPRC as the main comparison metric.
- Same rows, row-level AUROC: single-row dense AE 0.71–0.75, flattened window dense AE 0.82, GRU-AE window 10
  0.837 → time context matters, the recurrent part adds a little.
- Removing training windows with a gravity-axis switch: 0.837 → 0.839 (no effect).

## 4. Attention variants (2026-11-24, colleague) · `attention_compare_v3.ipynb`, `experiments_attention_v3.csv`, `attention_v3_summary.csv`

**Question.** Does attention in the GRU-AE help? Same data / training / threshold, 3 seeds, window AUROC.

| Variant | Window AUROC | Δ vs baseline |
|---|---|---|
| Baseline GRU-AE | 0.8477 ± 0.0027 | |
| A self-attention (MHA) | 0.8494 ± 0.0071 | +0.002 |
| B additive pooling | 0.8463 ± 0.0067 | −0.001 |
| C last-state query + concat | 0.8482 ± 0.0028 | +0.001 |
| D feature (sensor) attention | 0.8502 ± 0.0047 | +0.003 |
| E decoder cross-attention | 0.8461 ± 0.0104 | −0.002 (AUPRC −0.026: bypasses the bottleneck, rebuilds anomalies too) |
| F transformer encoder | 0.8479 ± 0.0031 | +0.000 |

**Conclusion.** No variant beats the seed spread. The architecture is not the bottleneck → look at the data
pipeline and the training objective instead (entry 5).

## 5. Improved pipeline (2026-11-30) · `improved_gru.ipynb`, `experiments_improved.csv`

Same GRU-AE (h 16, latent 8). Changed one thing per step, chose on half A, checked on half B. Row AUROC on CORE rows.

**5.0 Reproduction.** New code with the old preparation: 11,203 training windows, TP 36, FP 13, window AUROC
0.8474, identical to entries 2 and 4. Row AUROC of this baseline: **0.817 ± 0.002**.

**5.1 Data preparation.**

| Change | Row AUROC | Flagged @ q95 | Event F1 (TP / FP) | Anomalies reachable |
|---|---|---|---|---|
| Paper preparation (baseline) | 0.817 | 48 % | 0.818 (36 / 13) | 36 / 39 |
| Keep rows without GPS fix (their IMU values are normal) | 0.818 | 41 % | 0.806 (38 / 17) | 38 / 39 |
| + windows only inside a session (no pause > 5 min) | 0.817 | 42 % | 0.793 (37 / 17) | 36 / 39 |
| + 14 training sessions held out: early stopping and q95 threshold from validation errors | **0.823** | **32 %** | **0.838 (36 / 11)** | 36 / 39 |

Facts found on the way: the training file goes back in time 5 times (84 sessions); the old rule let 138 training
windows span a pause > 5 min; within-session windows lose anomalies #3 and #37, which sit at session starts.

**Conclusion.** Preparation fixes barely move the ranking, but a threshold taken from held-out data is far more
honest (flags 32 % instead of 48 %) and cuts false alarms.

**5.2 Engineered features** (all from the current or earlier rows of the same session).

| Features | Row AUROC | Half A | Half B |
|---|---|---|---|
| imu6 | 0.823 | 0.805 | 0.848 |
| imu6 + \|a\|, \|B\| | 0.813 | 0.811 | 0.827 |
| + turn angle since previous row | 0.802 | 0.795 | 0.821 |
| + row-to-row changes | 0.784 | 0.754 | 0.814 |
| + turn + changes | 0.784 | 0.753 | 0.815 |
| imu6 + \|a\|, \|B\|, MAG relative to window mean | 0.802 | 0.784 | 0.832 |
| Rule, no network: largest turn in the window | 0.749 | 0.700 | 0.803 |

**Conclusion.** No engineered feature helps. \|a\|, \|B\| won on half A only and lost on half B. That's chance,
and exactly what half B is for. The network sees more than "the box turned" (0.82 vs 0.75).

**5.3 Window length** (imu6 + \|a\|, \|B\|): L = 5 → 0.805; L = 6–10 → 0.813–0.819 (within seed spread). Shorter
windows reach more anomalies (L = 5–6: 39/39, L = 9–10: 36/39) but separate them worse. Picked L = 9.

**5.4 Denoising GRU-AE (Gaussian noise on the input during training, clean target).**

| σ (z-score units) | Row AUROC | Half B |
|---|---|---|
| 0 (plain AE) | 0.819 | 0.832 |
| 0.05 / 0.1 / 0.2 / 0.3 | 0.821 / 0.821 / 0.824 / 0.826 | 0.832 / 0.834 / 0.837 / 0.840 |
| **0.5** | **0.831** | **0.849** |
| 0.7 / 1.0 | 0.829 / 0.830 | 0.847 / 0.848 |
| 0.5 with hidden 32 | 0.827 | 0.846 |

The gain rises up to σ = 0.5 and then flattens, and seed spread shrinks (sd 0.008 → 0.002). Noise alone on the
original 6 columns, L = 10: 0.823 → 0.838 (half B 0.848 → 0.862).

**5.5 Final choice.**

| Model | Row AUROC | Half B | AUPRC | TP / FP | Flagged |
|---|---|---|---|---|---|
| Baseline (entry 2) | 0.817 | 0.843 | 0.734 | 36 / 13 | 48 % |
| Rule pick on half A: DAE σ 0.5, imu6 + \|a\|, \|B\|, L 9 | 0.831 | 0.849 | 0.765 | 33 / 8 | 27 % |
| **Recommended: DAE σ 0.5, imu6, L 9** | **0.843 ± 0.006** | **0.868** | **0.775** | **36 / 12** | 36 % |

The two are tied on half A (0.824 vs 0.828, inside the spread). We recommend the simpler 6-column model. Caveat:
this choice was made after seeing half B, so its half-B gain is not a fully independent check.

## 6. Reducing false alarms (2026-11-30) · `improved_gru.ipynb` section 7

**What the false alarms are** (recommended model, seed 0: 16 runs of false-alarm windows = 12 FP in the paper's metric):
- 7 of 16 start 1–7 min from a real label (January drives, March sessions 13, 14, 18). We guessed these were the
  same handling event just outside the ±1 min tolerance; entry 9b checked it: only 1–2 have a label within 5 min.
- 9 of 16 come from two March sessions (11: 20 March 18:12–18:30, about every 3 min; 12: 21 March ~11:00).
  The box was clearly moving (|a| up to 11.6 vs 9.8 at rest) but nothing is labelled there.

**Methods.** Same model, only the way its error becomes an alarm changes. All causal (current and earlier windows
of the session), all thresholds = q95 of the method's own validation score. At q95, mean over 3 seeds:

| Method | TP | FP | F1 | Row AUROC |
|---|---|---|---|---|
| a) raw error | 36.0 | 12.0 | 0.828 | 0.843 |
| **b) median of last 3 windows** | **36.0** | **10.3** | **0.844** | 0.827 |
| c1) error / session's past median (30 windows) | 16.0 | 12.7 | 0.473 | 0.612 |
| c2) same, but alarms excluded from the past level ("gated") | 32.7 | 13.3 | 0.769 | 0.782 |
| c3) raw AND gated ratio | 32.7 | 7.7 | 0.824 | 0.830 |
| **c4) median of last 3 AND gated ratio** | **32.7** | **6.3** | **0.838** | 0.817 |
| d) 2nd ML model: GBM quantile regression predicts the normal error from past context | 27.3 | 14.7 | 0.675 | 0.731 |
| ens: average of the 3 seeds, raw | 36 | 12 | 0.828 | 0.843 |
| **ens: average of the 3 seeds + median of last 3** | **36** | **10** | **0.847** | 0.828 |
| ens: average of the 3 seeds + c4 | 32 | 6 | 0.831 | 0.819 |

Fair comparison = sweep the threshold (q90 to q99.5) and compare FP at equal TP:

| Fewest FP needed for | TP ≥ 25 | TP ≥ 30 | TP ≥ 33 | TP ≥ 36 |
|---|---|---|---|---|
| a) raw error | 5.7 | 9.0 | 10.3 | 12.0 |
| b) median of last 3 | 3.0 | 9.3 | 9.3 | 10.3 |
| c3) raw AND gated ratio | 5.3 | 5.3 | 9.3 | – |
| ens + median of last 3 | 4.0 | 8.0 | 9.0 | 10.0 |

**Conclusions.**
- *Why adaptive thresholds fail (c1, d):* in the test set the anomalies come in bursts inside the same sessions,
  so "this session's recent normal level" already contains the previous anomaly and hides the next one. Gating
  (never learning from windows that alarmed) fixes most of it (c2).
- *Two operating points:* (1) keep every reachable anomaly: median of the last 3 windows, averaged over seeds →
  FP 12 → 10, TP 36. (2) fewer alarms: c4 → FP 12 → 6, at the cost of ~3 anomalies (TP 33).
- *Honesty note:* c2–c4 were designed after seeing c1 fail on the test set; their parameters (30 windows, q95,
  median of 3) were fixed in advance and not tuned.

## 7. Bidirectional GRU encoder (2026-11-30) · `improved_gru.ipynb` section 5c

Same class, `SeqAE(..., bidir=True)`: the encoder reads the window both ways (no look-ahead beyond the window).
6 IMU columns, L = 9, 3 seeds:

| Model | Row AUROC | Half A | Half B | TP / FP |
|---|---|---|---|---|
| GRU | 0.827 ± 0.005 | 0.811 | 0.851 | 36 / 12.7 |
| BiGRU | 0.826 ± 0.001 | 0.809 | 0.848 | 36 / 14.0 |
| DAE σ 0.5 (recommended) | 0.843 ± 0.006 | 0.824 | 0.868 | 36 / 12.0 |
| BiDAE σ 0.5 | 0.838 ± 0.002 | 0.822 | 0.863 | 36 / 11.7 |

**Conclusion.** Reading the window backwards adds nothing (differences inside the seed spread). Consistent with
entry 4: the encoder architecture is not the bottleneck; the training noise is what helps.

## 8. Other anomaly scores without retraining, and a classical baseline (2026-11-30) · `improved_gru.ipynb` section 7b

Same 3 trained denoising models; only the score changes. Settings fixed in advance; threshold q95 of validation.

| Score | Row AUROC | Half A | Half B | AUPRC | TP / FP @ q95 |
|---|---|---|---|---|---|
| **MSE (reference)** | **0.843** | 0.824 | **0.868** | **0.775** | 36 / 12.0 |
| Mahalanobis, per row (6), averaged over the window | 0.833 | 0.826 | 0.853 | 0.750 | 37 / 14.0 |
| Mahalanobis, whole window (54) | 0.830 | 0.817 | 0.854 | 0.742 | 37 / 15.0 |
| EWMA of MSE, α 0.5 | 0.837 | 0.820 | 0.862 | 0.756 | 36.3 / 10.7 |
| EWMA of MSE, α 0.3 | 0.837 | 0.822 | 0.857 | 0.741 | 35.3 / 10.0 |
| Latent (8 numbers) → Isolation Forest | 0.747 | 0.712 | 0.790 | 0.634 | 20 / 1.7 |
| Latent → One-Class SVM | 0.685 | 0.677 | 0.698 | 0.632 | 17.3 / 0.3 |
| Latent → ECOD | 0.642 | 0.654 | 0.633 | 0.587 | 19 / 0.3 |
| No network: window statistics → Isolation Forest | 0.812 | 0.782 | 0.848 | 0.699 | 36.7 / 15.0 |
| No network: window statistics → ECOD | 0.798 | 0.763 | 0.839 | 0.694 | 37 / 16 |

**Conclusions.**
- *Mahalanobis:* slightly worse than MSE. Our anomalies are big events that already show in the plain error,
  not subtle broken correlations.
- *EWMA:* behaves like the median of the last 3 (entry 6): ~1–2 fewer false alarms, no ranking gain.
- *Latent space:* useless for detection. The encoder was trained to rebuild windows, not to separate them,
  so anomalous windows land inside the normal cloud.
- *Classical baseline (presentation point):* Isolation Forest on simple window statistics (0.812) almost matches
  the plain GRU-AE (0.817). Only the denoising GRU-AE (0.843) clearly beats it, by ~0.03 AUROC.

## 9. Open questions: session starts, wider label tolerance, sessions 11 and 12 (2026-11-30) · `improved_gru.ipynb` section 8

**9a. Session starts.** Labels #3, #19 and #37 (numbered from 0) sit in the first 6–8 rows of their sessions, so no
9-row window inside the session reaches them. Fallback: a second DAE (σ 0.5, imu6) with L = 6, used only for the 60
test rows that have no 9-row window yet. L = 6 was fixed in advance (shortest window tied with L = 9 in 5.3 that
reaches all 39 labels). Scores divided by each model's validation q95. Mean of 3 seeds:

| Variant | Labels reachable | TP | FP | Session-start rows flagged (validation / test) |
|---|---|---|---|---|
| L = 9 only (recommended) | 36 | 36 | 12 | – |
| L = 6 only | 39 | 34.3 | 15.3 | 26 % / 17 % |
| L = 9 + L = 6 at starts, one threshold | 39 | 34.7 | 14.3 | 25 % / 16 % |
| L = 9 + L = 6 at starts, own q95 for start rows | 39 | 36 | 12.7 | 6 % / 0 % |
| ens + median of last 3, L = 9 only | 36 | 36 | 10 | – |
| ens + median of last 3, + L = 6 at starts | 39 | 33 | 10 | 29 % / 15 % |
| ens + median of last 3, + L = 6 at starts, own q95 for start rows | 39 | 36 | 11 | 6 % / 0 % |

The L = 6 model alone ranks as well as L = 9 (row AUROC 0.843 on CORE rows, AUPRC 0.784).

**Conclusion.** Not worth it. The starts of normal validation sessions look abnormal too (a quarter of their
rows exceed the normal q95, probably because the box was just picked up). With one threshold they raise it and
anomalies elsewhere are lost; with their own threshold not a single test start row is flagged.

**9b. Are the "false alarms" the same event, just outside ±1 min?** Same flags as entry 6 (q95); every ±1 min
false alarm checked again for a label within ±2 / ±3 / ±5 min of its window. Diagnostic only, TP unchanged.

| Method | TP | FP (±1 min) | no label within ±2 | ±3 | ±5 min |
|---|---|---|---|---|---|
| a) raw error | 36 | 12 | 10.7 | 10.7 | 9.7 |
| ens + median of last 3 | 36 | 10 | 10 | 9 | 9 |
| ens c4 | 32 | 6 | 5 | 4 | 4 |
| random flags, same count as ens + median (50 draws) | 36.1 | 190.6 | 175.7 | 167.8 | 155.1 |

Share of CORE rows within ±1 / ±3 / ±5 min of a label: 38 % / 52 % / 56 %.

**Conclusion.** No: only 1–2 false alarms have a label within 5 min. This corrects the guess in entry 6 ("most
likely the same handling event"). Of the 10 false alarms of ens + median of last 3, 5 are in test session 11,
3 in session 12, 1 in session 13 (label within 3 min) and 1 in the January drive (session 2).

**9c. Test sessions 11 and 12.** Session 11 (20 March 18:12–18:32, 121 rows) and 12 (21 March 10:57–11:09,
65 rows) have no labels, but |a| reaches 11.6 and 11.0 m/s² (7 and 3 rows above 10.5; normal March sessions 0–1),
and the 3-seed error is over the threshold in 49 and 22 rows, like labelled sessions. Figure:
`slides/fig_sessions_11_12.png`. We can't tell from the data whether these are unlabelled handling events or
ordinary loading; a question for the data owners. If they are events, most of our remaining false alarms are not
false.

## Where we stand (2026-11-30)

| Step | Row AUROC | TP / FP |
|---|---|---|
| Paper reproduction, GRU-AE (entry 2) | 0.817 | 36 / 13 |
| + held-out validation for early stopping and threshold (5.1) | 0.823 | 36 / 11 |
| + Gaussian input noise σ 0.5, L 9 (5.4–5.5) | 0.843 | 36 / 12 |
| + seed average and median of last 3 windows (6) | 0.828 | 36 / 10 |
| or + median AND gated ratio (6) | 0.817 | ~33 / ~6 |

Tried and didn't help: attention (6 variants), engineered features, demeaned MAG, hidden 32, bidirectional
encoder, Mahalanobis scores, latent-space detectors, adaptive thresholds without gating, a GBM threshold model,
a shorter fallback window at session starts (entry 9).

Remaining limits: 3 labels at session starts can't be caught without extra false alarms; 8 of the 10 remaining
false alarms are in two unlabelled test sessions (ask the data owners); with 39 labels and one test file,
AUROC differences of ~0.01 are at the edge of the seed spread.

Presentation of entries 5–9: `slides/progress.pptx` (built by `slides/build_progress_deck.js`).
