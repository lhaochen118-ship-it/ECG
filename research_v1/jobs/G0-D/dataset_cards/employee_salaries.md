# employee_salaries  (highcard_rare, partition: confirm)

- Source: OpenML did 42125 v14 — https://www.openml.org/d/42125; no matching OpenML task
- Licence (OpenML field): `Public Domain (CC0)`
- Domain: public-sector HR (Montgomery County 2016)
- Raw file: `/home/user/rv1_data/raw/employee_salaries.parquet` sha256 `505a745edf96fdcb98357acaeae2d75ccfb3ca37c7d773d62a2524cb94d90dfd`; content hash `ade91c4195868472…`; OpenML md5 `6b7f07d2953f8cf253ffcb3dab3d57af`

## Why included
Dirty high-cardinality categoricals (employee_position_title ~400 levels).

## Target and metric
- Target: `current_annual_salary` (regression)
- Primary metric: **RMSE** (regression; target skewness 0.875 -> not heavy-tailed -> RMSE).

## Shape
- n=9228, d=8 features after drops (1 numeric, 7 categorical; max cardinality 694; top: division=694;employee_position_title=385;underfilled_job_title=84;department_name=37;department=37)
- Missing fraction (feature cells): 0.1104; target missing: 0; exact duplicate rows (features+target): 1596; zero fraction of numeric cells: 0.0; in-memory 1.4 MB

## Split rule
- `iid`: 3x5-fold random CV (seed 20261212+r).
- Split file `/home/user/rv1_data/splits/employee_salaries.parquet` (sha256:4935efa3f07f6c0d4cbb326fe1675b831ed5f66c57a9e3bac1ef82d4e0baff96); rows excluded (missing target/group/time): 0. Fold-0 sizes: train 7382, test 1846.
- Preprocessing (imputation, encoding, scaling) fitted on the training part only.

## Leakage risks and columns dropped
- drop_cols: `full_name;2016_gross_pay_received;2016_overtime_pay;date_first_hired`
- cat_cols: 7 columns (see manifest)
- 2016_gross_pay_received / 2016_overtime_pay are realisations of the salary - dropped
- full_name identifies the person - dropped
- date_first_hired duplicates year_first_hired
- 1596 exact duplicate rows: report deduplicated sensitivity if relevant (§3.1).
