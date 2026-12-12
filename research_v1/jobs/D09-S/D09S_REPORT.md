# D09-S report — predictive context compression for a TFM (screen)
Protocol locked 0283448; Kaggle e10 `ecg-d09-screen` (one RTX PRO 6000 kernel, TabPFN-3.5 defaults, 1 worker so
timings are comparable); 384/384 rows, 0 implementation failures. Tables: `D09_TABLES.md`; verdict: `verdict.json`.

1. **Question.** Can a diversity + coverage subset (M1) of the context keep TabPFN-3.5 within 1 % of full context at
   a 25 % budget, without dropping rare classes/groups and with a net time saving?
2. **Verdict: FAIL.** M1 is within 1 % at 25 % on pbcseq (+0.15 %), moneyball (−0.50 %) and electricity_nsw
   (−7.0 %), and saves time only on the two small grouped tasks. However, minority recall falls 19.9 points on kick
   and 7.2 points on click_prediction (limit: 5), which is the protocol's FAIL condition.
3. **Why recall falls.** Farthest-first fills the non-quota slots with outlying majority rows. Class quotas keep the
   minority *count* at its prevalence, but the predicted minority probabilities shrink below the pool-prevalence
   threshold. M1-noDiv (same quotas, random fill) keeps recall (0.64 vs B0 0.68 on kick), so diversity is the cause.
4. **Selection overhead.** M1/B2 farthest-first costs 6–7 s on 10k-row pools against 1.5 s for full-context
   inference on this GPU. At ≤ 10k rows, compression cannot pay for itself with greedy k-center; only the
   0.01–0.2 s selectors (B1, B3, M1-noDiv) save time.
5. **Strongest arms.** B2 (k-center) is the best or tied-best arm on diamonds and bank at 25 % (+2.35 %, +1.14 %).
   Random (B1) is within 1 % nowhere at 25 %. At 50 % most arms are within 1–3 %.
6. **Temporal shift.** On electricity_nsw every compressed context beats the full context (−7 to −11 % loss at 25 %),
   which replicates D02-S T05. Removing stale rows helps under forward-time shift. That is a recency/dilution effect,
   not a property of M1.
7. **Grouped tasks.** M1's group floor lowers worst-group loss vs B0 on pbcseq (−26 %) and moneyball (−2 %).
8. **Attribution.** B1 never meets ≤ 1 % at 25 %, so M1's three ≤ 1 % datasets are not explained by random
   compression. Two of the three are small pools (≤ 1,000 rows) and one is a shift effect shared by all arms.
9. **Platform.** All arms ran in one kernel, sequentially, on the same GPU.
10. **Limits.** One TFM, 8 tasks, pools capped at 10k (where full context is cheap). Compression is more relevant
    above the TFM's context limit, which this screen does not test.
11. **Decision.** Do not advance D09 as specified. A follow-up worth registering is a temporal-recency context
    selector: D02 and D09 both show compressed contexts beating the full pool on electricity_nsw. It would need
    its own protocol and fresh temporal tasks, and would not be selected on these results.
12. **Artifacts.** `raw/{smoke,full}_w0.jsonl`, `raw/pip_freeze.txt`, `analyse_d09.py`.
