# A5 serving stage

**Status:** future stage; begin after the A4 hand-off is ready.

## Inputs

- `Project/references/Assignment5.md` — A5 acceptance requirements
- `Project/A3/A3.md` — approved request and feature design
- `Project/A4/` — training feature module and saved example
- `Project/artifacts/` — chosen model and metadata
- `Harness/GLOSSARY.md` — shared project terms

## Work

Specify and implement the import, inference feature pipeline, and FastAPI
`/predict` endpoint required by A5. Reuse A4's feature module rather than
reimplementing feature logic.

- Validate imported records against a defined contract and record rejects with
  reasons. Make repeated imports idempotent.
- Resolve an address to zero, one, or multiple lots and return clear errors.
- Ask before installing dependencies, importing/downloading data, building or
  running Docker, or deploying/publishing anything.

## Outputs

- `Project/A5/A5.md`, implementation, tests, and Dockerfile
- Clean imported data and a rejects log under `Project/data/`

## Check

Explain each check and ask the student before running it:

- A4 and serving features match exactly for the saved example.
- Good and invalid/ambiguous requests have the documented responses.
- A rejected record has an actionable reason; rerunning import adds no duplicate
  rows.
- Docker build/run and the endpoint have been tested if the student approves
  those commands.
- The student reviews the behavior and submission evidence.

Do not claim endpoint, parity, data-contract, or Docker checks passed unless
they were actually run.
