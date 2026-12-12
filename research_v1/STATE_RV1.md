# research_v1 — STATE (resume point)

Updated: 2026-12-12 ~14:45 UTC. Branch `claude/determined-noether-885alh` (built on `claude/brave-gauss-uyi3g6`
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

## Wave 0
| Gate | Status | Where |
|---|---|---|
| G0-A | PASS (CPU); TabICL GPU re-check pending | jobs/G0-A/test_report.md |
| G0-B | null run in progress (22,000 units, local, 3 workers; log scratchpad logs/g0b_null.log); power next | jobs/G0-B/protocol.md (locked 09aaedc) |
| G0-C | harness done + smoke OK on synthetic manifest (8 models); waiting for G0-D panel + Kaggle probes | jobs/G0-C/run_g0c.py, lib/models.py |
| G0-D | subagent curating OpenML panel -> jobs/G0-D/ | jobs/G0-D/README.md |

Kaggle accounts (aliases): e08, e09, e10 (now; probes queued >1 h since 14:2x), e11 (GPU from 12-12 21:51),
e13 (from 12-13 00:00), e12 (from 12-13 01:24). Owner rules: 1 GPU job per account at a time; if a usage limit
(5 h window) is hit -> pause, resume automatically after reset (heartbeat via send_later keeps the run going).
Kaggle: RTX requires internet OFF (push with internet -> 400). Probes `ecg-probe-*` queued 14:2x (e08 RTX off, e09 T4
+net, e10 RTX off). One GPU job per account (owner rule).

## Licences
TabPFN-3.5, LimiX-2: non-commercial; evaluation/benchmarking permitted; no distillation/training on outputs.
Kumo: hosted API, needs key -> unavailable. LimiX-2: inference code not yet integrated.

## Next
1. G0-B: when null finishes -> `python research_v1/jobs/G0-B/sim.py power --workers 3`, then analyse.py + report.
2. G0-D: review subagent output, commit manifest/cards/select.py.
3. G0-C: smoke 6 tasks (3 clf + 3 reg IID) then panel; TFMs on Kaggle GPU.
4. WAVE0_REPORT.md; then Wave-1 screens (CPU-first: D10, D06, D11, D04, D05, D08, D03; GPU: D01, D02, D07, D09).
