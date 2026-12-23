# Day 03 – Phase 1 Integration: Monitoring, Entropy and Logging

## What I worked on

Today, I connected the foundation modules from Day 02 to the existing Watchdog file monitor. The goal was to make the monitor use the project configuration, calculate entropy when files change and write events to the correct Loguru log files.

## 1. Connected configuration

The application now loads settings from `config.yaml` using `load_config()`.

The monitor reads:
- The folders listed under `monitoring.watch_paths`.
- The entropy sample size.
- The high-entropy threshold.
- The simulation-mode setting for startup logging.

This keeps settings separate from the monitoring logic. The configured watch folder is created if it does not already exist.

## 2. Integrated Watchdog and entropy analysis

The `FileActivityHandler` now receives the event logger, alert logger, sample size and entropy threshold.

It handles these file events:
- `on_created` – records file creation.
- `on_modified` – calculates file entropy and records the result.
- `on_deleted` – records file deletion.
- `on_moved` – records the source and destination paths for a rename or move.

When a modified file's sampled entropy is greater than or equal to the configured threshold, RDRS writes a high-entropy warning to `alerts.log`.

The current configuration uses a sample size of 65,536 bytes (64 KiB) and an initial threshold of 7.2. These are experimental starting values, not validated ransomware-detection thresholds.

## 3. Integrated Loguru

The monitor now uses the category-based Loguru setup created on Day 02.

- `system.log` – startup, shutdown and monitoring status.
- `events.log` – file activity and entropy results.
- `alerts.log` – high-entropy signals.
- `errors.log` – file-analysis errors.
- `audit.log` – reserved for audit-related records.

The logger is configured for 5 MB rotation, 10-day retention and ZIP compression of rotated logs. The category routing and log output were exercised during testing; rotation, retention and compression limits have not yet been tested at their limits.

## 4. Error handling and shutdown

The modified-file handler catches `OSError` and `ValueError` if entropy analysis cannot be completed. It records the exception using Loguru's `.exception()` method, which includes traceback information.

The monitor also handles `Ctrl+C` by stopping the Observer and waiting for it to finish with `join()`.

## 5. Testing performed

Started the application from the project root with:

```powershell
python -m src.main
```

The module form is important in this project because `app` is a top-level package alongside `src`. Running `python .\\src\\main.py` did not resolve that package correctly in our test environment.

Used harmless test files inside `monitored_files` to verify:
- File creation.
- File modification and entropy calculation.
- High-entropy warning generation using synthetic byte data.
- File rename/move.
- File deletion.
- Live terminal output and entries in `events.log` and `alerts.log`.
- Graceful shutdown using `Ctrl+C`.

The synthetic high-entropy test returned an entropy value of 8.0000 and triggered the configured high-entropy warning.

The final automated test run completed with **6 passed**. These are the existing entropy unit tests; they do not yet constitute a full integration-test suite for every Watchdog handler.

## What I learned

- How to connect separate Python modules through imports and function calls.
- How configuration values are passed into a file event handler.
- How Watchdog events can trigger file entropy analysis.
- How Loguru routes messages to category-specific files.
- Why filesystem monitoring can report multiple modification events for one save operation.
- Why high entropy is a signal to investigate rather than proof of ransomware.
- Why a project should be started from its root with the correct Python module invocation.

## Current limitations

- The detection time window and modified-file threshold are present in `config.yaml`, but are not used by the current implementation.
- There is no event debouncing or duplicate-event suppression yet.
- Entropy analysis reads only the first configured sample of a file.
- High entropy alone can produce false positives for legitimate compressed or encrypted files.
- The monitor does not yet identify the process responsible for a file change.
- Simulation mode is logged, but no quarantine or response action has been implemented.
- The six passing tests cover entropy functions, not the complete monitoring workflow.

## Next steps

- Add focused tests for the file event handler and its error paths.
- Build event tracking and behavioural detection using a sliding time window.
- Add process metadata and database storage in later phases.
- Keep all testing restricted to harmless files in the dedicated monitored folder.

**The Blue Notebook**

Learn → Understand → Practice → Document → Share.
