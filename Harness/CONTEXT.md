# Assignment workflow map

One job: route the student through the three linked assignments for the same
Queens home-sale prediction project.

## Stages

| Stage | Purpose | Main output |
|---|---|---|
| [01_a3_design](01_a3_design/CONTEXT.md) | Research and choose the project design and features | `Project/A3/A3.md` |
| [02_a4_build](02_a4_build/CONTEXT.md) | Build the labelled-data pipeline and compare models | `Project/A4/` |
| [03_a5_serve](03_a5_serve/CONTEXT.md) | Import data and serve the selected model | `Project/A5/` |

Start with A3. Move to A4 only after the student has reviewed the A3 decisions;
move to A5 only after the chosen A4 model and hand-off artifacts are available.
If new evidence changes an earlier decision, update the affected assignment
deliverable and downstream work rather than silently carrying on.

## Shared references

- Assignment requirements: `Project/references/Assignment3.md`,
  `Assignment4.md`, and `Assignment5.md`
- Domain terms: `Harness/GLOSSARY.md`
- Source adaptations: `Harness/REFERENCES.md`
- Course guidance: `Harness/LECTURE_NOTES.md` (guidance only; the assignment
  briefs remain authoritative)

Ask before major actions, including installing dependencies, downloading data,
running experiments, using the final holdout, or publishing/deploying. Explain
checks and wait for the student's choice to run them.
