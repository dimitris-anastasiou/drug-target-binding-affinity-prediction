"""Regenerate the benchmark report and classifier comparison figure."""

import argparse
import json
from pathlib import Path

import numpy as np
from matplotlib.figure import Figure

from .data import DATA, describe, encode, read_records
from .evaluation import evaluate


def plot(results: dict, path: Path) -> None:
    """
    Compare ranking performance and threshold-dependent errors.

    Args:
        results: Benchmark measurements.
        path: Output PNG path.
    """
    # Keep identical row ordering and limits across panels.
    figure = Figure(figsize=(11, 4), layout='constrained')
    axes = figure.subplots(1, 3, sharey=True)
    names = list(results['models'])
    positions = np.arange(len(names))
    colors = ['#08756c' if name == results['selected'] else '#425b79' for name in names]
    for axis, key in zip(axes, ['average_precision', 'precision', 'recall']):
        values = [results['models'][name][key] for name in names]
        bars = axis.barh(positions, values, color=colors, height=0.6)
        axis.bar_label(bars, fmt='%.3f', padding=4)
        axis.set_xlim(0, 1.13)
        axis.set_title(key.replace('_', ' ').title(), loc='left', weight='bold')
        axis.spines[['top', 'right', 'left']].set_visible(False)
    axes[0].set_yticks(positions, names)
    axes[0].invert_yaxis()
    figure.savefig(path, dpi=150)


def main() -> None:
    """
    Audit the source table, fit the benchmark and export aggregate results.
    """
    # Choose paths relative to the caller's working directory.
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--data', type=Path, default=DATA)
    parser.add_argument('--output', type=Path, default=Path('reports'))
    args = parser.parse_args()

    # Restrict feature construction to the molecular structure column.
    records = read_records(args.data)
    features, groups = encode(records.rdkit)
    results = evaluate(features, records.Binary.to_numpy(), groups, records.not_sure.to_numpy())
    results['audit'] = describe(records)

    # Save summary metrics without model weights or per-compound predictions.
    args.output.mkdir(exist_ok=True, parents=True)
    plot(results, args.output / 'comparison.png')
    report = args.output / 'metrics.json'
    report.write_text(json.dumps(results, indent=2, allow_nan=False) + '\n', encoding='utf-8')
    print(f'Selected {results["selected"]}. Report written to {report}')
