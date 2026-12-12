# qsar_tid_11  (high_dim, partition: confirm)

- Source: OpenML did 46953 v2 — https://www.openml.org/d/46953; task 363697 (suites: tabarena-v0.1)
- Licence (OpenML field): `Public`
- Domain: chemistry (QSAR, ChEMBL target 11)
- Raw file: `/home/user/rv1_data/raw/qsar_tid_11.parquet` sha256 `45b25e2e86b0c80abedc2827308d3c2ebc4cfd5c5a28fbd9b3e7c0f81c16c5e8`; content hash `8aee637a059c5531…`; OpenML md5 `6f0a3b3648a12674ef8885c01c12b288`

## Why included
TabArena-v0.1 regression; 1024 FCFP6 fingerprint bits (sparse binary).

## Target and metric
- Target: `MEDIAN_PXC50` (regression)
- Primary metric: **RMSE** (regression; target skewness 0.593 -> not heavy-tailed -> RMSE).

## Shape
- n=5742, d=1024 features after drops (1024 numeric, 0 categorical; max cardinality 0)
- Missing fraction (feature cells): 0.0000; target missing: 0; exact duplicate rows (features+target): 116; zero fraction of numeric cells: 0.9366; in-memory 5.7 MB

## Split rule
- `iid`: 3x5-fold random CV (seed 20261212+r).
- Split file `/home/user/rv1_data/splits/qsar_tid_11.parquet` (sha256:a88bea3c1f2bd69bb7177e922b0de2b927b1c204305b91283ab3c264ea6af331); rows excluded (missing target/group/time): 0. Fold-0 sizes: train 4593, test 1149.
- Preprocessing (imputation, encoding, scaling) fitted on the training part only.

## Leakage risks and columns dropped
- drop_cols: `(none)`
- cat_cols: 0 columns (see manifest)
- near-duplicate molecules possible
- 116 exact duplicate rows: report deduplicated sensitivity if relevant (§3.1).
