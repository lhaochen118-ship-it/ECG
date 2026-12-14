# sick_thyroid  (iid_mixed, partition: screen)

- Source: OpenML did 38 v1 — https://www.openml.org/d/38; task 3021 (suites: OpenML-CC18)
- Licence (OpenML field): `Public`
- Domain: clinical (thyroid)
- Raw file: `/home/user/rv1_data/raw/sick_thyroid.parquet` sha256 `ca4dedcae3d4978c8428de256fca15017147766590c0a6cc30acb5e9f9b0f0fa`; content hash `0ac14c9a03f85867…`; OpenML md5 `ee5cb4b7f41a5f44b0cd234f675ab492`

## Why included
Mixed-type clinical task with missing lab values and a rare positive class (~6%); OpenML-CC18-era classic.

## Target and metric
- Target: `Class` (binary); positive (minority) class `sick` = 0.0612
- Primary metric: **log-loss** (binary classification -> log-loss (also AUROC/AUPRC/balanced accuracy - imbalanced)).

## Shape
- n=3772, d=28 features after drops (6 numeric, 22 categorical; max cardinality 5; top: referral_source=5;tumor=2;thyroid_surgery=2;sick=2;sex=2)
- Missing fraction (feature cells): 0.0217; target missing: 0; exact duplicate rows (features+target): 61; zero fraction of numeric cells: 0.0; in-memory 0.3 MB

## Split rule
- `iid`: 3x5-fold stratified random CV (seed 20261212+r).
- Split file `/home/user/rv1_data/splits/sick_thyroid.parquet` (sha256:741a30e650795763d76529b68110d85544e10f358d3ba25b2d101880ce98ccec); rows excluded (missing target/group/time): 0. Fold-0 sizes: train 3017, test 755.
- Preprocessing (imputation, encoding, scaling) fitted on the training part only.

## Leakage risks and columns dropped
- drop_cols: `TBG`
- cat_cols: 22 columns (see manifest)
- *_measured flags record which lab tests were ordered (proxy for clinician suspicion)
- TBG is 100% missing - dropped
- duplicate rows present (count in stats)
- 61 exact duplicate rows: report deduplicated sensitivity if relevant (§3.1).
