# research_v1 — STATE (resume point)

Updated: 2026-12-12 ~21:15 UTC. Branch `claude/determined-noether-885alh` (built on `claude/brave-gauss-uyi3g6`
scaffold = historical `claude/egc-stronger-memory @ 9e3a996` merged; historical branch untouched, old loop stays off).

## Environment (this container; not durable across new containers)
- venv `/home/user/venv-rv1` (locked: `research_v1/environment.lock`); torch 2.15 CPU, tabicl, pytabkit, catboost,
  lightgbm, xgboost, openml, kaggle, tabpfn 10.3 (needs overlay `PYTHONPATH=/home/user/tabpfn_overlay`
  = sklearn 1.9.1; tabpfn breaks on sklearn 1.10).
- Weights `/home/user/rv1_weights` (+ SHA256SUMS): tabicl clf/reg v2-20260212, tabpfn-v3.5-20260909 (+ multiclass).
- Secrets (never in repo): scratchpad `secrets/accounts.tsv` (aliases e08, e09, e10 = 3 Kaggle accounts, "CPU stuck"),
  `secrets/hf_token`. Pre-commit scan: scratchpad `bin/secret_scan.sh`.
- Cloud env "ecg" network: HF (+ us.aws.cdn.hf.co), OpenML, kaggle.com, api.kaggle.com, pytorch.
- Data: `/home/user/rv1_data/raw/<slug>.parquet` (G0-D, outside repo).

## Wave 0 — ALL PASS (see WAVE0_REPORT.md)
G0-C primary run: Kaggle e10 `ecg-g0c-panel` v2 (raw in jobs/G0-C/raw/kaggle_e10; preds tarball outside git at
/home/user/rv1_kaggle/g0c_e10_preds.tar.gz + in Kaggle kernel output). e08 v2 = duplicate (ignore unless needed).
Kaggle launcher: `python research_v1/ops/kpush.py push <alias> <job> <entry.py> --gpu rtx --data <files> --datasets ecg-rv1-core,ecg-rv1-tabpfn35 --args ...`
(datasets exist on e08, e10 only; upload with `kpush.py dataset` before using another account).

Kaggle accounts (aliases): e08, e09, e10 (now; probes queued >1 h since 14:2x), e11 (GPU from 12-12 21:51),
e13 (from 12-13 00:00), e12 (from 12-13 01:24). Owner rules: 1 GPU job per account at a time; if a usage limit
(5 h window) is hit -> pause, resume automatically after reset (heartbeat via send_later keeps the run going).
Kaggle: RTX requires internet OFF (push with internet -> 400). Probes `ecg-probe-*` queued 14:2x (e08 RTX off, e09 T4
+net, e10 RTX off). One GPU job per account (owner rule).

## Licences
TabPFN-3.5, LimiX-2: non-commercial; evaluation/benchmarking permitted; no distillation/training on outputs.
Kumo: hosted API, needs key -> unavailable. LimiX-2: inference code not yet integrated.

## Next (updated ~22:15 UTC 12-12)
Screens done: D04-S PASS, D05-S FAIL, D06-S INCONCLUSIVE, D11-S INCONCLUSIVE, D10-S PASS (0bb573a; N05_1to50 partially
failed: EGC Huber delta=c*MAD with MAD=0 -> needs a delta floor).
Running (protocols locked before runs; analysis scripts written):
- D02-S Kaggle e08 `ecg-d02-screen` -> pull /home/user/rv1_kaggle/d02_e08 ; `python jobs/D02-S/analyse_d02.py <dir>/out`.
- D04-D Kaggle e09 `ecg-d04d` -> pull /home/user/rv1_kaggle/d04d_e09 ; `analyse_d04d.py <dir>/out/full.jsonl`
  (smoke: M1-ms recovers G06 at n=512, M1 single start does not -> optimisation, not statistics).
- D09-S Kaggle e10 `ecg-d09-screen` (locked 0283448) -> pull /home/user/rv1_kaggle/d09_e10 ; `analyse_d09.py <dir>/out`.
- D03-S local (locked 8aa7f37) -> jobs/D03-S/raw/full.jsonl, log /home/user/rv1_kaggle/d03_full.log ; `analyse_d03.py`.
Not started: D01 (TFM internals + DiagScale), D07 (router; OOF over >=12 dev tasks incl. GPU experts),
D08 (PySR needs Julia offline -> likely blocked), D12 (23 < 30 tasks -> exploratory only). Then Wave 3: choose 2-4
directions for confirmation (candidates: D04 (D04-D pending), D10 (power fix)); fresh holdout only.
Kaggle e11 datasets upload unverified; e12/e13 not yet used.
