# C1-DEPENDENCE-SIM — S1 report (13-12)

- Hypothesis: unchanged D10 loses calibration under some practically relevant between-group dependence.
- Protocol: protocol.md (locked, commit ad92d4d). Code: sim_c1.py.
- Cases run: 8 designs (iid; AR(1) rho .2/.5; Markov regime persistence .5/.8/.95; common shock blocks of 5; spatial
  torus graph, random visiting order) x G {50, 100} x delta {0, .2}; 300 null / 200 alt reps; D10 and a
  conservative block+gap baseline. Skipped: none.
- Raw: raw/s1.jsonl; tables C1_TABLES.md; verdict.json.
- Primary metric (null false promotion, Wilson 95%): D10 miscalibrated in Markov regime persistence .95 at G = 100:
  47/300 = .157 (.120-.202); borderline: common shock G = 100 19/300 = .063 (.041-.097), persistence .95 G = 50
  16/300 = .053; AR(1) .5 G = 100 9/300 = .030; iid 1/300. Block baseline: 0 false promotions everywhere (and very
  little power: it keeps only 5-10 block means). False rates grow with G (more chances for the persistent drift).
- Gate verdict: **PASS** (a correction is worth building). Zero false positives elsewhere do NOT prove validity.
- Compute: ~1 min, 1 core.
- Next permitted: C1 S2 (2,000 reps at G = 100, 200 for Markov persistence .95, common shock, AR(1) .8). C3 needs
  C2 too (C2 PASS below).

## S2 (13-12)
Cases: Markov persistence .95, common shock (blocks of 5), AR(1) rho .8; G 100/200; 2,000 null / 500 alt reps.
D10 false promotion (Wilson 95%): Markov .95: .155 (G=100), .235 (G=200); common shock .065 / .119; AR(1) .8
.132 / .217 — miscalibration replicates in all three regimes and grows with G. Block baseline: see C1_S2_TABLES.md.
**S2 verdict: PASS** (correction justified). Raw raw/s2.jsonl, verdict_s2.json.
