"""Verify grouped partitions and the distinction between precision and recall."""

import numpy as np
import pytest

from pi3k.evaluation import folds, measure


def test_disjoint_groups():
    """
    Keep entire groups out of training in each partition.
    """
    # Give each synthetic group both classes.
    labels = np.tile([0, 1], 20)
    groups = np.repeat(np.arange(20), 2)
    for train, test in folds(labels, groups, 5):
        assert set(groups[train]).isdisjoint(groups[test])
    with pytest.raises(ValueError, match='both classes'):
        folds(np.zeros(40), groups, 5)


def test_threshold():
    """
    Pin the cutoff and the orientation of errors.
    """
    # A probability equal to the threshold counts as negative.
    results = measure(np.array([0, 1, 1]), np.array([0.1, 0.5, 0.9]))
    assert results['confusion'] == [[1, 0], [1, 1]]
    assert results['precision'] == 1
    assert results['recall'] == 0.5
    assert results['average_precision'] == 1
