# X3b-DETECT-RESTORE — protocol (dev follow-up of X3; locked before the dev run)

Owner request 13-12. X3 (detect + flush) failed: flushing hurts recurring concepts (T03) and covariate drift (T01).
New arm DR: same detector as DF (holdout 20%, one-sided z, alpha .05/9); on an alarm the current replay buffer is
archived in a ledger (newest 4 kept) and the next model is chosen on the current phase's holdout rows (never on the
next phase) among: fresh (current phase only), keep (current phase + buffer), restore (current phase + one ledger
entry); the chosen buffer (a copy) continues as the replay buffer. No alarm -> same as B3 with the holdout carve.
Arms B1, B2, B3, DF, DR, DF-always; D11-S streams T01–T05 unchanged; new seeds 62,000,000 + 0..4.
Gate (same bar as X3, DR in place of DF; analyse_x3b.py): PASS if DR < B3 (paired 95% CI upper < 0) in >= 3/4 drift
streams, DR <= 1.01 x B3 on T05, DR < DF-always in >= 2/4 drift streams; FAIL if DR < B3 in <= 1/4 or T05 > 1.01;
else INCONCLUSIVE. Reported: DR worse than B3 (CI lower > 0) count, DR − DF per stream, choices made.
S0 smoke T03 seed 0: OK.
