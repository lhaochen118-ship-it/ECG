"""Restore research_v1 raw parquet files from OpenML into $RV1_DATA_DIR; fail unless raw_content_sha256 matches the
G0-D manifest. usage: python research_v3/ops/restore_data.py slug1,slug2,..."""
import csv, importlib.util, os, sys
from pathlib import Path
import pandas as pd
ROOT = Path(__file__).resolve().parents[2]
spec = importlib.util.spec_from_file_location("g0d", ROOT / "research_v1/jobs/G0-D/select.py")
g = importlib.util.module_from_spec(spec); spec.loader.exec_module(g)
import openml
g.RAW = Path(os.environ.get("RV1_DATA_DIR", g.RAW)); g.CACHE = g.RAW.parent / "openml_cache"
for p in (g.RAW, g.CACHE): p.mkdir(parents=True, exist_ok=True)
openml.config.set_root_cache_directory(str(g.CACHE))
man = {r["slug"]: r for r in csv.DictReader(open(os.environ.get("RV1_MANIFEST", ROOT / "research_v1/jobs/G0-D/dataset_manifest.csv")))}
bad = 0
for s in sys.argv[1].split(","):
    m = man[s]; did = int(m["openml_did"]); out = g.RAW / f"{s}.parquet"
    if not out.exists():
        g.prefetch(did)
        d = openml.datasets.get_dataset(did, download_data=True, download_qualities=False, download_features_meta_data=True)
        df, _, _, _ = d.get_data(target=None, include_row_id=True, include_ignore_attribute=True)
        if any(isinstance(t, pd.SparseDtype) for t in df.dtypes):
            df = df.apply(lambda c: c.sparse.to_dense() if isinstance(c.dtype, pd.SparseDtype) else c)
        df.columns = [str(c) for c in df.columns]
        df.to_parquet(out, index=False, compression="zstd")
    if g.sha256_file(out) == m["raw_sha256"]:   # byte-identical file (pandas-version independent)
        print("DATA", s, did, "file_sha256 OK", flush=True); continue
    ok = g.content_hash(pd.read_parquet(out)) == m["raw_content_sha256"]; bad += not ok
    print("DATA", s, did, "content_hash", "OK" if ok else "MISMATCH", flush=True)
sys.exit(5 if bad else 0)
