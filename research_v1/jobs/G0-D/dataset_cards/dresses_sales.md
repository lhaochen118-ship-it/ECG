# dresses_sales  (iid_mixed, partition: confirm)

- Source: OpenML did 23381 v2 — https://www.openml.org/d/23381; task 125920 (suites: OpenML-CC18)
- Licence (OpenML field): `Public`
- Domain: retail / fashion
- Raw file: `/home/user/rv1_data/raw/dresses_sales.parquet` sha256 `f0418434470bad829240ad88baca955c73f2ec7b8d5e969849bd855327ab0dda`; content hash `b5e26b0232913fbb…`; OpenML md5 `996f7aacb2eab289cc1a968e263f5281`

## Why included
Small almost-all-categorical task with heavy missingness in some attributes (season, material, decoration).

## Target and metric
- Target: `Class` (binary); positive (minority) class `2` = 0.4200
- Primary metric: **log-loss** (binary classification -> log-loss (also AUROC/AUPRC/balanced accuracy)).

## Shape
- n=500, d=12 features after drops (1 numeric, 11 categorical; max cardinality 24; top: V12=24;V10=23;V11=22;V8=17;V7=16)
- Missing fraction (feature cells): 0.1392; target missing: 0; exact duplicate rows (features+target): 0; zero fraction of numeric cells: 0.24; in-memory 0.0 MB

## Split rule
- `iid`: 3x5-fold stratified random CV (seed 20261212+r).
- Split file `/home/user/rv1_data/splits/dresses_sales.parquet` (sha256:8f8d02457ed59c71e9c4607284284569170476ca9b6f8e8798d0ece27df3346f); rows excluded (missing target/group/time): 0. Fold-0 sizes: train 400, test 100.
- Preprocessing (imputation, encoding, scaling) fitted on the training part only.

## Leakage risks and columns dropped
- drop_cols: `(none)`
- cat_cols: 11 columns (see manifest)
- attributes anonymised on OpenML (V2..V13); n=500 -> high variance estimates
