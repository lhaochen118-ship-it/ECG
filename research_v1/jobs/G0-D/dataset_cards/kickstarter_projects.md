# kickstarter_projects  (temporal, partition: confirm)

- Source: OpenML did 42076 v1 — https://www.openml.org/d/42076; no matching OpenML task
- Licence (OpenML field): `CC BY-NC-SA 4.0` — licence CC BY-NC-SA 4.0 (non-commercial; research use OK)
- Domain: crowdfunding (Kickstarter 2009-2018)
- Raw file: `/home/user/rv1_data/raw/kickstarter_projects.parquet` sha256 `56b9b9303dde876d29a8b772b53c068ec925bddbc17a291a35d8de6a972d7529`; content hash `27260466130ee408…`; OpenML md5 `39f29aec2980870c87447966a549fcf8`

## Why included
Explicit launched/deadline timestamps (description: columns self-explanatory). Binary target state stored as bool: counts (True=133,956 / False=197,719) match the Kaggle 2018 successful/failed counts, i.e. True = successful; other Kaggle states are absent in this version (inferred from counts, not documented).

## Target and metric
- Target: `state` (binary); positive (minority) class `True` = 0.4039
- Primary metric: **log-loss** (binary classification -> log-loss (also AUROC/AUPRC/balanced accuracy)).

## Shape
- n=331675, d=6 features after drops (2 numeric, 4 categorical; max cardinality 159; top: category=159;country=23;main_category=15;currency=14)
- Missing fraction (feature cells): 0.0000; target missing: 0; exact duplicate rows (features+target): 221812; zero fraction of numeric cells: 0.0; in-memory 62.6 MB
- Time column(s) `launched` (order asc): range 2009-04-21 21:02:48 .. 2017-12-29 03:22:32

## Split rule
- `temporal`: forward-chaining: rows ordered by launched (ascending), cut into 6 contiguous blocks (ties kept together); fold k=1..5 trains on blocks <k and tests on block k (expanding window); never shuffled.
- Split file `/home/user/rv1_data/splits/kickstarter_projects.parquet` (sha256:b74501650a0cc6a2d5d05cdf804a407693b4b170819d4bf97a7051f8e59a4925); rows excluded (missing target/group/time): 0. Fold-0 sizes: train 276396, test 55279.
- Preprocessing (imputation, encoding, scaling) fitted on the training part only.

## Leakage risks and columns dropped
- drop_cols: `ID;name;deadline;launched;pledged;backers;usd pledged;usd_pledged_real`
- cat_cols: 4 columns (see manifest)
- pledged/backers/usd pledged/usd_pledged_real are post-outcome - dropped
- name is free text (project title) - dropped
- deadline - launched duration is derivable (legit)
- ID is a project id - dropped
- 221812 exact duplicate rows: report deduplicated sensitivity if relevant (§3.1).
