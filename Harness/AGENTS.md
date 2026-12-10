# Harness entry and routing

This workspace contains a reusable guide and a separate project. Follow the
selected assignment stage; keep instructions short and load only that stage's
guide and its linked inputs.

## Start here

1. Read [CONTEXT.md](CONTEXT.md) to choose the assignment stage.
2. Read only the chosen stage guide.
3. Use the official brief in `../Project/references/` as the assignment
   authority; if it conflicts with this draft, follow the brief and flag the
   harness for correction.
4. Use [LECTURE_NOTES.md](LECTURE_NOTES.md) as design guidance, not as a
   replacement for the assignment brief or the student's decisions.

## Routes

| Request | Read |
|---|---|
| Assignment 3 research, design, or harness | [01_a3_design/CONTEXT.md](01_a3_design/CONTEXT.md) |
| Assignment 4 pipeline, training, or experiments | [02_a4_build/CONTEXT.md](02_a4_build/CONTEXT.md) |
| Assignment 5 import, serving, or API | [03_a5_serve/CONTEXT.md](03_a5_serve/CONTEXT.md) |

## Skills

The local skills live under `.agents/skills/`. Start with the A3 skill selector
when doing design work; load a companion skill only when its job is relevant.
Use `ketchup` for a project-status recap. These are assignment-specific
adaptations, not installed upstream packages.

## Working with the student

- Explain in plain words. Ask before each major action; proceed with small,
  reversible work already requested.
- Do not choose or invent the student's research conclusions. Show evidence,
  options, and a recommendation, then let the student decide.
- Explain proposed checks and what they prove. Do not run checks unless the
  student asks you to.
- Keep submitted assignment answers concise and in jot notes, following the
  brief's limits. Clearly separate known facts from open decisions.
- Never claim a check, experiment, walk test, or endpoint call passed unless it
  was actually run and its result was inspected.

## Canonical project files

- Official briefs: `../Project/references/`
- A3 deliverable: `../Project/A3/A3.md`
- A4 deliverable: `../Project/A4/A4.md`
- A5 deliverable: `../Project/A5/A5.md`
- Project terms: [GLOSSARY.md](GLOSSARY.md)
- Harness source choices: [REFERENCES.md](REFERENCES.md)
- Course lecture guidance: [LECTURE_NOTES.md](LECTURE_NOTES.md)

The `Project/` folder owns code, data, assignment deliverables, and experiment
outputs. Keep reusable agent guidance and harness stages in `Harness/`.
