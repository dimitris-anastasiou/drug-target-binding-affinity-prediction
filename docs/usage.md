# Usage

Follow the [installation instructions](../README.md#installation) first. See [Methodology](methodology.md), [Results](results.md) and [Testing](testing.md).


---



## Table of Contents

- [Benchmark](#benchmark)
- [Notebook](#notebook)
- [Important Notes](#important-notes)


---



## Benchmark

From the repository root after setup, run the CLI in Bash. The defaults are `Drug-PI3K Data.csv` and `reports/`. Use a separate directory to keep the original report.

```bash
uv run --locked pi3k-evaluate --data "Drug-PI3K Data.csv" --output /tmp/pi3k-results
```

A successful run writes `metrics.json` and `comparison.png`. The inputs must satisfy the bundled schema and contain enough independent groups and both labels for each fold.


---



## Notebook

From the same directory, use the project kernel to open [evaluation.ipynb](../notebooks/evaluation.ipynb), or run all cells offline.

```bash
make notebooks
```

The notebook compares saved results with the bundled labels and displays classification errors. It leaves the notebook file untouched.


---



> ## IMPORTANT NOTES
>
> The notebook reads the default reports directory. Rebuild it with `make analysis` if inputs change.
