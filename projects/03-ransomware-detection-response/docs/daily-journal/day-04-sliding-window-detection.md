# Day 04 – Sliding-Window Detection and Alert Deduplication

## What I worked on

Today, I added the first behavioural detection component to RDRS. The goal was to identify a burst of file modifications by counting distinct file paths inside a configurable time window, then avoid writing the same rapid-activity alert repeatedly during one suspicious burst.

The implementation is a heuristic signal for investigation. It does not identify ransomware with certainty.

## 1. Added the activity detector

Created `app/detectors/activity_detector.py` with an `ActivityDetector` class.

The detector receives two settings from `config.yaml`:

- `time_window_seconds: 60`
- `modified_files_threshold: 20`

It stores modification timestamps and file paths in a `collections.deque`. When a new modification is recorded, it removes entries older than the configured window and counts the distinct file paths still in the queue.

The detector uses `time.monotonic()` to measure elapsed time. A monotonic clock is suitable for measuring durations because it is not affected by wall-clock adjustments.

## 2. Counted unique files instead of raw events

A file can generate more than one modification notification. Counting every notification as a separate file would inflate the activity count.

The detector therefore reports both:

- `event_count` – number of modification records currently in the window.
- `unique_file_count` – number of distinct file-path strings currently in the window.

The suspicious-activity condition becomes true when the unique-file count is greater than or equal to the configured threshold.

This reduces inflation from repeated notifications for the same path. The current implementation compares the path strings as supplied by Watchdog; it does not yet normalize paths for case or alternate path representations.

## 3. Integrated the detector with the file monitor

Updated `src/main.py` to:

- Read the time-window and unique-file threshold from configuration.
- Create one `ActivityDetector` instance for the running monitor.
- Pass that instance to `FileActivityHandler`.
- Record a modification when Watchdog reports a file modification.
- Log the current unique-file count.
- Write a rapid-file-modification warning when the detector reports a newly triggered alert.

The existing entropy calculation remains in place. Activity and entropy are separate signals; normal test text can trigger the activity threshold without triggering the high-entropy threshold.

## 4. Added alert deduplication

The detector now tracks whether an alert is already active for the current suspicious state.

- `suspicious` indicates whether the unique-file threshold is currently met.
- `alert_triggered` indicates whether this event caused a new threshold crossing that should be logged.
- `alert_active` prevents repeated alerts while the detector remains in the suspicious state.

The alert state can reset when a later modification event causes the sliding-window count to fall below the threshold. Because this is event-driven, the detector does not reset itself during a period with no new file modifications. A later improvement could add scheduled expiry or a dedicated state-management mechanism.

## 5. Automated tests

Added `tests/test_activity_detector.py` to test:

- Modification event counting.
- Threshold detection.
- Expiration of old events.
- Behaviour below the threshold.
- Repeated modifications to the same path.
- One alert per suspicious burst.
- A fresh alert after the previous state resets.

The expiry tests use pytest's `monkeypatch` to control the monotonic clock. This avoids waiting in real time and makes the tests deterministic.

Final test command:

```powershell
python -m pytest -v
```

**Result: 13 passed.**

The application module was also checked with:

```powershell
python -m py_compile .\\src\\main.py
```

It completed without errors.

## 6. Live integration test

Started the application from the project root:

```powershell
python -m src.main
```

The startup output confirmed:

- Monitoring folder: `monitored_files`
- Simulation mode: `True`
- Activity detection: 20 distinct files within 60 seconds

Then created 25 harmless synthetic text files in a second PowerShell terminal. The live output showed the unique-file count increasing from 1 to 25.

Observed behaviour:

| Files processed | Observed result |
|---|---|
| 1–19 | No rapid-file-modification warning |
| 20 | One rapid-file-modification warning |
| 21–25 | No duplicate rapid-file-modification warnings |

The alert log contained exactly one new rapid-file-modification warning for this run. The synthetic text files had entropy values around 4.26–4.32, so they did not trigger the high-entropy warning.

The monitor was stopped with `Ctrl+C`. The generated `dedup-test-*.txt` files were removed, and a follow-up PowerShell check returned no matching files.

## What I learned

- A sliding window keeps only recent events for a defined duration.
- A deque is useful for appending new records and removing expired records from the oldest end.
- `time.monotonic()` is appropriate for measuring elapsed time.
- Raw event count and distinct-file count measure different things.
- Repeated notifications for one file should not automatically count as multiple affected files.
- Detection state and alert emission are separate: a condition can remain suspicious without needing a new alert every time.
- Unit tests can control time with `monkeypatch` instead of relying on real sleeps.
- A successful integration test demonstrates that the components work together for the tested scenario; it does not validate the heuristic against real ransomware.

## Current limitations

- The threshold of 20 distinct files within 60 seconds is an experimental starting heuristic, not a validated ransomware rule.
- A legitimate application can modify many files quickly and trigger a false positive.
- The detector uses exact path strings and does not normalize case or equivalent path representations.
- The alert state is recalculated only when a new modification event arrives; it does not expire automatically while the folder is idle.
- Watchdog may report duplicate or closely spaced events. Unique-path counting reduces repeated-path inflation but does not implement full event debouncing.
- The detector does not yet correlate activity with process metadata, database records, a combined threat score or incident response.
- High entropy and rapid file activity are signals to investigate, not proof of ransomware.
- Simulation mode remains enabled. No destructive response action is performed.

## Next steps

- Review the detector's path handling and event lifecycle as the detection engine grows.
- Add process metadata and persistent event storage.
- Build combined detection and threat scoring only after the underlying signals are tested.
- Continue using harmless synthetic files in the dedicated monitored folder.

**The Blue Notebook**

Learn → Understand → Practice → Document → Share.
