---
name: grill-with-docs
description: Interview the student about A3 design choices and capture confirmed answers.
---

# Grill with docs

Use for a deliberate A3 design discussion, not for routine edits.

- Start with one unresolved decision that can affect the design; inspect
  relevant brief/data evidence before asking the student for information.
- Ask one focused question at a time. Explain why the answer affects A4 or A5.
- Offer a small set of evidence-based options and a recommendation when useful,
  while leaving the decision with the student.
- Test assumptions with concrete examples or edge cases.
- Once confirmed, record domain terms in `Harness/GLOSSARY.md` and assignment
  decisions in `Project/A3/A3.md`; don't duplicate them in side documents.
- Keep to at most four jot notes per decision. Do not turn the assignment into
  paragraphs or fill open choices with guesses.

Use the [domain-modeling skill](../domain-modeling/SKILL.md) when terminology
needs to be sharpened. Stop when the student has enough evidence to decide;
do not continue interviewing for its own sake.

Inspired by [mattpocock/skills grill-with-docs](https://github.com/mattpocock/skills/tree/main/skills/engineering/grill-with-docs).
The upstream skill now composes `grilling` and `domain-modeling`; this local
version keeps the useful interview behavior without requiring an unselected
external skill.
