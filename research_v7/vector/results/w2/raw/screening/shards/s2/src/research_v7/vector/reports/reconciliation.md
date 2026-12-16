# C0-01 / C0-02 — Repo guard and reconciliation (VECTOR V7.0 package vs current repo)

Date 2026-12-16. Branch `claude/amazing-fermi-6xlnop`. VECTOR work starts at HEAD `bf700c1` (see `w0/` raw row for the
SHA recorded by the guard job).

## C0-01 repo guard
- Package audited SHA: `0b3b08f` (main at the time the package was written). Current branch HEAD at start: `bf700c1`.
- All VECTOR files are written under `research_v7/vector/` only. The guard (`experiments/w0_audit.py`, test C0-01)
  checks that every working-tree change is inside that folder and that the protected trees (`ecl/`,
  `ecl/_reference/`, `ops/kq.py`, `research_v1`..`research_v6`, the V7 locks under `research_v7/results/*/LOCK.json`)
  are byte-identical to HEAD.
- The package's "no push by default" is overridden by the standing repo rule (commit and push every step to the work
  branch, never to `main`, never a PR without the owner). Push goes to `claude/amazing-fermi-6xlnop` only.

## C0-02 newer evidence that the package did not know
The package says "do not label V6 as executed" (true at `0b3b08f`). On this branch it is no longer true:
| Item | State at 0b3b08f | State now (branch) | Consequence for VECTOR |
|---|---|---|---|
| V6 SABER (sharp TV, binwise) | protocol only | executed, 5/5 gates PASS (`research_v6/STATUS_V6.md`) | SABER is a real, run comparator; we re-implement it on the same contrast (`baselines/comparators.py`) |
| V7 SABER-X (expectile CS) | absent | executed, X0–X4 PASS | not a direct comparator (different estimand: expectile), cited |
| V7 CMM certified model menu, clipped candidates | absent | executed + X5/X6 (6 STRONG_POS, 3 CONFIRMED) | strongest *real-data* comparator for W3; on the synthetic W2 the matched comparators are scalar-V5 / weighted LTT / SABER |
| CTR23 fresh tasks | 6 untouched | 2 untouched (video_transcoding 44974, wave_energy 44975) | W4 needs >= 12 independent families: cannot be met (C0-05) |

Nothing newer supersedes VECTOR's question (continuous low-rank structural certificates); the reconciliation does
not change the plan, only (i) the comparator set and (ii) the W4 feasibility.
