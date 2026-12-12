# give_me_some_credit  (large_missing, partition: confirm)

- Source: OpenML did 46929 v1 — https://www.openml.org/d/46929; task 363673 (suites: tabarena-v0.1)
- Licence (OpenML field): `Public`
- Domain: consumer credit
- Raw file: `/home/user/rv1_data/raw/give_me_some_credit.parquet` sha256 `44210cade4abcd99a09442e0ffbfd8f70614831d2c532ece1ae76a53ae153b5d`; content hash `a5e727ec29b93fec…`; OpenML md5 `6d013a631b97b13d5372f097697e25a1`

## Why included
TabArena-v0.1; n=150,000 with missing MonthlyIncome / dependents.

## Target and metric
- Target: `FinancialDistressNextTwoYears` (binary); positive (minority) class `Yes` = 0.0668
- Primary metric: **log-loss** (binary classification -> log-loss (also AUROC/AUPRC/balanced accuracy - imbalanced)).

## Shape
- n=150000, d=10 features after drops (10 numeric, 0 categorical; max cardinality 0)
- Missing fraction (feature cells): 0.0224; target missing: 0; exact duplicate rows (features+target): 609; zero fraction of numeric cells: 0.3811; in-memory 5.6 MB

## Split rule
- `iid`: 3x5-fold stratified random CV (seed 20261212+r).
- Split file `/home/user/rv1_data/splits/give_me_some_credit.parquet` (sha256:410f80d8d325da8027664c4a87c964da1b9b45c2d7d6dc1c4998c8259c99f1e0); rows excluded (missing target/group/time): 0. Fold-0 sizes: train 120000, test 30000.
- Preprocessing (imputation, encoding, scaling) fitted on the training part only.

## Leakage risks and columns dropped
- drop_cols: `(none)`
- cat_cols: 0 columns (see manifest)
- past-due count columns contain sentinel codes 96/98
- 609 exact duplicate rows: report deduplicated sensitivity if relevant (§3.1).
