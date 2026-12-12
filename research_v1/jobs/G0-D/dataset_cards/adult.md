# adult  (iid_mixed, partition: confirm)

- Source: OpenML did 1590 v2 — https://www.openml.org/d/1590; task 7592 (suites: OpenML-CC18)
- Licence (OpenML field): `Public`
- Domain: census / income
- Raw file: `/home/user/rv1_data/raw/adult.parquet` sha256 `91f978ce1b6c192271f725f0075095551561db2a355221178fcdc988ab136df2`; content hash `49ff62e874ca295f…`; OpenML md5 `bb6510925e5d4b23d136715febb2cdf5`

## Why included
Classic mixed numeric+categorical census task with genuine missing values (workclass, occupation, native-country); OpenML-CC18 member.

## Target and metric
- Target: `class` (binary); positive (minority) class `>50K` = 0.2393
- Primary metric: **log-loss** (binary classification -> log-loss (also AUROC/AUPRC/balanced accuracy)).

## Shape
- n=48842, d=14 features after drops (6 numeric, 8 categorical; max cardinality 41; top: native-country=41;education=16;occupation=14;workclass=8;marital-status=7)
- Missing fraction (feature cells): 0.0095; target missing: 0; exact duplicate rows (features+target): 52; zero fraction of numeric cells: 0.3118; in-memory 1.7 MB

## Split rule
- `iid`: 3x5-fold stratified random CV (seed 20261212+r).
- Split file `/home/user/rv1_data/splits/adult.parquet` (sha256:8ab13fda1a76dbb94f4ee54bb74bc77dac22f5be9f02b2d9d5a6ef389748895e); rows excluded (missing target/group/time): 0. Fold-0 sizes: train 39073, test 9769.
- Preprocessing (imputation, encoding, scaling) fitted on the training part only.

## Leakage risks and columns dropped
- drop_cols: `(none)`
- cat_cols: 8 columns (see manifest)
- education-num is a 1:1 recoding of education (redundant, not leakage)
- fnlwgt is a survey sampling weight, not a person attribute (kept, but note)
- exact duplicate rows exist (count in stats)
- 52 exact duplicate rows: report deduplicated sensitivity if relevant (§3.1).
