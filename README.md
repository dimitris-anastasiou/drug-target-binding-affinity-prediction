# PI3K Binding Classification

How well can a classifier recover the binary labels in the bundled PI3K table for compounds whose molecular scaffolds were absent from training?

- **Data audit.** Verify the label rule on all 3,754 records and quantify discrepancies in the uncertainty field.
- **Grouped evaluation.** Compare five classifiers and a constant baseline while keeping related scaffolds together.
- **Error analysis.** Report both precision and recall alongside average precision and confusion counts.

The selected random forest recovered 191 of 250 positive labels on 629 held-out records. It also classified 39 negative records as positive.

![Held-out classification comparison](reports/comparison.png)

| Document | Contents |
|---|---|
| [Methodology](docs/methodology.md) | Data provenance, package structure, partitioning and metrics |
| [Results](docs/results.md) | Class balance, model comparison and limitations |
| [Usage](docs/usage.md) | Commands, files and notebook |
| [Testing](docs/testing.md) | Software checks, coverage and CI |


---



## Table of Contents

- [Installation](#installation)
- [Usage](#usage)
- [Important Notes](#important-notes)


---



## Installation

Install Git, Make and [uv](https://docs.astral.sh/uv/). In Bash from the parent directory for your checkout, run the following.

```bash
git clone --branch dev https://github.com/dimitris-anastasiou/drug-target-binding-affinity-prediction.git
cd drug-target-binding-affinity-prediction
make install
```

The lockfile supplies Python dependencies for the Python 3.12 environment. The repository includes the input CSV.


---



## Usage

From the checkout root after installation, reproduce the benchmark and inspect the [results](docs/results.md).

```bash
make analysis
```

See [Usage](docs/usage.md) for alternate output paths and the [evaluation notebook](notebooks/evaluation.ipynb).


---



> ## IMPORTANT NOTES
>
> The project classifies a recorded binary label. It does not estimate a continuous affinity, verify biological activity or demonstrate generalization across protein targets.
