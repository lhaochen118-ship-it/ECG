# creditcard_fraud  (highcard_rare, partition: screen)

- Source: OpenML did 1597 v1 — https://www.openml.org/d/1597; task 7608
- Licence (OpenML field): `Public`
- Domain: payments fraud
- Raw file: `/home/user/rv1_data/raw/creditcard_fraud.parquet` sha256 `1f2ac35e43d55f3087691718e3651794cf0f6e7c19ae32e2070d1abf06a6cb02`; content hash `9d2e3f3a62048c87…`; OpenML md5 `178bcf9bb1f31a3dfe12d0e577884add`

## Why included
Extremely rare positive class (~0.17%), n=284,807, PCA-transformed features.

## Target and metric
- Target: `Class` (binary); positive (minority) class `1` = 0.0017
- Primary metric: **log-loss** (binary classification -> log-loss (also AUROC/AUPRC/balanced accuracy - imbalanced)).

## Shape
- n=284807, d=29 features after drops (29 numeric, 0 categorical; max cardinality 0)
- Missing fraction (feature cells): 0.0000; target missing: 0; exact duplicate rows (features+target): 9144; zero fraction of numeric cells: 0.0002; in-memory 65.5 MB

## Split rule
- `iid`: 3x5-fold stratified random CV (seed 20261212+r).
- Split file `/home/user/rv1_data/splits/creditcard_fraud.parquet` (sha256:a8611e2c576e88bc5df3de2522b70d82d740feda6c43c38e0c47c14dfe72ddc4); rows excluded (missing target/group/time): 0. Fold-0 sizes: train 227845, test 56962.
- Preprocessing (imputation, encoding, scaling) fitted on the training part only.

## Leakage risks and columns dropped
- drop_cols: `Time`
- cat_cols: 0 columns (see manifest)
- Time is the OpenML row_id attribute (seconds since first transaction) - dropped
- duplicate rows present (count in stats)
- 9144 exact duplicate rows: report deduplicated sensitivity if relevant (§3.1).
