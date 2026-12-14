# A4-ADAPTIVE-SEARCH — S1 report (13-12)
- Hypothesis: K candidates x C checkpoints can be searched with FWER <= alpha (S-only frozen path, alpha/(KC),
  prequential predict-before-reveal); naive validation reuse is the negative control.
- Protocol: protocol.md (locked ad92d4d). Code sim_a4.py. Cases: N1, N2 (K 1/5 x C 1/3), N3 (K = 5), POS; 300 reps.
- Results (A4_TABLES.md): 0 false promotions for every arm in every null cell — including the naive negative
  control, so the S1 nulls did not discriminate (true gains too far below 0 for selection to matter at G = 60).
  Positive control (K = 5, C = 3): prequential 286/300, naive 293/300, S-only frozen path 156/300, alpha/(KC) only
  5/300 — Bonferroni over 15 models costs almost all power; prequential keeps it (its claim covers the online
  policy only; the frozen final pick had true gain > 0 whenever it rejected).
- Verdict: **PASS** by the locked gate, tag **uninformative_nulls**.
- Compute: ~6 min, 1 core. Next permitted: A4 S2 with K = 20 / C = 5 (K = 5 / C = 3 stayed calibrated), 2,000 reps.

## S2 (13-12)
Cases: N2, N3, POS x K {5, 20} x C {3, 5}; 2,000 null / 500 positive reps (sim_a4.py s2). Raw raw/s2.jsonl,
A4_S2_TABLES.md, verdict_s2.json.
- Nulls: 0 false promotions for every method, including naive reuse (N2/N3 too weak to induce selection bias) ->
  tag uninformative_nulls persists; the adaptive-search risk is not demonstrated by these nulls.
- POS: prequential (frozen-policy) power .95–.97, matching naive (.96–.98); S-only .24–.58; alpha/(KC) ≤ .016.
  Mean true gain of promoted policies +.137.
**S2 verdict: PASS** (gate: no false promotion; prequential ≥ S-only power). Tag uninformative_nulls.
Prior art: prequential/frozen-policy e-testing is a benchmark result, not novelty.
