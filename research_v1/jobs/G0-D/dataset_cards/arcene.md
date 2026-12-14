# arcene  (high_dim, partition: confirm)

- Source: OpenML did 41157 v2 — https://www.openml.org/d/41157; task 190412 (suites: AMLB-clf)
- Licence (OpenML field): `Public`
- Domain: proteomics (mass spectrometry, NIPS 2003 FS challenge)
- Raw file: `/home/user/rv1_data/raw/arcene.parquet` sha256 `09af89856317fe838d4dbe209639cb3c5b7639f594954602f8f8b84bdd92ab88`; content hash `5a0cc2c0653ac9f6…`; OpenML md5 `5e5a8e5953aeb104f2edd60d9106a3d0`

## Why included
d=10000 >> n=100 (d>n case); includes probe (distractor) features by design.

## Target and metric
- Target: `class` (binary); positive (minority) class `1` = 0.4400
- Primary metric: **log-loss** (binary classification -> log-loss (also AUROC/AUPRC/balanced accuracy)).

## Shape
- n=100, d=10000 features after drops (10000 numeric, 0 categorical; max cardinality 0)
- Missing fraction (feature cells): 0.0000; target missing: 0; exact duplicate rows (features+target): 0; zero fraction of numeric cells: 0.4591; in-memory 3.6 MB

## Split rule
- `iid`: 3x5-fold stratified random CV (seed 20261212+r).
- Split file `/home/user/rv1_data/splits/arcene.parquet` (sha256:d9a5d49cf6ec361b33a918592121debc93813e0d00367e593f2da4a1049f68ac); rows excluded (missing target/group/time): 0. Fold-0 sizes: train 80, test 20.
- Preprocessing (imputation, encoding, scaling) fitted on the training part only.

## Leakage risks and columns dropped
- drop_cols: `(none)`
- cat_cols: 0 columns (see manifest)
- only the 100-row challenge training split is on OpenML -> very high variance
