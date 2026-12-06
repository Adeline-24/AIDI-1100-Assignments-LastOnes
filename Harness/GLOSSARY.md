# Project glossary

These terms are taken from the official A3 task. Add or refine terms as the
student resolves design questions; do not use this glossary to store model or
implementation decisions.

| Term | Meaning |
|---|---|
| Eligible sale | A sale in building class category `01`–`03`, recorded at `$10,000` or more, joined to a PLUTO lot with a valid ZIP. |
| Comparison window | Eligible sales in the same PLUTO ZIP during the 12 months before a sale, ending the day before that sale. |
| Above-median label | `1` when the sale price is above the comparison-window median; `0` when equal to or below it. A sale with fewer than 20 comparison sales is skipped. |
| Prediction-time input | A Queens address and proposed sale date; selected features must be constructible from these inputs and the approved property data. |

Source: [Assignment 3 brief](../Project/references/Assignment3.md).
