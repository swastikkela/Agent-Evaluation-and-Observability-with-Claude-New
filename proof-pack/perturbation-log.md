# Perturbation Log

Each experiment uses the supplied reference system and data. No system source code was changed. The policy and mortgage perturbations use the course's targeted edge-case inputs; the supply-chain perturbation is a CLI configuration flag.

---

### System 1 — validated, routed pipeline

- **Change I made (file + what I changed):** I intentionally ran the bundled missing-source case in `work/policy/tests/test_us01_retry.py`, where the mock extraction response omits required `endorsements`. No source file was edited.
- **Command I ran:** `python -m pytest tests/test_us01_retry.py::test_ac_01_04_missing_source_halts_immediately -v` from `work/policy` using its `.venv`.
- **What I predicted:** The validator would identify absent source evidence as futile to retry and return an escalation after one client call.
- **What actually happened (paste the key output line):** `test_ac_01_04_missing_source_halts_immediately PASSED`; `retry-boundary.txt` records the asserted result `RetryFutileEscalation`, field `endorsements`, pattern `endorsements_absent`, and `client.call_count == 1`.
- **How this differs from the unperturbed run:** The same artifact also captures a format error that is retryable and asserts two calls. With missing evidence the system escalated after one; with a correctable format error it retried once (`retry-boundary.txt`).

---

### System 2 — schema-enforced two-pass extraction

- **Change I made (file + what I changed):** I selected the supplied `income_sum_mismatch.txt` fixture as the deliberately inconsistent input. Its stated total is `$10,892.17`, while its extracted monthly components sum to `$9,642.17` (a `$1,250.00` difference). The supplied clean appraisal fixture is the comparison baseline; neither source document was edited.
- **Command I ran:** `mortgage-extract fixtures/documents/income_sum_mismatch.txt --mode replay --verbose` from `work/mortgage` using its `.venv`.
- **What I predicted:** The two-pass extraction would produce a schema-valid income record, then the independent arithmetic check would flag the mismatch and return nonzero.
- **What actually happened (paste the key output line):** `"consistent": false`; discrepancy `calculated: 9642.17`, `stated: 10892.17`, `delta: -1250.0`; process exit code `1` (`02-mortgage-extraction/discrepancy-run.txt`).
- **How this differs from the unperturbed run:** `appraisal_informal_sqft.txt` returned `consistent: true` with no discrepancies and normalized `approximately 2,400 sq ft` to integer `2400` (`02-mortgage-extraction/extract-run.txt`).

---

### System 3 — multi-source synthesis

- **Change I made (file + what I changed):** I enabled the `--simulate-timeout` configuration for the logistics source.
- **Command I ran:** `supply-chain-investigate meridian --offline --simulate-timeout` from `work/supply` using its `.venv` (with `HF_HOME` set to the workspace cache and UTF-8 output enabled).
- **What I predicted:** The logistics reader would be marked unavailable, its unsupported metrics would move to `Incomplete`, and the coordinator would still finish with the other sources.
- **What actually happened (paste the key output line):** `Sources unavailable: logistics unavailable (timeout)`; `late_shipment_count` appears under `Incomplete` as `timeout reading logistics`; process exit code `0` (`03-supply-chain/timeout-run.txt`, `briefing-timeout.md`).
- **How this differs from the unperturbed run:** Without the flag, logistics contributes `11.0 shipments` for late shipments and `78.0 percent` on-time delivery, and the `95.0 percent` supplier-audit value remains visible under `Contested` (`03-supply-chain/briefing.md`). With the flag, logistics data is unavailable and its metric is explicitly incomplete, while the run completes.
