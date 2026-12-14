# click_prediction  (highcard_rare, partition: screen)

- Source: OpenML did 1220 v5 — https://www.openml.org/d/1220; task 7295
- Licence (OpenML field): `Public`
- Domain: online advertising (KDD Cup 2012, Tencent)
- Raw file: `/home/user/rv1_data/raw/click_prediction.parquet` sha256 `ae9b3d1879653705b7f6c623f583d485adc68f2efd5ab5d31e756a6841dcf897`; content hash `f8503ed228ed9bf0…`; OpenML md5 `2d0de4e34d32f9baf601ca3c917a9187`

## Why included
High-cardinality ID categoricals (ad, advertiser, keyword, title, description, user).

## Target and metric
- Target: `click` (binary); positive (minority) class `1` = 0.1684
- Primary metric: **log-loss** (binary classification -> log-loss (also AUROC/AUPRC/balanced accuracy - imbalanced)).

## Shape
- n=39948, d=9 features after drops (3 numeric, 6 categorical; max cardinality 30114; top: user_id=30114;title_id=25321;description_id=22381;keyword_id=19803;ad_id=19228)
- Missing fraction (feature cells): 0.0000; target missing: 0; exact duplicate rows (features+target): 166; zero fraction of numeric cells: 0.0; in-memory 2.9 MB

## Split rule
- `iid`: 3x5-fold stratified random CV (seed 20261212+r).
- Split file `/home/user/rv1_data/splits/click_prediction.parquet` (sha256:2b16abe14ffd44e7758ed17c2a169c3088c0ef660a970a6445be136a7984caff); rows excluded (missing target/group/time): 0. Fold-0 sizes: train 31958, test 7990.
- Preprocessing (imputation, encoding, scaling) fitted on the training part only.

## Leakage risks and columns dropped
- drop_cols: `url_hash;query_id`
- cat_cols: 6 columns (see manifest)
- url_hash/query_id are OpenML ignore attributes - dropped
- majority class downsampled to ~5:1 (base rate is not the population rate)
- user_id 0 = unknown user
- 166 exact duplicate rows: report deduplicated sensitivity if relevant (§3.1).
