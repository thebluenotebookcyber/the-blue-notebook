# Day 06 – Learning Notes: Process Lifecycle Monitoring

These notes explain how RDRS moved from a one-time process snapshot to polling-based process lifecycle observation.

## 1. Why a one-time snapshot is insufficient

A process snapshot records processes visible at one collection point. A startup-only snapshot cannot show processes that start or disappear after that moment.

For ongoing observation, RDRS needs to collect successive snapshots and compare them.

## 2. Polling-based process monitoring

**Polling** means checking for information at regular intervals.

RDRS currently uses a one-second process polling interval. On each eligible loop iteration, it calls the process collector, then compares the returned records with the previous complete snapshot.

The main loop uses `time.monotonic()` to measure elapsed time between polling checks. Monotonic time is appropriate for elapsed-duration measurement because it is not affected by ordinary wall-clock adjustments.

The loop sleeps for 0.1 seconds between checks. This keeps the loop responsive while scheduling process collection approximately once per second. It does not guarantee that every process will be observed.

## 3. Snapshot comparison

RDRS uses `ProcessTracker` in `app/monitoring/process_tracker.py`.

The tracker:
1. Builds a map of process records.
2. Uses the process identity key to compare snapshots.
3. Reports identities present only in the current snapshot as `PROCESS_STARTED`.
4. Reports identities present only in the previous snapshot as `PROCESS_MISSING`.
5. Replaces its baseline only after a complete snapshot.

The first complete snapshot establishes the baseline and does not produce start events because there is no earlier snapshot to compare.

## 4. Process identity and PID reuse

A PID can be reused after a process exits. Therefore, comparing only PIDs can confuse two different process instances.

RDRS uses a composite key:

`(pid, create_time)`

The creation time helps distinguish a later process that receives a previously used PID. Special system entries may expose unusual or unavailable creation-time values, so process identity still needs careful interpretation.

## 5. What PROCESS_STARTED and PROCESS_MISSING mean

- **PROCESS_STARTED** means a process identity was present in the current snapshot but not in the previous baseline. It is a newly observed process, not necessarily a process whose exact start time is known.
- **PROCESS_MISSING** means a process identity was present in the previous snapshot but absent from the current snapshot. It does not prove why or exactly when the process disappeared.

These are snapshot-difference events, not a substitute for authoritative operating-system process auditing.

## 6. Polling limitations

A process can start and terminate entirely between two snapshots. If it is absent from both snapshots, polling may not observe it at all.

Polling also introduces repeated enumeration overhead. Shortening the interval may improve observation frequency but increases collection activity and still cannot guarantee detection of every short-lived process.

Event-based telemetry can complement polling. Examples include:
- Windows Security Event ID 4688: process creation, when the relevant audit policy is enabled.
- Windows Security Event ID 4689: process termination, when configured and available.
- Sysmon Event ID 1: process creation, when Sysmon is installed and configured.
- Sysmon Event ID 5: process termination, when Sysmon is installed and configured.

Event-based visibility depends on correct configuration, event retention and collection. RDRS has not implemented event-log ingestion yet.

## 7. Handling incomplete snapshots

The process collector now returns a dictionary containing:
- `processes`: collected process records.
- `skipped_count`: number of process records skipped due to handled per-process exceptions.
- `is_complete`: whether no such per-process exceptions were caught.

The tracker accepts an `is_complete` argument. If it is false, the tracker returns no events and preserves its previous baseline.

This avoids treating a partial collection as if all omitted processes had disappeared.

The completeness flag is a practical safeguard, not a guarantee of a perfectly atomic operating-system snapshot. A failure while enumerating the process iterator itself may still need separate handling.

## 8. Polling integration in main.py

The application now:
1. Initializes `ProcessTracker`.
2. Collects an initial process snapshot.
3. Establishes a baseline if that snapshot is complete.
4. Checks the elapsed time in the main loop using `time.monotonic()`.
5. Collects another snapshot approximately every second.
6. Logs newly observed and missing process records.
7. Preserves the baseline when a snapshot is incomplete.

The process collector's return type changed from a list to a dictionary with collection metadata. The main application reads the `processes` and `is_complete` fields.

## 9. Polling vs event-based monitoring

| Polling | Event-based |
|---|---|
| Periodically compares snapshots | Consumes events generated by an operating-system or monitoring source |
| Relatively straightforward to implement with psutil | Requires an event source and suitable configuration |
| Can miss short-lived processes between polls | Can capture short-lived activity when events are generated and collected |
| Repeated enumeration has overhead | Event collection, storage and retention have their own overhead |

Neither approach is automatically complete. A robust design may combine them and document gaps in telemetry.

## 10. Live validation

The application was started with `python -m src.main`.

During the controlled test:
- The initial snapshot contained 296 process records.
- The snapshot was marked complete.
- The configured polling interval was 1.0 second.
- RDRS logged newly observed processes, including OpenConsole.exe, powershell.exe, chrome.exe and two python.exe process instances.
- RDRS also logged missing process instances, including a previous chrome.exe PID and the two python.exe instances.
- The application stopped cleanly with Ctrl+C.

The Chrome observation showed a previous Chrome PID becoming missing and a different Chrome PID being newly observed. This is consistent with the tracker treating distinct process identities separately.

The test demonstrated snapshot-difference logging on the live Windows system. It did not measure detection accuracy across all process activity or prove that every short-lived process would be observed.

## 11. Automated tests

The focused tracker suite contains eight tests covering:
- Initial baseline creation.
- Newly observed processes.
- Missing processes.
- PID reuse.
- Unchanged snapshots.
- Multiple changes.
- Ignoring an incomplete snapshot without changing the baseline.
- Resuming comparison after a later complete snapshot.

The process-monitor suite contains seven tests, including handling of AccessDenied, NoSuchProcess and ZombieProcess.

The complete project test command was:

```powershell
python -m pytest -v
```

**Result: 28 passed.**

The automated tests validate the existing detector, entropy, process collector and tracker components. The live run separately demonstrated that the integrated application logged process snapshot differences.

## 12. Current limitations

- Polling can miss processes that start and terminate between snapshots.
- A newly observed process is not necessarily malicious.
- A missing process does not prove termination or explain the reason.
- The one-second polling interval is currently hard-coded in `main.py`.
- The collector's completeness flag does not guarantee an atomic snapshot.
- Event-based Windows telemetry has not yet been integrated.
- Process lifecycle records are logged but are not yet persisted to a database.
- The current process metadata does not attribute a file modification to a specific process.

## 13. Key takeaways

- A snapshot is a view of running processes at one collection point.
- Polling compares successive snapshots.
- PID plus creation time helps distinguish process instances.
- Incomplete snapshots should not replace a valid baseline.
- Polling may miss short-lived processes.
- Process start and missing observations provide context, not a malware verdict.
- Event-based telemetry can complement polling but requires configuration and collection.

**The Blue Notebook**

Learn → Understand → Practice → Document → Share.
