"""G0-D — fresh dataset panel (runbook §2 G0-D, §3.1).

Run (from repo root, venv active):
    python research_v1/jobs/G0-D/select.py            # download (or reuse OpenML cache), hash, profile, split, write outputs
    python research_v1/jobs/G0-D/select.py --only adult,arcene   # restrict to some slugs (outputs then cover only those)

Re-running re-downloads through the openml client (cache: /home/user/rv1_data/openml_cache; delete it to force a
fresh network download), re-writes the raw parquet files and re-computes every hash.

Writes
  /home/user/rv1_data/raw/<slug>.parquet        raw OpenML dataframe (all columns incl. target, row-id and ignore attrs)
  /home/user/rv1_data/splits/<slug>.parquet     canonical split assignment (see README)
  research_v1/jobs/G0-D/dataset_manifest.csv, dataset_cards/<slug>.md, README.md, profile.json

Everything that is a judgement (regime, target, group/time column, columns to drop, leakage notes) is written
down explicitly in SPECS below; everything that is a measurement is computed from the downloaded data.
"""
from __future__ import annotations

import argparse, hashlib, json, math, os, subprocess, sys, time, warnings
from pathlib import Path

import numpy as np
import pandas as pd
import openml

warnings.filterwarnings("ignore")
JOB = Path(__file__).resolve().parent
DATA = Path("/home/user/rv1_data")
RAW, SPL, CACHE = DATA / "raw", DATA / "splits", DATA / "openml_cache"
SEED = 20261212
N_FOLDS, N_REPEATS, N_BLOCKS = 5, 3, 6
SKEW_MAE = 2.0  # regression: |skewness(target)| > 2 -> heavy-tailed -> MAE, else RMSE (decided here, before any run)
REGIMES = ["iid_mixed", "grouped", "temporal", "high_dim", "highcard_rare", "large_missing"]
SPLIT_OF = {"iid_mixed": "iid", "grouped": "group", "temporal": "temporal", "high_dim": "iid",
            "highcard_rare": "iid", "large_missing": "iid"}
BENCH_SUITES = {"tabarena-v0.1": "tabarena-v0.1", "OpenML-CC18": 99, "AMLB-reg": 269, "AMLB-clf": 271,
                "Grinsztajn-297": 297, "Grinsztajn-298": 298, "Grinsztajn-299": 299, "Grinsztajn-300": 300,
                "Grinsztajn-334": 334, "Grinsztajn-335": 335, "Grinsztajn-336": 336, "Grinsztajn-337": 337}


def S(slug, did, regime, domain, why, target=None, drop=(), cat=(), group=None, time=None, time_order="asc",
      leak=(), notes="", task_type=None, num=()):
    return dict(slug=slug, did=did, regime=regime, domain=domain, why=why, target=target, drop=list(drop),
                cat=list(cat), num=list(num), group=group, time=time, time_order=time_order, leak=list(leak), notes=notes,
                task_type=task_type)


SPECS = [
    # ---------------- 1. IID mixed-type -------------------------------------------------------------------------
    S("adult", 1590, "iid_mixed", "census / income",
      "Classic mixed numeric+categorical census task with genuine missing values (workclass, occupation, "
      "native-country); OpenML-CC18 member.",
      leak=["education-num is a 1:1 recoding of education (redundant, not leakage)",
            "fnlwgt is a survey sampling weight, not a person attribute (kept, but note)",
            "exact duplicate rows exist (count in stats)"]),
    S("credit_approval", 29, "iid_mixed", "consumer credit (anonymised)",
      "Small mixed-type credit-application task (6 numeric, 9 nominal) with missing values; OpenML-CC18 member.",
      leak=["attribute names anonymised (A1-A15): semantic leakage cannot be ruled out"]),
    S("house_prices_ames", 42563, "iid_mixed", "real estate (Ames, Iowa)",
      "Mixed-type regression: ~43 nominal + ~36 numeric columns with structural missingness. Not the excluded "
      "King County / California 'houses' data.",
      drop=["Id"],
      leak=["Id is the row id (OpenML row_id attribute) - dropped",
            "SaleType/SaleCondition/MoSold/YrSold are sale-time attributes (legitimate at sale time only)",
            "NA in Alley/PoolQC/Fence/FireplaceQu etc. means 'feature absent', not unknown"]),
    S("horse_colic", 27, "iid_mixed", "veterinary clinical",
      "Small clinical mixed-type task with ~30% missing cells; target = whether the lesion was surgical.",
      drop=["outcome"],
      leak=["outcome (lived/died/euthanised) is post-hoc - dropped",
            "hospital_number, lesion_1..3 (lesion type, would reveal the target) and cp_data are not present in this "
            "OpenML version (checked)"]),
    S("sick_thyroid", 38, "iid_mixed", "clinical (thyroid)",
      "Mixed-type clinical task with missing lab values and a rare positive class (~6%); OpenML-CC18-era classic.",
      drop=["TBG"],
      leak=["*_measured flags record which lab tests were ordered (proxy for clinician suspicion)",
            "TBG is 100% missing - dropped", "duplicate rows present (count in stats)"]),
    S("cylinder_bands", 6332, "iid_mixed", "manufacturing (rotogravure printing)",
      "Mixed-type process-delay task (numeric process settings + nominal ink/paper types) with missing values.",
      drop=["timestamp", "cylinder_number", "job_number"],
      leak=["timestamp/cylinder_number are OpenML ignore attributes (ID-like) - dropped",
            "job_number is a job identifier - dropped; repeated jobs may make rows non-independent",
            "customer has many levels relative to n"]),
    S("dresses_sales", 23381, "iid_mixed", "retail / fashion",
      "Small almost-all-categorical task with heavy missingness in some attributes (season, material, decoration).",
      leak=["attributes anonymised on OpenML (V2..V13); n=500 -> high variance estimates"]),
    S("bank_customer_churn", 46911, "iid_mixed", "retail banking",
      "TabArena-v0.1 mixed numeric/categorical task (not the excluded telecom 'churn' data). NOTE: has no missing "
      "values, so it covers the mixed-type but not the missingness aspect of the regime.",
      leak=["no ID columns in this version"]),
    # ---------------- 2. Grouped / entity -----------------------------------------------------------------------
    S("pbcseq", 802, "grouped", "clinical longitudinal (Mayo PBC trial)",
      "Repeated visits per patient; OpenML v1 description: 'prediction of short-term survival based on repeated "
      "patient visits', 312 trial cases. Group = case_number (patient).",
      group="case_number", drop=["case_number", "status", "number_of_days"], num=["day"],
      leak=["binaryClass is the v2 binarisation of status (v1 target) - status dropped",
            "number_of_days is follow-up / time-to-event and encodes the outcome - dropped",
            "target is constant within patient: patient overlap leaks the label -> GroupKFold mandatory"]),
    S("medicare_charges", 42559, "grouped", "health economics (CMS Inpatient PUF 2011)",
      "Rows are hospital x DRG; description: 'organized by hospital and Medicare Severity Diagnosis Related Group', "
      ">3,000 hospitals. Group = Provider_Id (hospital). Also large (163k) and high-cardinality (DRG ~100).",
      group="Provider_Id",
      drop=["Provider_Id", "Provider_Name", "Provider_Street_Address", "Provider_City", "Provider_Zip_Code",
            "Average_Medicare_Payments"],
      leak=["Average_Medicare_Payments is a component of the target Average_Total_Payments - dropped",
            "provider name/address/city/zip identify the hospital - dropped (unseen groups at test)",
            "Provider_State and HRR are coarser locations shared across groups (kept)"]),
    S("eucalyptus", 990, "grouped", "forestry / soil conservation trials",
      "Seedlot trials replicated at documented sites (v1 description: replicates at a site); group = Abbrev (site). "
      "Binary v2 target (majority Utility class vs rest).",
      group="Abbrev", drop=["Abbrev", "Locality", "Map_Ref", "Latitude"],
      leak=["Locality/Map_Ref/Latitude are 1:1 site descriptors - dropped with the group id",
            "binaryClass = majority Utility class vs rest (OpenML v2 binarisation)",
            "Rep (replicate) is within-site"]),
    S("avocado_sales", 43927, "grouped", "retail prices (US avocado markets)",
      "Weekly prices in 'multiple US markets' (description); group = region (market). Also has year/month/day.",
      group="region", drop=["region"],
      leak=["aggregate regions (TotalUS, West, California, ...) are sums of other markets -> information overlap "
            "across groups", "Total Volume ~= PLU volumes + Total Bags (identity among features)",
            "the same week appears in every region -> shared market shocks across groups"],
      notes="licence field 'public' (no named licence)"),
    S("moneyball", 41021, "grouped", "sports (MLB team seasons 1962-2012)",
      "Team-season rows; description lists Team, League, Year. Group = Team.",
      group="Team", drop=["Team", "W", "Playoffs", "RankSeason", "RankPlayoffs"],
      leak=["W, Playoffs, RankSeason, RankPlayoffs are season outcomes partly determined by RS - dropped",
            "RA (runs allowed) kept; OOBP/OSLG missing for early seasons",
            "franchise relocations/renames: Team codes are not perfectly entity-stable"]),
    S("mip2016_runtime", 41702, "grouped", "algorithm selection (MIPLIB2010 solver runtimes)",
      "ASlib-style instance x solver rows; explicit instance_id column (performances of solvers on MIPLIB "
      "instances). Group = instance_id.",
      group="instance_id", drop=["instance_id", "repetition", "runstatus"], cat=["algorithm"],
      leak=["runstatus (ok/timeout) reveals the PAR10 timeout penalty - dropped",
            "instance features are identical across solver rows of an instance -> GroupKFold on instance_id",
            "repetition is constant"]),
    # ---------------- 3. Temporal -------------------------------------------------------------------------------
    S("electricity_nsw", 151, "temporal", "energy market (NSW, 1996-1998)",
      "ELEC2: description documents 45,312 half-hour instances 'dated from 7 May 1996 to 5 December 1998' "
      "(date normalised to [0,1]) and period of day.",
      time=["date", "period"], drop=["date"],
      leak=["class = price UP/DOWN vs 24h moving average (defined from past prices)",
            "date used only for ordering", "strong autocorrelation -> forward split mandatory"]),
    S("online_news", 4545, "temporal", "online media (Mashable)",
      "UCI Online News Popularity; description documents timedelta = days between publication and acquisition "
      "(publication order = descending timedelta).",
      time=["timedelta"], time_order="desc", drop=["url", "timedelta"],
      leak=["url contains the publication date and is an ID - dropped",
            "timedelta documented as non-predictive; ordering only",
            "kw_*/self_reference_* statistics computed at acquisition time (possible look-ahead)"]),
    S("bike_sharing_dc", 42712, "temporal", "transport (Capital Bikeshare 2011-2012)",
      "Hourly rentals; description documents the 2011-2012 log; explicit year/month/hour columns.",
      time=["year", "month"], drop=["casual", "registered", "year"],
      leak=["casual + registered = count - dropped (OpenML ignore attributes)",
            "no day-of-month column: forward split resolution is one month",
            "temp and feel_temp nearly collinear"]),
    S("beijing_pm25", 42891, "temporal", "environment (Beijing PM2.5, 2010-2014)",
      "Hourly PM2.5 at the US Embassy (documented hourly data) with explicit year/month/day/hour.",
      target="pm2.5", time=["year", "month", "day", "hour"], drop=["No", "year"],
      leak=["No is a row index - dropped", "target missing for ~2k hours - rows excluded from splits",
            "Iws/Is/Ir are cumulated hours of wind/snow/rain (running sums along the series)"]),
    S("wind_ireland", 503, "temporal", "meteorology (Irish synoptic stations 1961-1978)",
      "Description: 'Each line corresponds to one day ... year, month, day, average wind speed at each station'. "
      "Target MAL station from the other stations.",
      time=["year", "month", "day"], drop=["year"],
      leak=["other stations' same-day speeds are contemporaneous predictors (nowcasting, not forecasting)"]),
    S("electricity_prices_icon", 1168, "temporal", "energy market (Irish SEM, ICON challenge 2011-2013)",
      "ICON forecasting challenge; explicit Year/Month/Day/PeriodOfDay (DateTime is an OpenML ignore attribute).",
      time=["Year", "Month", "Day", "PeriodOfDay"], drop=["DateTime", "Year"],
      leak=["DateTime is dd/mm/yyyy text - dropped; order by Year,Month,Day,PeriodOfDay",
            "SystemLoadEP2 and ActualWindProduction are ex-post quantities realised with the target",
            "SMPEA is the ex-ante price forecast (legitimate)"]),
    S("kickstarter_projects", 42076, "temporal", "crowdfunding (Kickstarter 2009-2018)",
      "Explicit launched/deadline timestamps (description: columns self-explanatory). Binary target state stored "
      "as bool: counts (True=133,956 / False=197,719) match the Kaggle 2018 successful/failed counts, i.e. "
      "True = successful; other Kaggle states are absent in this version (inferred from counts, not documented).",
      target="state", time=["launched"],
      drop=["ID", "name", "deadline", "launched", "pledged", "backers", "usd pledged", "usd_pledged_real"],
      leak=["pledged/backers/usd pledged/usd_pledged_real are post-outcome - dropped",
            "name is free text (project title) - dropped", "deadline - launched duration is derivable (legit)",
            "ID is a project id - dropped"],
      notes="licence CC BY-NC-SA 4.0 (non-commercial; research use OK)"),
    # ---------------- 4. High-dimensional -----------------------------------------------------------------------
    S("bioresponse", 46912, "high_dim", "chemistry (molecular bioresponse)",
      "TabArena-v0.1; d=1776 molecular descriptors, n=3751.",
      leak=["near-duplicate molecules possible"]),
    S("hiva_agnostic", 46933, "high_dim", "chemistry (HIV activity)",
      "TabArena-v0.1; d=1617 binary structural properties (sparse). MULTICLASS (3 classes as on OpenML: CI "
      "inactive / CM moderately active / CA confirmed active; CA 1.1%, CM 2.4%) - kept as TabArena defines it.",
      leak=["features stored as nominal 0/1"]),
    S("qsar_tid_11", 46953, "high_dim", "chemistry (QSAR, ChEMBL target 11)",
      "TabArena-v0.1 regression; 1024 FCFP6 fingerprint bits (sparse binary).",
      leak=["near-duplicate molecules possible"]),
    S("arcene", 41157, "high_dim", "proteomics (mass spectrometry, NIPS 2003 FS challenge)",
      "d=10000 >> n=100 (d>n case); includes probe (distractor) features by design.",
      leak=["only the 100-row challenge training split is on OpenML -> very high variance"]),
    S("ova_breast", 1128, "high_dim", "genomics (microarray, Breast vs other tissues)",
      "d=10935 > n=1545 (d>n case).", drop=["ID_REF"],
      leak=["ID_REF is an OpenML ignore attribute (sample id) - dropped"]),
    S("santander_value", 42572, "high_dim", "finance (anonymised transaction value)",
      "d=4991 > n=4459, mostly zeros (sparse d>n case), heavy-tailed regression target.",
      drop=["ID"],
      leak=["ID is the row id - dropped",
            "original Kaggle competition had a known lagged-column/row leak (columns are shifted copies)"],
      notes="Kaggle competition data; OpenML licence 'Public' - research-use terms of the original competition not verified"),
    S("mercedes_benz", 42570, "high_dim", "manufacturing (test-bench time)",
      "d=376 (8 nominal + 368 binary), n=4209 regression.", drop=["ID"],
      leak=["ID is the row id - dropped", "many constant / duplicated binary columns", "one extreme outlier in y"],
      notes="Kaggle competition data; OpenML licence 'Public'"),
    S("internet_ads", 40978, "high_dim", "web (image ad detection)",
      "d=1558, almost all sparse binary url/alt/caption indicators.",
      leak=["height/width/aratio have missing values encoded on OpenML", "duplicate rows present (count in stats)"]),
    # ---------------- 5. High-cardinality / rare class ----------------------------------------------------------
    S("click_prediction", 1220, "highcard_rare", "online advertising (KDD Cup 2012, Tencent)",
      "High-cardinality ID categoricals (ad, advertiser, keyword, title, description, user).",
      drop=["url_hash", "query_id"],
      cat=["ad_id", "advertiser_id", "keyword_id", "title_id", "description_id", "user_id"],
      leak=["url_hash/query_id are OpenML ignore attributes - dropped",
            "majority class downsampled to ~5:1 (base rate is not the population rate)",
            "user_id 0 = unknown user"]),
    S("employee_salaries", 42125, "highcard_rare", "public-sector HR (Montgomery County 2016)",
      "Dirty high-cardinality categoricals (employee_position_title ~400 levels).",
      drop=["full_name", "2016_gross_pay_received", "2016_overtime_pay", "date_first_hired"],
      cat=["division", "employee_position_title", "underfilled_job_title"],
      leak=["2016_gross_pay_received / 2016_overtime_pay are realisations of the salary - dropped",
            "full_name identifies the person - dropped", "date_first_hired duplicates year_first_hired"]),
    S("mammography", 310, "highcard_rare", "medical imaging (microcalcifications)",
      "Rare positive class (~2.3%), n=11183, 6 numeric features.",
      leak=["features anonymised (attr1..attr6)"]),
    S("satellite", 40900, "highcard_rare", "remote sensing (Landsat, anomaly version)",
      "Rare positive class (~1.5%), 36 spectral features.",
      leak=["3x3 pixel neighbourhoods may overlap between rows (spatial near-duplicates)"]),
    S("kick", 41162, "highcard_rare", "used-car auctions (Carvana 'bad buy')",
      "High-cardinality nominal Model/SubModel/Trim/zip/buyer columns, missing values, ~12% positives.",
      cat=["BYRNO", "VNZIP1"],
      leak=["WheelTypeID duplicates WheelType", "PurchDate is a purchase timestamp (dataset is also temporal)"]),
    S("allstate_claims", 42571, "highcard_rare", "insurance claims severity",
      "116 nominal columns (max ~326 levels), n=188k, heavy-tailed loss.", drop=["id"],
      leak=["id is the row id - dropped"],
      notes="Kaggle competition data; OpenML licence 'Public'"),
    S("diabetes130us", 46922, "highcard_rare", "clinical (US hospital encounters 1999-2008)",
      "TabArena-v0.1; ICD-9 diagnosis codes diag_1..3 with hundreds of levels; early-readmission target.",
      leak=["no patient id in this curated version (cannot group by patient)"]),
    S("creditcard_fraud", 1597, "highcard_rare", "payments fraud",
      "Extremely rare positive class (~0.17%), n=284,807, PCA-transformed features.",
      drop=["Time"],
      leak=["Time is the OpenML row_id attribute (seconds since first transaction) - dropped",
            "duplicate rows present (count in stats)"]),
    # ---------------- 6. Large-scale / missingness-heavy --------------------------------------------------------
    S("aps_failure", 46908, "large_missing", "automotive (Scania APS failures)",
      "TabArena-v0.1; n=76,000, 170 sensor features, ~8% missing cells, rare positives.",
      leak=["anonymised histogram bins"]),
    S("give_me_some_credit", 46929, "large_missing", "consumer credit",
      "TabArena-v0.1; n=150,000 with missing MonthlyIncome / dependents.",
      leak=["past-due count columns contain sentinel codes 96/98"]),
    S("airline_satisfaction", 46920, "large_missing", "customer survey (airline)",
      "TabArena-v0.1; n=129,880 mixed-type survey responses.",
      leak=["satisfaction is the overall survey answer; item ratings collected in the same survey"]),
    S("diamonds", 46923, "large_missing", "retail (diamond prices)",
      "TabArena-v0.1 regression; n=53,940.",
      leak=["x/y/z are physical dimensions tightly linked to carat; duplicate rows present (count in stats)"]),
    S("porto_seguro", 42742, "large_missing", "insurance (Porto Seguro safe driver)",
      "n=595,212, 57 features, missing values, ~3.6% positives.",
      leak=["anonymised features; -1 sentinels converted to missing on OpenML"],
      notes="Kaggle competition data; OpenML licence 'Public'"),
    S("kdd98", 42343, "large_missing", "fundraising (KDD Cup 1998 donors)",
      "n=82,318 (OpenML v3 subsample), 477 features with missing values and high-cardinality codes, ~12% responders.",
      leak=["TARGET_D (donation amount, companion target) and CONTROLN (record id) are not present in this version "
            "(checked)", "ADATE_*/RDATE_* are mailing/response dates of past promotions (pre-target, legitimate)"]),
    S("kddcup09_appetency", 46939, "large_missing", "telecom CRM (Orange KDD Cup 2009)",
      "TabArena-v0.1; n=50,000, 212 features, ~60% missing cells, ~1.8% positives, high-cardinality nominal vars.",
      leak=["the churn/upselling KDD09 tasks share the same X - do not add them as separate tasks"]),
    S("higgs", 23512, "large_missing", "particle physics (HIGGS subsample)",
      "n=98,050, 28 numeric kinematic features (AutoML benchmark).",
      leak=["7 high-level features are functions of the 21 low-level ones"]),
]

REJECTED = [
    ("SpeedDating", 40536, "grouped candidate: 'wave' not documented in the OpenML description; participant ids absent, "
     "so an IID split would leak participants -> rejected for both grouped and IID"),
    ("nba-shot-logs", 42806, "grouped candidate: OpenML description is only a Kaggle URL (player_id undocumented)"),
    ("nfl_games", 42143, "temporal candidate: description is just 'nfl_games' (date/season undocumented)"),
    ("weather (weatherAUS)", 46315, "grouped/temporal candidate: description is just 'weather data' (Date/Location "
     "undocumented); no default target"),
    ("rossmann_store_sales", 45647, "grouped/temporal candidate: Store/Date not documented ('from Kaggle with some "
     "pre-processing'); Kaggle competition terms"),
    ("Diabetes130US v1", 4541, "grouped candidate via patient_nbr, but same underlying data as TabArena "
     "Diabetes130US (selected in high-card regime); 3-class target"),
    ("SAT11-HAND-runtime-regression", 41980, "grouped candidate: no explicit instance id column"),
    ("appliances_energy_prediction", 46283, "temporal candidate: date column removed in the OpenML version"),
    ("seoul_bike_sharing_demand", 46297, "temporal candidate: column names anonymised to integers"),
    ("kdd_el_nino-small", 839, "temporal candidate: 'day' without year, buoy grouping undocumented"),
    ("Airlines_DepDelay_1M", 42721, "temporal candidate: Month/DayofMonth without Year -> no forward order"),
    ("Premier_League_matches", 42197, "temporal candidate: no target defined (would have to invent one)"),
    ("kick_starter_funding", 46810, "licence field 'Kaggle' (unclear) and text-modality columns"),
    ("colleges", 42727, "licence field 'NA' (unclear)"),
    ("black_friday", 44057, "User_ID/Product_ID removed in this version; licence 'GPL-1' odd for data"),
    ("Click_prediction_small v8-v11 (41434/42717/42733/43901)", 0,
     "same underlying data as Click_prediction_small v5 (1220, selected)"),
    ("KDDCup09_churn / KDDCup09_upselling", 0, "same X as kddcup09_appetency (selected)"),
    ("coil2000_insurance_policies / insurance_company", 46916, "no regime fit strong enough (d=85, rare 6%, no missing)"),
    ("physiochemical_protein / superconductivity", 46949, "TabArena numeric-only tasks with no regime fit "
     "(n<50k, d<100, no missing)"),
    ("MIC, SDSS17, anneal, maternal_health_risk, splice, students_dropout, website_phishing", 0,
     "TabArena multiclass tasks: not needed (binary/regression preferred)"),
    ("road-safety (Grinsztajn)", 45079, "surrogate target Sex_of_Driver; enough large-scale tasks"),
    ("madelon / gisette", 1485, "synthetic / artificial-distractor challenge data; enough real high-dim tasks"),
    ("christine / guillermo / SantanderCustomerSatisfaction", 41142, "anonymised AutoML/Kaggle data; enough high-dim "
     "and large tasks"),
    ("Traffic_violations, seattlecrime6, okcupid-stem, wine_reviews", 0, "multiclass high-card tasks; binary/"
     "regression alternatives available"),
    ("Grinsztajn re-uploads of selected data (electricity 44120/44156, OnlineNewsPopularity 44064, "
     "medical_charges 45048, house_prices 42165)", 0,
     "documented time/group columns removed or duplicate of the selected original version"),
    ("Exclusion list (historical / sealed)", 0, "abalone, airfoil, banknote, blood-transfusion, brazilian_houses, "
     "california_housing, concrete, cps88wages, diabetes (Pima), energy_efficiency, health_insurance, kings_county, "
     "qsar-biodeg, spambase, wine_quality and the 25 named TabArena tasks were never considered"),
]


# ------------------------------------------------------------------------------------------------------------------
def sha256_file(p: Path) -> str:
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def is_cat(s: pd.Series) -> bool:
    return (isinstance(s.dtype, pd.CategoricalDtype) or pd.api.types.is_string_dtype(s.dtype)
            or pd.api.types.is_object_dtype(s.dtype) or pd.api.types.is_bool_dtype(s.dtype))


def content_hash(df: pd.DataFrame) -> str:
    """Version-independent hash of the dataframe content (column names, dtypes, row hashes)."""
    h = hashlib.sha256()
    h.update(json.dumps([[str(c), str(t)] for c, t in df.dtypes.items()]).encode())
    h.update(pd.util.hash_pandas_object(df, index=False).to_numpy().tobytes())
    return h.hexdigest()


def suite_tasks() -> dict:
    out = {}
    for name, sid in BENCH_SUITES.items():
        try:
            s = openml.study.get_suite(sid)
            for t in s.tasks or []:
                out.setdefault(int(t), []).append(name)
        except Exception as e:  # pragma: no cover
            print(f"  suite {name} unavailable: {e}")
    return out


def pick_task(did: int, target: str, task_type: str, suites: dict):
    try:
        tl = openml.tasks.list_tasks(data_id=did, output_format="dataframe")
    except Exception:
        return "", ""
    if tl is None or len(tl) == 0 or "target_feature" not in tl.columns:
        return "", ""
    want = "Regression" if task_type == "regression" else "Classification"
    tl = tl[(tl["target_feature"] == target) & tl["task_type"].astype(str).str.contains(want)]
    if len(tl) == 0:
        return "", ""
    tl = tl.assign(in_suite=tl["tid"].map(lambda t: int(t) in suites),
                   cv10=tl.get("estimation_procedure", pd.Series("", index=tl.index)).astype(str)
                   .str.contains("10-fold Crossvalidation"))
    tl = tl.sort_values(["in_suite", "cv10", "tid"], ascending=[False, False, True])
    tid = int(tl.iloc[0]["tid"])
    return tid, "+".join(suites.get(tid, []))


def make_splits(df, spec, target, task_type, slug):
    n = len(df)
    elig = df[target].notna().to_numpy().copy()
    out = pd.DataFrame({"row": np.arange(n, dtype=np.int64)})
    rule = SPLIT_OF[spec["regime"]]
    if rule == "group":
        g = df[spec["group"]]
        elig &= g.notna().to_numpy()
    if rule == "temporal":
        tcols = spec["time"]
        elig &= df[tcols].notna().all(axis=1).to_numpy()
    idx = np.flatnonzero(elig)
    if rule == "iid":
        from sklearn.model_selection import KFold, StratifiedKFold
        y = df[target].to_numpy()[idx]
        for r in range(N_REPEATS):
            fold = np.full(n, -1, dtype=np.int8)
            if task_type in ("binary", "multiclass"):
                yy = pd.Series(y).astype(str).to_numpy()
                kf = StratifiedKFold(N_FOLDS, shuffle=True, random_state=SEED + r).split(idx, yy)
            else:
                kf = KFold(N_FOLDS, shuffle=True, random_state=SEED + r).split(idx)
            for k, (_, te) in enumerate(kf):
                fold[idx[te]] = k
            out[f"rep{r}"] = fold
        desc = f"{N_REPEATS}x{N_FOLDS}-fold {'stratified ' if task_type != 'regression' else ''}random CV (seed {SEED}+r)"
    elif rule == "group":
        gv = df[spec["group"]].astype(str).to_numpy()
        sizes = pd.Series(gv[idx]).value_counts().sort_index()
        for r in range(N_REPEATS):
            rng = np.random.default_rng(SEED + r)
            order = sizes.index.to_numpy()[rng.permutation(len(sizes))]
            load = np.zeros(N_FOLDS)
            gfold = {}
            for gname in order:  # greedy size balancing over a random group order
                k = int(np.argmin(load)); gfold[gname] = k; load[k] += sizes[gname]
            fold = np.full(n, -1, dtype=np.int8)
            fold[idx] = pd.Series(gv[idx]).map(gfold).to_numpy().astype(np.int8)
            out[f"rep{r}"] = fold
        desc = (f"{N_REPEATS}x{N_FOLDS}-fold group CV on {spec['group']} (groups shuffled with default_rng({SEED}+r), "
                f"greedy size-balanced); no group in both train and test")
    else:
        tcols = spec["time"]
        asc = spec["time_order"] == "asc"
        keys = df.loc[idx, tcols]
        order = keys.sort_values(tcols, ascending=[asc] * len(tcols), kind="mergesort")
        kid = order.groupby(tcols, sort=False, dropna=False).ngroup().to_numpy()
        pos = pd.Series(np.arange(len(order))).groupby(kid).transform("min").to_numpy()
        blk = np.floor(pos * N_BLOCKS / len(order)).astype(np.int8)
        block = np.full(n, -1, dtype=np.int8)
        block[order.index.to_numpy()] = blk
        out["block"] = block
        desc = (f"forward-chaining: rows ordered by {';'.join(tcols)} ({'ascending' if asc else 'descending'}), "
                f"cut into {N_BLOCKS} contiguous blocks (ties kept together); fold k=1..{N_BLOCKS-1} trains on "
                f"blocks <k and tests on block k (expanding window); never shuffled")
    col = "block" if rule == "temporal" else "rep0"
    if rule == "temporal":
        tr = int(((out[col] >= 0) & (out[col] < N_BLOCKS - 1)).sum()); te = int((out[col] == N_BLOCKS - 1).sum())
        sizes_txt = (tr, "inner split of train (protocol-defined)", te)
    else:
        te = int((out[col] == 0).sum()); tr = int((out[col] > 0).sum())
        sizes_txt = (tr, "inner split of train (protocol-defined)", te)
    p = SPL / f"{slug}.parquet"
    out.to_parquet(p, index=False)
    h = hashlib.sha256(out.drop(columns="row").to_numpy().tobytes()).hexdigest()
    return rule, desc, sizes_txt, h, int((~elig).sum())


def prefetch(did: int) -> str:
    """Put the data file into the openml cache with `requests` (honours the HTTPS proxy; the openml client's minio
    download does not work behind it, and its ARFF URLs use the bare openml.org host). Returns the file used."""
    import requests
    d = openml.datasets.get_dataset(did, download_data=False, download_qualities=False,
                                    download_features_meta_data=False)
    cdir = openml.utils._create_cache_directory_for_id("datasets", did)
    pq, arff = Path(cdir) / f"dataset_{did}.pq", Path(cdir) / "dataset.arff"
    if pq.is_file() or arff.is_file():
        return "cached"
    if getattr(d, "_parquet_url", None):
        r = requests.get(d._parquet_url, timeout=600)
        if r.status_code == 200 and r.content[:4] == b"PAR1":
            pq.write_bytes(r.content)
            return "parquet"
    url = d.url.replace("://openml.org/", "://www.openml.org/")
    r = requests.get(url, timeout=600)
    r.raise_for_status()
    if d.md5_checksum and hashlib.md5(r.content).hexdigest() != d.md5_checksum:
        raise RuntimeError(f"ARFF md5 mismatch for did {did}")
    arff.write_bytes(r.content)
    return "arff (md5 verified)"


def profile(spec, suites):
    slug, did = spec["slug"], spec["did"]
    t0 = time.time()
    how = prefetch(did)
    d = openml.datasets.get_dataset(did, download_data=True, download_qualities=False,
                                    download_features_meta_data=True)
    df, _, _, _ = d.get_data(target=None, include_row_id=True, include_ignore_attribute=True)
    if any(isinstance(t, pd.SparseDtype) for t in df.dtypes):
        df = df.sparse.to_dense() if all(isinstance(t, pd.SparseDtype) for t in df.dtypes) else \
            df.apply(lambda s: s.sparse.to_dense() if isinstance(s.dtype, pd.SparseDtype) else s)
    df.columns = [str(c) for c in df.columns]
    target = spec["target"] or d.default_target_attribute
    assert target in df.columns, (slug, target)
    raw_path = RAW / f"{slug}.parquet"
    df.to_parquet(raw_path, index=False, compression="zstd")
    raw_sha = sha256_file(raw_path)

    auto_drop = [c for c in (d.ignore_attribute or []) + ([d.row_id_attribute] if d.row_id_attribute else [])
                 if c and c in df.columns]
    missing_spec = [c for c in spec["drop"] if c not in df.columns]
    drop = [c for c in dict.fromkeys(spec["drop"] + auto_drop) if c in df.columns and c != target]
    feats = [c for c in df.columns if c != target and c not in drop]
    cat = [c for c in feats if (is_cat(df[c]) or c in spec["cat"]) and c not in spec["num"]]
    num = [c for c in feats if c not in cat]
    X = df[feats]
    y = df[target]
    n_tmiss = int(y.isna().sum())
    if spec["task_type"]:
        task_type = spec["task_type"]
    elif is_cat(y):
        task_type = "binary" if y.nunique(dropna=True) == 2 else "multiclass"
    else:
        task_type = "regression"
    vc = y.value_counts(dropna=True)
    stats = dict(n_rows=len(df), n_features=len(feats), n_numeric=len(num), n_categorical=len(cat),
                 missing_fraction=float(X.isna().to_numpy().mean()) if len(feats) else 0.0,
                 max_category_cardinality=int(max([X[c].nunique(dropna=True) for c in cat], default=0)),
                 n_target_missing=n_tmiss, memory_mb=round(df.memory_usage(deep=True).sum() / 2**20, 1),
                 n_duplicate_rows=int(df[feats + [target]].duplicated().sum()))
    if num:
        xn = np.column_stack([X[c].to_numpy(dtype=float, na_value=np.nan) if pd.api.types.is_numeric_dtype(X[c])
                              else pd.to_numeric(X[c].astype(str), errors="coerce").to_numpy(dtype=float)
                              for c in num])
        stats["zero_fraction_numeric"] = float(np.nanmean(xn == 0))
    top_cards = sorted(((int(X[c].nunique(dropna=True)), c) for c in cat), reverse=True)[:5]
    stats["top_cardinalities"] = ";".join(f"{c}={k}" for k, c in top_cards)
    # near-unique integer/categorical columns (possible IDs) - flagged for review, never auto-dropped
    stats["id_like_flags"] = ";".join(c for c in feats if (c in cat or pd.api.types.is_integer_dtype(X[c]))
                                       and X[c].nunique(dropna=True) > 0.95 * len(X))
    if task_type == "regression":
        yv = pd.to_numeric(y, errors="coerce").dropna()
        sk = float(yv.skew())
        stats.update(target_skew=round(sk, 3), target_mean=float(yv.mean()), target_std=float(yv.std()),
                     target_min=float(yv.min()), target_max=float(yv.max()))
        metric = "mae" if abs(sk) > SKEW_MAE else "rmse"
        pos_class, n_classes, minority = "", "", ""
    else:
        metric = "logloss"
        n_classes = int(len(vc))
        minority = float(vc.min() / vc.sum())
        pos_class = str(vc.idxmin()) if task_type == "binary" else ""
        stats["class_counts"] = ";".join(f"{k}={v}" for k, v in vc.items())
    if spec["group"]:
        gs = df.loc[y.notna(), spec["group"]].value_counts()
        stats.update(n_groups=int(len(gs)), rows_per_group_min=int(gs.min()),
                     rows_per_group_median=float(gs.median()), rows_per_group_max=int(gs.max()))
    if spec["time"]:
        tc = spec["time"]
        if len(tc) == 1:
            tv = df[tc[0]].dropna()
            stats["time_range"] = f"{tv.min()} .. {tv.max()}"
        else:
            o = df[tc].dropna().sort_values(tc)
            stats["time_range"] = f"{tuple(o.iloc[0].tolist())} .. {tuple(o.iloc[-1].tolist())} ({';'.join(tc)})"
    rule, sdesc, sizes, split_hash, n_inel = make_splits(df, spec, target, task_type, slug)
    tid, in_suites = pick_task(did, target, task_type, suites)
    q = {}
    rec = dict(
        slug=slug, dataset_id=slug, source="OpenML", source_url=f"https://www.openml.org/d/{did}",
        version=d.version, license=d.licence, licence=d.licence, task_type=task_type, domain=spec["domain"],
        regime=spec["regime"], n_classes=n_classes, minority_class_fraction=minority,
        group_column=spec["group"] or "", group_col=spec["group"] or "",
        timestamp_column=";".join(spec["time"] or []), time_col=";".join(spec["time"] or []),
        time_order=spec["time_order"] if spec["time"] else "",
        split_rule=rule, split_desc=sdesc, train_size=sizes[0], validation_size=sizes[1], test_size=sizes[2],
        n_rows_excluded_from_splits=n_inel,
        raw_data_hash=f"sha256:{raw_sha}", raw_sha256=raw_sha, raw_content_sha256=content_hash(df),
        processed_data_hash="n/a (no processing; harness applies drop_cols/cat_cols)",
        split_hash=f"sha256:{split_hash}", split_path=str(SPL / f"{slug}.parquet"),
        leakage_risks=" | ".join(spec["leak"]), primary_metric=metric, included_for_direction="all (shared panel)",
        notes=spec["notes"], raw_path=str(raw_path), target_col=target, positive_class=pos_class,
        drop_cols=";".join(drop), cat_cols=";".join(cat), n_ordinal="",
        openml_did=did, openml_version=d.version, openml_task_id=tid, benchmark_suites=in_suites,
        openml_md5=d.md5_checksum or "", openml_parquet_url=getattr(d, "parquet_url", "") or "",
        openml_upload_date=d.upload_date, citation=(d.citation or "").replace("\n", " ")[:300],
        original_data_url=d.original_data_url or "", drop_cols_absent_in_data=";".join(missing_spec),
        why=spec["why"], downloaded_as=how, seconds=round(time.time() - t0, 1),
    )
    rec.update(stats)
    print(f"  {slug}: n={stats['n_rows']} d={stats['n_features']} {task_type} metric={metric} "
          f"miss={stats['missing_fraction']:.3f} maxcard={stats['max_category_cardinality']} "
          f"minority={minority if minority == '' else round(minority, 4)} tid={tid} {rec['seconds']}s"
          + (f" ABSENT_DROP={missing_spec}" if missing_spec else ""), flush=True)
    return rec


def partition(recs):
    by = {}
    for r in recs:
        by.setdefault(r["regime"], []).append(r["slug"])
    part = {}
    for reg, slugs in by.items():
        s = sorted(slugs)
        perm = np.random.default_rng(SEED).permutation(len(s))
        k_screen = math.ceil(len(s) / 2)
        for i, j in enumerate(perm):
            part[s[j]] = "screen" if i < k_screen else "confirm"
    return part


TEMPLATE = ["dataset_id", "source", "source_url", "version", "license", "task_type", "domain", "regime", "n_rows",
            "n_features", "n_numeric", "n_categorical", "n_ordinal", "n_classes", "minority_class_fraction",
            "missing_fraction", "max_category_cardinality", "group_column", "n_groups", "timestamp_column",
            "split_rule", "train_size", "validation_size", "test_size", "raw_data_hash", "processed_data_hash",
            "split_hash", "leakage_risks", "primary_metric", "included_for_direction", "notes"]
EXTRA = ["slug", "partition", "raw_path", "target_col", "positive_class", "drop_cols", "cat_cols", "group_col",
         "time_col", "time_order", "openml_did", "openml_version", "openml_task_id", "licence", "raw_sha256",
         "raw_content_sha256", "openml_md5", "split_path", "split_desc", "n_rows_excluded_from_splits",
         "n_target_missing", "rows_per_group_min", "rows_per_group_median", "rows_per_group_max", "time_range",
         "zero_fraction_numeric", "top_cardinalities", "class_counts", "target_skew", "n_duplicate_rows",
         "id_like_flags", "memory_mb", "benchmark_suites", "downloaded_as", "citation", "original_data_url"]


def write_card(r):
    m = {"rmse": "RMSE", "mae": "MAE", "logloss": "log-loss"}[r["primary_metric"]]
    metric_why = (f"regression; target skewness {r.get('target_skew')} -> "
                  f"{'heavy-tailed (|skew|>2) -> MAE' if r['primary_metric'] == 'mae' else 'not heavy-tailed -> RMSE'}"
                  if r["task_type"] == "regression" else
                  f"{r['task_type']} classification -> log-loss (also AUROC/AUPRC/balanced accuracy"
                  f"{' - imbalanced' if r['minority_class_fraction'] != '' and float(r['minority_class_fraction']) < 0.2 else ''})")
    lines = [
        f"# {r['slug']}  ({r['regime']}, partition: {r['partition']})", "",
        f"- Source: OpenML did {r['openml_did']} v{r['openml_version']} — {r['source_url']}"
        + (f"; task {r['openml_task_id']}" if r["openml_task_id"] != "" else "; no matching OpenML task")
        + (f" (suites: {r['benchmark_suites']})" if r["benchmark_suites"] else ""),
        f"- Licence (OpenML field): `{r['licence']}`" + (f" — {r['notes']}" if r["notes"] else ""),
        f"- Domain: {r['domain']}",
        f"- Raw file: `{r['raw_path']}` sha256 `{r['raw_sha256']}`; content hash `{r['raw_content_sha256'][:16]}…`; "
        f"OpenML md5 `{r['openml_md5']}`",
        "", "## Why included", r["why"], "",
        "## Target and metric",
        f"- Target: `{r['target_col']}` ({r['task_type']})"
        + (f"; positive (minority) class `{r['positive_class']}` = {float(r['minority_class_fraction']):.4f}"
           if r["positive_class"] != "" else "")
        + (f"; class counts {r.get('class_counts')}" if r.get("class_counts") and r["task_type"] == "multiclass" else ""),
        f"- Primary metric: **{m}** ({metric_why}).",
        "", "## Shape",
        f"- n={r['n_rows']}, d={r['n_features']} features after drops ({r['n_numeric']} numeric, "
        f"{r['n_categorical']} categorical; max cardinality {r['max_category_cardinality']}"
        + (f"; top: {r['top_cardinalities']}" if r.get("top_cardinalities") else "") + ")",
        f"- Missing fraction (feature cells): {r['missing_fraction']:.4f}; target missing: {r['n_target_missing']}; "
        f"exact duplicate rows (features+target): {r['n_duplicate_rows']}; zero fraction of numeric cells: "
        f"{r.get('zero_fraction_numeric', 'n/a') if r.get('zero_fraction_numeric') is None else round(r['zero_fraction_numeric'], 4)}; "
        f"in-memory {r['memory_mb']} MB",
    ]
    if r["group_col"]:
        lines.append(f"- Group column `{r['group_col']}`: {r['n_groups']} groups; rows/group min "
                     f"{r['rows_per_group_min']} / median {r['rows_per_group_median']} / max {r['rows_per_group_max']}")
    if r["time_col"]:
        lines.append(f"- Time column(s) `{r['time_col']}` (order {r['time_order']}): range {r['time_range']}")
    lines += ["", "## Split rule", f"- `{r['split_rule']}`: {r['split_desc']}.",
              f"- Split file `{r['split_path']}` ({r['split_hash']}); rows excluded (missing target/group/time): "
              f"{r['n_rows_excluded_from_splits']}. Fold-0 sizes: train {r['train_size']}, test {r['test_size']}.",
              "- Preprocessing (imputation, encoding, scaling) fitted on the training part only.",
              "", "## Leakage risks and columns dropped",
              f"- drop_cols: `{r['drop_cols'] or '(none)'}`"
              + (f" (listed but absent in this version: {r['drop_cols_absent_in_data']})" if r["drop_cols_absent_in_data"] else ""),
              f"- cat_cols: {r['n_categorical']} columns (see manifest)"]
    lines += [f"- {x}" for x in r["leakage_risks"].split(" | ") if x]
    if r.get("id_like_flags"):
        lines.append(f"- Auto-flag (near-unique integer/categorical columns, review before use): {r['id_like_flags']}")
    if r["n_duplicate_rows"]:
        lines.append(f"- {r['n_duplicate_rows']} exact duplicate rows: report deduplicated sensitivity if relevant (§3.1).")
    (JOB / "dataset_cards" / f"{r['slug']}.md").write_text("\n".join(lines) + "\n")


def write_readme(recs, counts_note):
    df = pd.DataFrame(recs)
    tab = df.pivot_table(index="regime", columns="partition", values="slug", aggfunc="count", fill_value=0)
    tab = tab.reindex(REGIMES).fillna(0).astype(int)
    du = subprocess.run(["du", "-sh", str(RAW), str(SPL)], capture_output=True, text=True).stdout.strip()
    rows = ["| regime | screen | confirm | total | slugs (screen / confirm) |", "|---|---:|---:|---:|---|"]
    for reg in REGIMES:
        sub = df[df.regime == reg]
        sc = ", ".join(sorted(sub[sub.partition == "screen"].slug)); cf = ", ".join(sorted(sub[sub.partition == "confirm"].slug))
        rows.append(f"| {reg} | {int(tab.loc[reg].get('screen', 0))} | {int(tab.loc[reg].get('confirm', 0))} | "
                    f"{len(sub)} | {sc} / {cf} |")
    rej = "\n".join(f"- **{n}**{f' (did {d})' if d else ''}: {why}" for n, d, why in REJECTED)
    txt = f"""# G0-D — fresh dataset panel

Generated by `select.py` (re-run: `python research_v1/jobs/G0-D/select.py`). {len(df)} tasks, all from OpenML.
Raw data lives outside the repo in `/home/user/rv1_data/raw/<slug>.parquet` (OpenML dataframe incl. target, row-id and
ignore attributes, unmodified); canonical split assignments in `/home/user/rv1_data/splits/<slug>.parquet`.
Disk: {du.replace(chr(10), '; ')}.

## Regime counts

{chr(10).join(rows)}

{counts_note}

## Partition procedure (exact)

For each regime separately: take the selected slugs, sort them alphabetically (Python `sorted`), draw
`perm = numpy.random.default_rng({SEED}).permutation(k)` (a fresh generator per regime, k = number of slugs),
and walk the sorted list in the order `sorted_slugs[perm[0]], sorted_slugs[perm[1]], ...`: the first `ceil(k/2)`
are `screen`, the rest `confirm`. The confirm partition is sealed: Wave-1/2 jobs must not load confirm rows.

## Manifest columns

`dataset_manifest.csv` = the columns of `agent_runbook/DATASET_MANIFEST_TEMPLATE.csv` followed by machine-readable
harness columns: `slug, partition, raw_path, target_col, positive_class` (binary: minority label as stored),
`drop_cols` (semicolon list: IDs/leakage/ignore/row-id columns to remove from features; group/time columns are
listed separately in `group_col`/`time_col` even when dropped), `cat_cols` (semicolon list, treat as categorical;
everything else among non-dropped columns is numeric - coerce with `pd.to_numeric(col.astype(str), errors="coerce")`
when stored as category, e.g. pbcseq.day), `primary_metric` (rmse|mae|logloss), `split_rule`
(iid|group|temporal), `time_col` (semicolon list = lexicographic sort keys) and `time_order` (asc|desc), plus
provenance/profile columns (OpenML did/version/task id/md5, licence, raw sha256 of the parquet file, a
pyarrow-version-independent content hash, split file path + hash, group/time statistics, cardinalities, duplicates).
Rows with missing target are kept in the raw file but excluded from every split (fold = -1).

## Rules applied

- Regression metric decided now: |skewness(target)| > {SKEW_MAE} -> MAE, else RMSE. Classification -> log-loss.
- Splits (§3.1): iid -> {N_REPEATS}x{N_FOLDS}-fold (stratified for classification), seeds {SEED}+r; group ->
  {N_REPEATS}x{N_FOLDS}-fold group CV with shuffled, size-balanced group-to-fold assignment; temporal ->
  {N_BLOCKS} contiguous time blocks, forward-chaining (train on blocks < k, test on block k, k=1..{N_BLOCKS-1}).
  Split files hold `rep0..rep2` (fold id) or `block`; `split_hash` = sha256 of the fold-id matrix bytes.
  These are canonical defaults; if G0-B fixes a different repeat/fold count the harness regenerates them from the
  same rules and records new hashes.
- Group/time columns were accepted only when explicitly present as columns AND documented in the OpenML
  description (or the description of the OpenML version it binarises). Never inferred from row order.
- Exclusions: the sealed historical datasets and the 25 named TabArena tasks were not considered; datasets with
  the same underlying data were rejected (see below).
- Licence = OpenML licence field verbatim. Several are the generic OpenML value 'Public'/'public'; Kaggle-competition
  sources (santander_value, mercedes_benz, allstate_claims, porto_seguro) have OpenML licence 'Public' but the
  original competition terms were not verified (no network access to Kaggle).

## Rejected candidates

{rej}
"""
    (JOB / "README.md").write_text(txt)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--only", default="")
    a = ap.parse_args()
    for p in (RAW, SPL, CACHE, JOB / "dataset_cards"):
        p.mkdir(parents=True, exist_ok=True)
    openml.config.set_root_cache_directory(str(CACHE))
    specs = [s for s in SPECS if not a.only or s["slug"] in a.only.split(",")]
    assert len({s["slug"] for s in SPECS}) == len(SPECS) and len({s["did"] for s in SPECS}) == len(SPECS)
    print("fetching benchmark suites ...", flush=True)
    suites = suite_tasks()
    recs = []
    for s in specs:
        print(f"[{len(recs)+1}/{len(specs)}] {s['slug']} (did {s['did']})", flush=True)
        recs.append(profile(s, suites))
    part = partition(recs)
    for r in recs:
        r["partition"] = part[r["slug"]]
        write_card(r)
    df = pd.DataFrame(recs)
    cols = TEMPLATE + [c for c in EXTRA if c not in TEMPLATE]
    df.reindex(columns=cols).to_csv(JOB / "dataset_manifest.csv", index=False)
    (JOB / "profile.json").write_text(json.dumps(recs, indent=1, default=str))
    cnt = df.regime.value_counts()
    low = [f"{r} ({int(cnt.get(r, 0))})" for r in REGIMES if cnt.get(r, 0) < 4]
    thin = [f"{r} (confirm={int(((df.regime == r) & (df.partition == 'confirm')).sum())})" for r in REGIMES
            if cnt.get(r, 0) < 8]
    note = ("All regimes reach the minimum of 4 tasks." if not low else f"BELOW MINIMUM 4: {', '.join(low)}.")
    if thin:
        note += f" Regimes with k<8 (confirm partition thinner than 4): {', '.join(thin)}."
    write_readme(recs, note)
    print(note)


if __name__ == "__main__":
    main()
