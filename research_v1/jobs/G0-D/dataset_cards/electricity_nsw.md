# electricity_nsw  (temporal, partition: screen)

- Source: OpenML did 151 v1 — https://www.openml.org/d/151; task 219 (suites: OpenML-CC18)
- Licence (OpenML field): `Public`
- Domain: energy market (NSW, 1996-1998)
- Raw file: `/home/user/rv1_data/raw/electricity_nsw.parquet` sha256 `94f0f6f63771a2e380db1d138195542a83789ad8193643f6187fdf82020cdf5d`; content hash `1028d15ad46ae8b1…`; OpenML md5 `8ca97867d960ae029ae3a9ac2c923d34`

## Why included
ELEC2: description documents 45,312 half-hour instances 'dated from 7 May 1996 to 5 December 1998' (date normalised to [0,1]) and period of day.

## Target and metric
- Target: `class` (binary); positive (minority) class `UP` = 0.4245
- Primary metric: **log-loss** (binary classification -> log-loss (also AUROC/AUPRC/balanced accuracy)).

## Shape
- n=45312, d=7 features after drops (6 numeric, 1 categorical; max cardinality 7; top: day=7)
- Missing fraction (feature cells): 0.0000; target missing: 0; exact duplicate rows (features+target): 1; zero fraction of numeric cells: 0.0037; in-memory 2.5 MB
- Time column(s) `date;period` (order asc): range (0.0, 0.0) .. (1.0, 1.0) (date;period)

## Split rule
- `temporal`: forward-chaining: rows ordered by date;period (ascending), cut into 6 contiguous blocks (ties kept together); fold k=1..5 trains on blocks <k and tests on block k (expanding window); never shuffled.
- Split file `/home/user/rv1_data/splits/electricity_nsw.parquet` (sha256:f825110bcfd0eae2c3dd671cb33ecf4982d6d50f47ef11c72dad0844c3c5e942); rows excluded (missing target/group/time): 0. Fold-0 sizes: train 37760, test 7552.
- Preprocessing (imputation, encoding, scaling) fitted on the training part only.

## Leakage risks and columns dropped
- drop_cols: `date`
- cat_cols: 1 columns (see manifest)
- class = price UP/DOWN vs 24h moving average (defined from past prices)
- date used only for ordering
- strong autocorrelation -> forward split mandatory
- 1 exact duplicate rows: report deduplicated sensitivity if relevant (§3.1).
