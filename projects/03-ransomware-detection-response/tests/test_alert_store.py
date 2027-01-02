import json
import sqlite3

import pytest

from app.storage.alert_store import AlertStore


@pytest.fixture
def alert_store(tmp_path):
    database_path = tmp_path / "data" / "test_alerts.db"
    return AlertStore(database_path)


@pytest.fixture
def sample_alert():
    return {
        "alert_id": "test-alert-001",
        "severity": "HIGH",
        "risk_score": 85,
        "pid": 1234,
        "risk_factors": ["SUSTAINED_HIGH_CPU", "RAPID_FILE_MODIFICATION"],
        "investigation_context": {
            "evidence": ["PROCESS_STARTED", "SUSTAINED_HIGH_CPU"]
        },
    }


def test_database_and_table_are_created(alert_store):
    assert alert_store.database_path.exists()

    with sqlite3.connect(alert_store.database_path) as connection:
        result = connection.execute(
            "SELECT name FROM sqlite_master "
            "WHERE type = 'table' AND name = 'alerts'"
        ).fetchone()

    assert result is not None


def test_save_and_retrieve_alert(alert_store, sample_alert):
    saved_alert = alert_store.save_alert(sample_alert)

    retrieved_alert = alert_store.get_alert("test-alert-001")

    assert retrieved_alert["alert_id"] == "test-alert-001"
    assert retrieved_alert["severity"] == "HIGH"
    assert retrieved_alert["risk_score"] == 85
    assert retrieved_alert["pid"] == 1234
    assert saved_alert["created_at"] == retrieved_alert["created_at"]


def test_nested_alert_data_is_preserved(alert_store, sample_alert):
    alert_store.save_alert(sample_alert)

    retrieved_alert = alert_store.get_alert("test-alert-001")

    assert retrieved_alert["risk_factors"] == sample_alert["risk_factors"]
    assert (
        retrieved_alert["investigation_context"]
        == sample_alert["investigation_context"]
    )


def test_duplicate_alert_id_is_rejected(alert_store, sample_alert):
    alert_store.save_alert(sample_alert)

    with pytest.raises(sqlite3.IntegrityError):
        alert_store.save_alert(sample_alert)


def test_recent_alerts_are_returned_newest_first(alert_store, sample_alert):
    first_alert = dict(sample_alert)
    second_alert = dict(sample_alert)

    first_alert["alert_id"] = "test-alert-001"
    second_alert["alert_id"] = "test-alert-002"

    alert_store.save_alert(first_alert)
    alert_store.save_alert(second_alert)

    recent_alerts = alert_store.get_recent_alerts()

    assert len(recent_alerts) == 2
    assert recent_alerts[0]["alert_id"] == "test-alert-002"
    assert recent_alerts[1]["alert_id"] == "test-alert-001"


def test_recent_alerts_respect_limit(alert_store, sample_alert):
    for index in range(3):
        alert = dict(sample_alert)
        alert["alert_id"] = f"test-alert-{index}"
        alert_store.save_alert(alert)

    recent_alerts = alert_store.get_recent_alerts(limit=2)

    assert len(recent_alerts) == 2


def test_missing_alert_returns_none(alert_store):
    assert alert_store.get_alert("missing-alert") is None


@pytest.mark.parametrize(
    "invalid_alert",
    [
        None,
        [],
        {},
        {"alert_id": "test-001"},
        {"alert_id": "", "severity": "HIGH", "risk_score": 50},
        {"alert_id": "test-001", "severity": "", "risk_score": 50},
        {"alert_id": "test-001", "severity": "HIGH", "risk_score": -1},
        {"alert_id": "test-001", "severity": "HIGH", "risk_score": 101},
        {"alert_id": "test-001", "severity": "HIGH", "risk_score": True},
        {"alert_id": "test-001", "severity": "HIGH", "risk_score": 50.5},
    ],
)
def test_invalid_alerts_are_rejected(alert_store, invalid_alert):
    if invalid_alert is None or isinstance(invalid_alert, list):
        with pytest.raises(TypeError):
            alert_store.save_alert(invalid_alert)
    else:
        with pytest.raises(ValueError):
            alert_store.save_alert(invalid_alert)


@pytest.mark.parametrize("invalid_limit", [0, -1, 1.5, True, "10"])
def test_invalid_recent_alert_limit_is_rejected(alert_store, invalid_limit):
    with pytest.raises(ValueError):
        alert_store.get_recent_alerts(limit=invalid_limit)


def test_alert_is_stored_as_valid_json(alert_store, sample_alert):
    alert_store.save_alert(sample_alert)

    with sqlite3.connect(alert_store.database_path) as connection:
        row = connection.execute(
            "SELECT alert_data FROM alerts WHERE alert_id = ?",
            ("test-alert-001",),
        ).fetchone()

    stored_data = json.loads(row[0])

    assert stored_data["alert_id"] == "test-alert-001"
    assert "created_at" in stored_data
