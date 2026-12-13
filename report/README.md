# Project report (P170B132)

`ataskaita.docx` / `ataskaita.pdf` are generated; edit `content.py` (text, tables) or `build_report.py`
(layout), never the .docx. The KTU template `../sablonas_ktu.docx` is read, not changed.

```
uv run --no-project --with pandas --with matplotlib --with pillow python report/build_report.py
```

The last step drives Microsoft Word (AppleScript) to refresh the table of contents and export the PDF;
`--no-word` stops after `ataskaita_raw.docx`.

- `title_page.py`: title-page edits (names, group, module, lecturer, year, no footer on page 1).
- `data.py`: every table value and most numbers in the text, from the experiment CSVs (means and sd over
  the per-seed rows).
- `figures/fig_anomaly.png` is drawn from `../original/test.csv` (same view as `../slides/fig_anomaly.png`, smaller
  so the fonts are readable at report width); `figures/fig_auroc.png` is drawn from the CSVs.

## Numbers typed into the text (not in a CSV)

| Number | Source |
|---|---|
| flag-all F1 0.947 | `deep_dive/metric_check_output.txt` (GRU-AE L=10) |
| 47 % of test windows within ±1 min of a label (L = 10) | `deep_dive/metric_check_output.txt` |
| 932 / 191 rows without GPS fix, 84 / 21 sessions, 1210 CORE rows (38 %), halves 647 / 563 | `improved_gru.ipynb` setup output |
| 1 of 10 false alarms has a label within ±3 min; 5 in session 11, 3 in session 12 | `improved_gru.ipynb` section 8 (cell 28) |
| sessions 11 / 12: max abs(a) 11.6 / 11.0, 49 / 22 rows over threshold | `improved_gru.ipynb` section 8 (cell 29) |
| about a quarter of validation session-start rows over q95 | `improved_gru.ipynb` section 8 (cell 27: 25.7 % / 24.8 %) |
| 34 of 36 labels turn more than 20° in a window within ±1 min; 58 % vs 14 % | `unconventional.ipynb` sections 3 and 4.1 (cells 11, 16) |
| Table 5 means (synthetic-anomaly classifiers) | `unconventional.ipynb` output tables, cells 9, 14, 16 (read by `data.unconventional_display()`; the CSV stores per-seed values rounded to 4 decimals) |
| paper: F1 0.693 (ADM-EDGE-1, NO-GPS), 0.821 (L=17), 0.836 (L=18), 42 events | Savic et al. 2021, Table III and Sec. IV-C |

References follow the KTU publishing-house memo "Bibliografinio aprašo pateikimo reikalavimai" (based on
"Rašto darbų rengimo metodiniai nurodymai", 2019): numeric citations in square brackets, alphabetical
numbered list, authors in bold, journal or proceedings in italics. Bibliographic data were checked against
Crossref, arXiv, NeurIPS, JMLR, IJCAI and Zenodo on 2026-12-13.
