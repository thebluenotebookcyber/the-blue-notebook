# Day 03 – Learning Notes: Integrating Monitoring, Entropy and Logging

These notes explain how the Day 02 foundation modules were connected to the existing Watchdog monitor in the Ransomware Detection and Response System (RDRS).

## 1. Bringing modules together

A Python project can be split into modules so each part has a clear responsibility.

In RDRS:
- `app/core/config.py` loads settings.
- `app/core/entropy.py` calculates entropy.
- `app/core/logger.py` configures logging.
- `src/main.py` starts the monitor and connects these components.

The main application imports the functions it needs and passes configuration values into the file event handler.

## 2. Configuration-driven monitoring

The monitor reads the folder list from `config.yaml` instead of hardcoding the watched folder in the event-handling logic.

The current configuration includes:

```yaml
monitoring:
  watch_paths:
    - "monitored_files"

entropy:
  sample_size: 65536
  high_entropy_threshold: 7.2
```

The application resolves each configured path relative to the project root, creates the folder if needed and schedules a Watchdog Observer on it.

### Why separate configuration from code?

- Settings can be changed without editing the monitoring logic.
- The same code can be used with different folder paths or thresholds.
- The configuration is easier to review in one place.

## 3. Watchdog: Observer and event handler

Watchdog is a Python library for monitoring filesystem events.

Our implementation uses:
- **Observer** – watches the scheduled directory.
- **FileSystemEventHandler** – base class for processing filesystem notifications.
- **FileActivityHandler** – our own handler class with event methods.

The Observer is scheduled with `recursive=True`, which includes nested subdirectories. With `recursive=False`, the observer would monitor only the selected directory itself.

The handler implements:
- `on_created()`
- `on_modified()`
- `on_deleted()`
- `on_moved()`

Directory events are ignored because this version is focused on file activity.

## 4. Entropy analysis on file modification

When Watchdog reports a file modification, our handler calls `calculate_file_entropy()`.

The current sample size is 65,536 bytes, or 64 KiB. The entropy function reads at most that many bytes from the beginning of the file in binary mode.

For byte data, Shannon entropy ranges from 0 to 8 bits per byte:
- Near 0: the sample is highly predictable, such as repeated identical bytes.
- Near 8: byte values are distributed more evenly and the sample is highly unpredictable.

The current high-entropy threshold is 7.2. If the calculated value is greater than or equal to this threshold, the handler writes a warning to `alerts.log`.

### Important limitation

High entropy is not proof of ransomware. Compressed files, encrypted files and legitimate binary formats can also have high entropy. Also, sampling only the beginning of a file may miss different content elsewhere in a large file.

## 5. Loguru categories

The application calls `setup_logging()` and obtains category-specific loggers using `get_logger()`.

| Category | File | Purpose |
|---|---|---|
| system | `system.log` | Application lifecycle and status |
| events | `events.log` | File activity and entropy results |
| alerts | `alerts.log` | Suspicious signals |
| errors | `errors.log` | Exceptions and failures |
| audit | `audit.log` | Reserved for audit records |

The configuration includes 5 MB rotation, 10-day retention and ZIP compression for rotated logs. These options are configured; their behaviour at the limits has not yet been tested.

Loguru is more useful than relying only on `print()` because it supports severity levels, file output, category routing and log management.

## 6. Exception handling

Entropy analysis may fail if a file disappears between the filesystem notification and the read, or if the application cannot access it.

The handler catches:
- `OSError` – operating-system and file-access errors.
- `ValueError` – invalid values, such as an invalid sample size.

It logs the exception with Loguru's `.exception()` method. This records the error and traceback, helping with later investigation.

## 7. Multiple modification events

One normal save operation can result in multiple filesystem notifications. Applications may write data in stages, and the operating system may report several changes.

This is not automatically a bug in Watchdog or our code. However, counting every notification as a separate suspicious action could inflate a future threat score and create false positives.

A later improvement is to add event debouncing or duplicate suppression and track unique files within a time window.

## 8. Configured detection settings not yet implemented

The configuration also contains:

```yaml
detection:
  time_window_seconds: 60
  modified_files_threshold: 20
```

These values are currently **configuration only**. Day 03 does not yet track the number of files modified during a 60-second window. The next detection phase will use event history to build behavioural detection.

## 9. Running and testing the application

Run the monitor from the project root:

```powershell
python -m src.main
```

Using `python -m src.main` lets Python resolve the top-level `app` package correctly in this project layout.

The Day 03 practical test verified creation, modification, rename/move and deletion events. It also verified entropy output and a high-entropy warning using synthetic test data. The final existing pytest suite reported **6 passed**; these tests cover the entropy functions and are not full integration tests for the Watchdog handler.

## Quick revision

| Concept | Remember |
|---|---|
| Observer | Watches scheduled directories |
| FileSystemEventHandler | Base class for handling filesystem events |
| `recursive=True` | Includes nested subdirectories |
| `on_modified()` | Runs when a modification event is delivered |
| 65,536 bytes | Current 64 KiB entropy sample size |
| 7.2 | Experimental high-entropy threshold |
| Loguru | Routes messages to separate log categories |
| `OSError` | Handles file and operating-system access failures |
| `.exception()` | Logs an exception with traceback information |
| Event debouncing | Future improvement to reduce duplicate event handling |
| Behavioural detection | Analyses patterns such as many file changes in a short time |

**Remember:** RDRS currently produces a high-entropy signal. It does not yet confirm ransomware or perform response actions.

**The Blue Notebook** – Learn → Understand → Practice → Document → Share.
