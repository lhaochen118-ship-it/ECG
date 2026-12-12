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

## Next (updated ~21:40 UTC 12-12)
Done: D06-S INCONCLUSIVE (7c1db7a), D11-S INCONCLUSIVE (d34660a).
D04-S: synthetic gate PASS (G01/G05 n=4096; tables via jobs/D04-S/analyse_d04.py; raw synth/stress copied to
jobs/D04-S/raw, not yet committed) -> waiting for the local real part, then write D04S_REPORT.md + commit.
D04-D launched on Kaggle e09 `ecg-d04d` (locked 5390af7; pull -> /home/user/rv1_kaggle/d04d_e09/out/full.jsonl).
D10-S null relaunched on e10 after crash fix (per-unit failure capture).
Running / queued (protocols locked before runs):
- D10-S: power raw local (jobs/D10-S/raw/power_s0of1.jsonl, gitignored until analysed); null on Kaggle e10
  `ecg-d10-null` (pull -> /home/user/rv1_kaggle/d10_e10/out/null_s0of1.jsonl). Then write analyse + 12-point report.
- D04-S: synth+stress on Kaggle e09 `ecg-d04-synth` (pull -> /home/user/rv1_kaggle/d04_e09/out/{synth,stress}.jsonl);
  real part local (jobs/D04-S/raw/real.jsonl, log scratchpad logs/d04_real.log).
- D05-S: local full run starts after D04 real (log logs/d05_full.log -> jobs/D05-S/raw/full.jsonl).
- D02-S: Kaggle e08 `ecg-d02-screen` (smoke+full; pull -> /home/user/rv1_kaggle/d02_e08/out/*_w*.jsonl).
Not started: D01 (needs TabICL/TabPFN internals for Q/K adapters + DiagScale), D07 (router, OOF over >=12 dev tasks),
D09 (context compression), D03 (typed memory geometry), D08 (symbolic; PySR needs Julia, likely unavailable offline),
D12 (>= 40 tasks needed, else exploratory). Kaggle e11 usable from 21:51, e13 from 00:00, e12 from 01:24
(upload datasets with `kpush.py dataset` first). RTX queue waits have been 1-2 h.
