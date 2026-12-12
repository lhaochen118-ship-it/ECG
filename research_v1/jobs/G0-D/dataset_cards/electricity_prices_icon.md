# electricity_prices_icon  (temporal, partition: confirm)

- Source: OpenML did 1168 v1 — https://www.openml.org/d/1168; task 5345
- Licence (OpenML field): `Public`
- Domain: energy market (Irish SEM, ICON challenge 2011-2013)
- Raw file: `/home/user/rv1_data/raw/electricity_prices_icon.parquet` sha256 `49205353c4c81ddcefed402ad36e66ddf1990dcd8ea7fc47361891cd2fb062c9`; content hash `b5e507cf4861cf96…`; OpenML md5 `c05ca76f6505628437d4ebe436366768`

## Why included
ICON forecasting challenge; explicit Year/Month/Day/PeriodOfDay (DateTime is an OpenML ignore attribute).

## Target and metric
- Target: `SMPEP2` (regression)
- Primary metric: **MAE** (regression; target skewness 5.036 -> heavy-tailed (|skew|>2) -> MAE).

## Shape
- n=38014, d=15 features after drops (14 numeric, 1 categorical; max cardinality 15; top: Holiday=15)
- Missing fraction (feature cells): 0.0011; target missing: 2; exact duplicate rows (features+target): 0; zero fraction of numeric cells: 0.0809; in-memory 4.0 MB
- Time column(s) `Year;Month;Day;PeriodOfDay` (order asc): range (2011.0, 11.0, 1.0, 0.0) .. (2013.0, 12.0, 31.0, 47.0) (Year;Month;Day;PeriodOfDay)

## Split rule
- `temporal`: forward-chaining: rows ordered by Year;Month;Day;PeriodOfDay (ascending), cut into 6 contiguous blocks (ties kept together); fold k=1..5 trains on blocks <k and tests on block k (expanding window); never shuffled.
- Split file `/home/user/rv1_data/splits/electricity_prices_icon.parquet` (sha256:0700cb334ae32d960c1a188d9c90c85561244800c9c5485841abe06a32676f6f); rows excluded (missing target/group/time): 2. Fold-0 sizes: train 31677, test 6335.
- Preprocessing (imputation, encoding, scaling) fitted on the training part only.

## Leakage risks and columns dropped
- drop_cols: `DateTime;Year`
- cat_cols: 1 columns (see manifest)
- DateTime is dd/mm/yyyy text - dropped; order by Year,Month,Day,PeriodOfDay
- SystemLoadEP2 and ActualWindProduction are ex-post quantities realised with the target
- SMPEA is the ex-ante price forecast (legitimate)
