"""A5-REAL-GROUPED / A6-FRESH-CONFIRM — candidate grouped real datasets: download, hash, profile.

Run (from repo root):
    /home/user/venv-rv1/bin/python research_v2/jobs/A5-REAL-GROUPED/fetch.py              # all candidates
    /home/user/venv-rv1/bin/python research_v2/jobs/A5-REAL-GROUPED/fetch.py --only a,b   # some slugs

Writes
  /home/user/rv2_data/raw/<slug>.parquet          raw OpenML dataframe, unmodified (all columns incl. target,
                                                  row-id and ignore attributes), zstd parquet
  research_v2/jobs/A5-REAL-GROUPED/profile.json   measurements per slug (see PROFILE ONLY below)
  research_v2/jobs/A5-REAL-GROUPED/datasets.json  machine-readable spec + hashes + role (merged from SPECS)

PROFILE ONLY. This script never fits a model and never computes any statistic that involves the target together
with a feature or with the group (no correlations, no per-group target means, no mutual information). The only
target statistics are its own marginal ones (type, missing count, class counts / quantiles). Feature statistics are
X-only (dtype, missingness, cardinality, whether a column is constant within every group). These datasets may become
confirmation test data (A6), so nothing here may inform a modelling choice through the target.

Judgements (target, group column, columns to drop, role) are written down in SPECS before profiling; measurements are
computed from the downloaded data. Download path mirrors research_v1/jobs/G0-D/select.py (`requests` through the
HTTPS proxy into the openml cache, ARFF md5 verified against OpenML when the parquet mirror is not used).
"""
from __future__ import annotations

import argparse, hashlib, json, sys, time, warnings
from pathlib import Path

import numpy as np
import pandas as pd
import openml

warnings.filterwarnings("ignore")
JOB = Path(__file__).resolve().parent
DATA = Path("/home/user/rv2_data")
RAW = DATA / "raw"
CACHE = Path("/home/user/rv1_data/openml_cache")  # shared with research_v1 G0-D


def S(slug, did, version, domain, task_type, target, group_col, drop=(), positive=None, target_rule=None,
      role="", rank=0, notes=""):
    return dict(slug=slug, openml_id=did, version=version, domain=domain, task_type=task_type, target=target,
                group_col=group_col, drop_cols=list(drop), positive_class=positive, target_rule=target_rule,
                role=role, rank=rank, notes=notes)


# role: "A6-fresh" (held back, do not open beyond this profile), "A5-dev", "reserve" (eligible backup), "reject".
SPECS = [
    S("physionet_sepsis", 46817, 2, "clinical / ICU time series", "binary", "SepsisLabel", "Patient_ID",
      drop=["Patient_ID", "Unnamed__0"], positive=1, role="A6-fresh", rank=1,
      notes="Unnamed__0 == Hour on every row (row index inside each patient file) -> dropped as duplicate. "
            "Patient_ID < 100000 = hospital A, >= 100000 = hospital B (harness may add this group-level flag). "
            "OpenML licence field 'Physionet' (challenge-2019 data; CC BY 4.0 on PhysioNet, not re-verified: "
            "physionet.org unreachable here)."),
    S("wine_reviews", 41275, 1, "consumer products / food", "regression", "points", "winery",
      drop=["winery", "description", "title", "designation", "region_2", "taster_twitter_handle"],
      role="A6-fresh", rank=2,
      notes="description is the taster's review text (written with the score) -> leakage; title embeds winery "
            "name + vintage; designation/region_2/taster_twitter_handle are OpenML ignore attributes. 9983 exact duplicate rows "
            "(double-scraped reviews, same winery -> same group); de-duplicate before use."),
    S("fifa22_wage", 46976, 30, "sports (football player wages)", "regression", "wage_eur", "club_name",
      drop=["club_name", "club_joined", "club_loaned_from", "player_tags", "player_traits", "player_positions",
            "nationality_name"], role="A6-fresh", rank=3,
      notes="rows with missing club_name (free agents) must be dropped (no group). club_joined is a date string; "
            "tags/traits/positions are multi-label strings; nationality_name high-card. league_name kept "
            "(coarser than the group, constant within club). Target skew 6.5: fix the target transform (e.g. log) "
            "in the locked protocol before opening."),
    S("parkinsons_telemonitoring", 4531, 1, "clinical / biomedical voice", "regression", "motor_UPDRS", "subject.",
      drop=["subject.", "total_UPDRS"], role="A5-dev", rank=4,
      notes="total_UPDRS = motor_UPDRS + non-motor parts (alternative target, leakage) -> dropped."),
    S("nba_shot_logs", 42806, 1, "sports (basketball shots)", "binary", "FGM", "player_id",
      drop=["player_id", "player_name", "SHOT_RESULT", "PTS", "GAME_ID", "MATCHUP", "W", "FINAL_MARGIN",
            "CLOSEST_DEFENDER", "CLOSEST_DEFENDER_PLAYER_ID", "GAME_CLOCK"], positive=1, role="A5-dev", rank=5,
      notes="SHOT_RESULT == FGM and PTS = FGM*PTS_TYPE (direct leakage); W/FINAL_MARGIN are post-game outcomes "
            "(partly caused by the shots) -> leakage; GAME_ID/MATCHUP ids; defender columns are other players' "
            "ids (cross-group links); GAME_CLOCK is an mm:ss string (harness may parse). OpenML says CC0 but the "
            "Kaggle source says 'Unknown'; player_id undocumented on OpenML (G0-D rejected it for that)."),
    S("corporate_credit_rating", 43344, 1, "finance (corporate credit ratings)", "binary", "Rating", "Symbol",
      drop=["Symbol", "Name", "Date"], positive="speculative",
      target_rule="Rating in {BB, B, CCC, CC, C, D} -> 'speculative' (1); {AAA, AA, A, BBB} -> 0",
      role="A5-dev", rank=6,
      notes="10-class target binarised at the investment-grade boundary (rule fixed here, before any model). "
            "Name duplicates Symbol; Date string (harness may derive year)."),
    S("us_crime_state", 42730, 2, "social / criminology (US communities)", "regression", "ViolentCrimesPerPop",
      "state", drop=["state", "county", "community", "communityname", "fold"], role="A5-dev", rank=7,
      notes="county/community are mostly-missing FIPS codes; communityname is the OpenML ignore attribute; fold "
            "is the UCI CV-fold artefact."),
    S("lt_vehicle_loan", 46430, 1, "consumer credit (vehicle loans, India)", "binary", "loan_default", "branch_id",
      drop=["branch_id", "uniqueid", "employee_code_id", "supplier_id", "current_pincode_id", "date.of.birth",
            "disbursaldate", "mobileno_avl_flag"], positive=1, role="reserve", rank=8,
      notes="ids dropped (row id, loan officer, dealer, customer pincode); raw date strings dropped (harness may "
            "derive age at disbursal); mobileno_avl_flag is constant. Licence: OpenML 'Public', Kaggle source says 'Other (specified in "
            "description)' and the description specifies none -> licence unclear, so reserve only."),
    S("who_life_expectancy", 43505, 1, "public health (country-year panel)", "regression", "life_expect", "country",
      drop=["country", "country_code", "life_exp60", "une_life", "adult_mortality", "infant_mort", "age1-4mort"],
      role="reserve", rank=9,
      notes="une_life is a second life-expectancy series (near-copy of target); life_exp60 and the three "
            "mortality rates are life-table inputs that mechanically determine life expectancy -> dropped."),
    S("medical_noshow", 43439, 1, "health services (appointment no-shows, Brazil)", "binary", "No-show",
      "Neighbourhood", drop=["Neighbourhood", "PatientId", "AppointmentID", "ScheduledDay", "AppointmentDay"],
      positive="Yes", role="reserve", rank=10,
      notes="PatientId is an alternative (much finer) grouping; ScheduledDay/AppointmentDay are timestamp strings "
            "(harness may derive lead time / weekday)."),
    S("melbourne_housing", 43447, 1, "real estate (Melbourne sales)", "regression", "Price", "Suburb",
      drop=["Suburb", "Address", "Postcode", "Date"], role="reserve", rank=11,
      notes="Address is a row id; Postcode ~ Suburb (alias of group); Date string."),
    S("zurich_delays_line", 42495, 2, "transport (tram/bus delays)", "regression", "delay", "line_number",
      drop=["line_number", "stop_id"], role="reject", rank=12,
      notes="lines share stops, days and weather -> groups not independent; kept only as documented reject."),
]


# ------------------------------------------------------------------------------------------------------------------
def sha256_file(p: Path) -> str:
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def content_hash(df: pd.DataFrame) -> str:
    """Version-independent hash of the dataframe content (column names, dtypes, row hashes); same as G0-D."""
    h = hashlib.sha256()
    h.update(json.dumps([[str(c), str(t)] for c, t in df.dtypes.items()]).encode())
    h.update(pd.util.hash_pandas_object(df, index=False).to_numpy().tobytes())
    return h.hexdigest()


def is_cat(s: pd.Series) -> bool:
    return (isinstance(s.dtype, pd.CategoricalDtype) or pd.api.types.is_string_dtype(s.dtype)
            or pd.api.types.is_object_dtype(s.dtype) or pd.api.types.is_bool_dtype(s.dtype))


def prefetch(did: int) -> str:
    """Same as G0-D: fetch the data file with `requests` (honours the HTTPS proxy) into the openml cache."""
    import requests
    d = openml.datasets.get_dataset(did, download_data=False, download_qualities=False,
                                    download_features_meta_data=False)
    cdir = openml.utils._create_cache_directory_for_id("datasets", did)
    pq, arff = Path(cdir) / f"dataset_{did}.pq", Path(cdir) / "dataset.arff"
    if pq.is_file() or arff.is_file():
        return "cached"
    if getattr(d, "_parquet_url", None):
        r = requests.get(d._parquet_url, timeout=900)
        if r.status_code == 200 and r.content[:4] == b"PAR1":
            pq.write_bytes(r.content)
            return "parquet"
    url = d.url.replace("://openml.org/", "://www.openml.org/")
    r = requests.get(url, timeout=900)
    r.raise_for_status()
    if d.md5_checksum and hashlib.md5(r.content).hexdigest() != d.md5_checksum:
        raise RuntimeError(f"ARFF md5 mismatch for did {did}")
    arff.write_bytes(r.content)
    return "arff (md5 verified)"


def target_series(df: pd.DataFrame, spec) -> pd.Series:
    y = df[spec["target"]]
    if spec["slug"] == "corporate_credit_rating":
        spec_lv = {"BB", "B", "CCC", "CC", "C", "D"}
        ig_lv = {"AAA", "AA", "A", "BBB"}
        lv = set(y.dropna().astype(str).unique())
        assert lv <= spec_lv | ig_lv, f"unexpected rating levels {lv - spec_lv - ig_lv}"
        y = y.astype(str).map(lambda v: "speculative" if v in spec_lv else "investment").where(y.notna())
    return y


def profile(spec) -> dict:
    slug, did = spec["slug"], spec["openml_id"]
    t0 = time.time()
    how = prefetch(did)
    d = openml.datasets.get_dataset(did, download_data=True, download_qualities=False,
                                    download_features_meta_data=True)
    assert int(d.version) == spec["version"], (slug, d.version)
    df, _, _, _ = d.get_data(target=None, include_row_id=True, include_ignore_attribute=True)
    df.columns = [str(c) for c in df.columns]
    for c in [spec["target"], spec["group_col"], *spec["drop_cols"]]:
        assert c in df.columns, (slug, c)
    raw_path = RAW / f"{slug}.parquet"
    df.to_parquet(raw_path, index=False, compression="zstd")

    g = df[spec["group_col"]]
    y = target_series(df, spec)
    keep = g.notna() & y.notna()
    sizes = g[keep].value_counts().sort_values(ascending=False).to_numpy()
    k10 = max(1, int(np.ceil(0.10 * len(sizes))))
    feats = [c for c in df.columns if c not in set(spec["drop_cols"]) | {spec["target"], spec["group_col"]}]
    X = df.loc[keep, feats]
    gk = g[keep]
    # X-only: is a feature constant within every group (a pure group-level covariate)?
    nun = X.groupby(gk.astype(str).to_numpy(), observed=True).nunique(dropna=True).max()
    group_level = sorted(c for c in feats if nun.get(c, 0) <= 1)
    cat = [c for c in feats if is_cat(X[c])]
    rec = dict(
        slug=slug, openml_id=did, version=int(d.version), name=d.name, licence=d.licence,
        openml_md5=d.md5_checksum or "", original_url=d.original_data_url or "", download=how,
        raw_path=str(raw_path), sha256=sha256_file(raw_path), content_sha256=content_hash(df),
        n_raw=int(len(df)), n_cols_raw=int(df.shape[1]), n=int(keep.sum()),
        n_group_missing=int(g.isna().sum()), n_target_missing=int(y.isna().sum()),
        n_groups=int(len(sizes)), group_size_min=int(sizes.min()), group_size_median=float(np.median(sizes)),
        group_size_max=int(sizes.max()), n_singleton_groups=int((sizes == 1).sum()),
        share_rows_top10pct_groups=round(float(sizes[:k10].sum() / sizes.sum()), 4),
        n_features=len(feats), n_numeric=len(feats) - len(cat), n_categorical=len(cat),
        n_group_level_features=len(group_level), group_level_features=group_level,
        feature_missing_fraction=round(float(X.isna().to_numpy().mean()), 4) if feats else 0.0,
        max_cat_cardinality=int(max([X[c].nunique() for c in cat], default=0)),
        target_dtype=str(df[spec["target"]].dtype), seconds=round(time.time() - t0, 1),
    )
    if spec["task_type"] == "binary":
        vc = y[keep].astype(str).value_counts()
        rec["class_counts"] = {str(k): int(v) for k, v in vc.items()}
        rec["positive_fraction"] = round(float((y[keep].astype(str) == str(spec["positive_class"])).mean()), 4)
        assert len(vc) == 2, (slug, vc)
    else:
        q = pd.to_numeric(y[keep]).quantile([0, .25, .5, .75, 1]).round(4).tolist()
        rec["target_quantiles"] = q
        rec["target_skew"] = round(float(pd.to_numeric(y[keep]).skew()), 3)
    return rec


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--only", default="")
    a = ap.parse_args()
    RAW.mkdir(parents=True, exist_ok=True)
    CACHE.mkdir(parents=True, exist_ok=True)
    openml.config.set_root_cache_directory(str(CACHE))
    only = set(filter(None, a.only.split(",")))
    pfile = JOB / "profile.json"
    prof = json.loads(pfile.read_text()) if pfile.is_file() else {}
    for spec in SPECS:
        if only and spec["slug"] not in only:
            continue
        print(f"[{spec['slug']}] did {spec['openml_id']} ...", flush=True)
        prof[spec["slug"]] = profile(spec)
        r = prof[spec["slug"]]
        print(f"   n={r['n']} groups={r['n_groups']} sizes {r['group_size_min']}/{r['group_size_median']}/"
              f"{r['group_size_max']} top10%={r['share_rows_top10pct_groups']} sha256={r['sha256'][:12]}",
              flush=True)
    pfile.write_text(json.dumps(prof, indent=1, sort_keys=True) + "\n")
    out = []
    for spec in SPECS:
        r = prof.get(spec["slug"])
        if r is None:
            continue
        out.append(dict(slug=spec["slug"], openml_id=spec["openml_id"], version=spec["version"],
                        target=spec["target"], target_rule=spec["target_rule"],
                        positive_class=spec["positive_class"], group_col=spec["group_col"],
                        drop_cols=spec["drop_cols"], task_type=spec["task_type"], domain=spec["domain"],
                        n=r["n"], n_groups=r["n_groups"], licence=r["licence"], openml_md5=r["openml_md5"],
                        sha256=r["sha256"], content_sha256=r["content_sha256"], raw_path=r["raw_path"],
                        role=spec["role"], rank=spec["rank"], notes=spec["notes"]))
    (JOB / "datasets.json").write_text(json.dumps(out, indent=1) + "\n")


if __name__ == "__main__":
    sys.exit(main())
