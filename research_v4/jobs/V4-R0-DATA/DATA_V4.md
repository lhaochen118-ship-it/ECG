# V4-R0-DATA — task selection (metadata only; no labels read). Locked 2026-12-14 before any V4 run.
Method: repo-wide usage audit (git grep of every dataset name outside manifests; `usage audit` below) + OpenML-CTR23
suite metadata (`ctr23_metadata.json`: id, version, licence, n, d, missing %, target — no data downloaded).

## Dev (labels already used in V1–V3; allowed for E1–E3, F-ideas S1)
moneyball, bike_sharing_dc, diamonds, wind_ireland (V1–V3 screen); house_prices_ames, employee_salaries, qsar_tid_11
(V3 D4); california_housing (V0/B3). Time-ordered for F3: bike_sharing_dc, wind_ireland.

## Confirm — regression (E4; must not be loaded before E4's protocol is locked)
| task | source | n × d | licence | usage before V4 |
|---|---|---|---|---|
| mercedes_benz | OpenML d/42570 (G0-D) | 4,209 × 376 | Public | G0-D fetch/profile only |
| allstate_claims | OpenML d/42571 (G0-D) | 188,318 × 130 (subsample 20k) | Public | G0-D fetch/profile only |
| superconductivity | OpenML d/44964 v7 (CTR23) | 21,263 × 81 | CC BY 4.0 | frozen list only; HANDOFF: "chưa dùng ở đâu" |
| physiochemical_protein | OpenML d/44963 v7 (CTR23) | 45,730 × 9 (subsample 20k) | CC BY 4.0 | frozen list only; HANDOFF: "chưa dùng ở đâu" |
Backups (0 mentions in repo): grid_stability (d/44973, 10,000 × 12, CC BY 4.0), cpu_activity (d/44978, 8,192 × 21, Public).

## Classification (F4)
- Dev (S1): mammography (11,183 × 6, minority .023), give_me_some_credit (150k × 10, sub 20k), airline_satisfaction
  (129,880 × 21, sub 20k), higgs (98,050 × 28, sub 20k) — G0-D fetch/profile only.
- Confirm: internet_ads (3,279 × 1,558), kddcup09_appetency (50k × 212, sub 20k).

## Excluded
electricity_prices_icon, beijing_pm25, kickstarter (V2 C3/X2); medicare_charges, avocado_sales, mip2016_runtime
(V1/V2); adult, diabetes130us (V2 A5); all ta_* and npz sets (V0 J-jobs); fifa (used in docs/V0 lists).
