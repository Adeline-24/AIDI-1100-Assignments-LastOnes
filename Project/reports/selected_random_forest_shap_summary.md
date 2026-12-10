# Selected Random Forest — SHAP summary

- Model: final pipeline fitted on all 3,750 January–June 2025 development rows.
- Explanation: SHAP TreeExplainer on the fitted forest, using a reproducible sample of 300 development rows (random seed 42).
- ZIP one-hot contributions are summed by original feature before calculating mean absolute contribution.
- Values are in the classifier's class-1 output units; this is descriptive, not a holdout evaluation.

| Rank | Feature | Mean absolute SHAP contribution |
|---:|---|---:|
| 1 | `bldgarea` | 0.105193 |
| 2 | `lotarea` | 0.082930 |
| 3 | `unitsres` | 0.058466 |
| 4 | `zipcode` | 0.034085 |
| 5 | `numfloors` | 0.018625 |
| 6 | `building_age` | 0.016847 |

SHAP version: 0.54.1. The six feature groups follow the A4 feature module; no July–December rows were used for fitting or explanation.
