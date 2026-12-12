# diamonds  (large_missing, partition: screen)

- Source: OpenML did 46923 v9 — https://www.openml.org/d/46923; task 363631 (suites: tabarena-v0.1)
- Licence (OpenML field): `MIT License`
- Domain: retail (diamond prices)
- Raw file: `/home/user/rv1_data/raw/diamonds.parquet` sha256 `b306e0edf64cb53a12a6d437e18e778a99ff5a9b28a7da2cb41b9418c923fef8`; content hash `f8194cbeaf7e558b…`; OpenML md5 `cd5f91b70b25780d8dcce8d4dbdc6e41`

## Why included
TabArena-v0.1 regression; n=53,940.

## Target and metric
- Target: `price` (regression)
- Primary metric: **RMSE** (regression; target skewness 1.618 -> not heavy-tailed -> RMSE).

## Shape
- n=53940, d=9 features after drops (6 numeric, 3 categorical; max cardinality 8; top: clarity=8;color=7;cut=5)
- Missing fraction (feature cells): 0.0000; target missing: 0; exact duplicate rows (features+target): 146; zero fraction of numeric cells: 0.0001; in-memory 3.0 MB

## Split rule
- `iid`: 3x5-fold random CV (seed 20261212+r).
- Split file `/home/user/rv1_data/splits/diamonds.parquet` (sha256:603d60ab9ff9fe576ea79d0db58c89f2404518f1adefc5b2d63fad6f23ae2c0f); rows excluded (missing target/group/time): 0. Fold-0 sizes: train 43152, test 10788.
- Preprocessing (imputation, encoding, scaling) fitted on the training part only.

## Leakage risks and columns dropped
- drop_cols: `(none)`
- cat_cols: 3 columns (see manifest)
- x/y/z are physical dimensions tightly linked to carat; duplicate rows present (count in stats)
- 146 exact duplicate rows: report deduplicated sensitivity if relevant (§3.1).
