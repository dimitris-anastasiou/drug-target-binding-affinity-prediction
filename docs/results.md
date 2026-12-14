# Benchmark results

These are the [saved measurements](../reports/metrics.json) for the [PI3K benchmark](../README.md). See [Methodology](methodology.md), [Usage](usage.md) and [Testing](testing.md).


---



## Table of Contents

- [Class Balance](#class-balance)
- [Model Comparison](#model-comparison)
- [Flag Breakdown](#flag-breakdown)
- [Important Notes](#important-notes)


---



## Class Balance

The source contains 1,367 positive and 2,387 negative records. Training uses 3,125 rows across 1,173 scaffold groups. The test set has 629 rows across 305 other groups, with 250 positives. The positive fraction is 39.75% on the test set.


---



## Model Comparison

The random forest won by mean training-fold average precision. The historical notebook selected KNN settings on the test set. Its reported perfect precision represented just 21 positive predictions and 252 missed positives. Those scores came from a different split and are not directly comparable.

| Model | Validation AP | Test AP | Precision | Recall | F1 | Accuracy |
|---|---:|---:|---:|---:|---:|---:|
| Prior | — | 0.3975 | 0 | 0 | 0 | 0.6025 |
| Logistic regression | 0.7681 | 0.8632 | 0.7966 | 0.7520 | 0.7737 | 0.8251 |
| Decision tree | 0.7068 | 0.7666 | 0.7500 | 0.6720 | 0.7089 | 0.7806 |
| **Random forest** | **0.8178** | 0.8992 | 0.8304 | 0.7640 | 0.7958 | 0.8442 |
| KNN | 0.7761 | 0.8412 | 0.7787 | 0.7600 | 0.7692 | 0.8188 |
| Soft voting | 0.7912 | 0.8793 | 0.8008 | 0.7560 | 0.7778 | 0.8283 |

The selected model recorded 340 true negatives, 39 false positives, 59 false negatives and 191 true positives. The JSON also contains balanced accuracy, Matthews correlation and ROC AUC.


---



## Flag Breakdown

| Source flag | Test rows | Positives | AP | Recall |
|---|---:|---:|---:|---:|
| 0 | 346 | 146 | 0.9751 | 0.8630 |
| 1 | 283 | 104 | 0.7426 | 0.6250 |

The selected classifier missed 39 of 104 flagged positives and 20 of 146 unflagged positives. The groups have different positive fractions. The flag was never used for fitting or selection.


---



> ## IMPORTANT NOTES
>
> The flag depends on the recorded measurement. This retrospective comparison cannot establish prospective performance or explain the cause of the errors.
