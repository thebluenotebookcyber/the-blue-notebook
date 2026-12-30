
import pytest

from app.monitoring.cpu_monitor import CPUProcessMonitor


class FakeProcess:
    def __init__(self, pid, name, create_time, cpu_values):
        self.info = {
            "pid": pid,
            "name": name,
            "create_time": create_time,
        }
        self.cpu_values = iter(cpu_values)

    def cpu_percent(self, interval=None):
        return next(self.cpu_values)


def test_first_collection_initializes_cpu_measurements(monkeypatch):
    process = FakeProcess(100, "test.exe", 1000.0, [0.0])

    monkeypatch.setattr(
        "app.monitoring.cpu_monitor.psutil.process_iter",
        lambda attrs: [process],
    )

    monitor = CPUProcessMonitor()
    result = monitor.collect_cpu_usage()

    assert result["samples"] == []
    assert result["is_complete"] is True
    assert (100, 1000.0) in monitor.tracked_processes


def test_second_collection_returns_cpu_measurement(monkeypatch):
    process = FakeProcess(100, "test.exe", 1000.0, [0.0, 45.5])

    monkeypatch.setattr(
        "app.monitoring.cpu_monitor.psutil.process_iter",
        lambda attrs: [process],
    )

    monitor = CPUProcessMonitor()

    monitor.collect_cpu_usage()
    result = monitor.collect_cpu_usage()

    assert len(result["samples"]) == 1
    assert result["samples"][0]["pid"] == 100
    assert result["samples"][0]["cpu_percent"] == 45.5


def test_pid_reuse_initializes_new_process_instance(monkeypatch):
    first_process = FakeProcess(
        100, "first.exe", 1000.0, [0.0, 20.0]
    )
    second_process = FakeProcess(
        100, "second.exe", 2000.0, [0.0]
    )

    processes = [first_process]

    monkeypatch.setattr(
        "app.monitoring.cpu_monitor.psutil.process_iter",
        lambda attrs: processes,
    )

    monitor = CPUProcessMonitor()

    monitor.collect_cpu_usage()

    processes[:] = [second_process]
    result = monitor.collect_cpu_usage()

    assert result["samples"] == []
    assert (100, 2000.0) in monitor.tracked_processes
    assert (100, 1000.0) not in monitor.tracked_processes



def test_incomplete_collection_preserves_tracked_processes(monkeypatch):
    process = FakeProcess(100, "test.exe", 1000.0, [0.0])

    monkeypatch.setattr(
        "app.monitoring.cpu_monitor.psutil.process_iter",
        lambda attrs: [process],
    )

    monitor = CPUProcessMonitor()
    monitor.collect_cpu_usage()

    original_process = monitor.tracked_processes[(100, 1000.0)]

    def raise_access_denied(interval=None):
        import psutil
        raise psutil.AccessDenied(pid=100)

    monkeypatch.setattr(process, "cpu_percent", raise_access_denied)

    result = monitor.collect_cpu_usage()

    assert result["is_complete"] is False
    assert result["skipped_count"] == 1
    assert (100, 1000.0) in monitor.tracked_processes
    assert monitor.tracked_processes[(100, 1000.0)] is original_process
