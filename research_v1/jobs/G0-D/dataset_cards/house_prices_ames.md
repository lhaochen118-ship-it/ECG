# house_prices_ames  (iid_mixed, partition: confirm)

- Source: OpenML did 42563 v1 — https://www.openml.org/d/42563; task 359951 (suites: AMLB-reg)
- Licence (OpenML field): `Public`
- Domain: real estate (Ames, Iowa)
- Raw file: `/home/user/rv1_data/raw/house_prices_ames.parquet` sha256 `0f6da7b8f06048d5bf36d14863d46289b4c5aaa92213e49951b958d0f2aee5b0`; content hash `92ed69e2e34fda32…`; OpenML md5 `4d441dfaf1c681e131831087e76b20fa`

## Why included
Mixed-type regression: ~43 nominal + ~36 numeric columns with structural missingness. Not the excluded King County / California 'houses' data.

## Target and metric
- Target: `SalePrice` (regression)
- Primary metric: **RMSE** (regression; target skewness 1.883 -> not heavy-tailed -> RMSE).

## Shape
- n=1460, d=79 features after drops (36 numeric, 43 categorical; max cardinality 25; top: Neighborhood=25;Exterior2nd=16;Exterior1st=15;SaleType=9;Condition1=9)
- Missing fraction (feature cells): 0.0604; target missing: 0; exact duplicate rows (features+target): 0; zero fraction of numeric cells: 0.3304; in-memory 0.4 MB

## Split rule
- `iid`: 3x5-fold random CV (seed 20261212+r).
- Split file `/home/user/rv1_data/splits/house_prices_ames.parquet` (sha256:5d29f9e8297fbcd7bae5aee8c537d962cfedbc8e2f9e752f9a755aa7042bc4bd); rows excluded (missing target/group/time): 0. Fold-0 sizes: train 1168, test 292.
- Preprocessing (imputation, encoding, scaling) fitted on the training part only.

## Leakage risks and columns dropped
- drop_cols: `Id`
- cat_cols: 43 columns (see manifest)
- Id is the row id (OpenML row_id attribute) - dropped
- SaleType/SaleCondition/MoSold/YrSold are sale-time attributes (legitimate at sale time only)
- NA in Alley/PoolQC/Fence/FireplaceQu etc. means 'feature absent', not unknown
