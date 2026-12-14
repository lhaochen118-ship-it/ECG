# D11-S tables

135 units, 0 failures.

## Mean cumulative prequential logloss

| stream | B0 | B1 | B2 | B3 | M1 | M1-noRollback | M1-noDetector | M1-noReplay | M1-fixedThr |
|---|---|---|---|---|---|---|---|---|---|
| T01 | 2.3347 | 0.5700 | 0.5723 | 0.5759 | 0.5833 | 0.5833 | 0.5832 | 0.6026 | 0.5832 |
| T02 | 0.4038 | 0.3725 | 0.4023 | 0.3820 | 0.3888 | 0.3879 | 0.3859 | 0.4057 | 0.3859 |
| T03 | 0.7478 | 0.6491 | 0.6654 | 0.6203 | 0.6418 | 0.6447 | 0.6321 | 0.6630 | 0.6390 |
| T04 | 1.0474 | 0.7621 | 0.6851 | 0.6805 | 0.6378 | 0.6378 | 0.7020 | 0.6598 | 0.6370 |
| T05 | 0.4810 | 0.4576 | 0.4656 | 0.4646 | 0.4702 | 0.4702 | 0.4702 | 0.4893 | 0.4689 |

## Mean forgetting (final-model loss on phase-k fresh data minus loss right after phase k)

| stream | B0 | B1 | B2 | B3 | M1 | M1-noRollback | M1-noDetector | M1-noReplay | M1-fixedThr |
|---|---|---|---|---|---|---|---|---|---|
| T01 | +0.0000 | -0.0020 | +0.0460 | +0.0323 | +0.0356 | +0.0356 | +0.0212 | +0.0719 | +0.0338 |
| T02 | +0.0000 | -0.0057 | +0.0218 | +0.0025 | +0.0058 | +0.0033 | -0.0043 | +0.0444 | +0.0019 |
| T03 | +0.0000 | +0.0219 | +0.2098 | +0.1103 | +0.2380 | +0.2326 | +0.0863 | +0.2735 | +0.2235 |
| T04 | +0.0000 | +0.0367 | +0.7812 | +0.2243 | +0.5418 | +0.5418 | +0.1865 | +0.8894 | +0.5869 |
| T05 | +0.0000 | -0.0050 | -0.0010 | +0.0007 | -0.0034 | -0.0034 | -0.0034 | +0.0000 | -0.0026 |

## M1 rollbacks / alarms / adoptions per seed

- T01: rb [] al [4, 7] ad 5; rb [] al [4, 7] ad 4; rb [] al [4, 7] ad 5
- T02: rb [] al [] ad 2; rb [9] al [7, 8, 9, 10] ad 4; rb [] al [] ad 2
- T03: rb [7] al [4] ad 2; rb [] al [4, 7] ad 5; rb [] al [4, 7] ad 4
- T04: rb [] al [4, 7, 8] ad 5; rb [] al [4, 7, 8] ad 7; rb [] al [4, 7, 8] ad 7
- T05: rb [] al [] ad 1; rb [] al [] ad 1; rb [] al [] ad 1

## Gate

| stream | best base | M1 vs best: rel. reduction [95% t-CI] all seeds | forgetting: M1 vs B3 | cum vs B3 |
|---|---|---|---|---|
| T01 | B1 0.5700 | -2.3 % [-3.3, -1.4] False | -10 % (B3 +0.0323, M1 +0.0356) False | -1.3 % |
| T02 | B1 0.3725 | -4.4 % [-12.2, +3.5] False | -136 % (B3 +0.0025, M1 +0.0058) False | -1.8 % |
| T03 | B3 0.6203 | -3.5 % [-5.7, -1.2] False | -116 % (B3 +0.1103, M1 +0.2380) False | -3.5 % |
| T04 | B3 0.6805 | +6.3 % [+2.2, +10.3] True | -142 % (B3 +0.2243, M1 +0.5418) False | +6.3 % |

False rollbacks on T05 (3 seeds): 0 (limit 1); max rollbacks in one stream: 1 (limit < 3).
Regimes meeting the rule: ['T04']. Simpler baseline better on all 4 drift regimes: False. **Verdict: INCONCLUSIVE**
