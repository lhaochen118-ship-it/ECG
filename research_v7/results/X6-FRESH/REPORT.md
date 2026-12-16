# X6-FRESH — report (CONFIRMATORY for the X5 clip variants; protocol locked before any unit, commit b126c2b)

Four OpenML CTR23 tasks never used in V1–V7 (kin8nm, pumadyn32nh, naval_propulsion_plant, sarcos), IID, seeds 0..9 →
40 units, all ok (`units` PASS). Unit = locked X5 real unit. No unit was run before the lock (smoke skipped).
Runtime ≈ 5 min wall on 4 local CPUs (sarcos ≈ 75–80 s/unit).

## Verdicts (verdict_full.json)
**H6a (`menu_clips`) CONFIRMED · H6b (`clip90_betting`) CONFIRMED · H6c (`fixseq_clip90`) CONFIRMED.**
`base_betting` REFERENCE; `clip75_betting` STRONG_POS; `clip90_betting` STRONG_POS; `clip95_betting` POS;
`fixseq_clip90` STRONG_POS; `menu_clips` STRONG_POS; `fixseq_betting` POS; `split_menu` POS; `cv_alloc` MILD_NEG;
`cv_beta.5` MILD_NEG; `fh_eb` MILD_NEG; `fixseq_fh_eb` MILD_NEG; `split_betting` MILD_NEG; `units` PASS.
Count (12 variants): 4 STRONG_POS, 3 POS, 5 MILD_NEG, 0 FAIL; 3/3 primary hypotheses CONFIRMED.

## All 40 units (harm = deployed and T gain < 0)
| selector | deploy /40 | harm | harm CP up | captured |
|---|---|---|---|---|
| base_betting | 19 | 0 | .072 | .451 |
| clip75_betting | **30** | 0 | .072 | **.687** |
| menu_clips (H6a) | 28 | 0 | .072 | .653 |
| fixseq_clip90 (H6c) | 27 | 0 | .072 | .643 |
| clip90_betting (H6b) | 25 | 0 | .072 | .599 |
| clip95_betting | 21 | 0 | .072 | .502 |
| split_menu | 21 | 0 | .072 | .491 |
| fixseq_betting | 20 | 0 | .072 | .473 |
| fixseq_fh_eb | 11 | 0 | .072 | .265 |
| split_betting | 10 | 0 | .072 | .241 |
| cv_beta.5 | 7 | 0 | .072 | .170 |
| fh_eb | 4 | 0 | .072 | .097 |
| cv_alloc | 0 | 0 | .072 | 0 |

## Per task (deploy/10, captured); oracle_any > 0 in 10/10 units of every task
| task | B/sd(D) retrain_HS | base | clip75 | clip90 | menu_clips | fixseq_clip90 |
|---|---|---|---|---|---|---|
| kin8nm | 17.1 | 9 .85 | 10 .97 | 10 .96 | 10 .97 | 10 .96 |
| naval_propulsion_plant | **71.5** | **0** 0 | **10 .89** | 5 .48 | 8 .73 | 7 .66 |
| pumadyn32nh | 7.9 | 0 | 0 | 0 | 0 | 0 |
| sarcos | 33.8 | 10 .95 | 10 .88 | 10 .95 | 10 .91 | 10 .95 |

## Interpretation
1. The X5 finding replicates on fresh data: the gain comes exactly where B/sd is largest (naval 71.5: base 0/10 →
   clip75 10/10, captured .89), with 0 harm in all 40 units for every selector.
2. Tight clipping can cost a little on tasks where base already works (sarcos captured .95 → .88 at clip .75);
   menu_clips/fixseq_clip90 avoid most of that cost → menu_clips remains the recommended default.
3. pumadyn32nh: no selector deploys. Median oracle gain 4.7e-6 vs sd(D) 9.4e-5 with n_V = 1229 → gain/SE ≈ 1.8, below
   what any α = .025 certificate can detect. This is a power limit of the data (small true gain), not a method bug.
4. fh_eb / cv remain weaker (MILD_NEG), consistent with X5; split_betting weaker; fixseq_betting is POS on IID (correct
   order for IID) — its temporal weakness was shown in X5.
