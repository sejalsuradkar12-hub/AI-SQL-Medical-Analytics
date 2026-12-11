"""Simple uncertainty-sampling utilities for active learning."""
import math
from typing import Sequence

def uncertainty_score(probabilities: Sequence[float]) -> float:
    """Return normalized predictive entropy in [0, 1] for >=2 classes."""
    if len(probabilities) < 2:
        raise ValueError("At least two class probabilities are required.")
    if any(p < 0 or p > 1 for p in probabilities):
        raise ValueError("Probabilities must be between 0 and 1.")
    total = sum(probabilities)
    if not math.isclose(total, 1.0, rel_tol=1e-4, abs_tol=1e-4):
        raise ValueError("Probabilities must sum to 1.")
    entropy = -sum(p * math.log(p) for p in probabilities if p > 0)
    return entropy / math.log(len(probabilities))

def select_for_annotation(records, limit=10):
    """Return highest-uncertainty records first."""
    return sorted(records, key=lambda item: item["uncertainty"], reverse=True)[:limit]
