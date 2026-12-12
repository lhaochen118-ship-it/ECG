# Wave 0 — report (2026-12-12)

All four gates PASS → Wave 1 screens may start (runbook §5). Details in each job folder.

| Gate | Verdict | Key evidence | Report |
|---|---|---|---|
| G0-A integrity | PASS | 31/31 tests; EGC bitwise = `ecl/_reference` (6 cases); same-machine determinism; 10 edge cases (rare class → explicit contract error); TabICL TFMMemory = stock on CPU and on GPU (G0-A-06, rel tol 1e-3) | jobs/G0-A/test_report.md, jobs/G0-C/raw/kaggle_e10/env/g0a06_gpu.json |
| G0-B null calibration | PASS (claimed designs); power INCONCLUSIVE | 22,000 null units: claimed designs ≤ 0.0005 false-consolidation rate; RC-04 confirmed: duplicate-leak split gives row e-process 54 % false, bootstraps 76–84 %; e-process power ≤ 1.6 % at δ = 0.5 (alternative absorbed by the memory reference) | jobs/G0-B/G0B_REPORT.md |
| G0-C baselines | PASS (deviations recorded) | 23 tasks × 3 seeds × 9 models on RTX PRO 6000; TabPFN-3.5 mean rank 1.48; Kumo unavailable (API/internet), LimiX-2 not integrated; EGC/KernelMemory not bit-reproducible across machines | jobs/G0-C/G0C_REPORT.md |
| G0-D fresh panel | PASS | 45 tasks (23 screen / 22 confirmation), 6 regimes, manifest with hashes, licences, cards | jobs/G0-D/README.md |

## Constraints carried into Wave 1
1. Confirmation partition (22 tasks) untouched until Wave 3.
2. Same platform + thread count for all arms of one comparison (G0-C finding 1).
3. EGC envelope: binary/regression, d ≤ 300, n_train ≤ 2,000 (runtime); results outside it are NOT_RUN, not dropped.
4. G0-B power gap: e-process certification against the memory reference has very low power at these sizes; every
   direction that claims "certified improvement" must report power, not only type-I error.
5. Licences: TabPFN-3.5/LimiX-2 evaluation only; no training/distillation on their outputs.
