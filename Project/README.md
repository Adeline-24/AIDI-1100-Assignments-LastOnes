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

The A3 design draft is in [A3.md](A3/A3.md), and A4 work is underway from the
[A4 spec](A4/A4.md). The initial training-data builder can be run from the
repository root with `python -m Project.src.build_dataset`. Its output matches
the assignment's reference counts and is saved under `data/processed/`.

The source datasets are in `data/raw/`. January–June development
cross-validation has run and the tuned Random Forest was selected and refit.
The one-time July–December Brier score is recorded as 0.188750. SHAP and
feature-only PSI summaries are saved under `reports/`; threshold and address
matching remain open for A5. Focused pipeline and experiment-runner tests pass.

The official briefs remain the requirements authority:
[Assignment3.md](references/Assignment3.md),
[Assignment4.md](references/Assignment4.md), and
[Assignment5.md](references/Assignment5.md).
