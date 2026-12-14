# Dataset and methodology

This document describes the [PI3K benchmark](../README.md). See [Usage](usage.md), [Results](results.md) and [Testing](testing.md).


---



## Table of Contents

- [Source Data](#source-data)
- [Data Flow](#data-flow)
- [Comparison](#comparison)
- [Important Notes](#important-notes)


---



## Source Data

The [CSV](../Drug-PI3K%20Data.csv) originates from this repository at commit `b4ff460`. Its SHA-256 digest is `2801a50b930b1b09711e3a292f777239a408a49978f837cd983855179be9d1c9`. The checkout does not identify an upstream release, assay units, target isoform or separate data license.

| Column | Interpretation |
|---|---|
| `biolab_index` | Unique row identifier retained as text |
| `rdkit` | Input SMILES string |
| `standard_value` | Supplied numeric measurement on an unspecified scale |
| `Binary` | Target equal to one when `standard_value >= 7` |
| `assay_type` | Recorded as `binding` throughout |
| `not_sure` | Original flag retained for a descriptive subgroup check |

The original notebook described an uncertainty interval from 6.5 to 7.5. This disagrees with 552 records. The strict interval `6 < standard_value < 7.5` reproduces all recorded flags in this file. That observation cannot establish the intended annotation policy. No labels or flags were changed.


---



## Data Flow

[data.py](../src/pi3k/data.py) validates the table and gives only the structure strings to RDKit. For multicomponent records it selects the largest fragment with preference for organic fragments. It builds 1,024-bit Morgan fingerprints of radius two. Index, assay value, class and uncertainty never enter the feature matrix.

[evaluation.py](../src/pi3k/evaluation.py) groups records by nonchiral Bemis–Murcko scaffolds. Acyclic structures share a fallback group. Stratified grouped folds use shuffling and seed 56. The first of five outer folds is reserved. Three grouped folds within training choose the highest mean validation average precision (AP).

[analysis.py](../src/pi3k/analysis.py) writes aggregate JSON and the comparison plot. A fixed probability cutoff strictly above 0.5 determines predicted positives.


---



## Comparison

| Estimator | Training choices |
|---|---|
| Prior | Positive training fraction for every row |
| Logistic regression | Inverse regularization 0.1 or 1 |
| Decision tree | Minimum leaf size 2 or 10 |
| Random forest | 150 trees, minimum leaf size 1 or 4 |
| Distance-weighted KNN | Jaccard distance with 5, 15 or 31 neighbors |
| Soft voting | Equal mean of the default comparison logistic, tree and forest probabilities without separate tuning |

AP weights precision by increases in recall across thresholds. Precision measures the fraction of predicted positives that are positive. Recall measures the fraction of actual positives recovered. F1 is their harmonic mean. When no positives are predicted, precision is recorded as zero. Confusion matrices use observed rows and predicted columns in class order 0, 1.


---



> ## IMPORTANT NOTES
>
> A scaffold holdout separates exact scaffold keys. Similar structures can still cross folds. All comparisons use one dataset and one split. Verify upstream data permissions before reuse.
