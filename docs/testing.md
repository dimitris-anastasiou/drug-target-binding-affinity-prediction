# Testing

Validate the [Python package](../README.md) described in [Methodology](methodology.md). See [Usage](usage.md) for the full run.


---



## Table of Contents

- [Setup](#setup)
- [Automated Tests](#automated-tests)
- [Coverage](#coverage)
- [Important Notes](#important-notes)


---



## Setup

Use Git, uv and Make in Bash from the repository root. Install the locked development group, including pytest and pytest-cov.

```bash
make install
```


---



## Automated Tests

| File | Behavior |
|---|---|
| [test_data.py](../tests/unit/test_data.py) | Source labels, schema errors, parsing and scaffold identity |
| [test_evaluation.py](../tests/unit/test_evaluation.py) | Fold separation, cutoff and confusion counts |
| [test_report.py](../tests/integration/test_report.py) | Fit every candidate on a small sample and validate exported files |

From the same directory after installation, run the suite with lint and type checks, select a level or case, or list tests without running them.

```bash
make check
uv run --locked pytest tests/unit
uv run --locked pytest tests/integration
uv run --locked pytest tests/unit/test_evaluation.py::test_threshold
uv run --locked pytest --collect-only -q
```

Pytest reports skipped cases separately and exits with code 5 for empty selections.


---



## Coverage

From the repository root after setup, generate a fresh terminal and HTML report. The [coverage configuration](../pyproject.toml) restricts branch and statement measurement to `src/pi3k/`, excluding tests, notebooks and generated files.

```bash
make coverage
```

On a graphical workstation open the report from the same directory.

```bash
uv run --locked python -m webbrowser -t "file://$PWD/htmlcov/index.html"
```

[CI](../.github/workflows/checks.yml) enforces the [Makefile](../Makefile) coverage threshold and executes the notebook in a local kernel.


---



> ## IMPORTANT NOTES
>
> Tests validate the evaluation software. Only a full benchmark run reproduces the reported model scores.
