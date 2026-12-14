"""Check label definitions, record integrity and feature isolation."""

import pandas as pd
import pytest

from pi3k.data import describe, encode, read_records


def test_label_audit():
    """
    Detect changes to the supplied flags or the threshold convention.
    """
    # Confirm the recorded range mismatch without modifying any labels.
    data = read_records()
    assert describe(data) == {
        'rows': 3754, 'positive': 1367, 'flagged': 1838, 'documented_mismatches': 552,
        'observed_mismatches': 0, 'multiple_fragments': 12,
    }
    assert data.loc[data.standard_value == 7, 'Binary'].eq(1).all()


@pytest.mark.parametrize('column,value', [
    ('not_sure', 2), ('assay_type', 'other'), ('standard_value', float('inf')), ('rdkit', None), ('Binary', 3),
])
def test_invalid_input(tmp_path, column, value):
    """
    Fail before training when the schema or label contract is broken.

    Args:
        tmp_path: Temporary CSV directory.
        column: Field to corrupt.
        value: Invalid replacement.
    """
    # Change a copy so the bundled records stay unchanged.
    rows = read_records().head(3).copy()
    rows[column] = value
    path = tmp_path / 'invalid.csv'
    rows.to_csv(path, index=False)
    with pytest.raises(ValueError):
        read_records(path)


def test_structure_validation():
    """
    Detect invalid strings and preserve common scaffold membership.
    """
    # Structurally related examples must stay together during evaluation.
    features, groups = encode(pd.Series(['c1ccccc1', 'Cc1ccccc1', 'CC']))
    assert features.shape == (3, 1024)
    assert groups[0] == groups[1] != groups[2]
    with pytest.raises(ValueError, match='row 0'):
        encode(pd.Series(['invalid']))
