"""Vector similarity helpers for semantic search."""

import numpy as np


def cosine_similarity(a, b) -> float:
    """Return the cosine similarity of two 1-D vectors, between -1 and 1.
    """

    a = np.asarray(a, dtype=float)
    b = np.asarray(b, dtype=float)

    if a.shape != b.shape:
        raise ValueError(f"vectors must have same shape, got {a.shape} and {b.shape}")

    norm_a = np.linalg.norm(a)
    norm_b = np.linalg.norm(b)

    if norm_a == 0 or norm_b == 0:
        raise ValueError("zero vector has no direction, so can't compute cosine similarity")

    return float((a @ b)/(norm_a * norm_b))
