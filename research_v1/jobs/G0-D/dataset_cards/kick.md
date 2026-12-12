# kick  (highcard_rare, partition: screen)

- Source: OpenML did 41162 v1 — https://www.openml.org/d/41162; task 359991 (suites: AMLB-clf)
- Licence (OpenML field): `CC0`
- Domain: used-car auctions (Carvana 'bad buy')
- Raw file: `/home/user/rv1_data/raw/kick.parquet` sha256 `c79e0f77dbdd3a1d422acdaa1c59c36051be6111129a61dce0473e5a270f430e`; content hash `b70b6a9c42c2aa69…`; OpenML md5 `41360a49eb0efcb1ba67ea12f939ae4e`

## Why included
High-cardinality nominal Model/SubModel/Trim/zip/buyer columns, missing values, ~12% positives.

## Target and metric
- Target: `IsBadBuy` (binary); positive (minority) class `1` = 0.1230
- Primary metric: **log-loss** (binary classification -> log-loss (also AUROC/AUPRC/balanced accuracy - imbalanced)).

## Shape
- n=72983, d=32 features after drops (14 numeric, 18 categorical; max cardinality 1063; top: Model=1063;SubModel=863;VNZIP1=153;Trim=134;BYRNO=74)
- Missing fraction (feature cells): 0.0639; target missing: 0; exact duplicate rows (features+target): 0; zero fraction of numeric cells: 0.005; in-memory 9.0 MB

## Split rule
- `iid`: 3x5-fold stratified random CV (seed 20261212+r).
- Split file `/home/user/rv1_data/splits/kick.parquet` (sha256:f1018966790530f6b2cda9bd81704e6f532117cabe57ae807e1a790670b0666e); rows excluded (missing target/group/time): 0. Fold-0 sizes: train 58386, test 14597.
- Preprocessing (imputation, encoding, scaling) fitted on the training part only.

## Leakage risks and columns dropped
- drop_cols: `(none)`
- cat_cols: 18 columns (see manifest)
- WheelTypeID duplicates WheelType
- PurchDate is a purchase timestamp (dataset is also temporal)
