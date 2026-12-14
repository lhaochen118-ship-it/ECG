# D2-ARD-STABILITY — report (S1)
**Verdict: PASS; chosen budget M2_800_50** (cheapest passing budget within 1% of the best passing one).
Cases: 4 screen tasks × n {500,5000} × reps 0–2 × {B0, M1, M2_400_25, M2_800_50, M2_1200_75, LGB} = 24 units + 36
GP-seed refits; 0 failures, 0 non-finite. Kaggle CPU (e14, 2 kernels, 900 s and 977 s wall incl. boot; packages of the
Kaggle image: numpy 2.1.3, sklearn 1.6.1, lightgbm 4.6.0, torch 2.11 — paired comparisons only). Data restored from
OpenML with manifest content hash OK. Raw raw/d2_{0,1}.jsonl, tables D2_TABLES.md, verdict.json.

| budget | M2<B0 cells | log RMSE vs B0 (95% CI) | vs M1 | vs LGB | time /B0 pooled | /M1 | gate |
|---|---|---|---|---|---|---|---|
| 400/25 | 8/8 | −.087 (−.116, −.060) | +.059 (−.005, .129) | −.016 | .68 | .56 | pass |
| 800/50 | 8/8 | −.139 (−.175, −.104) | +.007 (−.034, .047) | −.069 (−.116, −.022) | .92 | .75 | **pass, chosen** |
| 1200/75 | 8/8 | −.174 (−.232, −.121) | −.028 (−.050, −.009) | −.103 | 1.56 | 1.27 | fail (runtime > 1.5×) |

- M2_800_50 replicates X1b on fresh subsamples: ≈ −13% RMSE vs B0, beats LGB 6/8 cells, statistically tied with M1
  (M1 = sklearn GP-ARD) at .75× its time. Only 1200/75 beats M1 with a CI, at 1.27× M1 time.
- Per-unit runtime is n-dependent: at n=500 M2_800_50 is 15.6× B0 (≈1.3 s vs .1 s), at n≈5000 .81×.
- Peak RSS 1.81 GB (≤ 2 GB, incl. torch).
- Seed stability (descriptive flag FALSE): at n=500 the 800-row subsample is the whole set (CV 0 by construction);
  at n=5000 RMSE CV across 4 GP seeds is .7–3.2% (bike_sharing_dc > 2%), and length scales are unstable on
  wind_ireland (mean Spearman between seeds .63–.73; median SD of log length scale .26–.31). ARD length scales from a
  subsample should not be interpreted as feature relevance.
- Caveat: moneyball "n=5000" uses the whole train split (≈950 rows), so its units repeat X1b exactly.
- Next permitted (D1+D2 PASS): D3-ARD-EGC-INTEGRATION, D4-ARD-FRESH-DEV, D5-ARD-SCALABILITY with M2_800_50.
