# C0-05 — Data audit and fresh-task list

Synthetic W1/W2 use only the frozen generator (`experiments/dgp.py`, DGP_MATRIX.json); no external data.

W3 (development replay) may only use tasks already spent in V3–V7 (registry R3-01..08: bike/wind chronological and
same-window, the six V5 tasks, known-law semi-synthetic on real X). These are DEV tasks: no confirmatory claim.

W4 needs >= 12 independent, never-used task families with >= 4 shift types (C4-01). Usage ledger (V3–V7 handoffs):
- spent: every CTR23 task used by V3–V7 including the four X6-FRESH tasks and mercedes_benz / allstate_claims;
- untouched CTR23: **video_transcoding (44974)** and **wave_energy (44975)** only.
2 < 12, and no other licensed, offline-cached, never-inspected regression family is available in this container.
**Decision (registered before any W2 result): W4 is NOT runnable without the owner adding >= 10 new independent task
families; per the package rule, W4 pauses for owner approval even if W3 passes.** No fresh label is read.
