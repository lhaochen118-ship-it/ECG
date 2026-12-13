# A3-POWER — S1 report (13-12)

- Hypothesis: a valid predictable betting strategy beats the D10 fixed-grid mixture in power/stopping time.
- Protocol: protocol.md (locked in commit ad92d4d before the run). Code: sim_a3.py, research_v2/lib/eproc.py.
- Cases run: 12 cells (delta {0,.2,.5} x sizes {bal, 1:50} x ICC {0,.6}), each evaluated at G = 50 and 100 (sequential
  methods on a 400-group horizon), 300 null / 200 alternative reps, 6 methods. Skipped: CS width for betting methods
  (only EB-CS gives an explicit CS — stated in protocol).
- Raw: raw/s1.jsonl. Tables: A3_TABLES.md. Verdict: verdict.json.
- Primary metric: all six methods calibrated in all 8 null cell x G combinations (Wilson lower <= .05).
  Mean power at G = 100, delta = .2 (4 cells): grid .073, aGRAPA .655 (+58.2 pp), ONS .038, fixed/EB-CS/seqfix 0.
  Median groups to 80% power: grid 209, aGRAPA 150 (-28%), ONS 234, EB-CS 315, fixed 365.
- Gate verdict: **PASS** (screening only) — aGRAPA meets both criteria (>= 15 pp, >= 25% fewer groups).
  Mechanism: the grid mixture pays log(20) for averaging 20 bets; aGRAPA plugs in mu/(var + mu^2) (capped .9) with
  no mixture penalty. Prior art: aGRAPA is Waudby-Smith & Ramdas (2024) — benchmark value, not novelty.
- Compute: < 1 min on 1 CPU core.
- Next permitted: A3 S2 with <= 3 methods (aGRAPA, grid, ONS): 2,000 null / 500 alternative reps at G = 100, 200
  (+ delta = .1 if power stays low). A5 still needs A1, A2, A4 to pass.

## S2 (13-12)
Cases: grid/aGRAPA/ONS; delta {0,.1,.2} x sizes x ICC; 2,000 null / 500 alt reps; power at G = 100, 200.
Result: all three calibrated in every null cell (Wilson lower <= .05). G = 100, delta = .2: grid .075, aGRAPA .631
(+55.6 pp), ONS .047; median N80 grid 212, aGRAPA 147 (-31%). Raw raw/s2.jsonl, tables A3_S2_TABLES.md,
verdict_s2.json. **S2 verdict: PASS.** Next permitted: S3 (10,000 reps on 2 key null cells, 2,000 alt reps).

## S3 (13-12)
Cases: grid vs aGRAPA; null and delta = .2 at ICC .6 (harder than S2), sizes bal and 1to50; 10,000 null / 2,000 alt
reps; G = 100, 200. Result: both calibrated (max false-rejection rate aGRAPA .016 at G = 200, Wilson upper .018;
grid .002). Power at G = 100: grid .093, aGRAPA .416 (+32.4 pp); G = 200: grid .62, aGRAPA .81; median N80 grid 252,
aGRAPA 196 (-22%). Raw raw/s3.jsonl, A3_S3_TABLES.md, verdict_s3.json. **S3 verdict: PASS** (gate: calibrated and
>= 15 pp at G = 100). Note: aGRAPA's null rate rises with G (.006 -> .016) but stays far below .05.
Track A status: A3 passes S1-S3. Prior art: aGRAPA (Waudby-Smith & Ramdas 2024) — benchmark result, not novelty.
