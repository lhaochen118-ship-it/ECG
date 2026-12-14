# santander_value  (high_dim, partition: screen)

- Source: OpenML did 42572 v1 — https://www.openml.org/d/42572; task 233214 (suites: AMLB-reg)
- Licence (OpenML field): `Public` — Kaggle competition data; OpenML licence 'Public' - research-use terms of the original competition not verified
- Domain: finance (anonymised transaction value)
- Raw file: `/home/user/rv1_data/raw/santander_value.parquet` sha256 `f582992eb6cc40f6df3600e4bb2bdec9e2fb9405353c99735454694fd15454ad`; content hash `fb1b9dac8a72c842…`; OpenML md5 `3a9b73d775b323bf851cec9b6374aea6`

## Why included
d=4991 > n=4459, mostly zeros (sparse d>n case), heavy-tailed regression target.

## Target and metric
- Target: `target` (regression)
- Primary metric: **MAE** (regression; target skewness 2.086 -> heavy-tailed (|skew|>2) -> MAE).

## Shape
- n=4459, d=4991 features after drops (4991 numeric, 0 categorical; max cardinality 0)
- Missing fraction (feature cells): 0.0000; target missing: 0; exact duplicate rows (features+target): 0; zero fraction of numeric cells: 0.9685; in-memory 162.3 MB

## Split rule
- `iid`: 3x5-fold random CV (seed 20261212+r).
- Split file `/home/user/rv1_data/splits/santander_value.parquet` (sha256:a281c6542d2aeb8c3654dca482664f9d33fefbd1047dd79011b39380bba7c83b); rows excluded (missing target/group/time): 0. Fold-0 sizes: train 3567, test 892.
- Preprocessing (imputation, encoding, scaling) fitted on the training part only.

## Leakage risks and columns dropped
- drop_cols: `ID`
- cat_cols: 0 columns (see manifest)
- ID is the row id - dropped
- original Kaggle competition had a known lagged-column/row leak (columns are shifted copies)
