# eucalyptus  (grouped, partition: screen)

- Source: OpenML did 990 v2 — https://www.openml.org/d/990; task 3853
- Licence (OpenML field): `Public`
- Domain: forestry / soil conservation trials
- Raw file: `/home/user/rv1_data/raw/eucalyptus.parquet` sha256 `b3d5d072b3730ec240743f4e3fe7bb0542712359bbdb6c5bfc420c7ae017d851`; content hash `a80cdf90b94d5aec…`; OpenML md5 `a0eab6ad42f21d877d752f0ae38d9baa`

## Why included
Seedlot trials replicated at documented sites (v1 description: replicates at a site); group = Abbrev (site). Binary v2 target (majority Utility class vs rest).

## Target and metric
- Target: `binaryClass` (binary); positive (minority) class `P` = 0.2908
- Primary metric: **log-loss** (binary classification -> log-loss (also AUROC/AUPRC/balanced accuracy)).

## Shape
- n=736, d=15 features after drops (14 numeric, 1 categorical; max cardinality 27; top: Sp=27)
- Missing fraction (feature cells): 0.0406; target missing: 0; exact duplicate rows (features+target): 0; zero fraction of numeric cells: 0.0008; in-memory 0.1 MB
- Group column `Abbrev`: 16 groups; rows/group min 5 / median 51.0 / max 84

## Split rule
- `group`: 3x5-fold group CV on Abbrev (groups shuffled with default_rng(20261212+r), greedy size-balanced); no group in both train and test.
- Split file `/home/user/rv1_data/splits/eucalyptus.parquet` (sha256:f59b8d1f0c97598459d653e64f0460bf09dc38f4ef31a1ccf33a9daf5fe3c9ec); rows excluded (missing target/group/time): 0. Fold-0 sizes: train 578, test 158.
- Preprocessing (imputation, encoding, scaling) fitted on the training part only.

## Leakage risks and columns dropped
- drop_cols: `Abbrev;Locality;Map_Ref;Latitude`
- cat_cols: 1 columns (see manifest)
- Locality/Map_Ref/Latitude are 1:1 site descriptors - dropped with the group id
- binaryClass = majority Utility class vs rest (OpenML v2 binarisation)
- Rep (replicate) is within-site
