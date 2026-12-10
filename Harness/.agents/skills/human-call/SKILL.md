---
name: human-call
description: Decide whether to proceed, investigate, or ask the student before a material action.
---

# Human call

Before a consequential action, check the current request, the student's latest
corrections, the file that owns the decision, and the evidence needed for the
next step. A prior answer applies only while its conditions still match.

Choose one:

- **Act** when the requested outcome and evidence make the next in-scope step
  clear. Do not ask the student to approve routine, reversible work already
  requested.
- **Investigate** when a bounded, read-only check can resolve uncertainty
  without crossing the student's authority. Do not ask for facts available in
  the workspace or supplied sources.
- **Ask** when a material choice remains, evidence conflicts, or a major action
  needs approval. The student's stated preference is to be asked before each
  major action, including downloads, installs, experiments, holdout evaluation,
  Docker operations, and publishing/deployment.

Make the call easy to answer: briefly state the context, why it matters,
evidence, options and trade-offs, your recommendation, and what the answer
authorizes. Ask one direct question. Keep it proportionate; the ICM template's
full decision ladder is not needed for routine assignment choices.

After an answer, preserve it in the existing canonical owner. Do not infer
approval from silence, a previous answer outside its conditions, or a check
result.

Inspired by the [ICM template human-call skill](https://github.com/bipin-a/icm-software-workspace-template/tree/main/.agents/skills/human-call).
