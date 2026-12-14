# online_news  (temporal, partition: screen)

- Source: OpenML did 4545 v1 — https://www.openml.org/d/4545; task 360093
- Licence (OpenML field): `Public`
- Domain: online media (Mashable)
- Raw file: `/home/user/rv1_data/raw/online_news.parquet` sha256 `82de542104d1daec100ebe32ed1191ff7b3aa66751127660e2b3ed7aa0090727`; content hash `e4791b89ef6e9776…`; OpenML md5 `8ce4d8638234e133202cb3a3f6e11899`

## Why included
UCI Online News Popularity; description documents timedelta = days between publication and acquisition (publication order = descending timedelta).

## Target and metric
- Target: `shares` (regression)
- Primary metric: **MAE** (regression; target skewness 33.964 -> heavy-tailed (|skew|>2) -> MAE).

## Shape
- n=39644, d=58 features after drops (58 numeric, 0 categorical; max cardinality 0)
- Missing fraction (feature cells): 0.0000; target missing: 0; exact duplicate rows (features+target): 0; zero fraction of numeric cells: 0.287; in-memory 15.8 MB
- Time column(s) `timedelta` (order desc): range 8.0 .. 731.0

## Split rule
- `temporal`: forward-chaining: rows ordered by timedelta (descending), cut into 6 contiguous blocks (ties kept together); fold k=1..5 trains on blocks <k and tests on block k (expanding window); never shuffled.
- Split file `/home/user/rv1_data/splits/online_news.parquet` (sha256:44255c8fe20040c14dab06fffbce3003cb2b7135c7a1aa5f256d0db9eb96a971); rows excluded (missing target/group/time): 0. Fold-0 sizes: train 33093, test 6551.
- Preprocessing (imputation, encoding, scaling) fitted on the training part only.

## Leakage risks and columns dropped
- drop_cols: `url;timedelta`
- cat_cols: 0 columns (see manifest)
- url contains the publication date and is an ID - dropped
- timedelta documented as non-predictive; ordering only
- kw_*/self_reference_* statistics computed at acquisition time (possible look-ahead)
