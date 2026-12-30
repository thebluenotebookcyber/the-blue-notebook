
import pytest

from app.detectors.cpu_analyzer import CPUBehaviourAnalyzer


def make_sample(pid=100, create_time=1000.0, cpu_percent=90.0):
    return {
        "pid": pid,
        "create_time": create_time,
        "cpu_percent": cpu_percent,
    }


def test_temporary_cpu_spike_does_not_trigger_signal():
    analyzer = CPUBehaviourAnalyzer(
        cpu_threshold=80.0,
        sustained_duration=10.0,
    )

    assert analyzer.evaluate(
        [make_sample(cpu_percent=95.0)],
        timestamp=0.0,
    ) == []

    assert analyzer.evaluate(
        [make_sample(cpu_percent=20.0)],
        timestamp=1.0,
    ) == []


def test_sustained_high_cpu_triggers_signal():
    analyzer = CPUBehaviourAnalyzer(
        cpu_threshold=80.0,
        sustained_duration=10.0,
    )

    for timestamp in range(10):
        signals = analyzer.evaluate(
            [make_sample(cpu_percent=90.0)],
            timestamp=float(timestamp),
        )
        assert signals == []

    signals = analyzer.evaluate(
        [make_sample(cpu_percent=90.0)],
        timestamp=10.0,
    )

    assert len(signals) == 1
    assert signals[0]["event_type"] == "SUSTAINED_HIGH_CPU"
    assert signals[0]["pid"] == 100
    assert signals[0]["average_cpu_percent"] == 90.0


def test_cpu_below_threshold_prevents_signal():
    analyzer = CPUBehaviourAnalyzer(
        cpu_threshold=80.0,
        sustained_duration=5.0,
    )

    for timestamp in range(6):
        cpu = 90.0 if timestamp != 3 else 50.0

        signals = analyzer.evaluate(
            [make_sample(cpu_percent=cpu)],
            timestamp=float(timestamp),
        )

    assert signals == []


def test_different_processes_have_separate_history():
    analyzer = CPUBehaviourAnalyzer(
        cpu_threshold=80.0,
        sustained_duration=2.0,
    )

    for timestamp in range(3):
        signals = analyzer.evaluate(
            [
                make_sample(pid=100, cpu_percent=90.0),
                make_sample(pid=200, cpu_percent=20.0),
            ],
            timestamp=float(timestamp),
        )

    assert len(signals) == 1
    assert signals[0]["pid"] == 100


def test_pid_reuse_creates_separate_cpu_history():
    analyzer = CPUBehaviourAnalyzer(
        cpu_threshold=80.0,
        sustained_duration=2.0,
    )

    for timestamp in range(2):
        analyzer.evaluate(
            [make_sample(pid=100, create_time=1000.0)],
            timestamp=float(timestamp),
        )

    signals = analyzer.evaluate(
        [make_sample(pid=100, create_time=2000.0)],
        timestamp=2.0,
    )

    assert signals == []
    assert (100, 1000.0) in analyzer.cpu_history
    assert (100, 2000.0) in analyzer.cpu_history


def test_invalid_configuration_is_rejected():
    with pytest.raises(ValueError):
        CPUBehaviourAnalyzer(cpu_threshold=0)

    with pytest.raises(ValueError):
        CPUBehaviourAnalyzer(sustained_duration=0)


def test_negative_cpu_measurement_is_ignored():
    analyzer = CPUBehaviourAnalyzer(
        cpu_threshold=80.0,
        sustained_duration=2.0,
    )

    signals = analyzer.evaluate(
        [make_sample(cpu_percent=-1.0)],
        timestamp=0.0,
    )

    assert signals == []

def test_repeated_high_cpu_does_not_generate_duplicate_alerts():
    analyzer = CPUBehaviourAnalyzer(
        cpu_threshold=80.0,
        sustained_duration=2.0,
    )

    first_alert = []

    for timestamp in range(3):
        signals = analyzer.evaluate(
            [make_sample(cpu_percent=90.0)],
            timestamp=float(timestamp),
        )

        if signals:
            first_alert.extend(signals)

    later_signals = analyzer.evaluate(
        [make_sample(cpu_percent=95.0)],
        timestamp=3.0,
    )

    assert len(first_alert) == 1
    assert later_signals == []


def test_sampling_gap_resets_sustained_observation():
    analyzer = CPUBehaviourAnalyzer(
        cpu_threshold=80.0,
        sustained_duration=2.0,
        max_sample_gap=2.0,
    )

    analyzer.evaluate(
        [make_sample(cpu_percent=90.0)],
        timestamp=0.0,
    )

    analyzer.evaluate(
        [make_sample(cpu_percent=90.0)],
        timestamp=1.0,
    )

    signals = analyzer.evaluate(
        [make_sample(cpu_percent=90.0)],
        timestamp=5.0,
    )

    assert signals == []


def test_cpu_recovery_allows_new_alert():
    analyzer = CPUBehaviourAnalyzer(
        cpu_threshold=80.0,
        sustained_duration=2.0,
    )

    for timestamp in range(3):
        analyzer.evaluate(
            [make_sample(cpu_percent=90.0)],
            timestamp=float(timestamp),
        )

    recovery = analyzer.evaluate(
        [make_sample(cpu_percent=30.0)],
        timestamp=3.0,
    )

    assert recovery == []

    for timestamp in range(4, 7):
        signals = analyzer.evaluate(
            [make_sample(cpu_percent=90.0)],
            timestamp=float(timestamp),
        )

    assert len(signals) == 1


def test_duplicate_timestamp_is_ignored():
    analyzer = CPUBehaviourAnalyzer(
        cpu_threshold=80.0,
        sustained_duration=2.0,
    )

    analyzer.evaluate(
        [make_sample(cpu_percent=90.0)],
        timestamp=0.0,
    )

    signals = analyzer.evaluate(
        [make_sample(cpu_percent=90.0)],
        timestamp=0.0,
    )

    assert signals == []
def test_sustained_high_cpu_with_irregular_sampling_triggers_signal():
    analyzer = CPUBehaviourAnalyzer(
        cpu_threshold=80.0,
        sustained_duration=10.0,
        max_sample_gap=2.0,
    )

    signals = []

    timestamps = [
        0.0, 1.01, 2.02, 3.03, 4.04,
        5.05, 6.06, 7.07, 8.08, 9.09, 10.10,
    ]

    for timestamp in timestamps:
        signals = analyzer.evaluate(
            [make_sample(cpu_percent=95.0)],
            timestamp=timestamp,
        )

    assert len(signals) == 1
    assert signals[0]["event_type"] == "SUSTAINED_HIGH_CPU"