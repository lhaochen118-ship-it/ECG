# satellite  (highcard_rare, partition: screen)

- Source: OpenML did 40900 v1 — https://www.openml.org/d/40900; task 359975 (suites: AMLB-clf)
- Licence (OpenML field): `Public`
- Domain: remote sensing (Landsat, anomaly version)
- Raw file: `/home/user/rv1_data/raw/satellite.parquet` sha256 `2fde1ae9551322e51f1426b683b3bddf68bd5ec4e28130d70110c1b7d777b878`; content hash `74ec2c82f2545b2f…`; OpenML md5 `7a4e6eb8113b885d48b74fb2eb754570`

## Why included
Rare positive class (~1.5%), 36 spectral features.

## Target and metric
- Target: `Target` (binary); positive (minority) class `Anomaly` = 0.0147
- Primary metric: **log-loss** (binary classification -> log-loss (also AUROC/AUPRC/balanced accuracy - imbalanced)).

## Shape
- n=5100, d=36 features after drops (36 numeric, 0 categorical; max cardinality 0)
- Missing fraction (feature cells): 0.0000; target missing: 0; exact duplicate rows (features+target): 0; zero fraction of numeric cells: 0.0; in-memory 0.2 MB

## Split rule
- `iid`: 3x5-fold stratified random CV (seed 20261212+r).
- Split file `/home/user/rv1_data/splits/satellite.parquet` (sha256:883054140c97571bfb56a716eb132c0028bc395376764b7728e0c3a27823141c); rows excluded (missing target/group/time): 0. Fold-0 sizes: train 4080, test 1020.
- Preprocessing (imputation, encoding, scaling) fitted on the training part only.

## Leakage risks and columns dropped
- drop_cols: `(none)`
- cat_cols: 0 columns (see manifest)
- 3x3 pixel neighbourhoods may overlap between rows (spatial near-duplicates)
