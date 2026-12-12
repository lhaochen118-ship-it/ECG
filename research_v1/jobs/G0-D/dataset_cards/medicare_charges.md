# medicare_charges  (grouped, partition: confirm)

- Source: OpenML did 42559 v1 — https://www.openml.org/d/42559; task 360101
- Licence (OpenML field): `Public`
- Domain: health economics (CMS Inpatient PUF 2011)
- Raw file: `/home/user/rv1_data/raw/medicare_charges.parquet` sha256 `30de35d82b6ffb791f56e103109e73665f8bfcc98b794c9a51ef97da7c488978`; content hash `26db025f03abc80f…`; OpenML md5 `40c7a599153912b0e6e6d59fbbcf8be7`

## Why included
Rows are hospital x DRG; description: 'organized by hospital and Medicare Severity Diagnosis Related Group', >3,000 hospitals. Group = Provider_Id (hospital). Also large (163k) and high-cardinality (DRG ~100).

## Target and metric
- Target: `Average_Total_Payments` (regression)
- Primary metric: **MAE** (regression; target skewness 3.329 -> heavy-tailed (|skew|>2) -> MAE).

## Shape
- n=163065, d=5 features after drops (2 numeric, 3 categorical; max cardinality 306; top: Hospital_Referral_Region_(HRR)_Description=306;DRG_Definition=100;Provider_State=51)
- Missing fraction (feature cells): 0.0000; target missing: 0; exact duplicate rows (features+target): 0; zero fraction of numeric cells: 0.0; in-memory 7.5 MB
- Group column `Provider_Id`: 3337 groups; rows/group min 1 / median 48.0 / max 100

## Split rule
- `group`: 3x5-fold group CV on Provider_Id (groups shuffled with default_rng(20261212+r), greedy size-balanced); no group in both train and test.
- Split file `/home/user/rv1_data/splits/medicare_charges.parquet` (sha256:c54e15098b19465e6787455449451cbd0e100f13014188288a4763e3e795bbcf); rows excluded (missing target/group/time): 0. Fold-0 sizes: train 130451, test 32614.
- Preprocessing (imputation, encoding, scaling) fitted on the training part only.

## Leakage risks and columns dropped
- drop_cols: `Provider_Id;Provider_Name;Provider_Street_Address;Provider_City;Provider_Zip_Code;Average_Medicare_Payments`
- cat_cols: 3 columns (see manifest)
- Average_Medicare_Payments is a component of the target Average_Total_Payments - dropped
- provider name/address/city/zip identify the hospital - dropped (unseen groups at test)
- Provider_State and HRR are coarser locations shared across groups (kept)
