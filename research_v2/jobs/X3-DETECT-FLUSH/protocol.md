# X3-DETECT-FLUSH — protocol (locked before the dev run; side track from research_v1 §6.6)

Origin: drift detection + discarding old data was the only useful component in D06 (concept restart +3.5%) and D11
(+9.1% vs no detector on T04); both INCONCLUSIVE. Hypothesis: replay + a drift detector that flushes the replay
buffer on alarm (DF) lowers cumulative prequential logloss vs plain replay (B3) on drifting streams, costs nothing
without drift, and beats always-forgetting (DF-always), i.e. detection itself adds value.

Streams: research_v1 D11-S generator unchanged (T01 class-incremental, T02 covariate drift, T03 recurring concept,
T04 abrupt + gradual, T05 no drift; 10 phases x 2,000 rows, d = 10). New seeds 61,000,000 + {0..4} (5 seeds).
Base learner LightGBM as D11 (200 trees, lr .05, 15 leaves, 1 thread, deterministic).
Arms: B1 full retraining; B2 last 2 phases; B3 current phase + reservoir replay (2,000 rows); DF = B3 + detector
(one-sided z-test, phase-t loss of the active model vs its loss on the 20% holdout of its own training phase,
alpha = .05/9; alarm -> flush buffer; DF trains on 80% of each phase); DF-oracle flushes at the true change phases;
DF-always flushes every phase (= train on current phase only).
Primary metric: cumulative prequential logloss (mean over phases 2–10), paired by seed.
Gate: PASS if DF < B3 in >= 3/4 drift streams (T01–T04; 5-seed mean, paired t 95% CI of DF − B3 upper < 0 in those
streams), DF <= 1.01 x B3 on T05, and DF < DF-always in >= 2/4 drift streams. FAIL if DF < B3 (CI) in <= 1/4 drift
streams or DF > 1.01 x B3 on T05. Otherwise INCONCLUSIVE. Reported: false alarms (T05 and non-change phases),
detection delay, DF-oracle gap.
Real-data confirmation only after PASS, with its own locked protocol (new temporal tasks).
