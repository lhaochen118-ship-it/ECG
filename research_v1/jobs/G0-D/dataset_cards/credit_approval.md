# credit_approval  (iid_mixed, partition: screen)

- Source: OpenML did 29 v1 — https://www.openml.org/d/29; task 29 (suites: OpenML-CC18)
- Licence (OpenML field): `Public`
- Domain: consumer credit (anonymised)
- Raw file: `/home/user/rv1_data/raw/credit_approval.parquet` sha256 `4347c938d4dc6695823d178a43f438dc0da8871acb03a2a8239f46ef72cb0399`; content hash `8ac26f494bb91784…`; OpenML md5 `a948be968270a823fce432227c1aa36e`

## Why included
Small mixed-type credit-application task (6 numeric, 9 nominal) with missing values; OpenML-CC18 member.

## Target and metric
- Target: `class` (binary); positive (minority) class `+` = 0.4449
- Primary metric: **log-loss** (binary classification -> log-loss (also AUROC/AUPRC/balanced accuracy)).

## Shape
- n=690, d=15 features after drops (6 numeric, 9 categorical; max cardinality 14; top: A6=14;A7=9;A5=3;A4=3;A13=3)
- Missing fraction (feature cells): 0.0065; target missing: 0; exact duplicate rows (features+target): 0; zero fraction of numeric cells: 0.22; in-memory 0.0 MB

## Split rule
- `iid`: 3x5-fold stratified random CV (seed 20261212+r).
- Split file `/home/user/rv1_data/splits/credit_approval.parquet` (sha256:8bedcfacbdea192ba46c6d65f68a35cd733a63e4969e3faa51ba1c126a52cb07); rows excluded (missing target/group/time): 0. Fold-0 sizes: train 552, test 138.
- Preprocessing (imputation, encoding, scaling) fitted on the training part only.

## Leakage risks and columns dropped
- drop_cols: `(none)`
- cat_cols: 9 columns (see manifest)
- attribute names anonymised (A1-A15): semantic leakage cannot be ruled out
