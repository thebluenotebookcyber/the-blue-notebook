
import pytest

from app.detectors.alert_enricher import AlertEnricher


@pytest.fixture
def risk_config():
    return {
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
    }


@pytest.fixture
def sample_alert():
    return {
        "event_type": "CORRELATED_SUSPICIOUS_ACTIVITY",
        "pid": 1234,
        "create_time": 50.0,
        "average_cpu_percent": 92.5,
        "unique_file_count": 45,
        "correlation_window_seconds": 15.0,
        "file_activity_attribution": "NOT_ATTRIBUTED_TO_PROCESS",
        "evidence": [
            "PROCESS_STARTED",
            "SUSTAINED_HIGH_CPU",
            "RAPID_FILE_MODIFICATION",
        ],
    }


def test_calculates_risk_score(risk_config, sample_alert):
    enricher = AlertEnricher(risk_config)

    result = enricher.enrich(sample_alert)

    assert result["risk_score"] == 70
    assert result["severity"] == "MEDIUM"


def test_assigns_high_severity(risk_config, sample_alert):
    enricher = AlertEnricher(risk_config)

    sample_alert["average_cpu_percent"] = 98.0
    sample_alert["unique_file_count"] = 120

    result = enricher.enrich(sample_alert)

    assert result["risk_score"] == 100
    assert result["severity"] == "HIGH"


def test_assigns_low_severity(risk_config, sample_alert):
    enricher = AlertEnricher(risk_config)

    sample_alert["average_cpu_percent"] = 82.0
    sample_alert["unique_file_count"] = 20

    risk_config["severity"]["low_minimum"] = 50
    risk_config["severity"]["medium_minimum"] = 70

    result = enricher.enrich(sample_alert)

    assert result["risk_score"] == 40
    assert result["severity"] == "LOW"


def test_process_start_does_not_add_risk_points(
    risk_config,
    sample_alert
):
    enricher = AlertEnricher(risk_config)

    result = enricher.enrich(sample_alert)

    assert result["risk_score"] == 70
    assert result["investigation_context"]["pid"] == 1234


def test_preserves_original_alert_fields(risk_config, sample_alert):
    enricher = AlertEnricher(risk_config)

    result = enricher.enrich(sample_alert)

    assert result["pid"] == sample_alert["pid"]
    assert result["evidence"] == sample_alert["evidence"]
    assert result["file_activity_attribution"] == (
        "NOT_ATTRIBUTED_TO_PROCESS"
    )


def test_generates_unique_alert_ids(risk_config, sample_alert):
    enricher = AlertEnricher(risk_config)

    first = enricher.enrich(sample_alert)
    second = enricher.enrich(sample_alert)

    assert first["alert_id"] != second["alert_id"]


def test_includes_investigation_recommendations(
    risk_config,
    sample_alert
):
    enricher = AlertEnricher(risk_config)

    result = enricher.enrich(sample_alert)

    assert len(result["investigation_recommendations"]) >= 4
    assert any(
        "attribution" in recommendation.lower()
        for recommendation in result["investigation_recommendations"]
    )


@pytest.mark.parametrize(
    "invalid_cpu",
    [-1, float("nan"), float("inf"), None, True, "95"],
)
def test_rejects_invalid_cpu_values(
    risk_config,
    sample_alert,
    invalid_cpu
):
    enricher = AlertEnricher(risk_config)
    sample_alert["average_cpu_percent"] = invalid_cpu

    with pytest.raises(ValueError):
        enricher.enrich(sample_alert)


@pytest.mark.parametrize(
    "invalid_file_count",
    [-1, 2.5, None, True, "20"],
)
def test_rejects_invalid_file_counts(
    risk_config,
    sample_alert,
    invalid_file_count
):
    enricher = AlertEnricher(risk_config)
    sample_alert["unique_file_count"] = invalid_file_count

    with pytest.raises(ValueError):
        enricher.enrich(sample_alert)


def test_rejects_invalid_alert(risk_config):
    enricher = AlertEnricher(risk_config)

    with pytest.raises(ValueError):
        enricher.enrich(None)
