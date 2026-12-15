"""Restore research_v1 raw parquet files from OpenML and verify raw_content_sha256 against the G0-D manifest.
usage: python restore_data.py <repo_root> slug1,slug2,..."""
import csv, importlib.util, sys
from pathlib import Path
import pandas as pd
root, slugs = Path(sys.argv[1]), sys.argv[2].split(",")
spec = importlib.util.spec_from_file_location("g0d", root / "research_v1/jobs/G0-D/select.py")
g = importlib.util.module_from_spec(spec); spec.loader.exec_module(g)
import openml
for p in (g.RAW, g.CACHE): p.mkdir(parents=True, exist_ok=True)
openml.config.set_root_cache_directory(str(g.CACHE))
man = {r["slug"]: r for r in csv.DictReader(open(root / "research_v1/jobs/G0-D/dataset_manifest.csv"))}
for s in slugs:
    m = man[s]; did = int(m["openml_did"]); out = g.RAW / f"{s}.parquet"
    if not out.exists():
        g.prefetch(did)
        d = openml.datasets.get_dataset(did, download_data=True, download_qualities=False, download_features_meta_data=True)
        df, _, _, _ = d.get_data(target=None, include_row_id=True, include_ignore_attribute=True)
        if any(isinstance(t, pd.SparseDtype) for t in df.dtypes):
            df = df.apply(lambda c: c.sparse.to_dense() if isinstance(c.dtype, pd.SparseDtype) else c)
        df.columns = [str(c) for c in df.columns]
        df.to_parquet(out, index=False, compression="zstd")
    df = pd.read_parquet(out)
    ok = g.content_hash(df) == m["raw_content_sha256"]
    print(s, did, len(df), "content_hash", "OK" if ok else "MISMATCH", "file_sha", "same" if g.sha256_file(out) == m["raw_sha256"] else "differs", flush=True)
