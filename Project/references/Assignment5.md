# Assignment 5 · Serve it: a FastAPI endpoint with its data pipelines

Your A4 model only helps someone if it can answer a request. In this assignment you put it behind a **FastAPI endpoint** (extending your Assignment 2 app), package it in a **Docker container**, and build the **data pipelines** that load the data and build its features **at prediction time**, using the features you chose in A3 Part 4.

The hard part is not the endpoint. It's making sure that the features you build for a request are **exactly the features you trained on**, and that bad data can't quietly reach your model.

Use your harness and your coding agent. You make the decisions and check the agent's work.

## What you submit

1. A link to your **public course GitHub repo** with your code, tests, and **`A5.md`** (or PDF) for Part 1.
2. **A separate recording, 8 minutes or less**, with your **screen, voice and face**. Run the import (including a bad record), start your container, call `/predict` for a good address and a problem address, and run your tests.

### Rules (same as before)

- **I don't need definitions. I need a why.** Up to **4 jot notes** per point.
- **Jot notes only.** If you write paragraphs, I won't read them.
- Don't read your recording from a script. I may ask follow-up questions in person. **Marks can change after that conversation.**

---

## Part 1 · Your spec for the coding agent

Write the spec your agent builds from. Base it on your A3 feature list and your A4 hand-off.

- **Intent:** what you're building in A5 (one or two lines).
- **Scope:** what it must do.
- **Exclusions:** what it must **not** do. For example: no retraining, no cloud deploy, no user accounts.
- **Acceptance examples:** one good request with its exact response, plus your problem requests (address not found, ambiguous address, invalid date) with their exact responses.

If you changed anything from your A3 design, list it here with the reason.

## Part 2 · Data pipeline (ETL)

Build an import that turns the raw files into the clean, feature-ready data your server reads.

- **Extract and load** the PLUTO lots (and the sales, if any feature or lookup needs them) with a **defined schema**: column names, types, and the key, such as BBL.
- **Choose your storage:** a Parquet or CSV file is enough for this data. Use SQLite or DuckDB if you want the practice. Justify your choice in a jot note.
- **Rerunnable:** running the import twice must not duplicate rows.
- **Data contract:** validate each record before loading. Examples are a valid BBL, a five-digit ZIP, a non-negative lot area, and a parseable date. Records that fail go to a **rejects file or log with a reason**. They never reach your clean data.
- **Show a bad record:** feed the import at least one record that breaks your contract and show where it ends up.
- **When the data changes (jot note, no build):** which source would change, such as a new PLUTO release or new sales, and what your import would do when it does.

## Part 3 · Inference feature pipeline

Build the path from a request to model features:

1. **Find the lot.** Normalize the address and look it up. Return **one lot**, **no lot**, or **several lots**. Expect gaps: matching cleaned-up sale addresses against PLUTO and the city's address directory found the right single lot for about **93%** of 2025 sales, so your lookup won't be perfect either. Decide which address formats you support.
2. **Load its data** from your imported data, not from the raw files.
3. **Build the features with the same feature module from A4.** Don't write a second version.
4. **Predict** with your saved model and metadata.

## Part 4 · The endpoint

Extend your Assignment 2 FastAPI app with `/predict`:

- **The request** takes an address and a proposed sale date, validated with a Pydantic model.
- **The response** includes the probability, the class, and enough metadata to trace it, such as the model version, the PLUTO version, and the lot's BBL.
- **Clear errors:** an address that matches no lot, an ambiguous address, and an invalid date each get a sensible status code and a message the caller can act on. None of them should crash the app.
- **Run it in Docker:** write a `Dockerfile` so that `docker build` and `docker run` serve `/predict` on any machine. Decide whether the model and imported data are copied into the image or mounted when it runs, and justify it in a jot note.

## Part 5 · Tests

Write automated tests (e.g. `pytest` with FastAPI's `TestClient`):

- **Feature parity:** for the saved example from A4 Part 5, the features your serving pipeline builds **equal** the features your training pipeline built. This is the most important test in the course.
- **Endpoint:** the good request returns your acceptance response, and each problem request returns its error.
- **Data contract:** a bad record is rejected with a reason, and a rerun doesn't duplicate rows.

---

## How it's marked

| Weight | What I'm looking for |
|---|---|
| **30%** · Spec and decisions | Part 1: a spec the code follows, sensible error behavior, a data contract that fits your features, and changes from A3 explained. |
| **30%** · Verification | The parity test passes, the contract rejects the bad record, and the endpoint tests pass. |
| **20%** · Working implementation | The import, the lookup and `/predict` run end to end, with `/predict` served from your Docker container. |
| **20%** · Explanation | The recording and any follow-up: you can explain your pipelines and the code your agent wrote. |

**Open book, AI encouraged.** Use notes, the lecture site, documentation and your coding agent.

**Academic integrity:** many projects will look alike, and that's fine. Your decisions, tests and recording are how I confirm the work is yours. If a recording can't explain the submitted work, or submissions share identical unusual choices, I'll follow up with the students involved and may refer it under the college's academic integrity policy.
