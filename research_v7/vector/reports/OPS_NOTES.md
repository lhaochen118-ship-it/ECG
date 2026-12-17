# VECTOR ops notes (owner rules applied in this run)
- Owner 2026-12-16: at every step minimise wall time without changing results (parallel Kaggle CPU shards, local +
  Kaggle hybrid; GPU only when the workload is GPU-shaped — VECTOR is many tiny conic programs + numpy: CPU).
- Speedups applied with exactness checks: screened betting LCB (bit-identical decisions, A0-26b); SABER penalties
  share one LCB pass; LPT shard partition (`run.py --shard i/N`), `ops/kshard.py` push/status/pull/merge.
- Owner: "if CPU accounts are short, ask for more". 2 accounts = 10 CPU kernels; Kaggle CPU ~4x slower per core.
- Wall times (this run): W0 local; W1 full Kaggle; W2 smoke local 382 s, screening 10 Kaggle shards (~745 s compute each),
  full 14 shards (10 Kaggle + 4 local, merged with `kshard.py merge w2 14`); W3 screening local 117 s, full local
  (OOM incident: 4 diamonds workers x 10 GB -> fixed, re-run 2 min; with the optimizer fix a diamonds unit takes 11 s / 325 MB).
- Incident 2026-12-16: cgroup OOM killed one pool worker; multiprocessing.Pool then hung (lost task). Fixed in run.py
  (ProcessPoolExecutor, BrokenProcessPool -> halve workers, re-run unfinished units; recorded in run_meta.jsonl).
- Root cause: cvxpy DPP Parameter of shape (m, K) inside norm1 builds an O(m^2) parameter tensor. core/optimizer.py now
  passes eps blocks with > 256 rows as constant data (DPP_MAX_ROWS). Equivalence: max |LCB diff| 4.6e-12 (32 problems),
  identical decisions on the re-run diamonds unit. Locks re-locked with `relock_note`.
- 2026-12-17: cvxpy default warm_start=True re-used the Clarabel solver (history-dependent solutions ~1e-7); optimizer now passes warm_start=False. W5 full ran locally in 4 min 47 s (132 units); W3 re-run 6 min.
