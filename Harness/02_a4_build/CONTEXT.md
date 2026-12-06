# A4 build stage

**Status:** future stage; begin after the student reviews the A3 design.

## Inputs

- `Project/references/Assignment4.md` — A4 acceptance requirements
- `Project/A3/A3.md` — approved research and feature decisions
- `Harness/GLOSSARY.md` — shared project terms
- Raw source files placed in `Project/data/raw/` after the student approves
  obtaining them

## Work

First write the short A4 spec required by the brief. Then build a rerunnable
training-data pipeline and its reusable feature module, followed by the
config-driven benchmark and model comparisons selected in A3.

- Preserve the July–December 2025 set as a final holdout; do not use it to tune
  or choose a model.
- Compare against the brief's reference counts and explain any deliberate
  differences.
- Save configurations/results and prepare the selected model, metadata, feature
  module, and a parity example for A5.
- Ask before downloading data, installing dependencies, running experiments,
  or evaluating the holdout.

## Outputs

- `Project/A4/A4.md` and the A4 specification
- Training/feature code in `Project/src/`
- Configurations and results in `Project/experiments/`
- Trained model and hand-off files in `Project/artifacts/`

## Check

Explain what each check proves and ask the student before running it:

- One command rebuilds the labelled data from raw files.
- The four expected A4 row-count/class-share checks match, or differences are
  explained and supported.
- Each saved experiment can be rerun from its config.
- The holdout is scored once after model selection.
- The feature module and saved example are usable by A5.
- The student reviews the result and approves any changes to A3 decisions.

Do not claim counts, metrics, or experiments without inspected run output.
