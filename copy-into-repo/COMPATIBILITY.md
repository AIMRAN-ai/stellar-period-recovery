# Technical compatibility

Stellar Period Recovery is a CPU-only Python benchmark for noisy, synthetic light curves. It does not require a GPU, live telescope data, API keys, or an external dataset. Keep `requirements.txt` as the authoritative dependency list and use the existing README for results and scientific interpretation.

## Support matrix

| Environment | Python / workflow | Evidence |
|---|---|---|
| Windows | Python 3.12; notebook, benchmark, tests, and PDF | The local project history reports a completed run. Existing CSVs and the PDF were confirmed. Run the new checks from a clean clone before claiming CI support. |
| Linux (GitHub-hosted Ubuntu) | Python 3.12; full command-line run | Configured in Actions; not yet run. |
| macOS (GitHub-hosted) | Python 3.12; full command-line run | Configured in Actions; not yet run. |
| Google Colab | Current CPU runtime; self-contained notebook only | Manual verification pending. Does not cover local report generation. |
| Other OS / Python releases | Not currently in the matrix | Untested, not necessarily incompatible. |

Replace status cells with a dated run link or evidence after testing. List the OS and minor Python version you actually tested; runner labels may change over time.

## Create a fresh environment

Run from the repository root. On Windows:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m pip check
.\.venv\Scripts\python.exe verify.py
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
.\.venv\Scripts\python.exe report.py
.\.venv\Scripts\python.exe scripts/check_release_outputs.py
```

On macOS/Linux, using an installed Python 3.12:

```sh
python3.12 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -m pip check
MPLBACKEND=Agg OPENBLAS_NUM_THREADS=1 .venv/bin/python verify.py
MPLBACKEND=Agg OPENBLAS_NUM_THREADS=1 .venv/bin/python -m unittest discover -s tests -v
MPLBACKEND=Agg OPENBLAS_NUM_THREADS=1 .venv/bin/python report.py
.venv/bin/python scripts/check_release_outputs.py
```

The verifier and report generator can update generated files. Use a fresh checkout, not your only copy of manually revised figures or results. In Colab, upload the standalone notebook, run all cells in a fresh CPU runtime, and check the regenerated benchmark outputs. The local scripts provide the additional figures, statistics, and PDF.

## What a passing run demonstrates

- The declared packages install and satisfy their dependencies.
- The existing benchmark verifier and unit tests pass for the checked commit.
- All 120 simulated curves are represented by paired estimates, for 240 result rows; the six method/noise groups each contain 40 estimates.
- The report script runs and the expected six PNGs and PDF have the correct file headers. This is a smoke check, not visual review or proof that the PDFs are identical.
- Scientific agreement should use numerical tolerances and the project tests. Do not compare PDF or image bytes across different font stacks and platforms.

## Git, line endings, and data

Use the same Git object format locally and on GitHub. SHA-1 offers broader compatibility; SHA-256 is optional and is chosen at repository creation. Confirm with `git rev-parse --show-object-format`. A Git object hash is unrelated to authorship or reuse permission.

The included attributes keep file endings consistent for code, CSVs and notebook JSON. Use UTF-8 and open CSVs with proper parsing. Keep generated research outputs that help reviewers, but do not commit the local environment, notebook checkpoints, or private files. No data download is needed; the documented random seeds reproduce synthetic inputs.

## Before labeling a release compatible

- Review the action run on each claimed operating system and the exact commit you want to share.
- Open the notebook, figures and PDF, and test relative README links.
- On Colab, compare the summary with your saved data; record the date and Python version. If it fails, record the error rather than advertising support.
- If you change the benchmark design or sample size, update the output smoke checks and documentation deliberately. Do not change test thresholds just to make a run pass.
- Record evidence: OS and version / Python / commit / action URL or dated manual run / status.

[GitHub Actions: building and testing Python](https://docs.github.com/en/actions/tutorials/build-and-test-code/python)
