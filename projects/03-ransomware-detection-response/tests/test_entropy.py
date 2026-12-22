import pytest

from app.core.entropy import calculate_entropy, calculate_file_entropy


def test_empty_data_entropy():
    assert calculate_entropy(b"") == 0.0


def test_repeated_data_entropy():
    data = b"A" * 10000

    assert calculate_entropy(data) == 0.0


def test_random_data_has_high_entropy():
    data = bytes(range(256)) * 40

    entropy = calculate_entropy(data)

    assert entropy > 7.9


def test_normal_text_has_lower_entropy():
    data = b"The Blue Notebook - Learn, Understand, Practice. " * 100

    entropy = calculate_entropy(data)

    assert entropy < 7.0


def test_file_entropy(tmp_path):
    test_file = tmp_path / "sample.txt"
    test_file.write_text("The Blue Notebook " * 100)

    entropy = calculate_file_entropy(test_file)

    assert 0.0 < entropy < 7.0


def test_invalid_sample_size(tmp_path):
    test_file = tmp_path / "sample.txt"
    test_file.write_text("Test data")

    with pytest.raises(ValueError):
        calculate_file_entropy(test_file, sample_size=0)
