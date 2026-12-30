
from app.monitoring.process_tracker import ProcessTracker


def test_first_snapshot_establishes_baseline():
    tracker = ProcessTracker()

    processes = [
        {"pid": 100, "create_time": 1000.0, "name": "explorer.exe"},
    ]

    events = tracker.update(processes)

    assert events == []


def test_detects_new_process():
    tracker = ProcessTracker()

    first_snapshot = [
        {"pid": 100, "create_time": 1000.0, "name": "explorer.exe"},
    ]

    second_snapshot = [
        {"pid": 100, "create_time": 1000.0, "name": "explorer.exe"},
        {"pid": 200, "create_time": 2000.0, "name": "python.exe"},
    ]

    tracker.update(first_snapshot)
    events = tracker.update(second_snapshot)

    assert len(events) == 1
    assert events[0]["event_type"] == "PROCESS_STARTED"
    assert events[0]["process"]["pid"] == 200


def test_detects_missing_process():
    tracker = ProcessTracker()

    first_snapshot = [
        {"pid": 100, "create_time": 1000.0, "name": "explorer.exe"},
        {"pid": 200, "create_time": 2000.0, "name": "python.exe"},
    ]

    second_snapshot = [
        {"pid": 100, "create_time": 1000.0, "name": "explorer.exe"},
    ]

    tracker.update(first_snapshot)
    events = tracker.update(second_snapshot)

    assert len(events) == 1
    assert events[0]["event_type"] == "PROCESS_MISSING"
    assert events[0]["process"]["pid"] == 200


def test_detects_pid_reuse():
    tracker = ProcessTracker()

    first_snapshot = [
        {"pid": 500, "create_time": 1000.0, "name": "old.exe"},
    ]

    second_snapshot = [
        {"pid": 500, "create_time": 2000.0, "name": "new.exe"},
    ]

    tracker.update(first_snapshot)
    events = tracker.update(second_snapshot)

    assert len(events) == 2

    event_types = {event["event_type"] for event in events}

    assert event_types == {
        "PROCESS_STARTED",
        "PROCESS_MISSING",
    }

def test_unchanged_snapshot_generates_no_events():
    tracker = ProcessTracker()

    snapshot = [
        {"pid": 100, "create_time": 1000.0, "name": "explorer.exe"},
        {"pid": 200, "create_time": 2000.0, "name": "python.exe"},
    ]

    tracker.update(snapshot)
    events = tracker.update(snapshot)

    assert events == []


def test_detects_multiple_process_changes():
    tracker = ProcessTracker()

    first_snapshot = [
        {"pid": 100, "create_time": 1000.0, "name": "explorer.exe"},
        {"pid": 200, "create_time": 2000.0, "name": "old.exe"},
    ]

    second_snapshot = [
        {"pid": 100, "create_time": 1000.0, "name": "explorer.exe"},
        {"pid": 300, "create_time": 3000.0, "name": "new1.exe"},
        {"pid": 400, "create_time": 4000.0, "name": "new2.exe"},
    ]

    tracker.update(first_snapshot)
    events = tracker.update(second_snapshot)

    started = [
        event for event in events
        if event["event_type"] == "PROCESS_STARTED"
    ]

    missing = [
        event for event in events
        if event["event_type"] == "PROCESS_MISSING"
    ]

    assert len(started) == 2
    assert len(missing) == 1
    assert missing[0]["process"]["pid"] == 200

def test_incomplete_snapshot_does_not_update_baseline():
    tracker = ProcessTracker()

    first_snapshot = [
        {"pid": 100, "create_time": 1000.0, "name": "explorer.exe"},
    ]

    incomplete_snapshot = []

    tracker.update(first_snapshot)

    events = tracker.update(
        incomplete_snapshot,
        is_complete=False,
    )

    assert events == []
    assert len(tracker.previous_processes) == 1


def test_tracker_resumes_after_incomplete_snapshot():
    tracker = ProcessTracker()

    first_snapshot = [
        {"pid": 100, "create_time": 1000.0, "name": "explorer.exe"},
    ]

    incomplete_snapshot = []

    recovered_snapshot = [
        {"pid": 100, "create_time": 1000.0, "name": "explorer.exe"},
        {"pid": 200, "create_time": 2000.0, "name": "python.exe"},
    ]

    tracker.update(first_snapshot)

    tracker.update(incomplete_snapshot, is_complete=False)

    events = tracker.update(recovered_snapshot)

    assert len(events) == 1
    assert events[0]["event_type"] == "PROCESS_STARTED"
    assert events[0]["process"]["pid"] == 200
