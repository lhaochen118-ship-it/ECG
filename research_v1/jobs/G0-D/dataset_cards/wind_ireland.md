# wind_ireland  (temporal, partition: screen)

- Source: OpenML did 503 v1 — https://www.openml.org/d/503; task 4831
- Licence (OpenML field): `Public`
- Domain: meteorology (Irish synoptic stations 1961-1978)
- Raw file: `/home/user/rv1_data/raw/wind_ireland.parquet` sha256 `90b1474bbd9851cfc0daa966877e4daa918a778e1c9b86d8de54a221161f52bf`; content hash `56ec7bf31a4af756…`; OpenML md5 `79202c457c559f7f95a1b6542a0e6bf6`

## Why included
Description: 'Each line corresponds to one day ... year, month, day, average wind speed at each station'. Target MAL station from the other stations.

## Target and metric
- Target: `MAL` (regression)
- Primary metric: **RMSE** (regression; target skewness 0.512 -> not heavy-tailed -> RMSE).

## Shape
- n=6574, d=13 features after drops (13 numeric, 0 categorical; max cardinality 0)
- Missing fraction (feature cells): 0.0000; target missing: 0; exact duplicate rows (features+target): 0; zero fraction of numeric cells: 0.0002; in-memory 0.6 MB
- Time column(s) `year;month;day` (order asc): range (61, 1, 1) .. (78, 12, 31) (year;month;day)

## Split rule
- `temporal`: forward-chaining: rows ordered by year;month;day (ascending), cut into 6 contiguous blocks (ties kept together); fold k=1..5 trains on blocks <k and tests on block k (expanding window); never shuffled.
- Split file `/home/user/rv1_data/splits/wind_ireland.parquet` (sha256:ceaaf127d348282b20d94029483cbcfca9b1b9b5448e6e290897c09ebada1459); rows excluded (missing target/group/time): 0. Fold-0 sizes: train 5479, test 1095.
- Preprocessing (imputation, encoding, scaling) fitted on the training part only.

## Leakage risks and columns dropped
- drop_cols: `year`
- cat_cols: 0 columns (see manifest)
- other stations' same-day speeds are contemporaneous predictors (nowcasting, not forecasting)
