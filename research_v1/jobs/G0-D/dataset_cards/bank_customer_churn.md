# bank_customer_churn  (iid_mixed, partition: screen)

- Source: OpenML did 46911 v1 — https://www.openml.org/d/46911; task 363619 (suites: tabarena-v0.1)
- Licence (OpenML field): `Public`
- Domain: retail banking
- Raw file: `/home/user/rv1_data/raw/bank_customer_churn.parquet` sha256 `f38e5a4dfde286e8320208581d7bd4405526e63c73f3eb5f6f68c8736b6962ca`; content hash `2271f5e7020de55c…`; OpenML md5 `6ddf75fffeef527a8a3f38179c4353c5`

## Why included
TabArena-v0.1 mixed numeric/categorical task (not the excluded telecom 'churn' data). NOTE: has no missing values, so it covers the mixed-type but not the missingness aspect of the regime.

## Target and metric
- Target: `churn` (binary); positive (minority) class `Yes` = 0.2037
- Primary metric: **log-loss** (binary classification -> log-loss (also AUROC/AUPRC/balanced accuracy)).

## Shape
- n=10000, d=10 features after drops (6 numeric, 4 categorical; max cardinality 3; top: country=3;gender=2;credit_card=2;active_member=2)
- Missing fraction (feature cells): 0.0000; target missing: 0; exact duplicate rows (features+target): 0; zero fraction of numeric cells: 0.0672; in-memory 0.3 MB

## Split rule
- `iid`: 3x5-fold stratified random CV (seed 20261212+r).
- Split file `/home/user/rv1_data/splits/bank_customer_churn.parquet` (sha256:f332a33c4f571c2c3369a9a359912027401ee680f96a699c7e9b1269393b27b9); rows excluded (missing target/group/time): 0. Fold-0 sizes: train 8000, test 2000.
- Preprocessing (imputation, encoding, scaling) fitted on the training part only.

## Leakage risks and columns dropped
- drop_cols: `(none)`
- cat_cols: 4 columns (see manifest)
- no ID columns in this version
