# pbcseq  (grouped, partition: screen)

- Source: OpenML did 802 v2 — https://www.openml.org/d/802; task 3667
- Licence (OpenML field): `Public`
- Domain: clinical longitudinal (Mayo PBC trial)
- Raw file: `/home/user/rv1_data/raw/pbcseq.parquet` sha256 `b1929fae84818dfda13b20ba64b03791f7050ffbb2239364119c51949a80fdda`; content hash `648507252a63a90a…`; OpenML md5 `78f5b312a52be517f25e60e3f8dbded0`

## Why included
Repeated visits per patient; OpenML v1 description: 'prediction of short-term survival based on repeated patient visits', 312 trial cases. Group = case_number (patient).

## Target and metric
- Target: `binaryClass` (binary); positive (minority) class `N` = 0.4997
- Primary metric: **log-loss** (binary classification -> log-loss (also AUROC/AUPRC/balanced accuracy)).

## Shape
- n=1945, d=15 features after drops (10 numeric, 5 categorical; max cardinality 2; top: sex=2;presence_of_spiders=2;presence_of_hepatomegaly=2;presence_of_asictes=2;drug=2)
- Missing fraction (feature cells): 0.0388; target missing: 0; exact duplicate rows (features+target): 0; zero fraction of numeric cells: 0.072; in-memory 0.2 MB
- Group column `case_number`: 312 groups; rows/group min 1 / median 5.0 / max 16

## Split rule
- `group`: 3x5-fold group CV on case_number (groups shuffled with default_rng(20261212+r), greedy size-balanced); no group in both train and test.
- Split file `/home/user/rv1_data/splits/pbcseq.parquet` (sha256:e4ca8c403bb9e7c76bc753bb1d3aaf38f30636d4e4bca99f403bef7ac4985fc7); rows excluded (missing target/group/time): 0. Fold-0 sizes: train 1559, test 386.
- Preprocessing (imputation, encoding, scaling) fitted on the training part only.

## Leakage risks and columns dropped
- drop_cols: `case_number;status;number_of_days`
- cat_cols: 5 columns (see manifest)
- binaryClass is the v2 binarisation of status (v1 target) - status dropped
- number_of_days is follow-up / time-to-event and encodes the outcome - dropped
- target is constant within patient: patient overlap leaks the label -> GroupKFold mandatory
