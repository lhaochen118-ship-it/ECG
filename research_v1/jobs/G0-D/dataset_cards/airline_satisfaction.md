# airline_satisfaction  (large_missing, partition: confirm)

- Source: OpenML did 46920 v1 — https://www.openml.org/d/46920; task 363628 (suites: tabarena-v0.1)
- Licence (OpenML field): `CC0: Public Domain`
- Domain: customer survey (airline)
- Raw file: `/home/user/rv1_data/raw/airline_satisfaction.parquet` sha256 `c39a1dcb2f263cdc3648caf070ca84424f2f12e27f164f7088d529b838e779ed`; content hash `c39fbd419a262212…`; OpenML md5 `e14d70c49aa285f50dde1889d75cf4bb`

## Why included
TabArena-v0.1; n=129,880 mixed-type survey responses.

## Target and metric
- Target: `satisfaction` (binary); positive (minority) class `dissatisfied` = 0.4527
- Primary metric: **log-loss** (binary classification -> log-loss (also AUROC/AUPRC/balanced accuracy)).

## Shape
- n=129880, d=21 features after drops (5 numeric, 16 categorical; max cardinality 6; top: Seatcomfort=6;Onlinesupport=6;Onboardservice=6;Legroomservice=6;Inflightwifiservice=6)
- Missing fraction (feature cells): 0.0001; target missing: 0; exact duplicate rows (features+target): 0; zero fraction of numeric cells: 0.225; in-memory 5.3 MB

## Split rule
- `iid`: 3x5-fold stratified random CV (seed 20261212+r).
- Split file `/home/user/rv1_data/splits/airline_satisfaction.parquet` (sha256:1a01a564c189810c228649ea461ef489ff616e6243d4fc71406e08b5b5a0c0e5); rows excluded (missing target/group/time): 0. Fold-0 sizes: train 103904, test 25976.
- Preprocessing (imputation, encoding, scaling) fitted on the training part only.

## Leakage risks and columns dropped
- drop_cols: `(none)`
- cat_cols: 16 columns (see manifest)
- satisfaction is the overall survey answer; item ratings collected in the same survey
