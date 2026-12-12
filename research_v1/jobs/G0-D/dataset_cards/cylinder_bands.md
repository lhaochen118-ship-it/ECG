# cylinder_bands  (iid_mixed, partition: confirm)

- Source: OpenML did 6332 v2 — https://www.openml.org/d/6332; task 14954 (suites: OpenML-CC18)
- Licence (OpenML field): `Public`
- Domain: manufacturing (rotogravure printing)
- Raw file: `/home/user/rv1_data/raw/cylinder_bands.parquet` sha256 `4dacb440c36b32046f2921eed3c4c19e8dda13f66076692e0ddaa4522d278563`; content hash `617c7f8f4f58153b…`; OpenML md5 `59ec3d17d1fb9fa79c3108a7a5a9bc5e`

## Why included
Mixed-type process-delay task (numeric process settings + nominal ink/paper types) with missing values.

## Target and metric
- Target: `band_type` (binary); positive (minority) class `band` = 0.4222
- Primary metric: **log-loss** (binary classification -> log-loss (also AUROC/AUPRC/balanced accuracy)).

## Shape
- n=540, d=36 features after drops (17 numeric, 19 categorical; max cardinality 71; top: customer=71;caliper=20;press=8;current_density=7;paper_mill_location=5)
- Missing fraction (feature cells): 0.0514; target missing: 0; exact duplicate rows (features+target): 0; zero fraction of numeric cells: 0.1122; in-memory 0.1 MB

## Split rule
- `iid`: 3x5-fold stratified random CV (seed 20261212+r).
- Split file `/home/user/rv1_data/splits/cylinder_bands.parquet` (sha256:f498195cf5d88f27c8c3a4412a666595360989eda0a71edaf86f8044eeebb2ee); rows excluded (missing target/group/time): 0. Fold-0 sizes: train 432, test 108.
- Preprocessing (imputation, encoding, scaling) fitted on the training part only.

## Leakage risks and columns dropped
- drop_cols: `timestamp;cylinder_number;job_number`
- cat_cols: 19 columns (see manifest)
- timestamp/cylinder_number are OpenML ignore attributes (ID-like) - dropped
- job_number is a job identifier - dropped; repeated jobs may make rows non-independent
- customer has many levels relative to n
