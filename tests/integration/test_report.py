"""Fit all candidates on a small real sample and validate exported measurements."""

import json
import sys

import matplotlib.image as image

from pi3k.analysis import main
from pi3k.data import read_records


def test_report(tmp_path, monkeypatch):
    """
    Exercise the CLI, nested grouped selection and figure generation.

    Args:
        tmp_path: Isolated input and output directory.
        monkeypatch: Temporary process arguments.
    """
    # Sample deterministically across the file to retain class diversity.
    path = tmp_path / 'sample.csv'
    read_records().sample(250, random_state=15).to_csv(path, index=False)
    monkeypatch.setattr(sys, 'argv', ['pi3k-evaluate', '--data', str(path), '--output', str(tmp_path)])
    main()

    # Verify training-only model selection and independent test accounting.
    report = json.loads((tmp_path / 'metrics.json').read_text())
    models = report['models']
    assert len(models) == 6
    assert report['selected'] == max(models, key=lambda name: models[name].get('validation_ap', -1))
    assert report['train_rows'] + report['test_rows'] == 250
    assert sum(group['rows'] for group in report['by_flag'].values()) == report['test_rows']
    for model in models.values():
        assert sum(map(sum, model['confusion'])) == report['test_rows']
    assert image.imread(tmp_path / 'comparison.png').std() > 0.05
