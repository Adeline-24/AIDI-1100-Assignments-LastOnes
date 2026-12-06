# Assignment 3 · Build your harness, research your decisions, choose your features

This is the first of three assignments that build **one project**:

- **A3 (this one):** set up your harness, research the decisions, and choose features you can build from an address and a date. No model code yet.
- **A4:** implement it. Build the training data pipeline, then train and compare models.
- **A5:** serve it. Put your model behind a FastAPI endpoint, with the pipelines that build its features at prediction time.

The final project puts them together. Decide carefully: you'll build exactly what you decide here.

Use a coding agent of your choice. You make the decisions and check the agent's work.

## The task

For the **supported track**, take a **Queens address** and a **proposed sale date**. Predict whether the property will sell above the median of recent comparable sales in its ZIP code. This is **binary classification**.

- **Data:** the **[2024 Queens sales workbook](https://home4.nyc.gov/assets/finance/downloads/pdf/rolling_sales/annualized-sales/2024/2024_queens.xlsx)**, the **[2025 Queens sales workbook](https://home4.nyc.gov/assets/finance/downloads/pdf/rolling_sales/annualized-sales/2025/2025_queens.xlsx)** and **[PLUTO 24v2](https://s-media.nyc.gov/agencies/dcp/assets/files/zip/data-tools/bytes/pluto/nyc_pluto_24v2_csv.zip)** (NYC's tax-lot records, released May 2024, which is before the 2025 sales you predict). Join sales to PLUTO by borough, block and lot. Use PLUTO for the ZIP and property features.
- **Eligible sales:** building class categories `01`–`03` (one- to three-family homes), a recorded price of **$10,000 or more**, and a matched lot with a valid ZIP. The price cutoff screens out transfers that aren't real sales.
- **Label:** for each 2025 sale, take the eligible sales in the same PLUTO ZIP during the preceding **12 months**, ending the day before the sale. The label is `1` if the price is above their median and `0` if it's equal or below. Skip a sale with fewer than **20** comparison sales. The 2024 sales supply the earlier history.

**Capstone option:** you can use your own project instead if Part 2 shows **usable labels** and features that **exist at prediction time**. Adapt the Queens-specific questions to your data.

## What you submit

1. A link to your **public course GitHub repo** containing your **harness** (Part 1) and **`A3.md`** (or PDF) with Parts 1–4.
2. **A separate recording, 10 minutes or less**, with your **screen, voice and face**. Show your harness and its walk test, then walk me through your decisions and your features.

### Rules (same as before)

- **I don't need definitions. I need a why.** Up to **4 jot notes** per decision.
- **Jot notes only.** If you write paragraphs, I won't read them.
- Redundant or padded answers **lose** marks.
- If you explore the data, screenshots of your EDA are welcome.
- Don't read your recording from a script. Explain it like you would to a classmate. I may ask follow-up questions in person. **Marks can change after that conversation.**

---

## Part 1 · Build your own harness

A harness is the set of files your agent reads before it works: an entry file such as `AGENTS.md`, the stages your work goes through, the skills it can call, and the checks that end each stage. You'll use this harness for Assignments 3, 4 and 5, so build it for those.

**Start from these references.** Read them first. Don't install everything.

- **[ICM Software Workspace Template](https://github.com/bipin-a/icm-software-workspace-template):** the workspace from the November 24 demo. It takes work through stages from Understand to Learn, using a living `PROJECT.md` and a checker. Use its **solo** size if you start from it.
- **[icm-architect](https://github.com/RinDig/icm-architect):** a skill that turns a process into a workspace of numbered folders and markdown files, where every stage ends with a check.
- **[firstmate](https://github.com/kunchenguid/firstmate):** one agent that runs a crew of agents and only brings you real decisions. It needs macOS or Linux and tmux, so read it for ideas even if you can't run it.
- **[mattpocock/skills](https://github.com/mattpocock/skills):** small skills you can combine, such as grilling you about a plan, writing a spec, and test-driven development.
- **[pstack](https://github.com/cursor/plugins/tree/main/pstack):** a plugin of skills built around rigor and verification, written for Cursor with a Claude Code adapter.

**My favourites.** These are skills I've hand-picked from the references and use every day. They're a good place to start, but you don't have to use them.

| Skill | From | What it does |
|---|---|---|
| [`domain-modeling`](https://github.com/mattpocock/skills/tree/main/skills/engineering/domain-modeling) | mattpocock/skills | **The most important one.** It builds a shared language for your problem: it challenges vague terms, tests them with edge cases, and writes them to a glossary (`GLOSSARY.md`) and decision records. That way you and your agent mean the same thing by "eligible sale" or "comparison window", which keeps you aligned on the problem |
| [`grill-with-docs`](https://github.com/mattpocock/skills/tree/main/skills/engineering/grill-with-docs) | mattpocock/skills | Interviews you relentlessly about your plan, as in the November 24 demo, and writes the glossary and decisions down as you go. It runs `grilling` and `domain-modeling` together |
| [`bro`](https://github.com/cursor/plugins/tree/main/pstack/skills/bro) | pstack | Restates the agent's last message in plain language, with no jargon |
| [`in-your-own-words`](https://github.com/cursor/plugins/tree/main/pstack/skills/in-your-own-words) | pstack | The agent restates what it thinks your goal and problem are, so you can catch a misunderstanding before it builds anything |
| [`handoff`](https://github.com/mattpocock/skills/tree/main/skills/productivity/handoff) | mattpocock/skills | Compacts a long conversation into a handoff document, so a fresh session can pick up the work |
| [`human-call`](https://github.com/bipin-a/icm-software-workspace-template/tree/main/.agents/skills/human-call) | ICM template | Decides whether the agent should act, investigate or ask you, so it only stops for real decisions |

**Then build a hybrid with your agent.**

1. Give your agent the references and what Assignments 3–5 need: research and design (A3), implement and run experiments (A4), and serve the model with its data pipelines (A5).
2. Ask it to draft a first harness that picks and adapts what fits from the references and leaves out the rest. Read any skill before you install it.
3. Read the draft and steer it. If you have a preferred working style, add it now. For example: short or detailed plans, whether it should ask before acting, how much testing you want, and your editor and operating system.
4. Commit the harness to your repo. At minimum include an entry file (`AGENTS.md` or `CLAUDE.md`), a stage or route for each of A3–A5, at least one skill you'll actually use, and a short **domain glossary** for your project's terms, such as "eligible sale" and "comparison window." Building it with `domain-modeling` or `grill-with-docs` is the easiest way.
5. **Walk test:** start a fresh agent session with no history and ask it what to do for Assignment 3. It should find the right stage from your files alone. Note what it got right or wrong and fix one thing.

**In `A3.md`:**

- **What you took and why:** one or two pieces from each reference you used, and what each does for A3–A5.
- **What you left out and why:** at least one piece you rejected.
- **How you steered the first draft:** what you changed after reading it, including any working-style preferences.
- **Walk test:** what the fresh session did, and what you changed.

## Part 2 · Framing

1. **The user and their decision**
   - Who uses this model, and what decision does it help them make?
   - Why does an above-median class help them act? Would they need a class, a probability, or both?

2. **An example input and output**
   - Write **one example** request and the response you'd want back. Use a complete address from PLUTO and a proposed sale date in 2025.
   - This is on paper only, to show what your system will take in and give back. You don't build anything to answer it in A3.

3. **What one training row represents**
   - State what one row represents and why.
   - What do you do with several sales of the same lot?

## Part 3 · Research decisions

Research each area and decide what you'll do in A4. **This part is decisions only: no code, no models trained.** **Your choices must fit the models you pick and this data.** Your agent can help with the research. You make the call.

1. **Models and benchmark** (choose only; you build and train them in A4)
   - Pick **at least two models** to compare, plus **one simple benchmark** that every model must beat.
   - Simple and interpretable (e.g. logistic regression) or more complex (e.g. random forest, XGBoost, CatBoost)? Why?
   - What does the benchmark tell you that the models alone can't?

2. **Preprocessing for your models**
   - Which features need encoding (e.g. building class, ZIP) or scaling? Does each model need it, or does it handle it already?
   - Does normality matter for any model you chose? If so, what do you do with skewed features like lot area?

3. **Class balance**
   - Is this data imbalanced? (Check the share of `1`s.)
   - Do SMOTE, undersampling or class weights help here, or would they cause problems? Justify doing nothing if that's your answer.

4. **Outliers**
   - Which extreme values are errors and which are real information? Think of unusual lot areas, year built of `0`, and very high prices in the comparison sales.
   - What do you treat, and what do you keep?

5. **Validation and holdout**
   - Develop on **January–June 2025** and keep **July–December 2025** for one final evaluation. Why do these dates rule out a random split?
   - Which cross-validation strategy fits time-ordered data (e.g. `TimeSeriesSplit`, or expanding windows by month)? Does stratifying make sense here?
   - How will you check that the two splits differ (e.g. PSI on key features, class share per split)? Why does it matter?

6. **Features: engineering, overlap and selection**
   - Can you build useful features beyond the raw PLUTO fields? Examples are building age at the sale date, or floor area per unit.
   - How will you detect multicollinearity (correlation matrix, VIF)? Does it matter for the models you chose?
   - Which selection method will you use (correlation filtering, model importance or gain, L1 regularization)? How many features is too many, and how few is too few?
   - Would PCA help or hide meaning? What improvement would make it worth it?

7. **Hyperparameter tuning**
   - Grid search, random search or Bayesian optimization (e.g. Optuna)? Choose one that fits your models and your laptop. You must apply it in A4.

8. **Metrics**
   - Will you evaluate `predict(X)` or `predict_proba(X)`? Why?
   - Choose **one primary metric** (e.g. ROC AUC for ranking, Brier score for probability error, PR AUC or F1) and say how it reflects the user's decision.

9. **Drift and explainability**
   - How would you notice drift once the model is serving (e.g. PSI on incoming features, the share of `1`s predicted)?
   - Which method will explain predictions to your user (SHAP, permutation importance, coefficients)? Why that one?

## Part 4 · Your features and how you'll build them

In A5, a request gives you only an **address and a date**, and you'll have to build every feature from those. So pick features that are **easy to get later**. If a feature is hard to build at prediction time, leave it out.

List at least five features you'll use. For each one, one line:

- **What it is and where it comes from:** for example, "lot area, from PLUTO `lotarea`" or "building age, from the sale date minus PLUTO `yearbuilt`".
- **How you'll get it from an address and a date.**

Then add:

- **One column you left out:** name one tempting column from the sales workbook that you can't build from an address and a date, and say why using it would make your model look better than it is.

---

## How it's marked

| Weight | What I'm looking for |
|---|---|
| **30%** · Decisions and features | Parts 2–4: justified, consistent with each other and with your chosen models. Every feature can really be built from an address and a date. |
| **30%** · Verification | Your walk test, and evidence that your decisions match the real data: the columns exist in PLUTO 24v2, and you checked counts such as the share of `1`s. |
| **20%** · Working harness | Part 1: committed, covers A3–A5, and a fresh agent session can follow it. |
| **20%** · Explanation | The recording and any follow-up: you can explain your decisions and what your harness does. |

**Open book, AI encouraged.** Use notes, the lecture site, documentation and your coding agent.

**Academic integrity:** many projects will look alike, and that's fine. Your decisions and your recording are how I confirm the work is yours. If a recording can't explain the submitted work, or submissions share identical unusual choices, I'll follow up with the students involved and may refer it under the college's academic integrity policy.
