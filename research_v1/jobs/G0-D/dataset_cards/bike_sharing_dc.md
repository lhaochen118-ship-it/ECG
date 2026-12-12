# bike_sharing_dc  (temporal, partition: screen)

- Source: OpenML did 42712 v2 — https://www.openml.org/d/42712; task 317615
- Licence (OpenML field): `Public`
- Domain: transport (Capital Bikeshare 2011-2012)
- Raw file: `/home/user/rv1_data/raw/bike_sharing_dc.parquet` sha256 `103066ed3cd4f75a79d5298fe8226fd87fc7354a40fd847dbd5da9a1ead66c84`; content hash `3021e83740f39fd7…`; OpenML md5 `d1f84b9ec74c54c1dfbca165452a5154`

## Why included
Hourly rentals; description documents the 2011-2012 log; explicit year/month/hour columns.

## Target and metric
- Target: `count` (regression)
- Primary metric: **RMSE** (regression; target skewness 1.277 -> not heavy-tailed -> RMSE).

## Shape
- n=17379, d=11 features after drops (7 numeric, 4 categorical; max cardinality 4; top: weather=4;season=4;workingday=2;holiday=2)
- Missing fraction (feature cells): 0.0000; target missing: 0; exact duplicate rows (features+target): 2; zero fraction of numeric cells: 0.0447; in-memory 1.1 MB
- Time column(s) `year;month` (order asc): range (0, 1) .. (1, 12) (year;month)

## Split rule
- `temporal`: forward-chaining: rows ordered by year;month (ascending), cut into 6 contiguous blocks (ties kept together); fold k=1..5 trains on blocks <k and tests on block k (expanding window); never shuffled.
- Split file `/home/user/rv1_data/splits/bike_sharing_dc.parquet` (sha256:0d30173b8fdc56a2390b28a9b6832c2a74ffdbc2df66741c275ec5cd100c3953); rows excluded (missing target/group/time): 0. Fold-0 sizes: train 14491, test 2888.
- Preprocessing (imputation, encoding, scaling) fitted on the training part only.

## Leakage risks and columns dropped
- drop_cols: `casual;registered;year`
- cat_cols: 4 columns (see manifest)
- casual + registered = count - dropped (OpenML ignore attributes)
- no day-of-month column: forward split resolution is one month
- temp and feel_temp nearly collinear
- 2 exact duplicate rows: report deduplicated sensitivity if relevant (§3.1).
