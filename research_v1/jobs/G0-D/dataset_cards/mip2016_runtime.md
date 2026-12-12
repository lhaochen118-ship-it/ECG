# mip2016_runtime  (grouped, partition: confirm)

- Source: OpenML did 41702 v1 — https://www.openml.org/d/41702; task 189933
- Licence (OpenML field): `Public`
- Domain: algorithm selection (MIPLIB2010 solver runtimes)
- Raw file: `/home/user/rv1_data/raw/mip2016_runtime.parquet` sha256 `474f51ab3d87fb7e11ecce2d7733193432db360d387e1fe734a9846920a81307`; content hash `5f466de36883d9fc…`; OpenML md5 `91a74d1d325765e61530ebf8c2ba3263`

## Why included
ASlib-style instance x solver rows; explicit instance_id column (performances of solvers on MIPLIB instances). Group = instance_id.

## Target and metric
- Target: `PAR10` (regression)
- Primary metric: **RMSE** (regression; target skewness 1.498 -> not heavy-tailed -> RMSE).

## Shape
- n=1090, d=144 features after drops (143 numeric, 1 categorical; max cardinality 5; top: algorithm=5)
- Missing fraction (feature cells): 0.0000; target missing: 0; exact duplicate rows (features+target): 0; zero fraction of numeric cells: 0.2384; in-memory 1.2 MB
- Group column `instance_id`: 218 groups; rows/group min 5 / median 5.0 / max 5

## Split rule
- `group`: 3x5-fold group CV on instance_id (groups shuffled with default_rng(20261212+r), greedy size-balanced); no group in both train and test.
- Split file `/home/user/rv1_data/splits/mip2016_runtime.parquet` (sha256:03a93d71b96e845b4a86bd54bf39d37f7cd9eab018987d87baacdaf0ddd28215); rows excluded (missing target/group/time): 0. Fold-0 sizes: train 870, test 220.
- Preprocessing (imputation, encoding, scaling) fitted on the training part only.

## Leakage risks and columns dropped
- drop_cols: `instance_id;repetition;runstatus`
- cat_cols: 1 columns (see manifest)
- runstatus (ok/timeout) reveals the PAR10 timeout penalty - dropped
- instance features are identical across solver rows of an instance -> GroupKFold on instance_id
- repetition is constant
