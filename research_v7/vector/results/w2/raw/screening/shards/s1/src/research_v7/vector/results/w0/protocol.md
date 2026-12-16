# VECTOR W0 protocol (C0-01..C0-06)
Deterministic audits, one unit each (`experiments/w0_audit.py`). Pass conditions (registry):
C0-01 protected files + SHA recorded (no change outside research_v7/vector, protected trees identical to HEAD);
C0-02 reconciliation note states V6 IS executed on this branch (package premise superseded) ;
C0-03 prior-art audit verdict "no unresolved theorem duplicate";
C0-04 theorems.md covers T1–T7, T10, T13–T15 + T8/T12 status; numeric check c_T3* <= min(c_T3, c_HKZ) for
      k = 1..64, alpha in {.05,.025,.01,.001}; ray2 constant < k = 1 ball;
C0-05 fresh-task list + W4 feasibility decision recorded;
C0-06 protocol/reference files match the package MANIFEST.sha256 (PDF excluded, not in repo); per-job LOCK.json is
      written before every full run (checked by run.py).
Gate GATE_W0 = all six PASS. Levels: smoke = screening = full (deterministic).
