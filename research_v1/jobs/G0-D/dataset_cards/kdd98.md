# kdd98  (large_missing, partition: screen)

- Source: OpenML did 42343 v3 — https://www.openml.org/d/42343; task 361329
- Licence (OpenML field): `Public`
- Domain: fundraising (KDD Cup 1998 donors)
- Raw file: `/home/user/rv1_data/raw/kdd98.parquet` sha256 `7f5ff6b26e1a23a55afa9e2e7e0453b185873f71412dad9e97226bffe0f85b25`; content hash `29b1da9874aa9ead…`; OpenML md5 `7e43f2e52e2a01e11ec9706499b2d810`

## Why included
n=82,318 (OpenML v3 subsample), 477 features with missing values and high-cardinality codes, ~12% responders.

## Target and metric
- Target: `TARGET_B` (binary); positive (minority) class `1` = 0.1177
- Primary metric: **log-loss** (binary classification -> log-loss (also AUROC/AUPRC/balanced accuracy - imbalanced)).

## Shape
- n=82318, d=477 features after drops (341 numeric, 136 categorical; max cardinality 18543; top: ZIP=18543;DOB=924;OSOURCE=888;MSA=297;DMA=204)
- Missing fraction (feature cells): 0.0611; target missing: 0; exact duplicate rows (features+target): 0; zero fraction of numeric cells: 0.1869; in-memory 69.4 MB

## Split rule
- `iid`: 3x5-fold stratified random CV (seed 20261212+r).
- Split file `/home/user/rv1_data/splits/kdd98.parquet` (sha256:30dc7bd2aeea6da015b37606bcd2420afaf7efda3447a42c104533cf44591b8d); rows excluded (missing target/group/time): 0. Fold-0 sizes: train 65854, test 16464.
- Preprocessing (imputation, encoding, scaling) fitted on the training part only.

## Leakage risks and columns dropped
- drop_cols: `(none)`
- cat_cols: 136 columns (see manifest)
- TARGET_D (donation amount, companion target) and CONTROLN (record id) are not present in this version (checked)
- ADATE_*/RDATE_* are mailing/response dates of past promotions (pre-target, legitimate)
