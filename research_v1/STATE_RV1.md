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

## Next
Wave 1 in progress (protocols locked by commit before full runs):
- D10-S: power done locally (raw/power_s0of1.jsonl, not committed yet); null on Kaggle e10 `ecg-d10-null`
  (pull -> /home/user/rv1_kaggle/d10_e10/out/null_s0of1.jsonl) -> analyse + 12-point report.
- D06-S: full running locally (log scratchpad logs/d06_full.log -> jobs/D06-S/raw/full.jsonl) -> analyse + report.
- D11-S: queued locally after D06 (logs/d11_full.log).
- Then CPU: D04, D05, D08, D03, D12; GPU (Kaggle, 1 job/account): D01, D02, D07, D09.
