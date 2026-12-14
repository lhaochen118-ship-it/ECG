# A5-REAL-GROUPED — W2 development protocol (locked before the dev run)

Preconditions: A1–A4 PASS S2 (A3 also S3), 13-12. Datasets: DATASETS.md / datasets.json (agent search, profiling
only, no model fitted). Dev tasks (role A5-dev): parkinsons_telemonitoring (42 subjects), nba_shot_logs (281
players), corporate_credit_rating (593 firms), us_crime_state (46 states). A6-fresh sets (physionet_sepsis,
wine_reviews, fifa22_wage) are not opened here. medicare/avocado/mip are not used (diagnostic only per blueprint).

Hypothesis: on real grouped data the dual-reference rule (promote iff SAFE_REPAIR vs incumbent AND FEATURE_SIGNAL vs
no-feature anchor, each a one-sided alpha = .05 cluster-average e-process over validation groups) never certifies a
FEATURE_SIGNAL when features carry no signal, while an incumbent-only rule does promote (semantic gap), and it keeps
useful power where the candidate genuinely beats the anchor.

Design (code sim_a5.py; S0 smoke run = correctness only): per task x scenario x seed (20 seeds), groups split 50/50
into S (fit) and V (test) — group split, never row split, same split for all arms; S capped at 20,000 rows (uniform
row subsample of S groups). Scenarios: real (data as is) and xnull (rows of X permuted over the whole table, y and
groups untouched => no feature signal; every FEATURE_SIGNAL claim is false by construction).
Models fit on S only: anchor = mean(y_S); incumbent = 1-NN on NumericPrep features (overfit/memorising);
candidate = LightGBM (300 trees, lr .05, 31 leaves, min_child 20; fixed, no tuning). Loss: squared error (Brier for
binary) clipped at L (L = 1 binary; 2 var(y_S) regression). Z_g = (mean loss_ref − mean loss_cand)/L per V group, V
groups in random order. Tests: primary aGRAPA (A3 PASS), secondary grid (D10); participant-average estimand
(A2, Z = (S_ref − S_cand)/(N_max L), N_max = largest group size in the table) with grid, reported separately.
Reported per task: cluster-average, participant-average, worst-group and overall losses; SAFE_REPAIR (SR) and
FEATURE_SIGNAL (FS) decisions separately; size-tercile harm (one-sided t on Z vs incumbent within each V-size
tercile, alpha/3); Spearman(group size, candidate group loss).

Gate (dev, analyse_a5.py):
1. >= 3 tasks evaluable (>= 20 V groups, 0 implementation failures).
2. No false FEATURE_SIGNAL: xnull FS rejections (aGRAPA) pooled over tasks and seeds have Wilson lower <= .05 and
   count <= 4/80; same check reported for grid.
3. No subgroup harm: no task where a size tercile shows significant harm vs the incumbent in > 25% of promoted seeds.
4. Practical effect (predeclared): >= 2 tasks where the real scenario promotes (SR and FS) in >= 50% of seeds with
   median relative cluster-average gain vs anchor (gainC_anc / lossC_anc) >= 2% among promoted seeds.
PASS = 1–4; FAIL if 1, 2 or 3 fails; INCONCLUSIVE if only 4 fails (power/effect, not validity).
Also reported (not gated): incumbent-only promotion rate in xnull (semantic gap on real data).
TabPFN/TabICL baselines skipped (GPU; not needed for the validity question) — recorded as skipped.
Seeds 55,000,000 + 1000 task + 10 seed + scenario. 4 workers, 1 thread each.
