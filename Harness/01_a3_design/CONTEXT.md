# A3 design stage

**Status:** ready for student-led research and decisions.

## Inputs

- `Project/references/Assignment3.md` — requirements and grading criteria
- `Harness/GLOSSARY.md` — assignment-defined project terms
- `Harness/LECTURE_NOTES.md` — course guidance for designing and steering the harness
- The student's research, evidence, and explicit choices

## Work

Help the student complete Parts 1–4 of A3. Use the
[assignment-design-interview skill](../.agents/skills/assignment-design-interview/SKILL.md)
to select the smallest relevant companion skill when clarifying the problem,
testing terms, or recording a decision.

- Begin by reading `Project/references/Assignment3.md`, then restate the task in
  plain words and confirm the student's understanding before making design
  choices.
- Part 1: adapt and explain the harness choices; record the fresh-session walk
  test only after it has actually been done.
- Part 2: frame the user, request/response, and training row.
- Part 3: research and choose models, preprocessing, balance, outliers,
  validation, features, tuning, metrics, drift, and explainability.
- Part 4: choose at least five features buildable from an address and date,
  and name one tempting but unavailable sales-workbook field.
- Keep each answer within the brief's jot-note limit. The student owns the
  choices; never fill an open choice with a guess.

## Outputs

- `Project/A3/A3.md` — student's A3 submission in jot notes
- `Harness/GLOSSARY.md` — precise shared project terms
- Decision evidence and source links included in A3.md where relevant

## Check

Explain this checklist and ask before running any verification:

- All four parts are present and align with the official A3 brief.
- Research claims cite a source or are marked as not yet verified.
- The selected features are genuinely available from an address and proposed
  date at prediction time.
- Part 3 choices are compatible with the planned A4 experiments and A5 serving.
- The walk test describes an actual fresh-session result, not a prediction.
- Student reviews and approves the final decisions and wording.

Do not train models or build the A4 pipeline in this stage.
