# A1-PARTICIPANT-CS — report (S0 + S1)
**Verdict: FAIL (S1 screen).** Protocol locked (LOCKS.txt 06:3x UTC), theory THEORY.md, tables A1_S1_TABLES.md,
verdict_s1.json, raw raw/s1_{0..3}.jsonl. 22 cells (6 designs × hypotheses; 300 null / 200 alt reps; G ≤ 100),
0 failures, ~6 min local on 4 processes.
- Validity: every candidate (EB-CS, Catoni-U, joint ratio) has 0 false rejections in all 18 non-negative-control null
  cells (Wilson upper ≤ .0126). Coverage ≥ P-ep everywhere. Reversal: no method declares ΔP > 0.
- Power: no candidate gains on the better P-ep baseline in any alternative cell; mean Δpower −.35 (EB-CS) and −.37
  (Catoni-U, joint ratio). Catoni-U and the joint ratio CS reject 0 times in every cell at G = 100 (CS width = whole
  range). EB-CS is below P-ep-grid everywhere (balanced 23/200 vs 106/200).
- Strongest method is the known baseline P-ep-aGRAPA (balanced 141/200, reversal 190/200 alt at G = 100). On
  lognormal/Zipf no ΔP method reaches any power by G = 100 (P-ep-aGRAPA median stop on lognormal alt: 442 groups).
- Cluster-mean aGRAPA (ΔC) rejects H0: ΔP ≤ 0 in 25–92% of ΔP-null reps with informative size — estimand swap
  shown again, not an error of ΔP methods.
- Diagnosis (post-verdict, `diag_catoni.txt`; not used for the verdict): the code is correct — Catoni with the oracle
  E[U²] has power 1.0 at T = 3,000, but the only design-valid envelope E[N²]·L² overstates E[U²] by 9× (balanced:
  100 vs 10.8) and 32× (lognormal: 623 vs 19.5) because ±1 row gains cancel within groups. A fixed second-moment
  envelope is valid but powerless; power for ΔP comes from adapting to the within-group variance, which bounded
  variance-adaptive betting (aGRAPA, prior art) already does.
- Consequence (V3 stop rules): A2-GROUPED-REAL and A3-GROUPED-CONFIRM are pruned; no S2. Not repeated with larger n.
  An idea that would need a new theorem (not run): a heavy-tailed CS that adapts to an unknown variance without a cap.
