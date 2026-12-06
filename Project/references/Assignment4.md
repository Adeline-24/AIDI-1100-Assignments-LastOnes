# Assignment 4 · Implement it: training pipeline and experiments

You designed the project in Assignment 3. Now build it: the **training data pipeline**, then the **models and experiments** your A3 research decided on. A5 will serve the model you select here, so write code it can reuse.

Use your harness and your coding agent. You make the decisions and check the agent's work.

## What you submit

1. A link to your **public course GitHub repo** with your code, your experiment configs and results, and **`A4.md`** (or PDF) for Parts 1 and 4.
2. **A separate recording, 10 minutes or less**, with your **screen, voice and face**. Run your pipeline, show the checks passing, walk through your experiments, and explain the model you chose.

### Rules (same as before)

- **I don't need definitions. I need a why.** Up to **4 jot notes** per point.
- **Jot notes only.** If you write paragraphs, I won't read them.
- Redundant or padded answers **lose** marks.
- Don't read your recording from a script. I may ask follow-up questions in person. **Marks can change after that conversation.**

---

## Part 1 · Your spec for the coding agent

Before any code, write the spec your agent builds from. Base it on your A3 design and keep it short.

- **Intent:** what you're building in A4 (one or two lines).
- **Scope:** what it must do.
- **Exclusions:** what it must **not** do. For example: no API yet, no serving pipeline yet, and no peeking at July–December.
- **Acceptance checks:** the exact results that mean it works. Include the reference counts in Part 2.

If you changed any A3 decision, list it here with the reason.

## Part 2 · Training data pipeline

Build the training pipeline: raw files → eligible sales → PLUTO join → labels → the features you listed in A3 Part 4.

- **Make it rerunnable:** one command rebuilds the labelled table from the raw files.
- **Put the feature code in its own module** (e.g. `features.py`) that takes a lot's PLUTO record and a sale date and returns the features. A5 imports this same code at prediction time.
- **Check it against these reference counts** using the task's rules:

| Check | Expected |
|---|---|
| 2025 eligible sales joined to PLUTO | 7,908 |
| Labelled 2025 rows (at least 20 comparison sales) | **7,894** |
| January–June rows · share of `1`s | 3,750 · 54.1% |
| July–December rows · share of `1`s | 4,144 · 53.1% |

If your counts differ because you made a deliberate choice, such as removing one price recorded on several lots, explain the difference in `A4.md`. An unexplained difference is a bug.

## Part 3 · Experiments

Run what your A3 research decided on.

- **Benchmark first,** then **at least two models**.
- **3 to 5 comparisons** after the benchmark. Each one changes one thing: the model family, a feature set, a preprocessing choice, class weights, or a feature-selection threshold. Write down what you expect **before** you run it.
- **Config-driven:** each run is defined by a saved config file (YAML or JSON), and its results are saved next to it. Anyone can rerun a comparison from its config.
- **Apply your A3 decisions:** time-ordered cross-validation on January–June only, your preprocessing, your tuning method, and your primary metric.
- **Final holdout once:** after you've chosen your model, score July–December **one time**. Report it even if it's worse than you hoped.

## Part 4 · Results (in `A4.md`)

1. **Results table:** one row per run, with its config name, your primary metric from cross-validation, and one line on what it showed.
2. **Each comparison:** what you expected, what happened, and why.
3. **Your chosen model:** why this one, and its final holdout score.
4. **Explainability:** apply the method you picked in A3 (SHAP, permutation importance or coefficients). What drives the predictions? Does that make sense for a Queens home?
5. **Splits:** class share per split, plus PSI or a similar check on two or three key features between January–June and July–December. What does it tell you about A5?
6. **What changed from A3:** any decision the evidence changed, and why.

## Part 5 · Hand-off to A5

Save what A5 needs to serve your model:

- **The trained model** (e.g. with `joblib`), plus a small metadata file: the model version, the training date range, the PLUTO version (`24v2`), the feature list in order, and the decision threshold if you use one.
- **The feature module** from Part 2, importable on its own.
- **One saved example:** a lot's raw inputs and the exact features and prediction your pipeline produced. A5 uses it to prove that serving builds the same features.

---

## How it's marked

| Weight | What I'm looking for |
|---|---|
| **30%** · Spec and decisions | Part 1 and Part 4: a spec your code follows, comparisons that each answer a question, and a model choice justified by evidence. Changes from A3 are explained. |
| **30%** · Verification | The reference counts match or the differences are explained; the holdout is used once; each comparison reruns from its config. |
| **20%** · Working implementation | The pipeline rebuilds the table in one command, and each run reproduces from its config. The Part 5 artifacts load. |
| **20%** · Explanation | The recording and any follow-up: you can explain your results and the code your agent wrote. |

**Open book, AI encouraged.** Use notes, the lecture site, documentation and your coding agent.

**Academic integrity:** many projects will look alike, and that's fine. Your configs, results and recording are how I confirm the work is yours. If a recording can't explain the submitted work, or submissions share identical unusual choices, I'll follow up with the students involved and may refer it under the college's academic integrity policy.
