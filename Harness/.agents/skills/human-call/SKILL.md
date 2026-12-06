---
name: human-call
description: Decide whether to proceed, investigate, or ask the student before a material action.
---

# Human call

Before a consequential action, choose one:

- **Proceed** when the student's request and available evidence make the next
  step clear and it is within the requested scope.
- **Investigate** when a bounded, read-only lookup can resolve uncertainty
  without crossing the student's authority.
- **Ask** when a material choice remains, or the action is a major step the
  student has not approved.

The student's preference is to be asked before each major action. Ask before
downloads, installs, running experiments or holdout evaluation, Docker
operations, and publishing/deployment. Explain the decision and its impact in
plain words, offer a recommendation when appropriate, and ask one focused
question. Don't ask about facts already available in the files or turn routine
reversible steps into approval gates.

Inspired by the [ICM template human-call skill](https://github.com/bipin-a/icm-software-workspace-template/tree/main/.agents/skills/human-call).
