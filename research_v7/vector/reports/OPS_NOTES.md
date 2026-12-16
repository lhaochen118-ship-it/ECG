# VECTOR ops notes (owner rules applied in this run)
- Owner 2026-12-16: at every step minimise wall time without changing results (parallel Kaggle CPU shards, local +
  Kaggle hybrid; GPU only when the workload is GPU-shaped — VECTOR is many tiny conic programs + numpy: CPU).
- Speedups applied with exactness checks: screened betting LCB (bit-identical decisions, A0-26b); SABER penalties
  share one LCB pass; LPT shard partition (`run.py --shard i/N`), `ops/kshard.py` push/status/pull/merge.
- Owner: "if CPU accounts are short, ask for more". 2 accounts = 10 CPU kernels; Kaggle CPU ~4x slower per core.
