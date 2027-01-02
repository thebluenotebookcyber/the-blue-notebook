
from math import isfinite
from pathlib import Path

import yaml


PROJECT_ROOT = Path(__file__).resolve().parents[2]
CONFIG_FILE = PROJECT_ROOT / "config.yaml"


def _is_valid_number(value):
    """Check whether a value is a finite number, excluding booleans."""

    return (
        isinstance(value, (int, float))
        and not isinstance(value, bool)
        and isfinite(value)
    )


def _validate_config(config):
    """Validate required application configuration and its values."""

    required_sections = [
        "app",
        "monitoring",
        "entropy",
        "detection",
        "correlation",
        "risk_scoring",
    ]

    for section in required_sections:
        if not isinstance(config.get(section), dict):
            raise ValueError(
                f"Missing or invalid configuration section: {section}"
            )

    # Application settings
    app = config["app"]

    if not isinstance(app.get("name"), str) or not app["name"].strip():
        raise ValueError("Application name must be a non-empty string.")

    if not isinstance(app.get("simulation_mode"), bool):
        raise ValueError("simulation_mode must be a boolean.")

    # Monitoring settings
    watch_paths = config["monitoring"].get("watch_paths")

    if (
        not isinstance(watch_paths, list)
        or not watch_paths
        or any(
            not isinstance(path, str) or not path.strip()
            for path in watch_paths
        )
    ):
        raise ValueError("watch_paths must be a non-empty list of paths.")

    # Entropy settings
    entropy = config["entropy"]

    sample_size = entropy.get("sample_size")

    if (
        not isinstance(sample_size, int)
        or isinstance(sample_size, bool)
        or sample_size <= 0
    ):
        raise ValueError("sample_size must be a positive integer.")

    entropy_threshold = entropy.get("high_entropy_threshold")

    if (
        not _is_valid_number(entropy_threshold)
        or not 0 <= entropy_threshold <= 8
    ):
        raise ValueError(
            "high_entropy_threshold must be between 0 and 8."
        )

    # Detection and correlation settings
    detection = config["detection"]
    correlation = config["correlation"]

    for section_name, section in (
        ("detection", detection),
        ("correlation", correlation),
    ):
        value = section.get("time_window_seconds")

        if not _is_valid_number(value) or value <= 0:
            raise ValueError(
                f"{section_name}.time_window_seconds must be positive."
            )

    modified_threshold = detection.get("modified_files_threshold")

    if (
        not isinstance(modified_threshold, int)
        or isinstance(modified_threshold, bool)
        or modified_threshold <= 0
    ):
        raise ValueError(
            "modified_files_threshold must be a positive integer."
        )

    # Risk scoring settings
    risk_scoring = config["risk_scoring"]

    for section_name in ("cpu", "file_activity", "severity"):
        if not isinstance(risk_scoring.get(section_name), dict):
            raise ValueError(
                f"Missing or invalid risk scoring section: {section_name}"
            )

    maximum_points = {}

    for section_name in ("cpu", "file_activity"):
        rules = risk_scoring[section_name]

        thresholds = []
        points_by_level = []

        for level in ("moderate", "high", "critical"):
            threshold_key = f"{level}_threshold"
            points_key = f"{level}_points"

            threshold = rules.get(threshold_key)
            points = rules.get(points_key)

            if not _is_valid_number(threshold) or threshold < 0:
                raise ValueError(
                    f"{section_name}.{threshold_key} must be "
                    "a non-negative finite number."
                )

            if (
                not isinstance(points, int)
                or isinstance(points, bool)
                or points < 0
            ):
                raise ValueError(
                    f"{section_name}.{points_key} must be a "
                    "non-negative integer."
                )

            thresholds.append(threshold)
            points_by_level.append(points)

        if not thresholds[0] < thresholds[1] < thresholds[2]:
            raise ValueError(
                f"{section_name} thresholds must increase from "
                "moderate to critical."
            )

        if section_name == "cpu" and any(
            threshold > 100 for threshold in thresholds
        ):
            raise ValueError("CPU thresholds must not exceed 100.")

        if not (
            points_by_level[0]
            <= points_by_level[1]
            <= points_by_level[2]
        ):
            raise ValueError(
                f"{section_name} risk points must not decrease "
                "from moderate to critical."
            )

        maximum_points[section_name] = max(points_by_level)

    maximum_risk_score = (
        maximum_points["cpu"] + maximum_points["file_activity"]
    )

    if maximum_risk_score > 100:
        raise ValueError(
            "Combined maximum risk points must not exceed 100."
        )

    # Severity settings
    severity = risk_scoring["severity"]

    severity_values = [
        severity.get("low_minimum"),
        severity.get("medium_minimum"),
        severity.get("high_minimum"),
    ]

    if any(
        not _is_valid_number(value) or not 0 <= value <= 100
        for value in severity_values
    ):
        raise ValueError(
            "Severity thresholds must be between 0 and 100."
        )

    if not (
        severity_values[0]
        < severity_values[1]
        < severity_values[2]
    ):
        raise ValueError(
            "Severity thresholds must increase from low to high."
        )

    # Optional alert persistence settings
    persistence = config.get("alert_persistence")

    if persistence is not None:
        if not isinstance(persistence, dict):
            raise ValueError("alert_persistence must be a dictionary.")

        enabled = persistence.get("enabled", False)

        if not isinstance(enabled, bool):
            raise ValueError("alert_persistence.enabled must be a boolean.")

        if enabled:
            database_path = persistence.get("database_path")

            if (
                not isinstance(database_path, str)
                or not database_path.strip()
            ):
                raise ValueError(
                    "An enabled alert persistence setting requires "
                    "a valid database_path."
                )


def load_config():
    """Load and validate application settings from config.yaml."""

    if not CONFIG_FILE.exists():
        raise FileNotFoundError(
            f"Configuration file not found: {CONFIG_FILE}"
        )

    with CONFIG_FILE.open("r", encoding="utf-8") as file:
        config = yaml.safe_load(file)

    if not isinstance(config, dict):
        raise ValueError("Configuration file is empty or invalid.")

    _validate_config(config)

    return config
