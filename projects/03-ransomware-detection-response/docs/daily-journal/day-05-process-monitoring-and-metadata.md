# Day 05 – Process Monitoring and Metadata Collection

## What I worked on

Today, I introduced process metadata collection to RDRS using the Python `psutil` library. The goal was to understand what processes are running on the system and collect useful context that may support a later investigation of suspicious file activity.

This is an initial process snapshot, not continuous process monitoring. It does not identify which process caused a particular file modification.

## 1. Learned the process fundamentals

I reviewed the difference between a program and a process:

- A **program** is an executable or set of instructions stored on disk.
- A **process** is a running instance of a program.
- A **PID (Process ID)** identifies a process while it is running.
- A **PPID (Parent Process ID)** identifies the process's reported parent.

A single executable can have multiple running processes. For example, Chrome and Visual Studio Code commonly use multiple processes for different tasks.

PIDs can be reused after a process exits, so a PID alone should not be treated as a permanent identity. A process creation timestamp can add useful context.

## 2. Inspected Windows process information

Before writing the Python collector, I used PowerShell commands such as:

```powershell
Get-Process |
    Select-Object -First 15 ProcessName, Id, CPU, WorkingSet64 |
    Format-Table -AutoSize
```

I also used `Get-CimInstance Win32_Process` to inspect process IDs, parent process IDs, executable paths and command lines.

This helped me understand process relationships and why process names or high resource usage should not be treated as proof of malicious activity. For example, CPU in the basic `Get-Process` output is accumulated CPU time, not an instantaneous CPU percentage.

## 3. Added psutil

Installed and verified `psutil` in the project's virtual environment. I used it to enumerate running processes and inspect their metadata.

Created the monitoring package:

```text
app/
└── monitoring/
    ├── __init__.py
    └── process_monitor.py
```

## 4. Implemented ProcessMonitor

Created `app/monitoring/process_monitor.py` with a `ProcessMonitor` class and a static `collect_processes()` method.

For each process that can be inspected, the collector requests:

- `pid` – process ID.
- `ppid` – parent process ID.
- `name` – process name.
- `exe` – executable path, returned in the output as `executable`.
- `username` – account associated with the process.
- `create_time` – process creation time.
- `memory_info` – used to extract resident set size (RSS), returned as `memory_rss` in bytes.

The method returns a list of dictionaries. If a process disappears or cannot be accessed while it is being inspected, the collector skips it by handling `psutil.NoSuchProcess`, `psutil.AccessDenied` and `psutil.ZombieProcess`.

Some Windows system entries may have empty or unavailable fields. Special system processes may also report a creation time of `0.0`. These values should be interpreted in context rather than automatically treated as suspicious.

### Why command lines are not collected

The current collector deliberately does not request full command lines. Process command-line arguments can contain sensitive information such as tokens, credentials or other secrets. If command-line telemetry is considered later, it will need careful handling and redaction.

## 5. Integrated a startup snapshot into RDRS

Updated `src/main.py` to import and call:

```python
process_snapshot = ProcessMonitor.collect_processes()
```

The application records the snapshot collection time with `time.time()` and logs:

- The number of process records collected.
- The snapshot timestamp.

During the integration run, the application logged a snapshot of 289 processes and then continued starting the Watchdog file monitor. The count can vary as processes start and stop.

The snapshot is currently held in a local variable during the `main()` execution. It is not written to SQLite, exported, refreshed periodically or passed to a detector. The timestamp is a Unix wall-clock timestamp used to record when the snapshot was collected.

## 6. Important investigation limitation

Process metadata provides context, but the current implementation does **not** correlate a process with a specific file event.

For example, if RDRS observes 25 files being modified, the startup process snapshot cannot prove which process modified those files. Reliable file-to-process attribution requires additional event telemetry and a separate correlation design.

The collector also runs once at application startup. It does not continuously detect process starts or exits.

## 7. Automated tests

Added `tests/test_process_monitor.py` with four tests:

- `test_collect_processes_returns_list` – checks that the collector returns a list.
- `test_process_records_contain_expected_fields` – checks the expected metadata keys.
- `test_process_memory_is_valid` – checks that RSS is either `None` or an integer.
- `test_collect_processes_handles_empty_process_list` – verifies that an empty process iterator returns an empty list.

The complete test suite contains:

- 6 entropy tests.
- 7 activity-detector tests.
- 4 process-monitor tests.

Final Day 05 test command:

```powershell
python -m pytest -v
```

**Result: 17 passed.**

The application was also started with `python -m src.main`. Startup logs confirmed the process count and timestamp, monitoring folder, simulation mode and activity-detection configuration. The application stopped cleanly after `Ctrl+C`.

## What I learned

- A program on disk and a running process are different things.
- PID and PPID help describe process identity and parent-child relationships.
- Process trees can provide investigation context, but a parent-child relationship is not proof of malicious activity.
- `psutil.process_iter()` can enumerate processes and request selected attributes.
- RSS is resident physical memory and is represented in bytes by the collector.
- Process metadata may be unavailable because a process exits or access is denied.
- A one-time process snapshot is different from continuous process monitoring.
- Process context does not automatically provide file-to-process attribution.
- Process command lines can contain secrets, so collecting them has privacy implications.

## Current limitations

- The process collector runs once at application startup.
- Process records remain in memory only; they are not persisted to SQLite or another store.
- The snapshot is not refreshed, and process start/stop events are not monitored.
- File modifications are not attributed to individual processes.
- Command-line arguments are not collected.
- Some process metadata may be unavailable because of permissions, process lifecycle changes or special system-process behaviour.
- The four tests check the returned structure and empty-list handling; they do not validate detection accuracy or file-to-process attribution.
- Process metadata is context for investigation, not a malware verdict.

## Next steps

- Design persistent storage for filesystem events, process snapshots, alerts and incidents.
- Decide how process snapshots should be refreshed and associated with event timestamps.
- Research and design an appropriate telemetry source before attempting file-to-process attribution.
- Build combined detection logic only after its input signals and limitations are understood.

**The Blue Notebook**

Learn → Understand → Practice → Document → Share.
