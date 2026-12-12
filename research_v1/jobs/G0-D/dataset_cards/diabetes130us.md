# diabetes130us  (highcard_rare, partition: confirm)

- Source: OpenML did 46922 v4 — https://www.openml.org/d/46922; task 363630 (suites: tabarena-v0.1)
- Licence (OpenML field): `CC BY 4.0`
- Domain: clinical (US hospital encounters 1999-2008)
- Raw file: `/home/user/rv1_data/raw/diabetes130us.parquet` sha256 `cdc97475b8071535f71e7f696aed097b17ff48a6d53a37bcaffe1c6e5ad40c38`; content hash `201a7238d66923bd…`; OpenML md5 `44b1975f531a75709635016145544fec`

## Why included
TabArena-v0.1; ICD-9 diagnosis codes diag_1..3 with hundreds of levels; early-readmission target.

## Target and metric
- Target: `EarlyReadmission` (binary); positive (minority) class `Yes` = 0.0880
- Primary metric: **log-loss** (binary classification -> log-loss (also AUROC/AUPRC/balanced accuracy - imbalanced)).

## Shape
- n=71518, d=47 features after drops (8 numeric, 39 categorical; max cardinality 758; top: diag_3=758;diag_2=725;diag_1=696;medical_specialty=70;discharge_disposition_id=26)
- Missing fraction (feature cells): 0.0410; target missing: 0; exact duplicate rows (features+target): 0; zero fraction of numeric cells: 0.3898; in-memory 3.5 MB

## Split rule
- `iid`: 3x5-fold stratified random CV (seed 20261212+r).
- Split file `/home/user/rv1_data/splits/diabetes130us.parquet` (sha256:64659c1406e31b39ee149606a516a6aa61d47e507a66162508a9917954fd5c72); rows excluded (missing target/group/time): 0. Fold-0 sizes: train 57214, test 14304.
- Preprocessing (imputation, encoding, scaling) fitted on the training part only.

## Leakage risks and columns dropped
- drop_cols: `(none)`
- cat_cols: 39 columns (see manifest)
- no patient id in this curated version (cannot group by patient)
