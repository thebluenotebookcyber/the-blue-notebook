import math
from collections import Counter
from pathlib import Path


def calculate_entropy(data: bytes) -> float:
    """Calculate Shannon entropy of byte data."""

    if not data:
        return 0.0

    total_bytes = len(data)
    byte_counts = Counter(data)

    entropy = 0.0

    for count in byte_counts.values():
        probability = count / total_bytes
        entropy -= probability * math.log2(probability)

    return entropy


def calculate_file_entropy(
    file_path: str | Path,
    sample_size: int = 65536
) -> float:
    """Calculate entropy using the first sample of a file."""

    if sample_size <= 0:
        raise ValueError("Sample size must be greater than zero.")

    path = Path(file_path)

    with path.open("rb") as file:
        data = file.read(sample_size)

    return calculate_entropy(data)
