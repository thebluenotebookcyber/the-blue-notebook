# Day 01 – Learning Notes: Project Setup and File Monitoring

These notes capture the first working version of the Ransomware Detection and Response System (RDRS). The goal on Day 01 was to set up the Python project and make a program that notices file activity in a dedicated folder.

## 1. Project setup

The project was placed inside The Blue Notebook repository:

`projects/03-ransomware-detection-response`

A Python virtual environment was created:

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

A virtual environment keeps the project's Python packages separate from other Python projects on the computer.

The Watchdog library was installed and pinned in the project requirements:

```powershell
python -m pip install watchdog
```

Watchdog is a Python library that observes changes in files and directories.

## 2. What the first monitor does

The initial program is in `src/main.py`.

It watches the dedicated `monitored_files` directory and reports four types of file activity:

| Event | Meaning |
|---|---|
| Created | A new file appeared |
| Modified | An existing file changed |
| Deleted | A file was removed |
| Moved | A file was renamed or moved |

The monitor writes messages to the terminal and to `logs/activity.log`.

## 3. How the code works

### Project paths with pathlib

The code uses `Path` from Python's `pathlib` module to build paths:

- `PROJECT_ROOT` identifies the project directory.
- `WATCH_FOLDER` points to `monitored_files`.
- `LOG_FOLDER` points to `logs`.
- `LOG_FILE` points to `logs/activity.log`.

Using `Path` makes path handling clearer and more portable than manually joining path strings.

### Logging

The `configure_logging()` function creates the logs directory if it does not exist, then configures Python's built-in `logging` module.

It sends log messages to two places:

- `logging.FileHandler` writes them to the log file.
- `logging.StreamHandler` displays them in the terminal.

The format includes a timestamp, severity level and message.

### Watchdog event handler

`FileActivityHandler` inherits from `FileSystemEventHandler`.

It defines callback methods:

- `on_created()`
- `on_modified()`
- `on_deleted()`
- `on_moved()`

Watchdog calls the appropriate method when it observes a matching filesystem event.

The code checks `event.is_directory` and ignores directory events, because this first version is focused on files.

### Observer

The `Observer` watches the selected directory and sends events to the event handler.

The monitor is scheduled with `recursive=True`, so activity in subfolders is observed too.

### Keeping the monitor running

The main loop sleeps for one second repeatedly while the observer runs in the background.

Pressing `Ctrl+C` raises `KeyboardInterrupt`. The program then asks the observer to stop and calls `observer.join()` to wait for its monitoring thread to finish.

## 4. What we tested

We started the monitor and used a harmless sample file named `test.txt` inside `monitored_files`.

Observed results:

- The file creation was reported.
- File modifications were reported.
- File deletion was reported.
- The messages were written to `logs/activity.log`.
- The monitor stopped cleanly after `Ctrl+C`.

The test also showed multiple modification events for a save operation. This can happen because applications and operating systems may perform several underlying file operations when saving. It is important not to assume that every event represents a separate user action or an attack.

## 5. First detection idea: rapid file changes

Ransomware may modify many files in a short period. That led to an initial idea for a simple behavioural rule:

- Observe a 10-second time window.
- Count unique files modified in that window.
- Start with an experimental threshold of more than 20 unique files.
- Raise a suspicious-activity alert if the threshold is exceeded.

This was an initial design idea, not a completed detection feature or a validated ransomware rule. Legitimate applications can also change many files quickly. The threshold will need testing and refinement, and the alert should be treated as a signal for investigation rather than proof of ransomware.

## 6. Important limitations of Day 01

At the end of Day 01, the program was a basic file activity monitor.

It did not yet:

- Calculate file entropy.
- Identify which process changed a file.
- Store structured events in a database.
- Detect ransomware using a validated behavioural engine.
- Calculate a threat score.
- Quarantine files or respond to incidents.

Those are later development goals. Monitoring file changes is the starting point, not the finished detection system.

## Quick revision

| Term | Meaning in this project |
|---|---|
| Virtual environment | Isolated Python package environment for this project |
| Watchdog | Python library for observing filesystem changes |
| Event handler | Code that responds to observed filesystem events |
| Callback | A method called when a particular event occurs |
| Observer | Watchdog component that watches the directory |
| Recursive monitoring | Watching a folder and its subfolders |
| File handler | Logging component that writes to a file |
| Stream handler | Logging component that writes to the terminal |
| `Ctrl+C` | Keyboard interrupt used to stop the running monitor |

## Day 01 takeaway

I built and tested a basic file activity monitor. I learned how Watchdog reports filesystem events, how Python logging can save activity to a file, and why repeated modification events need careful handling.

**The Blue Notebook** – Learn → Understand → Practice → Document → Share.
