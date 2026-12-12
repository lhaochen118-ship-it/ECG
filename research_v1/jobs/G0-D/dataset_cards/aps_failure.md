# aps_failure  (large_missing, partition: screen)

- Source: OpenML did 46908 v2 — https://www.openml.org/d/46908; task 363616 (suites: tabarena-v0.1)
- Licence (OpenML field): `CC BY 4.0`
- Domain: automotive (Scania APS failures)
- Raw file: `/home/user/rv1_data/raw/aps_failure.parquet` sha256 `6b18ccd69d6d095fb7c530a37725c7cca28753a460695e827f0fe412b4713351`; content hash `a72eb3b3ad959be2…`; OpenML md5 `3896ad0c77f3c96cc9eafad55b268863`

## Why included
TabArena-v0.1; n=76,000, 170 sensor features, ~8% missing cells, rare positives.

## Target and metric
- Target: `AirPressureSystemFailure` (binary); positive (minority) class `pos` = 0.0181
- Primary metric: **log-loss** (binary classification -> log-loss (also AUROC/AUPRC/balanced accuracy - imbalanced)).

## Shape
- n=76000, d=170 features after drops (170 numeric, 0 categorical; max cardinality 0)
- Missing fraction (feature cells): 0.0835; target missing: 0; exact duplicate rows (features+target): 0; zero fraction of numeric cells: 0.3188; in-memory 98.6 MB

## Split rule
- `iid`: 3x5-fold stratified random CV (seed 20261212+r).
- Split file `/home/user/rv1_data/splits/aps_failure.parquet` (sha256:f37c49eab5f923197df93ea2f6c62bd9a24d2c2027d329863826ba253e6a7b98); rows excluded (missing target/group/time): 0. Fold-0 sizes: train 60800, test 15200.
- Preprocessing (imputation, encoding, scaling) fitted on the training part only.

## Leakage risks and columns dropped
- drop_cols: `(none)`
- cat_cols: 0 columns (see manifest)
- anonymised histogram bins
