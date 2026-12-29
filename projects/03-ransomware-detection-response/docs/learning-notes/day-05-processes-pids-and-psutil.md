# Day 05 – Learning Notes: Processes, PIDs, Process Trees and psutil

These notes cover the process-monitoring concepts used in Day 05 of the Ransomware Detection and Response System (RDRS).

## 1. Program vs process

A **program** is a set of instructions stored on disk, commonly as an executable file.

A **process** is an instance of a program that is currently running. When an application is launched, the operating system creates a process to execute it.

For example:

- `chrome.exe` is the executable program.
- A running Chrome instance is a process.
- Chrome may create multiple processes for tabs, rendering, GPU work and utility tasks.

Multiple processes from the same executable are normal. Process count alone is not a reliable security signal.

## 2. PID – Process ID

A PID is a numeric identifier assigned by the operating system to a running process.

Example PowerShell command:

```powershell
Get-Process |
    Select-Object -First 15 ProcessName, Id, CPU, WorkingSet64 |
    Format-Table -AutoSize
```

In this output:

- `ProcessName` is the process name.
- `Id` is the PID.
- `CPU` is accumulated processor time in seconds in this view, not an instantaneous CPU percentage.
- `WorkingSet64` is the process working-set size in bytes.

A PID is useful while investigating a running process, but it is not a permanent identifier. Operating systems can reuse PIDs after a process exits.

## 3. PPID – Parent Process ID

The PPID identifies the process's reported parent process.

A parent process may create one or more child processes. Looking at parent-child relationships helps build a process tree and understand how a process was launched.

For example, a process tree might look like:

```text
explorer.exe
└── chrome.exe
    ├── chrome.exe
    ├── chrome.exe
    └── chrome.exe
```

This is an illustrative structure, not a rule that every Chrome process must follow.

A process relationship is an investigation clue, not proof of malicious behaviour. Also, if a parent exits, later interpretation of its PID can be complicated by PID reuse.

## 4. Executable path and command line

An executable path indicates the location of the executable image associated with a process. A command line can show the executable and arguments used to launch it.

On Windows, process details can be inspected with:

```powershell
Get-CimInstance Win32_Process |
    Where-Object { $_.Name -eq "chrome.exe" } |
    Select-Object ProcessId, ParentProcessId, Name, ExecutablePath |
    Format-Table -AutoSize
```

To inspect selected parent and child processes:

```powershell
Get-CimInstance Win32_Process |
    Where-Object { $_.ProcessId -in @(12112, 20164) } |
    Format-List ProcessId, ParentProcessId, Name, ExecutablePath, CommandLine
```

Paths and command-line arguments can help an analyst investigate a process. Neither a familiar path nor a familiar name guarantees that a process is safe.

**Privacy note:** Command-line arguments can accidentally expose passwords, API keys, tokens or other sensitive values. RDRS does not currently collect command lines.

## 5. What is psutil?

`psutil` is a Python library for retrieving information about running processes and system resource usage.

It provides a cross-platform interface for inspecting process information without writing separate low-level operating-system code for every platform.

A basic example:

```python
import psutil

for process in psutil.process_iter(["pid", "name"]):
    try:
        print(process.info)
    except (psutil.NoSuchProcess, psutil.AccessDenied):
        continue
```

The `process_iter()` method iterates over processes. Passing an attribute list requests the fields needed by the program.

## 6. Why can process information be unavailable?

Processes can start or stop while an enumeration is in progress. A process may also be protected or owned by another account, preventing the current user from reading some fields.

Common psutil exceptions include:

- `psutil.NoSuchProcess` – the process no longer exists.
- `psutil.AccessDenied` – access to the process or requested information is denied.
- `psutil.ZombieProcess` – the process is in a zombie state on systems that expose this condition.

A robust collector handles these expected lifecycle and permission conditions rather than crashing the entire enumeration.

Empty or `None` values are not automatically suspicious. Special Windows system entries may not expose ordinary executable paths, usernames or creation times.

## 7. Memory usage and RSS

Resident Set Size (RSS) is the amount of physical memory currently resident for a process.

In psutil, `memory_info().rss` is reported in bytes.

To convert bytes to mebibytes (MiB):

```python
memory_mib = memory_rss / (1024 * 1024)
```

For example, 2,310,144 bytes is approximately 2.20 MiB.

A large memory value is not by itself evidence of malware. It needs to be interpreted alongside process purpose, behaviour, time and other telemetry.

## 8. Process creation time and PID reuse

A process creation timestamp records when the process started. It can add context when examining a PID because PIDs may be reused.

A combination such as `(pid, create_time)` can be a stronger process-instance reference than PID alone. The current RDRS collector stores PID and creation time as separate fields; it does not yet create a combined identity key.

Special system entries may report a creation time of `0.0`, so this value should be handled carefully.

## 9. The RDRS ProcessMonitor implementation

RDRS defines `ProcessMonitor` in `app/monitoring/process_monitor.py`.

Calling:

```python
processes = ProcessMonitor.collect_processes()
```

returns a list of dictionaries. Each record currently contains:

| Field | Meaning |
|---|---|
| `pid` | Process ID |
| `ppid` | Parent process ID |
| `name` | Process name |
| `executable` | Executable path, when available |
| `username` | Associated account, when available |
| `create_time` | Process creation timestamp |
| `memory_rss` | Resident memory in bytes, or `None` |

The collector requests the psutil attributes `pid`, `ppid`, `name`, `exe`, `username`, `create_time` and `memory_info`.

It catches `NoSuchProcess`, `AccessDenied` and `ZombieProcess`, skipping records that cannot be collected safely.

## 10. How RDRS currently uses the process snapshot

At application startup, `src/main.py` calls `ProcessMonitor.collect_processes()`, records the collection time with `time.time()`, and logs the number of processes and timestamp.

This is a **one-time startup snapshot**. It is not a continuous process monitor.

The returned list is held in a local variable while `main()` runs. It is not currently persisted to a database, refreshed periodically, used by the activity detector or attached to individual file events.

The timestamp is a Unix wall-clock timestamp. This differs from `time.monotonic()`, which the activity detector uses to measure elapsed durations.

## 11. Process context is not file-to-process attribution

Knowing which processes were running when RDRS started does not tell us which process later modified a particular file.

For example, if 25 file paths are modified in a short period, a startup process snapshot cannot prove whether Chrome, an editor, a backup program or another process caused those changes.

Reliable attribution requires an appropriate source of process/file event telemetry and a correlation design. RDRS does not implement that capability yet.

Do not describe the current snapshot as identifying the process responsible for a file change.

## 12. Automated tests

The process-monitor tests are in `tests/test_process_monitor.py`.

They check:

1. The collector returns a list.
2. Each returned record contains the expected fields.
3. RSS is either `None` or an integer.
4. An empty process iterator produces an empty list.

Run all project tests from the project root:

```powershell
python -m pytest -v
```

The Day 05 result was **17 passed** across the entropy, activity-detector and process-monitor tests.

These tests verify basic collector behaviour and output structure. They do not prove that the process data can identify malware or attribute file modifications to a process.

## 13. Key takeaways

- A program is stored on disk; a process is a running instance.
- PID identifies a running process, while PPID describes its reported parent.
- PIDs can be reused, so process creation time adds useful context.
- Multiple processes from one application are often normal.
- Process names, paths, memory use and parent-child relationships are clues, not verdicts.
- psutil makes process enumeration and metadata collection accessible in Python.
- Access errors and process lifecycle changes must be handled.
- Command lines can contain secrets and should not be collected casually.
- RDRS currently collects one startup snapshot only.
- A process snapshot does not establish which process modified a file.

**The Blue Notebook**

Learn → Understand → Practice → Document → Share.
