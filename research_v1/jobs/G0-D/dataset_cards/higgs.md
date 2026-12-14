# higgs  (large_missing, partition: confirm)

- Source: OpenML did 23512 v2 — https://www.openml.org/d/23512; task 52950
- Licence (OpenML field): `Public`
- Domain: particle physics (HIGGS subsample)
- Raw file: `/home/user/rv1_data/raw/higgs.parquet` sha256 `87e9459a8dacebb73df37a37784ef33ecc244460da8d9b39d34380e05d1c8e96`; content hash `b8dafea96aca13be…`; OpenML md5 `1a216f3bb3f6a961b4023179fca78452`

## Why included
n=98,050, 28 numeric kinematic features (AutoML benchmark).

## Target and metric
- Target: `class` (binary); positive (minority) class `0` = 0.4714
- Primary metric: **log-loss** (binary classification -> log-loss (also AUROC/AUPRC/balanced accuracy)).

## Shape
- n=98050, d=28 features after drops (28 numeric, 0 categorical; max cardinality 0)
- Missing fraction (feature cells): 0.0000; target missing: 0; exact duplicate rows (features+target): 25; zero fraction of numeric cells: 0.0789; in-memory 21.0 MB

## Split rule
- `iid`: 3x5-fold stratified random CV (seed 20261212+r).
- Split file `/home/user/rv1_data/splits/higgs.parquet` (sha256:ddc4893b5fce42c8988ac1dea17b9fa73e14774e6d5a3a36cf33767814fe6614); rows excluded (missing target/group/time): 0. Fold-0 sizes: train 78440, test 19610.
- Preprocessing (imputation, encoding, scaling) fitted on the training part only.

## Leakage risks and columns dropped
- drop_cols: `(none)`
- cat_cols: 0 columns (see manifest)
- 7 high-level features are functions of the 21 low-level ones
- 25 exact duplicate rows: report deduplicated sensitivity if relevant (§3.1).
