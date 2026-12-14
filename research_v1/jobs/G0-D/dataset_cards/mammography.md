# mammography  (highcard_rare, partition: confirm)

- Source: OpenML did 310 v1 — https://www.openml.org/d/310; task 3483
- Licence (OpenML field): `Public`
- Domain: medical imaging (microcalcifications)
- Raw file: `/home/user/rv1_data/raw/mammography.parquet` sha256 `028a8872698a635bc6fd3adab8af4e8f2e621030487b911ee285f13efd3b5c08`; content hash `2e198ddd7d4f5eff…`; OpenML md5 `5feded5bcc067a737ec94f50ad42e93a`

## Why included
Rare positive class (~2.3%), n=11183, 6 numeric features.

## Target and metric
- Target: `class` (binary); positive (minority) class `1` = 0.0232
- Primary metric: **log-loss** (binary classification -> log-loss (also AUROC/AUPRC/balanced accuracy - imbalanced)).

## Shape
- n=11183, d=6 features after drops (6 numeric, 0 categorical; max cardinality 0)
- Missing fraction (feature cells): 0.0000; target missing: 0; exact duplicate rows (features+target): 3334; zero fraction of numeric cells: 0.0; in-memory 0.5 MB

## Split rule
- `iid`: 3x5-fold stratified random CV (seed 20261212+r).
- Split file `/home/user/rv1_data/splits/mammography.parquet` (sha256:34501836153f101cacf070aec98f865676faa3541e43b0bd80d10a2c51a8e16d); rows excluded (missing target/group/time): 0. Fold-0 sizes: train 8946, test 2237.
- Preprocessing (imputation, encoding, scaling) fitted on the training part only.

## Leakage risks and columns dropped
- drop_cols: `(none)`
- cat_cols: 0 columns (see manifest)
- features anonymised (attr1..attr6)
- 3334 exact duplicate rows: report deduplicated sensitivity if relevant (§3.1).
