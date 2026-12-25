# Day 04 – Learning Notes: Sliding Windows, Unique Files and Alert Deduplication

These notes explain the first behavioural detection component added to the Ransomware Detection and Response System (RDRS).

## 1. What is a sliding time window?

A sliding window is a time range that moves forward as new events arrive. Instead of counting every file modification since the application started, the detector considers only events that occurred within the most recent configured period.

In RDRS, the current configuration is:

```yaml
detection:
  time_window_seconds: 60
  modified_files_threshold: 20
```

This means the detector checks how many distinct file paths have modification records within the latest 60 seconds. When the count reaches 20, it raises a suspicious-activity signal.

The window is sliding because its start and end move as time advances and new events are recorded.

## 2. Why monitor the number of distinct files?

One file can produce several filesystem modification notifications. If every notification is counted as a separate affected file, one file could inflate the activity count.

For example:

| Modification records | Raw event count | Distinct file count |
|---|---:|---:|
| `a.txt`, `b.txt`, `c.txt` | 3 | 3 |
| `a.txt`, `b.txt`, `a.txt` | 3 | 2 |
| `a.txt`, `b.txt`, `a.txt`, `c.txt` | 4 | 3 |

RDRS keeps both values:
- `event_count` measures the number of modification records in the window.
- `unique_file_count` measures the number of distinct path strings in the window.

The threshold uses `unique_file_count`, not `event_count`.

This reduces inflation caused by repeated notifications for the same path. It is not full event debouncing: repeated events are still stored in the queue, and path strings are not yet normalized.

## 3. Why use deque?

Python's `collections.deque` is a double-ended queue. It supports efficient appending at one end and removing items from the other end.

The detector stores records in this form:

```python
(timestamp, file_path)
```

New modification records are appended. Since records are added in time order, the oldest record is at the front. When it falls outside the configured window, the detector removes it with `popleft()`.

This is a good fit for a simple time-ordered event queue.

## 4. Why use time.monotonic()?

`time.monotonic()` returns a clock value that only moves forward. It is designed for measuring elapsed time.

A wall clock can change because of clock synchronization or manual adjustment. Elapsed-time calculations should not depend on those changes.

The detector compares the current monotonic time with the oldest event timestamp:

```python
current_time - oldest_timestamp
```

If the difference is greater than the configured window, that event is expired and removed.

The detector does not need the timestamp to represent a calendar date. It only needs a reliable duration measurement.

## 5. How the activity detector works

The `ActivityDetector` class in `app/detectors/activity_detector.py` follows this sequence when `record_modification(file_path)` is called:

1. Read the current monotonic time.
2. Append the timestamp and file path to the deque.
3. Remove records older than the configured time window.
4. Build a set of the remaining path strings to count distinct files.
5. Compare the distinct-file count with the configured threshold.
6. Decide whether this event caused a new alert.
7. Return the counts and detection state to the caller.

Simplified logic:

```python
unique_files = {
    path for timestamp, path in recent_events
}

file_count = len(unique_files)
suspicious = file_count >= modified_files_threshold
```

A Python set stores unique values, so repeated identical path strings contribute only one item to the count.

## 6. Suspicious state versus a newly triggered alert

These two values have different meanings:

| Field | Meaning |
|---|---|
| `suspicious` | The current unique-file count meets or exceeds the threshold. |
| `alert_active` | The detector has already entered the alert state. |
| `alert_triggered` | This event caused a new threshold crossing and should generate a warning. |

The alert condition is:

```python
alert_triggered = suspicious and not alert_active
```

This prevents the application from writing the same warning for every additional modification while the detector remains suspicious.

The caller in `src/main.py` checks `alert_triggered` before logging the rapid-file-modification warning.

### Important state-reset limitation

The detector updates its state only when `record_modification()` is called. If the folder becomes idle, no new call occurs to remove expired records or reset `alert_active`.

When a later modification arrives, expired records are removed and the count is recalculated. If the count falls below the threshold, the alert state resets. A subsequent new burst can then trigger another alert.

This is event-driven expiry, not automatic time-based expiry. A future design could use a scheduled cleanup or a separate state-management mechanism if automatic reset during idle periods is required.

## 7. How this connects to Watchdog

Watchdog remains responsible for reporting filesystem notifications. RDRS connects the components as follows:

```text
Watchdog modification event
          |
          v
FileActivityHandler.on_modified()
          |
          v
ActivityDetector.record_modification(path)
          |
          v
Prune expired records
          |
          v
Count distinct file paths
          |
          v
Check threshold and alert state
          |
          v
Log a new alert only when alert_triggered is True
```

The existing entropy calculation still runs for modified files. The activity detector and entropy calculation provide separate signals.

## 8. Understanding the threshold

The current threshold is 20 distinct file paths within 60 seconds.

This is an experimental starting value for the learning project. It is not a universal ransomware threshold and has not been validated against a representative dataset.

A normal backup, synchronization tool, software update or bulk file operation could modify many files quickly. That activity may trigger the same heuristic.

The signal means: **investigate this burst of file activity**. It does not mean: **ransomware has been confirmed**.

## 9. Automated testing with pytest

The activity detector has focused unit tests in `tests/test_activity_detector.py`.

The tests cover:
- Event counting.
- Threshold crossing.
- Expiry of old records.
- Activity below the threshold.
- Repeated modification of the same path.
- One alert per suspicious burst.
- A new alert after the previous state resets.

The expiry tests use pytest's `monkeypatch` to replace `time.monotonic()` with a controlled clock value. This makes the tests fast and repeatable without waiting for real time to pass.

Run the complete test suite from the project root:

```powershell
python -m pytest -v
```

Day 04's final result was **13 passed**: 7 activity-detector tests and 6 entropy tests.

## 10. Integration test result

The application was started from the project root:

```powershell
python -m src.main
```

Twenty-five harmless synthetic text files were created in `monitored_files` while the monitor was running.

Observed result:
- The distinct-file count increased from 1 to 25.
- The first rapid-activity warning appeared when the count reached 20.
- No duplicate rapid-activity warning appeared for files 21–25.
- The test text entropy remained around 4.26–4.32, below the configured high-entropy threshold.
- The monitor stopped cleanly with `Ctrl+C`.
- The generated test files were removed afterward.

This verifies the tested integration path. It does not establish detection accuracy against real ransomware.

## Quick revision

| Concept | Remember |
|---|---|
| Sliding window | Considers only recent events in a moving time range |
| `deque` | Stores ordered event records and removes old records from the front |
| `time.monotonic()` | Measures elapsed time without relying on wall-clock time |
| Raw event count | Number of modification records in the window |
| Unique-file count | Number of distinct path strings in the window |
| Python set | Helps count distinct path strings |
| Threshold | Current experimental rule: 20 distinct paths in 60 seconds |
| `suspicious` | The threshold is currently met |
| `alert_triggered` | A new alert should be emitted for this threshold crossing |
| Alert deduplication | Avoids repeating the same alert during one active suspicious state |
| `monkeypatch` | Lets tests control the clock deterministically |
| False positive | Legitimate activity incorrectly triggers a suspicious signal |

**Remember:** Rapid file modification is a behavioural signal, not proof of ransomware. RDRS is still a simulation-first learning project.

**The Blue Notebook** – Learn → Understand → Practice → Document → Share.
