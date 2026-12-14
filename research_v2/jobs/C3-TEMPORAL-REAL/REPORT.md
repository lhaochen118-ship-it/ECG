# C3-TEMPORAL-REAL — W2 development report (13-12)

- Hypothesis: on real time series, unchanged D10 can be miscalibrated by serial dependence, and an envelope-based
  correction (route 1 blocks + gaps, route 2 drift envelope; THEORY.md of C2) restores calibration while beating
  a conservative block baseline in power.
- Protocol: protocol.md (locked before the run). Code sim_c3.py, analyse_c3.py.
- Cases run: 4 temporal tasks (electricity_nsw, wind_ireland, bike_sharing_dc, online_news), chronological 40/20/40
  split, LightGBM incumbent (T) vs recency-refreshed candidate (T + D); real-dependence null = centred unit series
  with 500 random circular origins; power = +.2 sd(Z). Skipped: none.
- Results (C3_TABLES.md):
  - electricity_nsw (lag-1 autocorrelation of Z on V .31; rho_hat on D .43): D10 false alarm 293/500 = .586 on the
    real-dependence null; block 0, route 2 0, route 1 0. Power: D10 500/500 (but uncalibrated), route 2 192/500,
    block 0, route 1 0 (route 1 discards 62% of units). Real decision: D10 promotes the refresh at day 82, route 2 at
    day 149, block/route 1 never; realised mean Z +.022.
  - wind_ireland, bike_sharing_dc (rho .66), online_news: no method rejects anything (null or power): the
    +.2 sd effect is tiny on these scales (sd(Z) .008-.02), so the power comparison is uninformative there.
- Gate: route 2 calibrated on all 4 tasks but better than the block baseline on only 1 task (needs 2); route 1
  never better. **Verdict: FAIL** (power criterion). C4 (fresh confirmation) is pruned for Track C.
- What stands: D10 can be badly miscalibrated on real serially dependent data (electricity: 59% false alarms on a
  null that keeps the real dependence), and the route-2 drift envelope estimated on development data removed it
  while keeping some power. This is development evidence only; the envelope was estimated (not known), so no
  exactness is claimed.
- Compute: ~2 min, 1 core.
