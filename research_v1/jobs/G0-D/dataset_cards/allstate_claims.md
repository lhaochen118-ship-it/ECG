# allstate_claims  (highcard_rare, partition: confirm)

- Source: OpenML did 42571 v1 — https://www.openml.org/d/42571; task 233212 (suites: AMLB-reg)
- Licence (OpenML field): `Public` — Kaggle competition data; OpenML licence 'Public'
- Domain: insurance claims severity
- Raw file: `/home/user/rv1_data/raw/allstate_claims.parquet` sha256 `b064f446be72a55c83f6e656f7cf171662abea720cf561bbb5dd06a654c2dad0`; content hash `e729c904e426ac25…`; OpenML md5 `70a238891416643efa444110075284f5`

## Why included
116 nominal columns (max ~326 levels), n=188k, heavy-tailed loss.

## Target and metric
- Target: `loss` (regression)
- Primary metric: **MAE** (regression; target skewness 3.795 -> heavy-tailed (|skew|>2) -> MAE).

## Shape
- n=188318, d=130 features after drops (14 numeric, 116 categorical; max cardinality 326; top: cat116=326;cat110=131;cat109=84;cat113=61;cat112=51)
- Missing fraction (feature cells): 0.0000; target missing: 0; exact duplicate rows (features+target): 0; zero fraction of numeric cells: 0.0001; in-memory 44.2 MB

## Split rule
- `iid`: 3x5-fold random CV (seed 20261212+r).
- Split file `/home/user/rv1_data/splits/allstate_claims.parquet` (sha256:ca0abeec57b7b66b2935f7424a8bbb1c5eb6a1ee8312c141546540acbe34c012); rows excluded (missing target/group/time): 0. Fold-0 sizes: train 150654, test 37664.
- Preprocessing (imputation, encoding, scaling) fitted on the training part only.

## Leakage risks and columns dropped
- drop_cols: `id`
- cat_cols: 116 columns (see manifest)
- id is the row id - dropped
