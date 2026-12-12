# kddcup09_appetency  (large_missing, partition: confirm)

- Source: OpenML did 46939 v2 — https://www.openml.org/d/46939; task 363683 (suites: tabarena-v0.1)
- Licence (OpenML field): `Public`
- Domain: telecom CRM (Orange KDD Cup 2009)
- Raw file: `/home/user/rv1_data/raw/kddcup09_appetency.parquet` sha256 `fef6e772a89743cd3b35954c61ea0128ddffe005c4305ed3ef5d67dae92d4fde`; content hash `efd5e0d6b8fb7a19…`; OpenML md5 `d8c4ff84954f0ed2fc5ab283eade19b1`

## Why included
TabArena-v0.1; n=50,000, 212 features, ~60% missing cells, ~1.8% positives, high-cardinality nominal vars.

## Target and metric
- Target: `appetency` (binary); positive (minority) class `1` = 0.0178
- Primary metric: **log-loss** (binary classification -> log-loss (also AUROC/AUPRC/balanced accuracy - imbalanced)).

## Shape
- n=50000, d=212 features after drops (174 numeric, 38 categorical; max cardinality 15416; top: Var214=15416;Var200=15416;Var217=13991;Var202=5714;Var199=5074)
- Missing fraction (feature cells): 0.6347; target missing: 0; exact duplicate rows (features+target): 0; zero fraction of numeric cells: 0.0694; in-memory 69.7 MB

## Split rule
- `iid`: 3x5-fold stratified random CV (seed 20261212+r).
- Split file `/home/user/rv1_data/splits/kddcup09_appetency.parquet` (sha256:df9725f15ddf7e8027317af87bc94b64e2ea07276305a943d02a982829bd5fb6); rows excluded (missing target/group/time): 0. Fold-0 sizes: train 40000, test 10000.
- Preprocessing (imputation, encoding, scaling) fitted on the training part only.

## Leakage risks and columns dropped
- drop_cols: `(none)`
- cat_cols: 38 columns (see manifest)
- the churn/upselling KDD09 tasks share the same X - do not add them as separate tasks
