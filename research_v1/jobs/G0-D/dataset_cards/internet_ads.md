# internet_ads  (high_dim, partition: confirm)

- Source: OpenML did 40978 v2 — https://www.openml.org/d/40978; task 167125 (suites: OpenML-CC18)
- Licence (OpenML field): `Public`
- Domain: web (image ad detection)
- Raw file: `/home/user/rv1_data/raw/internet_ads.parquet` sha256 `2cbe4d9b6975340463046d00af994ed63c832f9afc0ac8bbe8420d3e47e8940c`; content hash `32ddf3226a450133…`; OpenML md5 `4f8829d20c886c86de4bc06c4eeb5cc6`

## Why included
d=1558, almost all sparse binary url/alt/caption indicators.

## Target and metric
- Target: `class` (binary); positive (minority) class `ad` = 0.1400
- Primary metric: **log-loss** (binary classification -> log-loss (also AUROC/AUPRC/balanced accuracy - imbalanced)).

## Shape
- n=3279, d=1558 features after drops (3 numeric, 1555 categorical; max cardinality 2; top: url.zueri.ch=2;url.yahoo.co.uk=2;url.www.yahoo.co.uk=2;url.www.worlddrugstore.com=2;url.www.wednet.com=2)
- Missing fraction (feature cells): 0.0000; target missing: 0; exact duplicate rows (features+target): 857; zero fraction of numeric cells: 0.2759; in-memory 5.0 MB

## Split rule
- `iid`: 3x5-fold stratified random CV (seed 20261212+r).
- Split file `/home/user/rv1_data/splits/internet_ads.parquet` (sha256:43a2ea7adea1e5682743da4c89a44569d34ceb73d9eba4b805fb4dc7c1257e24); rows excluded (missing target/group/time): 0. Fold-0 sizes: train 2623, test 656.
- Preprocessing (imputation, encoding, scaling) fitted on the training part only.

## Leakage risks and columns dropped
- drop_cols: `(none)`
- cat_cols: 1555 columns (see manifest)
- height/width/aratio have missing values encoded on OpenML
- duplicate rows present (count in stats)
- 857 exact duplicate rows: report deduplicated sensitivity if relevant (§3.1).
