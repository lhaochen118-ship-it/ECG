# mercedes_benz  (high_dim, partition: confirm)

- Source: OpenML did 42570 v2 — https://www.openml.org/d/42570; task 233215 (suites: AMLB-reg)
- Licence (OpenML field): `Public` — Kaggle competition data; OpenML licence 'Public'
- Domain: manufacturing (test-bench time)
- Raw file: `/home/user/rv1_data/raw/mercedes_benz.parquet` sha256 `ad70be680482340ed45cebd43dd216f946de6ebab8802a643bc3c6cb410a4ab8`; content hash `90ac37adabe01027…`; OpenML md5 `911ec27d0321a1ae709d81d052e6350d`

## Why included
d=376 (8 nominal + 368 binary), n=4209 regression.

## Target and metric
- Target: `y` (regression)
- Primary metric: **RMSE** (regression; target skewness 1.207 -> not heavy-tailed -> RMSE).

## Shape
- n=4209, d=376 features after drops (368 numeric, 8 categorical; max cardinality 47; top: X0=47;X2=44;X5=29;X1=27;X8=25)
- Missing fraction (feature cells): 0.0000; target missing: 0; exact duplicate rows (features+target): 1; zero fraction of numeric cells: 0.8423; in-memory 1.6 MB

## Split rule
- `iid`: 3x5-fold random CV (seed 20261212+r).
- Split file `/home/user/rv1_data/splits/mercedes_benz.parquet` (sha256:c36e854a523382b6550c8b638d11fda3a0c92a5a19d1539cd815346d539020a4); rows excluded (missing target/group/time): 0. Fold-0 sizes: train 3367, test 842.
- Preprocessing (imputation, encoding, scaling) fitted on the training part only.

## Leakage risks and columns dropped
- drop_cols: `ID`
- cat_cols: 8 columns (see manifest)
- ID is the row id - dropped
- many constant / duplicated binary columns
- one extreme outlier in y
- 1 exact duplicate rows: report deduplicated sensitivity if relevant (§3.1).
