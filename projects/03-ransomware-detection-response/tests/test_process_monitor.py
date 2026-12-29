
import psutil

from app.monitoring.process_monitor import ProcessMonitor


def test_collect_processes_returns_list():
    processes = ProcessMonitor.collect_processes()

    assert isinstance(processes, list)


def test_process_records_contain_expected_fields():
    processes = ProcessMonitor.collect_processes()

    expected_fields = {
        "pid",
        "ppid",
        "name",
        "executable",
        "username",
        "create_time",
        "memory_rss",
    }

    for process in processes:
        assert expected_fields.issubset(process.keys())


def test_process_memory_is_valid():
    processes = ProcessMonitor.collect_processes()

    for process in processes:
        memory = process["memory_rss"]

        assert memory is None or isinstance(memory, int)


def test_collect_processes_handles_empty_process_list(monkeypatch):
    monkeypatch.setattr(
        psutil,
        "process_iter",
        lambda attrs: iter([]),
    )

    processes = ProcessMonitor.collect_processes()

    assert processes == []
