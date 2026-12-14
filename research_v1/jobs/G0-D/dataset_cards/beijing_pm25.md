# beijing_pm25  (temporal, partition: confirm)

- Source: OpenML did 42891 v1 — https://www.openml.org/d/42891; no matching OpenML task
- Licence (OpenML field): `CC-BY`
- Domain: environment (Beijing PM2.5, 2010-2014)
- Raw file: `/home/user/rv1_data/raw/beijing_pm25.parquet` sha256 `1cd91c416ec96ed885174e2391c4859759f32d8d55d8b779bea34af941347f02`; content hash `61d057650f6cf99e…`; OpenML md5 `6fb4508b97a9cc6b78eb00a34f93f09d`

## Why included
Hourly PM2.5 at the US Embassy (documented hourly data) with explicit year/month/day/hour.

## Target and metric
- Target: `pm2.5` (regression)
- Primary metric: **RMSE** (regression; target skewness 1.802 -> not heavy-tailed -> RMSE).

## Shape
- n=43824, d=10 features after drops (9 numeric, 1 categorical; max cardinality 4; top: cbwd=4)
- Missing fraction (feature cells): 0.0000; target missing: 2067; exact duplicate rows (features+target): 0; zero fraction of numeric cells: 0.2263; in-memory 3.0 MB
- Time column(s) `year;month;day;hour` (order asc): range (2010, 1, 1, 0) .. (2014, 12, 31, 23) (year;month;day;hour)

## Split rule
- `temporal`: forward-chaining: rows ordered by year;month;day;hour (ascending), cut into 6 contiguous blocks (ties kept together); fold k=1..5 trains on blocks <k and tests on block k (expanding window); never shuffled.
- Split file `/home/user/rv1_data/splits/beijing_pm25.parquet` (sha256:aec964735d5506d57a82a47bd7fda508d70ce114f2b4c67e260e8c788f19c5bb); rows excluded (missing target/group/time): 2067. Fold-0 sizes: train 34798, test 6959.
- Preprocessing (imputation, encoding, scaling) fitted on the training part only.

## Leakage risks and columns dropped
- drop_cols: `No;year`
- cat_cols: 1 columns (see manifest)
- No is a row index - dropped
- target missing for ~2k hours - rows excluded from splits
- Iws/Is/Ir are cumulated hours of wind/snow/rain (running sums along the series)
