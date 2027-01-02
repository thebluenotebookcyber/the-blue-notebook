# Day 01 – Project Setup and Initial File Monitoring

## Objective

Establish the initial Ransomware Detection and Response System (RDRS) project inside The Blue Notebook repository and build a basic monitor that reports file activity in a dedicated test directory.

The purpose of this first milestone was to create a working filesystem-monitoring foundation. It was not intended to be a complete ransomware detector.

## Work completed

1. Created the RDRS project under `projects/03-ransomware-detection-response`.
2. Set up a project-specific Python virtual environment.
3. Installed the Watchdog library and recorded the dependency in the project requirements.
4. Built the initial monitoring program in `src/main.py`.
5. Added a dedicated `monitored_files` directory for controlled testing.
6. Configured logging to write activity to both the terminal and `logs/activity.log`.
7. Tested file creation, modification, deletion and move/rename activity with a harmless sample file.
8. Identified rapid file modification as a possible behavioural signal for a later detection component.

## Implementation notes

### 1. Python environment and dependency

A virtual environment was created and activated for the project:

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

Watchdog was installed with:

```powershell
python -m pip install watchdog
```

Using a virtual environment isolates project dependencies from other Python work. This makes the development environment easier to manage and reduces the risk of package-version conflicts.

### 2. Filesystem event monitoring

The initial monitor uses Watchdog's `Observer` and `FileSystemEventHandler` components.

The custom `FileActivityHandler` class inherits from `FileSystemEventHandler` and implements callbacks for:

| Callback | Filesystem activity |
|---|---|
| `on_created()` | A file is created |
| `on_modified()` | A file is modified |
| `on_deleted()` | A file is deleted |
| `on_moved()` | A file is moved or renamed |

The handler checks `event.is_directory` and ignores directory events because this initial version focuses on file activity.

The Observer is scheduled with `recursive=True`. This means the selected monitoring directory and its subdirectories are watched.

### 3. Project paths

The initial implementation uses `pathlib.Path` to manage project paths, including:

- `PROJECT_ROOT` – the RDRS project directory.
- `WATCH_FOLDER` – the `monitored_files` directory.
- `LOG_FOLDER` – the `logs` directory.
- `LOG_FILE` – the `logs/activity.log` file.

Using `Path` keeps path construction readable and avoids manually concatenating path strings.

### 4. Logging

The `configure_logging()` function creates the log directory when required and configures Python's built-in `logging` module.

Two handlers are used:

- `logging.StreamHandler` displays messages in the terminal.
- `logging.FileHandler` writes messages to `logs/activity.log`.

The log format includes a timestamp, severity level and message. This provides both immediate feedback during testing and a file that can be reviewed afterwards.

### 5. Monitor lifecycle

The Observer performs monitoring in a background thread. The main program keeps running while the Observer watches the directory.

When the user presses `Ctrl+C`, the program handles the keyboard interrupt, requests that the Observer stop and calls `observer.join()` to wait for the monitoring thread to finish. This supports a clean shutdown rather than abruptly abandoning the observer thread.

## Controlled validation

The monitor was started and tested using a harmless file named `test.txt` inside `monitored_files`.

The manual checks covered:

| Test action | Expected observation |
|---|---|
| Create `test.txt` | A file-created event is reported |
| Modify the file | A file-modified event is reported |
| Rename or move the file | A file-moved event is reported |
| Delete the file | A file-deleted event is reported |
| Review `logs/activity.log` | Activity messages are present in the log |
| Press `Ctrl+C` | The monitor stops cleanly |

The observed activity was visible in the terminal and recorded in the log file.

During testing, a single save operation produced multiple modification notifications. This is possible because applications and the operating system may perform several underlying filesystem operations while saving a file. Multiple notifications should not automatically be interpreted as multiple user actions or malicious behaviour.

## Initial detection idea

Ransomware can modify many files over a short period. Based on that behaviour, an early design idea was to count distinct modified file paths within a short sliding time window.

The initial experimental idea was:

- Observe a 10-second time window.
- Count unique files modified during that window.
- Consider more than 20 unique modified files a suspicious-activity signal.

This was only a proposed heuristic at the end of Day 01. It was not yet implemented or validated as a detection rule. Legitimate applications can also modify many files quickly, so any such rule needs controlled testing and must be treated as an investigative signal rather than proof of ransomware.

## Limitations at the end of Day 01

At this milestone, RDRS was a basic filesystem activity monitor. It did not yet:

- Calculate file entropy.
- Identify the process responsible for a file modification.
- Count unique modified files in a time window.
- Correlate file activity with process behaviour.
- Generate enriched alerts or calculate a risk score.
- Store structured alerts in a database.
- Quarantine files or perform incident response actions.

These capabilities belong to later development milestones and should not be attributed to the Day 01 implementation.

## Outcome

**Day 01 completed:** the initial Python project environment and Watchdog-based file monitor were established. The monitor reported file creation, modification, move/rename and deletion events in the controlled monitoring directory, wrote activity to the terminal and log file, and shut down cleanly during the manual test.

This milestone provided the filesystem telemetry foundation on which later RDRS detection components could be developed.

## Daily reflection

The first day established an important distinction: observing file activity is not the same as detecting ransomware. Watchdog can tell the application that filesystem events occurred, but those events need context and analysis before they can support a meaningful security alert.

I also learned the value of controlled testing. Using a dedicated directory and harmless sample files made it possible to verify the monitor without interfering with personal or important data.

## Next milestone

Build the initial core modules for configuration management, entropy analysis and structured application logging, then connect those components to the file-monitoring workflow.

---

**The Blue Notebook** – Learn → Understand → Practice → Document → Share.
