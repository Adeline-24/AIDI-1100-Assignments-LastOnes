# Harness source adaptations

**Status:** draft for the student's review and A3 write-up.

The harness uses ideas from the sources below, not their complete frameworks or
all of their skills. The student should confirm the final "what I took and left
out" notes in `Project/A3/A3.md`.

| Source | Adapted for this workspace | Not adopted |
|---|---|---|
| [ICM Software Workspace Template](https://github.com/bipin-a/icm-software-workspace-template) | A small entry/routing file, stage contracts, human checkpoints, and a walk test. Refreshed local adaptations of its `human-call`, `bro`, `handoff`, and `ketchup` skills; `human-call` resolves workspace evidence before asking, and `ketchup` gives concise status recaps. | Its additional generic delivery stages and Node-based workspace tooling; the full decision-ladder format is unnecessary for this concise assignment; three assignment stages are enough here. |
| [icm-architect](https://github.com/RinDig/icm-architect) | Numbered stage folders, one-purpose context files, explicit inputs/outputs/checks, and a cold walk test. | Its larger set of workspace forms and optional scripts; this project is a linear A3–A5 workflow. |
| [firstmate](https://github.com/kunchenguid/firstmate) | The idea that an agent should bring the student meaningful decisions rather than noise. | Do not install or run it: the A3 brief says it needs macOS/Linux and tmux, while this workspace is on Windows. The harness keeps the student as the decision-maker. |
| [mattpocock/skills](https://github.com/mattpocock/skills) | Local adaptations of [domain-modeling](https://github.com/mattpocock/skills/tree/main/skills/engineering/domain-modeling), [grill-with-docs](https://github.com/mattpocock/skills/tree/main/skills/engineering/grill-with-docs), and [handoff](https://github.com/mattpocock/skills/tree/main/skills/productivity/handoff). The current `grill-with-docs` composes `grilling` and `domain-modeling`; this harness keeps a small local interview without adding an unselected external skill. | Do not install the whole skill collection; keep only the assignment-specific behaviors needed here. |
| [pstack](https://github.com/cursor/plugins/tree/main/pstack) | Local adaptations of [in-your-own-words](https://github.com/cursor/plugins/tree/main/pstack/skills/in-your-own-words) and [bro](https://github.com/cursor/plugins/tree/main/pstack/skills/bro). | Do not install the full plugin or unrelated skills. |
| [AIDI 1100 December 1 lecture](https://aidi-1100.pages.dev/dec-01/) | Guidance to build only what this assignment needs, keep the student steering the proposal, align the glossary/voice/docs, and test the harness with a fresh session. See [LECTURE_NOTES.md](LECTURE_NOTES.md). | The lecture informs the design but does not replace the assignment requirements or the student's own A3 decisions. |

No external skill or tool has been installed. The eight skills above are
concise, locally written adaptations. `assignment-design-interview` routes A3
work to the smallest relevant companion skill.
