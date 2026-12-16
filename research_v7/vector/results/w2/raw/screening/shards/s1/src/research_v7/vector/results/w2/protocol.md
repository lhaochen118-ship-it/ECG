# VECTOR W2 protocol — known-law synthetic benchmark (V2-01..V2-23)

Locked (LOCK.json) before any full-level result. Code: `experiments/w2_synth.py` (units, generators, methods),
`experiments/dgp.py` (frozen generator, DGP_MATRIX.json), `core/*`, `baselines/comparators.py`; analysis:
`results/w2/analysis.py` (gates and definitions in its docstring — the authoritative statement).

## 1. Design
- Cells: DGP_MATRIX N1–N4 (null), M1–M4 (moderate), W1, H1, S1 (valid misspec, declared eps = .025), S2/S3
  (out-of-scope stresses, report only), S4 (non-identified), L1 (low noise; sigma = .5 default and the registered
  sigma = .05 variant), P1 (population mode, m in {500, 2000, 10000}, alpha .04 + delta .01), R1 (r in {8,16,32} at K = 4;
  K in {2,8,12} at r = 4; anchor r = 4, K = 4 = M1), M4_samesign (V2-23: M4 without the negative direction d2, so
  the exact same-sign ray applies).
- n_V in {100, 250, 500, 1000, 2000}; m = 2000 unless P1. Reps: smoke 100; screening 500; full 5000 per null cell and
  2000 per alternative cell (per n_V). Seeds: SHA-256 of ("W2", variant, n_V, m, rep, level) — disjoint from the
  development probe namespace "DEVPROBE" and from W1.
- O1 (V2-20): one V stream per replicate, scheduled looks 64·2^l (l = 0..5), alpha_l = .05·6/(pi^2 (l+1)^2) (T11), on N1
  (gate) and M1 (labels-to-certification report).
- J1 (V2-18): T15 generator, J in {2,4,8,16,32}, h in {.05,.1,.2}, n in {100,500,2000,8000}, null and alternative.
- E2E (V2-21): learned dictionary from an independent source split H (n_H = 500), cells M1–M4, H1, n_V in {250,500,1000}.

## 2. Methods (all at alpha = .05, same clipped squared-loss contrast)
- **vec (PRIMARY)**: ridge W (lambda0 = 1e-3), coordinate one-sided noise geometry, known R = ||theta|| + 1e-12,
  declared eps (S1/S2), status KNOWN_VALID in scope / DECLARED_SENSITIVITY out of scope.
  *Choice of the primary geometry (pre-lock development probe, recorded here before any W2 result):* 40 reps per
  cell on M1–M4, H1, W1, R1_r16, R1_K12, M4_samesign, S1 at n_V in {250, 500}, seed namespace "DEVPROBE". Mean power
  (deploy with positive gain): coord .49/.79/.125 on M2/H1/W1 vs union .45/.69/.10, A.1-select .18/.53/.025,
  T3 ball .11/.44/.01, colopt 0/.41/0; all = 1.0 on M1, M3, M4, R1, M4_samesign. Rule fixed before the probe:
  primary = highest mean probe power. The other geometries stay as registered secondary variants.
- vec_sel (A.1 feature-only selector incl. ray/ray2), vec_union (two geometries at alpha/2), vec_t3 (spec T3 ball;
  T6 regret check), vec_colopt (T8/AML-type column-optimal W; V2-22), vec_pop (P1 only).
- Comparators: scalar_V5 (source-only betting, Bonferroni over K x 3 scales), wltt (known ratio, weighted betting
  LTT), saber_sharp / saber_gruss (J = 4 equal bins on the known support overlap, known within-bin kappa,
  Bonferroni over J·K·3). The comparators certify the source-side contrast mean of a FIXED (k, t) patch, i.e. they are
  given the population ratio information, not the target batch: this is favourable to them. direct_target uses n_V
  labelled target points (separate information, never in a gate).
- Information asymmetry (stated, not hidden): VECTOR assumes the structural model with known radius R (and eps);
  SABER assumes known kappa; wltt assumes a known bounded ratio; scalar_V5 assumes no shift. The gate compares
  methods at equal alpha, loss and n_V, each under its own registered assumption, as the spec requires.

## 3. Outcomes, gates, red flags
See analysis.py docstring (harmful, power, noncover, capped label cost; G1–G4; red flags). Out-of-scope S2/S3 are
reported (harmful certification rates) with no theorem claim. A red flag (validity failure of any VECTOR variant in
scope) or failed G1 stops escalation (no W3).

## 4. Sequence
smoke (100) -> screening (500) -> review (written in REPORT_review.md) -> LOCK -> full. Any code change after the
lock requires a new lock and a full re-run (never a partial patch).
