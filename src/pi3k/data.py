"""Validate the bundled PI3K labels and compute structure-only descriptors."""

from pathlib import Path

import numpy as np
import pandas as pd
from rdkit import Chem
from rdkit.Chem import rdFingerprintGenerator
from rdkit.Chem.MolStandardize.rdMolStandardize import LargestFragmentChooser
from rdkit.Chem.Scaffolds.MurckoScaffold import MurckoScaffoldSmiles

DATA = Path('Drug-PI3K Data.csv')
COLUMNS = {'biolab_index', 'rdkit', 'standard_value', 'Binary', 'assay_type', 'not_sure'}


def read_records(path: Path = DATA) -> pd.DataFrame:
    """
    Validate source identifiers, assay type and threshold labels.

    Args:
        path: Input CSV, with identifiers read as strings.

    Returns:
        Original rows and flags in file order.
    """
    # Preserve the signed 64-bit identifiers without floating-point coercion.
    data = pd.read_csv(path, dtype={'biolab_index': str, 'rdkit': str})
    if data.empty or not COLUMNS.issubset(data) or data[sorted(COLUMNS)].isna().any().any():
        raise ValueError('Expected complete records in all six required columns')
    if not data.biolab_index.is_unique or not data.assay_type.eq('binding').all():
        raise ValueError('Expected unique IDs and binding records')

    # Keep the source uncertainty flag intact even when its documentation disagrees.
    values = pd.to_numeric(data.standard_value, errors='raise')
    if not np.isfinite(values).all() or not data.Binary.eq(values.ge(7)).all():
        raise ValueError('Binary must match the finite standard_value >= 7 rule')
    if not data.not_sure.isin([0, 1]).all():
        raise ValueError('Expected binary not_sure flags')
    return data


def describe(data: pd.DataFrame) -> dict:
    """
    Compare recorded flags with documented and empirically observed intervals.

    Args:
        data: Validated input rows.

    Returns:
        Counts only. Neither interval changes the supervised labels.
    """
    # Test the historical description separately from the observed pattern.
    values = data.standard_value
    return {
        'rows': len(data),
        'positive': int(data.Binary.sum()),
        'flagged': int(data.not_sure.sum()),
        'documented_mismatches': int(values.between(6.5, 7.5).ne(data.not_sure).sum()),
        'observed_mismatches': int(values.between(6, 7.5, inclusive='neither').ne(data.not_sure).sum()),
        'multiple_fragments': int(data.rdkit.str.contains('.', regex=False).sum()),
    }


def encode(smiles: pd.Series) -> tuple[np.ndarray, np.ndarray]:
    """
    Generate fixed Morgan bits and nonchiral Murcko scaffold group keys.

    Args:
        smiles: Structure strings, independent of measurements and labels.

    Returns:
        Fingerprint rows and corresponding scaffold identifiers.
    """
    # Represent each record by its largest fragment, preferring organic fragments.
    chooser = LargestFragmentChooser(preferOrganic=True)
    generator = rdFingerprintGenerator.GetMorganGenerator(radius=2, fpSize=1024)
    bits = []
    groups = []
    for index, value in smiles.items():
        molecule = Chem.MolFromSmiles(value)
        if molecule is None or molecule.GetNumAtoms() == 0:
            raise ValueError(f'Invalid structure at row {index}')
        parent = chooser.choose(molecule)
        bits.append(generator.GetFingerprintAsNumPy(parent))
        groups.append(MurckoScaffoldSmiles(mol=parent, includeChirality=False) or '<acyclic>')
    return np.stack(bits), np.asarray(groups)
