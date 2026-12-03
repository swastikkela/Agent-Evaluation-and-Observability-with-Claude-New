# Capstone Evidence Pack

This folder contains the run evidence, perturbation log, and completed reflection brief for the three supplied reference systems. The reference source code remains in the course ZIP; the evidence ZIP contains only the submission artifacts.

## Run results

- **Policy:** 45 passed, 3 live tests skipped; mypy and ruff passed. No API key was configured, so the live pipeline over `data/policies/` was unavailable. The course-prescribed offline routing test produced `routing_decisions.json` and passed 9/9. Its two records give 1 `auto_approve`, 1 `human_review`, and 0 `spot_check`; these are test-fixture counts, not bundled-data pipeline counts.
- **Mortgage:** 25 passed; mypy and ruff passed. The bundled final solution collected 25 tests on this run. Three replay runs show an appraisal extraction, a missing-field `null`, and the `$1,250` arithmetic discrepancy.
- **Supply chain:** 34 passed; mypy and ruff passed. Offline investigation and timeout simulation both completed. The model cache was redirected to `work/.hf-cache`; NumPy was set to 2.2.6 in that venv so mypy could honor the project’s Python 3.11 target.

## Visual captures

The `screenshots/` PNGs are rendered views of the exact captured run artifacts named in their filenames. The plain-text logs and JSON/Markdown artifacts are the source of record.

## Before submitting

Review `reflection-brief.md` and add your name if the course requires it. Then submit `capstone-submission.zip`; it contains this folder’s layout and artifacts.
