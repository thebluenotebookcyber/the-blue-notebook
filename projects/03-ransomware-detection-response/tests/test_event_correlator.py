
from app.detectors.event_correlator import EventCorrelator


def test_correlates_process_cpu_and_file_activity():
    correlator = EventCorrelator(time_window_seconds=15)

    process_event = {
        "event_type": "PROCESS_STARTED",
        "timestamp": 100.0,
        "process": {
            "pid": 1234,
            "create_time": 50.0,
        },
    }

    cpu_event = {
        "event_type": "SUSTAINED_HIGH_CPU",
        "timestamp": 105.0,
        "pid": 1234,
        "create_time": 50.0,
        "average_cpu_percent": 92.5,
    }

    file_event = {
        "event_type": "RAPID_FILE_MODIFICATION",
        "timestamp": 110.0,
        "unique_file_count": 25,
    }

    assert correlator.add_event(process_event) == []
    assert correlator.add_event(cpu_event) == []

    alerts = correlator.add_event(file_event)

    assert len(alerts) == 1
    assert alerts[0]["event_type"] == (
        "CORRELATED_SUSPICIOUS_ACTIVITY"
    )
    assert alerts[0]["pid"] == 1234
    assert alerts[0]["create_time"] == 50.0
    assert alerts[0]["average_cpu_percent"] == 92.5
    assert alerts[0]["unique_file_count"] == 25
    assert alerts[0]["file_activity_attribution"] == (
        "NOT_ATTRIBUTED_TO_PROCESS"
    )

def test_does_not_correlate_different_processes():
    correlator = EventCorrelator(time_window_seconds=15)

    process_event = {
        "event_type": "PROCESS_STARTED",
        "timestamp": 100.0,
        "process": {
            "pid": 1234,
            "create_time": 50.0,
        },
    }

    cpu_event = {
        "event_type": "SUSTAINED_HIGH_CPU",
        "timestamp": 105.0,
        "pid": 5678,
        "create_time": 60.0,
        "average_cpu_percent": 95.0,
    }

    file_event = {
        "event_type": "RAPID_FILE_MODIFICATION",
        "timestamp": 110.0,
        "unique_file_count": 30,
    }

    correlator.add_event(process_event)
    correlator.add_event(cpu_event)

    alerts = correlator.add_event(file_event)

    assert alerts == []

def test_does_not_correlate_events_outside_time_window():
    correlator = EventCorrelator(time_window_seconds=15)

    process_event = {
        "event_type": "PROCESS_STARTED",
        "timestamp": 100.0,
        "process": {
            "pid": 1234,
            "create_time": 50.0,
        },
    }

    cpu_event = {
        "event_type": "SUSTAINED_HIGH_CPU",
        "timestamp": 105.0,
        "pid": 1234,
        "create_time": 50.0,
        "average_cpu_percent": 92.5,
    }

    file_event = {
        "event_type": "RAPID_FILE_MODIFICATION",
        "timestamp": 116.0,
        "unique_file_count": 25,
    }

    correlator.add_event(process_event)
    correlator.add_event(cpu_event)

    alerts = correlator.add_event(file_event)

    assert alerts == []

def test_correlates_events_arriving_out_of_order():
    correlator = EventCorrelator(time_window_seconds=15)

    file_event = {
        "event_type": "RAPID_FILE_MODIFICATION",
        "timestamp": 110.0,
        "unique_file_count": 25,
    }

    cpu_event = {
        "event_type": "SUSTAINED_HIGH_CPU",
        "timestamp": 105.0,
        "pid": 1234,
        "create_time": 50.0,
        "average_cpu_percent": 92.5,
    }

    process_event = {
        "event_type": "PROCESS_STARTED",
        "timestamp": 100.0,
        "process": {
            "pid": 1234,
            "create_time": 50.0,
        },
    }

    correlator.add_event(file_event)
    correlator.add_event(cpu_event)

    alerts = correlator.add_event(process_event)

    assert len(alerts) == 1
    assert alerts[0]["event_type"] == (
        "CORRELATED_SUSPICIOUS_ACTIVITY"
    )
    assert alerts[0]["pid"] == 1234

def test_does_not_emit_duplicate_correlation_alerts():
    correlator = EventCorrelator(time_window_seconds=15)

    correlator.add_event({
        "event_type": "PROCESS_STARTED",
        "timestamp": 100.0,
        "process": {
            "pid": 1234,
            "create_time": 50.0,
        },
    })

    correlator.add_event({
        "event_type": "SUSTAINED_HIGH_CPU",
        "timestamp": 105.0,
        "pid": 1234,
        "create_time": 50.0,
        "average_cpu_percent": 92.5,
    })

    first_alerts = correlator.add_event({
        "event_type": "RAPID_FILE_MODIFICATION",
        "timestamp": 110.0,
        "unique_file_count": 25,
    })

    second_alerts = correlator.add_event({
        "event_type": "RAPID_FILE_MODIFICATION",
        "timestamp": 111.0,
        "unique_file_count": 28,
    })

    assert len(first_alerts) == 1
    assert second_alerts == []

def test_rejects_invalid_or_malformed_events():
    correlator = EventCorrelator(time_window_seconds=15)

    invalid_events = [
        None,
        "invalid event",
        {},
        {
            "event_type": "UNKNOWN_EVENT",
            "timestamp": 100.0,
        },
        {
            "event_type": "PROCESS_STARTED",
            "timestamp": 100.0,
            "process": None,
        },
        {
            "event_type": "SUSTAINED_HIGH_CPU",
            "timestamp": float("nan"),
            "pid": 1234,
            "create_time": 50.0,
        },
        {
            "event_type": "SUSTAINED_HIGH_CPU",
            "timestamp": 100.0,
            "pid": True,
            "create_time": 50.0,
        },
        {
            "event_type": "RAPID_FILE_MODIFICATION",
            "timestamp": 100.0,
            "unique_file_count": -1,
        },
    ]

    for event in invalid_events:
        assert correlator.add_event(event) == []

    assert correlator.recent_events == []

def test_allows_new_cpu_episode_for_same_process():
    correlator = EventCorrelator(time_window_seconds=15)

    correlator.add_event({
        "event_type": "PROCESS_STARTED",
        "timestamp": 100.0,
        "process": {
            "pid": 1234,
            "create_time": 50.0,
        },
    })

    first_alerts = correlator.add_event({
        "event_type": "SUSTAINED_HIGH_CPU",
        "timestamp": 105.0,
        "pid": 1234,
        "create_time": 50.0,
        "average_cpu_percent": 92.5,
    })

    # The first file event completes the first correlation.
    first_alerts = correlator.add_event({
        "event_type": "RAPID_FILE_MODIFICATION",
        "timestamp": 110.0,
        "unique_file_count": 25,
    })

    # A new CPU episode occurs for the same process.
    second_cpu_alerts = correlator.add_event({
        "event_type": "SUSTAINED_HIGH_CPU",
        "timestamp": 112.0,
        "pid": 1234,
        "create_time": 50.0,
        "average_cpu_percent": 94.0,
    })

    assert len(first_alerts) == 1
    assert len(second_cpu_alerts) == 1
    assert second_cpu_alerts[0]["pid"] == 1234

import pytest


@pytest.mark.parametrize(
    "invalid_window",
    [
        0,
        -5,
        True,
        float("nan"),
        float("inf"),
        None,
        "15",
    ],
)
def test_rejects_invalid_correlation_windows(invalid_window):
    with pytest.raises(ValueError):
        EventCorrelator(time_window_seconds=invalid_window)
def test_multiple_buffered_file_events_create_one_correlation_alert():
    correlator = EventCorrelator(time_window_seconds=15)

    # File activity arrives before the process and CPU events.
    correlator.add_event({
        "event_type": "RAPID_FILE_MODIFICATION",
        "timestamp": 110.0,
        "unique_file_count": 25,
    })

    correlator.add_event({
        "event_type": "RAPID_FILE_MODIFICATION",
        "timestamp": 111.0,
        "unique_file_count": 28,
    })

    # The process and CPU events arrive afterwards.
    correlator.add_event({
        "event_type": "PROCESS_STARTED",
        "timestamp": 100.0,
        "process": {
            "pid": 1234,
            "create_time": 50.0,
        },
    })

    alerts = correlator.add_event({
        "event_type": "SUSTAINED_HIGH_CPU",
        "timestamp": 105.0,
        "pid": 1234,
        "create_time": 50.0,
        "average_cpu_percent": 92.5,
    })

    assert len(alerts) == 1
    assert alerts[0]["event_type"] == (
        "CORRELATED_SUSPICIOUS_ACTIVITY"
    )
    assert alerts[0]["pid"] == 1234