# ECG VECTOR V7.0 - Research handoff

Start with RESEARCH_EXECUTION_SPECIFICATION_V7.0.md (full theory, methods, module tree, experiments, gates). Then PRIOR_ART_AND_KILL_GATES.md, AGENT_EXECUTION_PROMPT_V7.0.txt, TEST_CASE_REGISTRY_V7.0.json, DGP_MATRIX.json and WAVE_DEPENDENCY_GRAPH.json.

Reference core and 20 numerical/algebra tests are supplied, not a trained end-to-end implementation. Run:
```bash
python -m pip install numpy scipy
python run_reference_tests.py
```
No full V7 research experiment or external repository edit performed. New main method requires a conditional structural assumption. Unknown assumptions are explicit sensitivity scenarios; never silently declare them true. PDF overview mirrors the research specification. Reference test log and manifest record actual scope.

## Evidence and package inventory
- 15 theorem obligations, 68 registered cases (6 / 26 / 23 / 8 / 5 across W0–W4); registry is specified, not run.
- `MECHANISM_PROBE.json` and `reference/mechanism_probe.py`: exploratory 2,000-replicate per-condition synthetic diagnostic. VECTOR improves over fragmented binwise testing, but loses to the pooled scalar bound in the rank-one example; the geometry selector is a proposed follow-up, not implemented.
- `ECG_VECTOR_Research_Execution_V7.0.pdf`: human-readable specification and literature appendix.
- `REFERENCE_TEST_LOG.txt`: actual standalone test results; not the W1 acceptance gate.
- `MANIFEST.sha256`: checksums for package files, excluding the manifest itself.
