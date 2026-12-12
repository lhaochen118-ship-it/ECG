# ova_breast  (high_dim, partition: screen)

- Source: OpenML did 1128 v1 — https://www.openml.org/d/1128; task 3962
- Licence (OpenML field): `Public`
- Domain: genomics (microarray, Breast vs other tissues)
- Raw file: `/home/user/rv1_data/raw/ova_breast.parquet` sha256 `6faad508cdddddfc3c499fe8e7371ccf1c535bba4e320d40fc7b137e2ee7b42d`; content hash `59da4cfb2f015c40…`; OpenML md5 `8a7e2c9e1cb53295d074e03189b505bc`

## Why included
d=10935 > n=1545 (d>n case).

## Target and metric
- Target: `Tissue` (binary); positive (minority) class `Breast` = 0.2227
- Primary metric: **log-loss** (binary classification -> log-loss (also AUROC/AUPRC/balanced accuracy)).

## Shape
- n=1545, d=10935 features after drops (10935 numeric, 0 categorical; max cardinality 0)
- Missing fraction (feature cells): 0.0000; target missing: 0; exact duplicate rows (features+target): 0; zero fraction of numeric cells: 0.0; in-memory 128.9 MB

## Split rule
- `iid`: 3x5-fold stratified random CV (seed 20261212+r).
- Split file `/home/user/rv1_data/splits/ova_breast.parquet` (sha256:78cdd8b6554928ecd65eae390fc578790f07a5ca6ae76f0424615b45a9abfd56); rows excluded (missing target/group/time): 0. Fold-0 sizes: train 1236, test 309.
- Preprocessing (imputation, encoding, scaling) fitted on the training part only.

## Leakage risks and columns dropped
- drop_cols: `ID_REF`
- cat_cols: 0 columns (see manifest)
- ID_REF is an OpenML ignore attribute (sample id) - dropped
