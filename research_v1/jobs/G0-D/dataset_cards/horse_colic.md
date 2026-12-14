# horse_colic  (iid_mixed, partition: screen)

- Source: OpenML did 27 v2 — https://www.openml.org/d/27; task 27
- Licence (OpenML field): `Public`
- Domain: veterinary clinical
- Raw file: `/home/user/rv1_data/raw/horse_colic.parquet` sha256 `3eb8ad3cbcd9f3e2dd83158e1e32b7558ec60e85502dea7d2f43735a1ec7b127`; content hash `270e2938a0af50f5…`; OpenML md5 `17380a1a6a64e6069ea28a3409a094b2`

## Why included
Small clinical mixed-type task with ~30% missing cells; target = whether the lesion was surgical.

## Target and metric
- Target: `surgical_lesion` (binary); positive (minority) class `no` = 0.3696
- Primary metric: **log-loss** (binary classification -> log-loss (also AUROC/AUPRC/balanced accuracy)).

## Shape
- n=368, d=21 features after drops (7 numeric, 14 categorical; max cardinality 6; top: mucous_membranes=6;pain=5;abdomen=5;temp_extremities=4;rectal_examination=4)
- Missing fraction (feature cells): 0.2491; target missing: 0; exact duplicate rows (features+target): 12; zero fraction of numeric cells: 0.0; in-memory 0.0 MB

## Split rule
- `iid`: 3x5-fold stratified random CV (seed 20261212+r).
- Split file `/home/user/rv1_data/splits/horse_colic.parquet` (sha256:87acc837daf2fa32c2a0979b0672f5fb63573817494ba526c03ac1d714df2f43); rows excluded (missing target/group/time): 0. Fold-0 sizes: train 294, test 74.
- Preprocessing (imputation, encoding, scaling) fitted on the training part only.

## Leakage risks and columns dropped
- drop_cols: `outcome`
- cat_cols: 14 columns (see manifest)
- outcome (lived/died/euthanised) is post-hoc - dropped
- hospital_number, lesion_1..3 (lesion type, would reveal the target) and cp_data are not present in this OpenML version (checked)
- 12 exact duplicate rows: report deduplicated sensitivity if relevant (§3.1).
