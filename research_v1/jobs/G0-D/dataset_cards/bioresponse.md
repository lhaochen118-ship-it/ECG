# bioresponse  (high_dim, partition: screen)

- Source: OpenML did 46912 v4 — https://www.openml.org/d/46912; task 363620 (suites: tabarena-v0.1)
- Licence (OpenML field): `Public Domain`
- Domain: chemistry (molecular bioresponse)
- Raw file: `/home/user/rv1_data/raw/bioresponse.parquet` sha256 `8a2365d4154d44443e664777d8ce22d3ff002e7e92ca416f92e4b88dd2d38cfa`; content hash `977bfe60ed26812a…`; OpenML md5 `3cb639b0f5434e0a9ad236ae0cbab2da`

## Why included
TabArena-v0.1; d=1776 molecular descriptors, n=3751.

## Target and metric
- Target: `MoleculeElicitsResponse` (binary); positive (minority) class `No` = 0.4577
- Primary metric: **log-loss** (binary classification -> log-loss (also AUROC/AUPRC/balanced accuracy)).

## Shape
- n=3751, d=1776 features after drops (1776 numeric, 0 categorical; max cardinality 0)
- Missing fraction (feature cells): 0.0000; target missing: 0; exact duplicate rows (features+target): 0; zero fraction of numeric cells: 0.8396; in-memory 29.9 MB

## Split rule
- `iid`: 3x5-fold stratified random CV (seed 20261212+r).
- Split file `/home/user/rv1_data/splits/bioresponse.parquet` (sha256:8bbf1b7be84609a3ed1d2c7c7ed69c3f28a49a6fdec611f8be1827ec830689f3); rows excluded (missing target/group/time): 0. Fold-0 sizes: train 3000, test 751.
- Preprocessing (imputation, encoding, scaling) fitted on the training part only.

## Leakage risks and columns dropped
- drop_cols: `(none)`
- cat_cols: 0 columns (see manifest)
- near-duplicate molecules possible
