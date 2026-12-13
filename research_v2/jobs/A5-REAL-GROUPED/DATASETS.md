# A5-REAL-GROUPED / A6-FRESH-CONFIRM — candidate grouped real datasets

Status: **candidate list, profiling only** (2026-12-13). Nothing here involved fitting a model or any target-vs-feature
or target-vs-group statistic. The only target numbers are marginal (type, missing count, positive fraction or skew).
Feature numbers are X-only: dtype, missingness, and whether a column is constant inside every group
("grp-level"). Reproduce with `fetch.py` (see its header). Measurements are in `profile.json`; the machine-readable
spec is in `datasets.json`.

## Exclusions checked before proposing
- The 45 tasks in `research_v1/jobs/G0-D/dataset_manifest.csv`, including medicare_charges (42559), avocado_sales
  (43927), mip2016_runtime (41702), diabetes130us, pbcseq, eucalyptus and moneyball. Re-uploads of the same data were
  also excluded (for example Diabetes-130-Hospitals_(Fairlearn) 43874/43903 and The-Price-and-Sales-of-Avocado 43659).
- The ECG v1 TabArena panel (`bench/frozen_lists.json`). This excludes **Food_Delivery_Time** (`Delivery_person_ID`,
  1,320 groups; v1 dev) and **HR_Analytics_Job_Change_of_Data_Scientists** (`city`, 123 groups; v1 holdout). Both have
  a usable group column, but neither is fresh, so neither is proposed. Also excluded: the J1.5/J2.4 CTR23 sets
  (`bench/datasets_manifest.json`).
- The other research_v2 jobs (C3 used electricity_nsw) use none of the candidates below.

## Ranked candidates

Group sizes are min/median/max rows per group. "top10%" is the share of rows in the largest 10% of groups. n counts
rows with a non-missing group and target. sha256 is the hash of `/home/user/rv2_data/raw/<slug>.parquet` (full
hashes are in `datasets.json`).

| # | slug | OpenML | domain | task (marginal) | group col | n | groups | sizes | top10% | features after drops | X miss | licence (OpenML) | sha256 | role |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | physionet_sepsis | 46817 v2 | clinical / ICU time series | binary (pos 0.018) | Patient_ID | 1,552,210 | 40,336 | 8/38/336 | 0.20 | 41 (41n/0c; 5 grp-level) | 0.68 | Physionet | 21540ca21092 | **A6-fresh** |
| 2 | wine_reviews | 41275 v1 | consumer products / food | regression (skew 0.05) | winery | 129,971 | 16,757 | 1/3/222 | 0.48 | 6 (1n/5c; 0 grp-level) | 0.07 | CC BY-NC-SA 4.0 | 9de31be2d87d | **A6-fresh** |
| 3 | fifa22_wage | 46976 v30 | sports / labour (player wages) | regression (skew 6.47) | club_name | 19,178 | 701 | 19/28/33 | 0.12 | 57 (50n/7c; 2 grp-level) | 0.03 | Public Domain | f72597470a33 | **A6-fresh** |
| 4 | parkinsons_telemonitoring | 4531 v1 | clinical / biomedical voice | regression (skew 0.07) | subject. | 5,875 | 42 | 101/141/168 | 0.14 | 19 (19n/0c; 2 grp-level) | 0.00 | Public | 1c2f48ea28af | **A5-dev** |
| 5 | nba_shot_logs | 42806 v1 | sports (basketball shots) | binary (pos 0.452) | player_id | 128,069 | 281 | 47/418/1054 | 0.20 | 9 (8n/1c; 0 grp-level) | 0.00 | CC0 | a74ea94a25d9 | **A5-dev** |
| 6 | corporate_credit_rating | 43344 v1 | finance (credit ratings) | binary, derived (pos 0.426) | Symbol | 2,029 | 593 | 1/3/7 | 0.19 | 27 (25n/2c; 1 grp-level) | 0.00 | CC BY 4.0 | 59aaea1952ec | **A5-dev** |
| 7 | us_crime_state | 42730 v2 | social / criminology | regression (skew 1.52) | state | 1,994 | 46 | 1/25.5/278 | 0.44 | 122 (122n/0c; 0 grp-level) | 0.15 | Public | 67d7090e4f2f | **A5-dev** |
| 8 | lt_vehicle_loan | 46430 v1 | consumer credit | binary (pos 0.217) | branch_id | 233,154 | 82 | 69/1915/13138 | 0.34 | 32 (28n/4c; 0 grp-level) | 0.00 | Public (source unclear) | 70d2bc0ed6dd | reserve |
| 9 | who_life_expectancy | 43505 v1 | public health (country-year) | regression (skew -0.72) | country | 3,111 | 183 | 17/17/17 | 0.10 | 24 (23n/1c; 2 grp-level) | 0.20 | CC0 | 6b36c194e2af | reserve |
| 10 | medical_noshow | 43439 v1 | health services | binary (pos 0.202) | Neighbourhood | 110,527 | 81 | 1/851/7717 | 0.34 | 8 (7n/1c; 0 grp-level) | 0.00 | CC BY-NC-SA 4.0 | cff9506835ea | reserve |
| 11 | melbourne_housing | 43447 v1 | real estate | regression (skew 2.24) | Suburb | 13,580 | 314 | 1/20.5/359 | 0.41 | 16 (11n/5c; 2 grp-level) | 0.06 | CC BY-NC-SA 4.0 | 75f6209f335d | reserve |
| 12 | zurich_delays_line | 42495 v2 | transport | regression (skew 4.54) | line_number | 26,670 | 67 | 1/262/1255 | 0.30 | 15 (12n/3c; 1 grp-level) | 0.00 | CCZero | b6a2c725cf20 | reject |

### Proposed split
- **A6-fresh (3): physionet_sepsis, wine_reviews, fifa22_wage.** Each is large, has many groups (≥701) and a group
  ID that is a clear, independent unit (patient, producer, club). They cover three different domains (clinical,
  consumer goods, sports/labour). **Do not open these beyond this profile** until the A6 protocol and hashes are
  locked.
- **A5-dev (4): parkinsons_telemonitoring, nba_shot_logs, corporate_credit_rating, us_crime_state.** These cover the
  same or neighbouring domains (biomedical, sports, finance, social), so methods developed on them should transfer,
  but they are smaller or less clean: 42 subjects; undocumented player_id; tiny groups with a derived target; 1,994
  rows across 46 unequal states.
- **Reserve:** lt_vehicle_loan, who_life_expectancy, medical_noshow and melbourne_housing. Each is eligible, but has a
  licence, independence or feature-set weakness (see the notes). Do not use them unless an A5/A6 task drops out.
- **Fallback if the PhysioNet licence is not accepted:** A6 = wine_reviews, fifa22_wage and
  parkinsons_telemonitoring (promoted). A5 then keeps nba, corporate and us_crime (3 tasks, still ≥3) plus
  lt_vehicle_loan if its licence is accepted for dev use. A6 needs 2–4 tasks, so 3 works.

Result: ≥3 acceptable new datasets exist (7 proposed + 4 reserve), so the INCONCLUSIVE fallback does not apply at the
selection stage.

## Per-dataset notes

**1. physionet_sepsis** (OpenML 46817 v2; PhysioNet/CinC Challenge 2019, training sets A+B).
Group: `Patient_ID` (40,336 ICU stays). Target: `SepsisLabel` (hourly; 1 from 6 h before sepsis onset). Drop:
`Patient_ID`, and `Unnamed__0` (equals `Hour` on every row, so it is a per-patient row index).
Independence: different patients from two hospital systems. IDs below 100000 are hospital A (20,336 patients); IDs at
or above 100000 are hospital B (20,000 patients). The harness may add this as a group-level flag. Within a patient,
rows are a strongly autocorrelated hourly series, so the patient is the natural sampling unit.
Licence: the OpenML field says only "Physionet". As far as I know, the challenge-2019 database is released on
PhysioNet under CC BY 4.0, but I could **not** re-verify this because physionet.org is blocked from this session.
Caveats: 68% of feature cells are missing (labs), positives are rare (1.8% of rows), and 1.55M rows will need a fixed
patient-level subsample in the protocol. 5 features are group-level (age, sex, ICU unit flags, hospital-to-ICU time).

**2. wine_reviews** (OpenML 41275 v1; WineEnthusiast scrape via Kaggle zynicide/wine-reviews).
Group: `winery` (16,757). Target: `points` (80–100). Drop: `winery`, `description` (the taster's review text,
written together with the score, so it leaks), `title` (contains the winery name and vintage), and the OpenML ignore
attributes `designation`, `region_2` and `taster_twitter_handle`. Kept: `price`, `country`, `province`, `region_1`,
`variety` and `taster_name`. These vary within a winery, so features can carry signal beyond the group.
Independence: separate producers. Tasters and regions cut across wineries but are features, not groups.
Licence: CC BY-NC-SA 4.0 (non-commercial; confirmed on Kaggle). Caveats: there are **9,983 exact duplicate rows**
(double-scraped reviews, always the same winery). De-duplicate them in the locked protocol. Group sizes are very
skewed (4,240 single-row wineries; the top 10% of wineries hold 48% of rows), and `price` is missing for about 7% of
rows.

**3. fifa22_wage** (OpenML 46976 v30; TabArena curation of the Kaggle FIFA 22 player dataset).
Group: `club_name` (701 clubs with 19–33 players each; no rows without a club). Target: `wage_eur`. Drop:
`club_name`, `club_joined` (date string), `club_loaned_from`, the multi-label strings `player_tags`,
`player_traits` and `player_positions`, and the high-cardinality `nationality_name`. `league_name` and
`league_level` are kept; they are constant within a club (coarser than the group).
Independence: separate clubs. Clubs in the same league share a wage scale, which the league features capture.
Leakage: no market-value or release-clause column is present (checked). Licence: Public Domain on OpenML and CC0 on
Kaggle. Caveat: the target is heavy-tailed (skew 6.5), so the target transform (for example log) must be fixed in the
locked protocol before opening. ECG v1 never used fifa data. J2.4 only scanned the schema of the CTR23 `fifa` set (a
different, 6-feature upload of FIFA wages) and ruled it ineligible, without loading it.

**4. parkinsons_telemonitoring** (OpenML 4531 v1; UCI, Tsanas & Little).
Group: `subject.` (42 patients with 101–168 recordings each; the description documents "42 people"). Target:
`motor_UPDRS`. Drop: `subject.`, and `total_UPDRS` (the alternative target, which contains motor_UPDRS).
Independence: separate patients, recruited at several US centres. `age` and `sex` are group-level; the 16 voice
measures and `test_time` vary within a subject. Licence: "Public" on OpenML (UCI, CC BY 4.0). Caveats: 42 groups is
below the preferred 50 (but above 30), and the UPDRS scores are interpolated over time within each patient, so the
within-subject series is very smooth.

**5. nba_shot_logs** (OpenML 42806 v1; Kaggle dansbecker/nba-shot-logs, 2014-15 season).
Group: `player_id` (281 shooters; the 1:1 `player_name` is dropped as well). Target: `FGM`. Drop: `SHOT_RESULT`
(equals FGM) and `PTS` (FGM × PTS_TYPE), which are direct leakage; `W` and `FINAL_MARGIN`, which are post-game
outcomes partly caused by the shots; the game IDs `GAME_ID` and `MATCHUP`; `CLOSEST_DEFENDER` and
`CLOSEST_DEFENDER_PLAYER_ID`, which are other players' IDs and so link groups; and `GAME_CLOCK`, an mm:ss string
that the harness may parse.
Independence: shooters are separate people, but teammates share games (904 games), so groups are not fully
independent. Licence: CC0 on OpenML, but **Unknown on the Kaggle source**, and the OpenML description is only a URL
(research_v1 G0-D rejected it for the undocumented player_id). That is why it is dev only.

**6. corporate_credit_rating** (OpenML 43344 v1; Kaggle "Corporate Credit Rating", 593 US listed firms).
Group: `Symbol` (593 companies; `Name` is the same ID). Target: `Rating`, binarised by a rule fixed here:
{BB, B, CCC, CC, C, D} → speculative (1), {AAA, AA, A, BBB} → investment (0). Drop: `Symbol`, `Name`, `Date`
(string). Kept: 25 financial ratios, `Sector` (group-level) and `Rating_Agency_Name` (5 agencies).
Independence: separate firms. One firm can be rated by several agencies on several dates, which is the reason to
group. Licence: CC BY 4.0. Caveats: groups are tiny (1–7 rows, 115 single-row firms), the target is derived, and the
dataset is small (2,029 rows).

**7. us_crime_state** (OpenML 42730 v2; UCI Communities and Crime, Redmond).
Group: `state` (46 states). Target: `ViolentCrimesPerPop` (normalised to [0, 1]). Drop: `state`, `county` and
`community` (mostly missing FIPS codes), `communityname` (the OpenML ignore attribute) and `fold` (a UCI CV-fold
artefact). Independence: states are policy/legal units, but communities in neighbouring states are not independent,
so this is the weakest dev choice. Licence: "Public" (UCI, CC BY 4.0). Caveats: 1,994 rows (just under the preferred
2,000), very unequal groups (1–278 rows, 3 single-row states), and 15% missing feature cells (the LEMAS police
variables are mostly missing).

**8. lt_vehicle_loan, reserve** (OpenML 46430 v1). Group: `branch_id` (82 branches). Target: `loan_default`. Drop:
`uniqueid`, `employee_code_id`, `supplier_id`, `current_pincode_id`, the raw `date.of.birth` and `disbursaldate`
strings, and the constant `mobileno_avl_flag`. Large and clean, with good within-branch features. **Licence
unclear**: OpenML says "Public", but the Kaggle source (mamtadhaker) says "Other (specified in description)" and the
description specifies none. The data originates from an L&T / Analytics Vidhya hackathon.

**9. who_life_expectancy, reserve** (OpenML 43505 v1, CC0). Group: `country` (183 countries × 17 years). Target:
`life_expect`. Drop: `une_life` (a second life-expectancy series, near-copy of the target), and `life_exp60`,
`adult_mortality`, `infant_mort` and `age1-4mort` (life-table inputs that mechanically determine the target), plus
`country_code`. Independence between countries is weak (regional shocks), and each group is a smooth time series.

**10. medical_noshow, reserve** (OpenML 43439 v1, CC BY-NC-SA). Group: `Neighbourhood` (81 areas in Vitória, Brazil).
`PatientId` (about 62k patients) is a finer alternative grouping. The feature set is weak (8 columns) unless the
harness derives lead time from `ScheduledDay` and `AppointmentDay`. Neighbourhoods are spatially adjacent units.

**11. melbourne_housing, reserve** (OpenML 43447 v1, CC BY-NC-SA). Group: `Suburb` (314). Drop: `Address` (row ID),
`Postcode` (alias of suburb) and `Date`. Neighbouring suburbs are spatially dependent.

**12. zurich_delays_line, reject** (OpenML 42495 v2). Group: `line_number` (67). Lines share stops, days and weather,
so the groups are not independent units. 657 rows have no line.

### Considered and not proposed
These were not proposed because they have no group ID column, too few groups, or are not fresh:
- SpeedDating: no participant ID; only 21 waves.
- black_friday 44057: User_ID removed.
- rossmann_store_sales 45647: Kaggle competition terms; Store undocumented (G0-D rejected it).
- SAT11-HAND / CPMP-2015 runtime: ASlib, the same family as mip2016; no instance-ID column.
- COVID-19-Hospitals-Treatment-Plan: 32 hospitals; 11-class target.
- Corporate_Credit_Rating 46569: the company ID was removed. 43344 is used instead.
- road-safety: surrogate target.
- in_vehicle_coupon, Students, TVS_Loan_Default: no usable ID.
- Weather AUS: 49 spatially correlated stations, undocumented.

### Provenance and hashes
Every file was downloaded from the OpenML parquet mirror (`requests` through the proxy, same path as G0-D). OpenML
publishes an md5 only for the ARFF file, so the parquet cannot be checked against it. `datasets.json` therefore pins
both the file sha256 and a pyarrow-independent `content_sha256`, which is the same scheme as G0-D. A second run of
`fetch.py` reproduced both hashes for all 12 files.
