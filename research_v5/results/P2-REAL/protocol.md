# P2-REAL — grouped real development for Pareto-safe certification (P2-01)

Track P, wave W3. Registered 2026-12-14 after the P1 full gate PASS and BEFORE any P2 run. Code:
`research_v5/experiments/p2_real.py` (uses `e3_real.py` helpers, `track_e/frozen_base_crb.py`, `track_p/pareto.py`;
exact code = the commit containing this file). Development tasks only.

Groups (pre-declared from covariate metadata, never from labels): diamonds/cut (5), employee_salaries/
assignment_category (2), bike_sharing_dc/season (4), house_prices_ames/MSZoning (5, two tiny groups),
california_housing/latitude bands (<34.0, 34.0–37.3, >=37.3).
Pipeline per (task, seed): H/S/V/T split as E3; F = LightGBM on H; ONE patch from S only = full S-selected
FrozenBaseCRB path with S-only clip M (V labels are never passed to the path builder); D = Huber(F) - Huber(F+patch),
delta from y_S, normalised D' = D / (delta*M) in [-1, 1] (B_P = 1, a proven bound by Lipschitz continuity).
V split once at random into a global half (iid population order) and a group half (random order within group).
alpha = .05; global margin gamma_0 = 0 (normalised units; the synthetic gamma_0 = .05 corresponds to an effect far
larger than real patch gains relative to delta*M); group margin epsilon = .01; m0 = 20; adaptive_bottleneck
allocation; a group with < m0 rows in the group half -> ABSTAIN_INSUFFICIENT_EVIDENCE (never marked safe);
a group exhausting its rows without crossing -> ABSTAIN_INSUFFICIENT_EVIDENCE.
Seeds: smoke 1 (diamonds), screening 5, full 10 (independent).
Reported: decision (ACCEPT / REJECT / ABSTAIN / NO_PATCH_FROM_S), labels used per stream, global and per-group T
gain (normalised and relative), worst-group T gain, false_safe_T = accepted AND (T global gain <= gamma_0 OR some
group T gain <= -epsilon) (T is finite: small groups are noisy).
Verdict (registry: report abstention / label cost): REPORTED; a SAFETY FLAG is raised if false_safe_T occurs in more
than alpha of accepted units with CP upper > .06.
