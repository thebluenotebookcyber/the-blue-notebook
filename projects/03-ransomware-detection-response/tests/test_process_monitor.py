
import psutil

from app.monitoring.process_monitor import ProcessMonitor


def test_collect_processes_returns_expected_structure():
    result = ProcessMonitor.collect_processes()

    assert isinstance(result, dict)
    assert "processes" in result
    assert "skipped_count" in result
    assert "is_complete" in result


def test_process_records_contain_expected_fields():
    result = ProcessMonitor.collect_processes()

    expected_fields = {
        "pid",
        "ppid",
        "name",
        "executable",
        "username",
        "create_time",
        "memory_rss",
    }

    for process in result["processes"]:
        assert expected_fields.issubset(process.keys())


def test_process_memory_is_valid():
    result = ProcessMonitor.collect_processes()

    for process in result["processes"]:
        memory = process["memory_rss"]

        assert memory is None or isinstance(memory, int)


def test_collect_processes_handles_empty_process_list(monkeypatch):
    monkeypatch.setattr(
        psutil,
        "process_iter",
        lambda attrs: iter([]),
    )

    result = ProcessMonitor.collect_processes()

    assert result == {
        "processes": [],
        "skipped_count": 0,
        "is_complete": True,
    }


def test_collect_processes_handles_access_denied(monkeypatch):
    class FakeProcess:
        @property
        def info(self):
            raise psutil.AccessDenied(pid=1234)

    monkeypatch.setattr(
        psutil,
        "process_iter",
        lambda attrs: iter([FakeProcess()]),
    )

    result = ProcessMonitor.collect_processes()

    assert result["processes"] == []
    assert result["skipped_count"] == 1
    assert result["is_complete"] is False


def test_collect_processes_handles_no_such_process(monkeypatch):
    class FakeProcess:
        @property
        def info(self):
            raise psutil.NoSuchProcess(pid=1234)

    monkeypatch.setattr(
        psutil,
        "process_iter",
        lambda attrs: iter([FakeProcess()]),
    )

    result = ProcessMonitor.collect_processes()

    assert result["processes"] == []
    assert result["skipped_count"] == 1
    assert result["is_complete"] is False


def test_collect_processes_handles_zombie_process(monkeypatch):
    class FakeProcess:
        @property
        def info(self):
            raise psutil.ZombieProcess(pid=1234)

    monkeypatch.setattr(
        psutil,
        "process_iter",
        lambda attrs: iter([FakeProcess()]),
    )

    result = ProcessMonitor.collect_processes()

    assert result["processes"] == []
    assert result["skipped_count"] == 1
    assert result["is_complete"] is False
