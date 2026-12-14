# R0-REPRO — report (13-12)

- Hypothesis: the research_v1 Wave-3 results (D10-C, D04-C) reproduce from the committed code (commit 20a1988).
- Protocol: protocol.md (locked before the run).
- Cases run: (1) D10-C C05_N05_1to50 + C04_dup_imb, 2 x 2,000 reps, 4 arms, local; (2) D04-C synthetic H01–H04,
  640 units, one Kaggle RTX PRO 6000 kernel (e09; a duplicate push on e12 stayed queued and is not used);
  (3) 8-unit local cross-platform probe. Skipped: none.
- Results (compare.json):
  - D10: 4,000/4,000 units bit-identical, 0 failures; false-consolidation counts identical (C05: B0 0, B2 boot 47,
    M1 0, B1 283; C04: B0 463, B2 boot 711, M1 0, B1 28).
  - D04 (Kaggle): 640/640 units exact (risk and capture), 0 failures; kernel wall 1,193 s.
  - D04 local probe (descriptive): 0/8 exact, max relative risk difference .63% (different CPU/BLAS); capture .92–1.00.
- **Verdict: PASS.** Raw: raw/d10_repro.jsonl, raw/d04_kaggle_synth.jsonl, raw/d04_local_probe.jsonl,
  raw/d04_kaggle_kernel.log; env.txt.
- Note: D04 numbers are platform-dependent at the 1e-3 level; exact claims hold per platform only.
- Next permitted: B1 S1 and B2 S1 (Track B), which waited for this.
