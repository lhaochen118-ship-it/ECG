# moneyball  (grouped, partition: screen)

- Source: OpenML did 41021 v2 — https://www.openml.org/d/41021; task 167210 (suites: AMLB-reg)
- Licence (OpenML field): `Public`
- Domain: sports (MLB team seasons 1962-2012)
- Raw file: `/home/user/rv1_data/raw/moneyball.parquet` sha256 `9a8412f841dc0911905b1416fe78b83b076ae1404e2bb44d1610df92da82e65f`; content hash `b35794aee4165238…`; OpenML md5 `02c4e8eebda23a22df68cde0ec53c9de`

## Why included
Team-season rows; description lists Team, League, Year. Group = Team.

## Target and metric
- Target: `RS` (regression)
- Primary metric: **RMSE** (regression; target skewness 0.175 -> not heavy-tailed -> RMSE).

## Shape
- n=1232, d=9 features after drops (7 numeric, 2 categorical; max cardinality 8; top: G=8;League=2)
- Missing fraction (feature cells): 0.1465; target missing: 0; exact duplicate rows (features+target): 0; zero fraction of numeric cells: 0.0; in-memory 0.1 MB
- Group column `Team`: 39 groups; rows/group min 1 / median 40.0 / max 47

## Split rule
- `group`: 3x5-fold group CV on Team (groups shuffled with default_rng(20261212+r), greedy size-balanced); no group in both train and test.
- Split file `/home/user/rv1_data/splits/moneyball.parquet` (sha256:0087943621a2b82123c9f0ad53f42a2ee43c54d36cc43cc916e337974c955674); rows excluded (missing target/group/time): 0. Fold-0 sizes: train 989, test 243.
- Preprocessing (imputation, encoding, scaling) fitted on the training part only.

## Leakage risks and columns dropped
- drop_cols: `Team;W;Playoffs;RankSeason;RankPlayoffs`
- cat_cols: 2 columns (see manifest)
- W, Playoffs, RankSeason, RankPlayoffs are season outcomes partly determined by RS - dropped
- RA (runs allowed) kept; OOBP/OSLG missing for early seasons
- franchise relocations/renames: Team codes are not perfectly entity-stable
