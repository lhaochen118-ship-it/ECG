# porto_seguro  (large_missing, partition: screen)

- Source: OpenML did 42742 v3 — https://www.openml.org/d/42742; task 360113 (suites: AMLB-clf)
- Licence (OpenML field): `Public` — Kaggle competition data; OpenML licence 'Public'
- Domain: insurance (Porto Seguro safe driver)
- Raw file: `/home/user/rv1_data/raw/porto_seguro.parquet` sha256 `d2e4e96d2fcb47a04794d8fcf5b87ba3a10b0b06902d8829a2461401b7a3791e`; content hash `8b2add96ec8fe4bc…`; OpenML md5 `566f4952b65d0e6899d114f61b6210b9`

## Why included
n=595,212, 57 features, missing values, ~3.6% positives.

## Target and metric
- Target: `target` (binary); positive (minority) class `1` = 0.0364
- Primary metric: **log-loss** (binary classification -> log-loss (also AUROC/AUPRC/balanced accuracy - imbalanced)).

## Shape
- n=595212, d=57 features after drops (26 numeric, 31 categorical; max cardinality 104; top: ps_car_11_cat=104;ps_car_06_cat=18;ps_car_01_cat=12;ps_car_04_cat=10;ps_ind_05_cat=7)
- Missing fraction (feature cells): 0.0249; target missing: 0; exact duplicate rows (features+target): 0; zero fraction of numeric cells: 0.0947; in-memory 76.6 MB

## Split rule
- `iid`: 3x5-fold stratified random CV (seed 20261212+r).
- Split file `/home/user/rv1_data/splits/porto_seguro.parquet` (sha256:c4daf2febbff5b3bc6886de8c714ce6cdcf537ee94812d9d4f6d7e14b6478c6f); rows excluded (missing target/group/time): 0. Fold-0 sizes: train 476169, test 119043.
- Preprocessing (imputation, encoding, scaling) fitted on the training part only.

## Leakage risks and columns dropped
- drop_cols: `(none)`
- cat_cols: 31 columns (see manifest)
- anonymised features; -1 sentinels converted to missing on OpenML
