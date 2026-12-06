# Lecture notes for this harness

These are short, assignment-focused paraphrases of the AIDI 1100 December 1
lecture notebook's chapter summaries and captions. They are design guidance,
not extra assignment requirements. The lecture audio was not used.

Source: [December 1 lecture](https://aidi-1100.pages.dev/dec-01/), especially
“Build only the harness you need,” “Harness and message prompts,” “Skills in a
harness, and the assignments,” “Sub-agents and prototypes to compare
harnesses,” “Domain modeling, and steering the proposal,” and “Checking
alignment: glossary, voice and a doc keeper.”

| Lecture idea | How it shapes this harness |
|---|---|
| A harness combines the task with the skills that help do it. | State the A3–A5 task clearly and link the small, assignment-specific skill; don't collect skills without a job for them. |
| Build for your own scope; borrow ideas, not a whole team's system. | Keep this harness to the three course stages. Reuse useful patterns, but leave out generic release workflows and unnecessary tools. |
| A harness prompt, a message prompt, and system instructions have different roles. | Keep reusable routing and guardrails in `AGENTS.md`; keep each current task in the user's request; don't pretend workspace files can change an agent provider's hidden system instructions. |
| Instructions should lead to useful actions. | Each stage says what to read, what to do, what to produce, and how the student can check it. Skills and tools are included only when they help with that work. |
| The context window is limited; specialized agents can keep research context separate. | Route to one stage and its relevant references instead of loading every document. Use another agent only when a bounded research task genuinely benefits from separate context. |
| Prototype and steer the proposal before trusting it. | Treat the harness as a draft. The student reviews its choices, then uses the A3 fresh-session walk test to find and fix one real routing or instruction problem. |
| Domain modeling creates shared meaning. | Agree on project terms in `GLOSSARY.md`, test ambiguous terms with examples, then steer the agent's proposal before writing final A3 decisions. |
| Check alignment between the glossary, the agent's voice, and project documents. | Use plain words, update the canonical document when a decision changes, and keep the glossary free of implementation details. |
| A3 sets up and plans the project; implementation belongs later. | Keep this stage focused on the harness, research, and design. Don't start model training or the A4/A5 implementation early. |

The official [Assignment 3 brief](../Project/references/Assignment3.md) remains
the authority for deliverables and grading.
