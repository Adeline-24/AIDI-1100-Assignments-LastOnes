# Queens home sale prediction project

This is the project workspace for Assignments 3–5. Assignment 4 is the current
focus; Assignment 5 continues the same project as a serving application.

## Layout

- `A3/`, `A4/`, `A5/` — assignment-specific working areas and deliverables
- `references/` — official assignment briefs
- `data/raw/` — downloaded source data; do not edit source files
- `data/processed/` — generated, cleaned, or labelled data
- `src/` — reusable project code, including features shared with A5
- `tests/` — automated checks
- `experiments/` — saved experiment configurations and results
- `artifacts/` — trained model and metadata produced in A4
- `reports/` — analysis and supporting project reports

The A3 design draft is in [A3.md](A3/A3.md), and A4 is complete according to
the [A4 spec](A4/A4.md). The training-data builder can be run from the
repository root with `python -m Project.src.build_dataset`. Its output matches
the assignment's reference counts and is saved under `data/processed/`.

The source datasets are in `data/raw/`. January–June development
cross-validation has run and the tuned Random Forest was selected and refit.
The one-time July–December Brier score is recorded as 0.188750. SHAP and
feature-only PSI summaries are saved under `reports/`.

A5's [spec](A5/A5.md), PLUTO importer, and FastAPI endpoint are implemented.
The selected model's A5 class threshold is 0.5, and address lookup requires one
exact normalized PLUTO match. The clean A5 lot CSV and rejects file were
generated (856,223 clean lots and 2,789 rejects); import-contract and existing
pipeline tests pass. API/parity tests also pass (7 tests), using a temporary
isolated FastAPI environment. The Docker image built successfully, and its
container returned the expected successful prediction, not-found, and
invalid-date responses during a local smoke test.

The official briefs remain the requirements authority:
[Assignment3.md](references/Assignment3.md),
[Assignment4.md](references/Assignment4.md), and
[Assignment5.md](references/Assignment5.md).
