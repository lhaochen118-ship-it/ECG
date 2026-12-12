# hiva_agnostic  (high_dim, partition: screen)

- Source: OpenML did 46933 v2 — https://www.openml.org/d/46933; task 363677 (suites: tabarena-v0.1)
- Licence (OpenML field): `Public`
- Domain: chemistry (HIV activity)
- Raw file: `/home/user/rv1_data/raw/hiva_agnostic.parquet` sha256 `f2f8ed47f2d6f945ca712792431b96e40612009a1a5452c0318c012c0a2c1511`; content hash `1194ed04aa114178…`; OpenML md5 `ebefa079b113097db68d934a2a4c5353`

## Why included
TabArena-v0.1; d=1617 binary structural properties (sparse). MULTICLASS (3 classes as on OpenML: CI inactive / CM moderately active / CA confirmed active; CA 1.1%, CM 2.4%) - kept as TabArena defines it.

## Target and metric
- Target: `CompoundActivity` (multiclass); class counts CI=3710;CM=93;CA=42
- Primary metric: **log-loss** (multiclass classification -> log-loss (also AUROC/AUPRC/balanced accuracy - imbalanced)).

## Shape
- n=3845, d=1617 features after drops (0 numeric, 1617 categorical; max cardinality 2; top: molecule_structure_property_999=2;molecule_structure_property_998=2;molecule_structure_property_997=2;molecule_structure_property_996=2;molecule_structure_property_995=2)
- Missing fraction (feature cells): 0.0000; target missing: 0; exact duplicate rows (features+target): 20; zero fraction of numeric cells: n/a; in-memory 6.0 MB

## Split rule
- `iid`: 3x5-fold stratified random CV (seed 20261212+r).
- Split file `/home/user/rv1_data/splits/hiva_agnostic.parquet` (sha256:e4ecc1121ea9abdad71b7ebc733bd57fec1211ce88d9440f37ebf4d0c9dda136); rows excluded (missing target/group/time): 0. Fold-0 sizes: train 3076, test 769.
- Preprocessing (imputation, encoding, scaling) fitted on the training part only.

## Leakage risks and columns dropped
- drop_cols: `(none)`
- cat_cols: 1617 columns (see manifest)
- features stored as nominal 0/1
- 20 exact duplicate rows: report deduplicated sensitivity if relevant (§3.1).
