# X3b-DETECT-RESTORE — dev report (13-12)

**Verdict: FAIL.** Protocol `protocol.md` (locked a6027d2), tables `X3b_TABLES.md`, raw `raw/dev.jsonl` (150 units,
0 failures, ~5 min locally), DR choices `raw/dr_choices.json`.

- DR (detect, archive buffer in a ledger, choose fresh/keep/restore on the current-phase holdout) vs plain replay B3,
  cumulative prequential logloss, 5 seeds: T01 +1.3% (worse), T02 +0.9% (worse), T03 +2.3% (worse),
  T04 −6.0% (better, CI below 0), T05 +0.7% (ratio 1.007 ≤ 1.01). DR < B3 in 1/4 drift streams → FAIL.
- DR vs DF (flush): nearly identical (−0.2% to +0.6%); DR beats always-flush in 4/4 drift streams.
- Choices: T04 mostly fresh (correct), T01/T02 mostly keep, T03 (recurring concept) restored the old buffer in 4/10
  alarms and chose fresh in 6/10. The remaining loss vs B3 comes from the 20% holdout carve (less training data each
  phase), not from flushing. Logging fix: the choices line was commented out by an edit; DR was re-run for
  diagnostics only and reproduced every DR loss bit-for-bit.
