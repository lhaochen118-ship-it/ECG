# avocado_sales  (grouped, partition: confirm)

- Source: OpenML did 43927 v1 — https://www.openml.org/d/43927; task 362418
- Licence (OpenML field): `public` — licence field 'public' (no named licence)
- Domain: retail prices (US avocado markets)
- Raw file: `/home/user/rv1_data/raw/avocado_sales.parquet` sha256 `b82ac4ee6da0ff66cb08464840698fb99882556013cd9e5a7443b9a6aae0e90a`; content hash `858f10bd357eeab0…`; OpenML md5 `7f19b0de1ea562bb02488d0e7c32569b`

## Why included
Weekly prices in 'multiple US markets' (description); group = region (market). Also has year/month/day.

## Target and metric
- Target: `AveragePrice` (regression)
- Primary metric: **RMSE** (regression; target skewness 0.58 -> not heavy-tailed -> RMSE).

## Shape
- n=18249, d=12 features after drops (11 numeric, 1 categorical; max cardinality 2; top: type=2)
- Missing fraction (feature cells): 0.0000; target missing: 0; exact duplicate rows (features+target): 0; zero fraction of numeric cells: 0.1016; in-memory 1.5 MB
- Group column `region`: 54 groups; rows/group min 335 / median 338.0 / max 338

## Split rule
- `group`: 3x5-fold group CV on region (groups shuffled with default_rng(20261212+r), greedy size-balanced); no group in both train and test.
- Split file `/home/user/rv1_data/splits/avocado_sales.parquet` (sha256:aced8bf3437c12ad5da783e328f12863ba97e5eb4ae249adf016e197eccf8448); rows excluded (missing target/group/time): 0. Fold-0 sizes: train 14531, test 3718.
- Preprocessing (imputation, encoding, scaling) fitted on the training part only.

## Leakage risks and columns dropped
- drop_cols: `region`
- cat_cols: 1 columns (see manifest)
- aggregate regions (TotalUS, West, California, ...) are sums of other markets -> information overlap across groups
- Total Volume ~= PLU volumes + Total Bags (identity among features)
- the same week appears in every region -> shared market shocks across groups
