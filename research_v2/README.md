# research_v2 — ECG Detailed Experiment Blueprint V2.1 (owner package, 13-12-2026)

Plan: `research_v2/plan/` (PDF text, start prompt, registry). Live state: `research_v2/STATE_V2.md`.
Tracks: A = DREGA (dual-reference, dual-estimand evidence-gated adaptation), B = robust multi-index (D04 successor),
C = dependence-aware certification. Waves W0 (R0-REPRO, R0-PRIOR) -> W1 (A1-A4, B1-B2, C1-C2) -> W2 (A5, B3, C3)
-> W3 (A6, B4, C4). Stages S0..S4; S1 = screening only.

Repository policy for this package (recorded deviation): the package says "no commit/push without owner approval".
The owner asked (13-12) to run the package; this session's standing rule is to commit/push only to the research
branch `claude/determined-noether-885alh`, and CLAUDE.md requires locking protocols by commit before reading
results. So: commits go only to that branch, only under `research_v2/` (+ the bundle list in
`research_v1/ops/kpush.py`), never touching `ecl/` defaults or historical `research_v1` results.

Deviation (13-12 ~09:20 UTC): W1 Track A/C S1 started after the D10 half of R0-REPRO passed (4000/4000 units
bit-identical) and R0-PRIOR passed, while the D04 half was still queued on Kaggle RTX. Track B (which builds on D04)
waits for the D04 half. Reason: the RTX queue can take hours; A/C do not use the D04 code.
