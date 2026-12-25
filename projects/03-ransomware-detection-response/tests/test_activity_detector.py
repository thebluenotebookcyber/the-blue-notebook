from app.detectors.activity_detector import ActivityDetector


def test_event_count_increases():
    detector = ActivityDetector(60, 3)

    result = detector.record_modification("file1.txt")

    assert result["event_count"] == 1
    assert result["unique_file_count"] == 1
    assert result["suspicious"] is False
    assert result["alert_triggered"] is False


def test_threshold_triggers_suspicious_activity():
    detector = ActivityDetector(60, 3)

    detector.record_modification("file1.txt")
    detector.record_modification("file2.txt")
    result = detector.record_modification("file3.txt")

    assert result["unique_file_count"] == 3
    assert result["suspicious"] is True
    assert result["alert_triggered"] is True


def test_old_events_expire(monkeypatch):
    current_time = [100.0]

    monkeypatch.setattr(
        "app.detectors.activity_detector.time.monotonic",
        lambda: current_time[0]
    )

    detector = ActivityDetector(2, 2)
    detector.record_modification("file1.txt")

    current_time[0] = 103.0
    result = detector.record_modification("file2.txt")

    assert result["unique_file_count"] == 1
    assert result["suspicious"] is False


def test_threshold_is_not_triggered_below_limit():
    detector = ActivityDetector(60, 5)

    detector.record_modification("file1.txt")
    detector.record_modification("file2.txt")
    result = detector.record_modification("file3.txt")

    assert result["unique_file_count"] == 3
    assert result["suspicious"] is False


def test_repeated_modification_does_not_increase_unique_count():
    detector = ActivityDetector(60, 3)

    detector.record_modification("file1.txt")
    detector.record_modification("file2.txt")
    result = detector.record_modification("file1.txt")

    assert result["event_count"] == 3
    assert result["unique_file_count"] == 2
    assert result["suspicious"] is False
    assert result["alert_triggered"] is False


def test_alert_triggers_only_once_per_burst():
    detector = ActivityDetector(60, 2)

    detector.record_modification("file1.txt")
    first_alert = detector.record_modification("file2.txt")
    second_alert = detector.record_modification("file3.txt")

    assert first_alert["alert_triggered"] is True
    assert second_alert["suspicious"] is True
    assert second_alert["alert_triggered"] is False


def test_alert_can_trigger_again_after_window_expires(monkeypatch):
    current_time = [100.0]

    monkeypatch.setattr(
        "app.detectors.activity_detector.time.monotonic",
        lambda: current_time[0]
    )

    detector = ActivityDetector(2, 2)

    detector.record_modification("file1.txt")
    first_alert = detector.record_modification("file2.txt")

    assert first_alert["alert_triggered"] is True

    # Move beyond the original activity window.
    current_time[0] = 104.0
    reset_result = detector.record_modification("file3.txt")

    assert reset_result["suspicious"] is False
    assert reset_result["alert_triggered"] is False

    # A new burst should trigger a fresh alert.
    current_time[0] = 105.0
    second_alert = detector.record_modification("file4.txt")

    assert second_alert["suspicious"] is True
    assert second_alert["alert_triggered"] is True