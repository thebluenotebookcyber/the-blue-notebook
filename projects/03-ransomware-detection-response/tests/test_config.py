
from copy import deepcopy

import pytest
import yaml

from app.core import config


@pytest.fixture
def valid_config():
    return {
        "app": {
            "name": "RDRS",
            "simulation_mode": True,
        },
        "monitoring": {
            "watch_paths": ["monitored_files"],
        },
        "entropy": {
            "sample_size": 65536,
            "high_entropy_threshold": 7.2,
        },
        "detection": {
            "time_window_seconds": 60,
            "modified_files_threshold": 20,
        },
        "correlation": {
            "time_window_seconds": 15,
        },
        "risk_scoring": {
            "cpu": {
                "moderate_threshold": 80,
                "high_threshold": 90,
                "critical_threshold": 95,
                "moderate_points": 20,
                "high_points": 35,
                "critical_points": 50,
            },
            "file_activity": {
                "moderate_threshold": 20,
                "high_threshold": 40,
                "critical_threshold": 100,
                "moderate_points": 20,
                "high_points": 35,
                "critical_points": 50,
            },
            "severity": {
                "low_minimum": 40,
                "medium_minimum": 60,
                "high_minimum": 80,
            },
        },
        "alert_persistence": {
            "enabled": True,
            "database_path": "data/rdrs_alerts.db",
        },
    }


# Configuration loading tests

def test_load_config_returns_dictionary():
    config_data = config.load_config()

    assert isinstance(config_data, dict)
    assert "app" in config_data
    assert "monitoring" in config_data
    assert "entropy" in config_data


def test_load_config_missing_file(monkeypatch, tmp_path):
    missing_file = tmp_path / "missing.yaml"

    monkeypatch.setattr(config, "CONFIG_FILE", missing_file)

    with pytest.raises(FileNotFoundError):
        config.load_config()


def test_load_config_empty_file(monkeypatch, tmp_path):
    empty_file = tmp_path / "empty.yaml"
    empty_file.write_text("", encoding="utf-8")

    monkeypatch.setattr(config, "CONFIG_FILE", empty_file)

    with pytest.raises(ValueError, match="empty or invalid"):
        config.load_config()


def test_load_config_invalid_yaml(monkeypatch, tmp_path):
    invalid_file = tmp_path / "invalid.yaml"
    invalid_file.write_text("app: [invalid yaml", encoding="utf-8")

    monkeypatch.setattr(config, "CONFIG_FILE", invalid_file)

    with pytest.raises(yaml.YAMLError):
        config.load_config()


def test_load_config_rejects_list_root(monkeypatch, tmp_path):
    invalid_file = tmp_path / "list.yaml"
    invalid_file.write_text("- item1\n- item2", encoding="utf-8")

    monkeypatch.setattr(config, "CONFIG_FILE", invalid_file)

    with pytest.raises(ValueError, match="empty or invalid"):
        config.load_config()


# Configuration validation tests

def test_validate_config_accepts_valid_configuration(valid_config):
    config._validate_config(valid_config)


def test_validate_config_rejects_missing_section(valid_config):
    del valid_config["monitoring"]

    with pytest.raises(ValueError, match="monitoring"):
        config._validate_config(valid_config)


@pytest.mark.parametrize(
    "section,key,value",
    [
        ("app", "name", ""),
        ("app", "name", None),
        ("app", "simulation_mode", "true"),
        ("monitoring", "watch_paths", []),
        ("monitoring", "watch_paths", [""]),
        ("entropy", "sample_size", 0),
        ("entropy", "sample_size", True),
        ("entropy", "high_entropy_threshold", 8.1),
        ("entropy", "high_entropy_threshold", float("nan")),
        ("detection", "time_window_seconds", 0),
        ("detection", "modified_files_threshold", -1),
        ("correlation", "time_window_seconds", -5),
        ("alert_persistence", "enabled", "yes"),
        ("alert_persistence", "database_path", ""),
    ],
)
def test_validate_config_rejects_invalid_values(
    valid_config,
    section,
    key,
    value,
):
    invalid_config = deepcopy(valid_config)
    invalid_config[section][key] = value

    with pytest.raises(ValueError):
        config._validate_config(invalid_config)


@pytest.mark.parametrize(
    "section,values",
    [
        ("cpu", [90, 80, 95]),
        ("cpu", [80, 95, 90]),
        ("file_activity", [40, 20, 100]),
        ("file_activity", [20, 100, 40]),
    ],
)
def test_validate_config_rejects_unordered_risk_thresholds(
    valid_config,
    section,
    values,
):
    invalid_config = deepcopy(valid_config)

    rules = invalid_config["risk_scoring"][section]
    rules["moderate_threshold"] = values[0]
    rules["high_threshold"] = values[1]
    rules["critical_threshold"] = values[2]

    with pytest.raises(ValueError, match="thresholds must increase"):
        config._validate_config(invalid_config)


def test_validate_config_rejects_cpu_threshold_above_100(valid_config):
    valid_config["risk_scoring"]["cpu"]["critical_threshold"] = 101

    with pytest.raises(ValueError, match="CPU thresholds"):
        config._validate_config(valid_config)


def test_validate_config_rejects_negative_risk_points(valid_config):
    valid_config["risk_scoring"]["cpu"]["moderate_points"] = -5

    with pytest.raises(ValueError, match="non-negative integer"):
        config._validate_config(valid_config)


def test_validate_config_rejects_boolean_risk_points(valid_config):
    valid_config["risk_scoring"]["cpu"]["moderate_points"] = True

    with pytest.raises(ValueError, match="non-negative integer"):
        config._validate_config(valid_config)


def test_validate_config_rejects_maximum_risk_above_100(valid_config):
    valid_config["risk_scoring"]["cpu"]["critical_points"] = 60

    with pytest.raises(ValueError, match="must not exceed 100"):
        config._validate_config(valid_config)


def test_validate_config_rejects_unordered_severity_thresholds(
    valid_config,
):
    valid_config["risk_scoring"]["severity"]["medium_minimum"] = 30

    with pytest.raises(ValueError, match="Severity thresholds"):
        config._validate_config(valid_config)


def test_validate_config_rejects_severity_above_100(valid_config):
    valid_config["risk_scoring"]["severity"]["high_minimum"] = 101

    with pytest.raises(ValueError, match="Severity thresholds"):
        config._validate_config(valid_config)


def test_validate_config_rejects_missing_risk_section(valid_config):
    del valid_config["risk_scoring"]["cpu"]

    with pytest.raises(ValueError, match="cpu"):
        config._validate_config(valid_config)


def test_validate_config_rejects_enabled_persistence_without_path(
    valid_config,
):
    del valid_config["alert_persistence"]["database_path"]

    with pytest.raises(ValueError, match="database_path"):
        config._validate_config(valid_config)


def test_validate_config_accepts_disabled_persistence(valid_config):
    valid_config["alert_persistence"] = {
        "enabled": False,
    }

    config._validate_config(valid_config)
