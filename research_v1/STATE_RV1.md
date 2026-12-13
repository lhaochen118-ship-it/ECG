# research_v1 — STATE (resume point)
Đọc trước: `HANDOFF_RV1.md` (toàn bộ kết quả, bài học, giả thuyết, hướng đề xuất).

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

## Next (updated 13-12)
Wave 1: see WAVE1_SUMMARY.md. Owner chose Wave 3 for D04 and D10 (13-12). Protocols locked 00a08e8 before any run.
Running:
- D04-C synthetic: DONE (e09, CONFIRMED 6/8, f1e4323; e08 duplicate ignored). Was: Kaggle e09 AND e08 `ecg-d04c` (race; use first COMPLETE) -> pull /home/user/rv1_kaggle/d04c_<alias>/out/synth.jsonl
  -> copy to jobs/D04-C/raw/synth.jsonl ; `python jobs/D04-C/analyse_d04c.py`.
- D10-C: local `jobs/D10-C/sim_d10c.py full --workers 4` (log /home/user/rv1_kaggle/d10c_full.log, resumable) ->
  jobs/D10-C/raw/full.jsonl ; `analyse_d10c.py`.
- D04-C real (descriptive): local, starts after D10-C (log /home/user/rv1_kaggle/d04c_real.log) -> jobs/D04-C/raw/real.jsonl.
Then: CONFIRMATION_REPORT.md (runbook §17 reports/), update HANDOFF_RV1.md §5/§7.
Not started: D01, D07 (GPU); D08 blocked; D12 exploratory.
