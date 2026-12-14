"""Evaluate classifiers without choosing models or parameters on the test set."""

import numpy as np
from sklearn.dummy import DummyClassifier
from sklearn.ensemble import RandomForestClassifier, VotingClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score, average_precision_score, balanced_accuracy_score, confusion_matrix, f1_score,
    matthews_corrcoef, precision_score, recall_score, roc_auc_score,
)
from sklearn.model_selection import GridSearchCV, StratifiedGroupKFold
from sklearn.neighbors import KNeighborsClassifier
from sklearn.tree import DecisionTreeClassifier

SEED = 56


def folds(labels: np.ndarray, groups: np.ndarray, count: int) -> list:
    """
    Construct reproducible folds with disjoint scaffolds and both classes.

    Args:
        labels: Binary target vector.
        groups: Scaffold identities aligned to the labels.
        count: Required number of folds.

    Returns:
        Pairs of training and validation indices.
    """
    # Reject degenerate partitions before computing discrimination metrics.
    splitter = StratifiedGroupKFold(n_splits=count, shuffle=True, random_state=SEED)
    splits = list(splitter.split(labels, labels, groups))
    for train, valid in splits:
        if np.unique(labels[train]).size != 2 or np.unique(labels[valid]).size != 2:
            raise ValueError('Every scaffold partition needs both classes')
    return splits


def candidates() -> dict:
    """
    Define comparison models and small training-only parameter grids.

    Returns:
        Classifiers and their grid search settings.
    """
    # Use fixed seeds for all randomized components, including the voting ensemble.
    logistic = LogisticRegression(solver='liblinear', max_iter=1000, random_state=SEED)
    tree = DecisionTreeClassifier(random_state=SEED)
    forest = RandomForestClassifier(n_estimators=150, random_state=SEED)
    neighbors = KNeighborsClassifier(weights='distance', metric='jaccard', algorithm='brute')
    ensemble = VotingClassifier([('lr', logistic), ('forest', forest), ('tree', tree)], voting='soft')
    return {
        'Logistic regression': (logistic, {'C': [0.1, 1.0]}),
        'Decision tree': (tree, {'min_samples_leaf': [2, 10]}),
        'Random forest': (forest, {'min_samples_leaf': [1, 4]}),
        'KNN': (neighbors, {'n_neighbors': [5, 15, 31]}),
        'Soft voting': (ensemble, {}),
    }


def measure(labels: np.ndarray, probabilities: np.ndarray) -> dict:
    """
    Compute thresholded errors and ranking metrics for one held-out sample.

    Args:
        labels: Observed binary labels.
        probabilities: Positive-class probabilities.

    Returns:
        Metrics with confusion counts in negative, positive order.
    """
    # Use a fixed cutoff and report the precision of an empty selection as zero.
    predicted = probabilities > 0.5
    return {
        'confusion': confusion_matrix(labels, predicted, labels=[0, 1]).tolist(),
        'precision': float(precision_score(labels, predicted, zero_division=0)),
        'recall': float(recall_score(labels, predicted)),
        'f1': float(f1_score(labels, predicted)),
        'accuracy': float(accuracy_score(labels, predicted)),
        'balanced_accuracy': float(balanced_accuracy_score(labels, predicted)),
        'mcc': float(matthews_corrcoef(labels, predicted)),
        'roc_auc': float(roc_auc_score(labels, probabilities)),
        'average_precision': float(average_precision_score(labels, probabilities)),
    }


def evaluate(features: np.ndarray, labels: np.ndarray, groups: np.ndarray, flags: np.ndarray) -> dict:
    """
    Select by average precision in training folds, then score a reserved scaffold fold.

    Args:
        features: Binary fingerprints.
        labels: Source class labels.
        groups: Scaffold identifier per record.
        flags: Source uncertainty indicator for descriptive subgroup checks.

    Returns:
        Partition sizes, comparisons and an uncertainty breakdown.
    """
    # Retain the first outer fold for the final comparison only.
    train, test = folds(labels, groups, 5)[0]
    inner = folds(labels[train], groups[train], 3)
    x = features.astype(bool)
    searches = {}
    for name, (model, grid) in candidates().items():
        search = GridSearchCV(model, grid, scoring='average_precision', cv=inner, error_score='raise')
        searches[name] = search.fit(x[train], labels[train])
    selected = max(searches, key=lambda name: searches[name].best_score_)

    # Compare every model on the same rows after freezing the winner.
    baseline = DummyClassifier(strategy='prior').fit(x[train], labels[train])
    scores = {'Prior': measure(labels[test], baseline.predict_proba(x[test])[:, 1])}
    for name, search in searches.items():
        scores[name] = measure(labels[test], search.predict_proba(x[test])[:, 1])
        scores[name]['validation_ap'] = float(search.best_score_)
        scores[name]['parameters'] = search.best_params_

    # Keep all rows in the main result and separately describe the recorded uncertainty flag.
    probabilities = searches[selected].predict_proba(x[test])[:, 1]
    subgroups = {}
    for flag in (0, 1):
        mask = flags[test] == flag
        subset = labels[test][mask]
        subgroups[str(flag)] = {
            'rows': int(mask.sum()), 'positive': int(subset.sum()),
            'metrics': measure(subset, probabilities[mask]) if np.unique(subset).size == 2 else None,
        }
    return {
        'train_rows': len(train), 'test_rows': len(test), 'test_positive': int(labels[test].sum()),
        'train_scaffolds': len(set(groups[train])), 'test_scaffolds': len(set(groups[test])),
        'selected': selected, 'models': scores, 'by_flag': subgroups,
    }
