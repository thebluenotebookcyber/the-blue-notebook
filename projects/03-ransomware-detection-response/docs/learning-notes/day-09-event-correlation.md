# Day 09 – Event Correlation: Combining Process, CPU and File Activity

## Learning objectives

- Understand why independent detection signals are often more useful when correlated.
- Distinguish event detection, event correlation and incident verdicts.
- Understand correlation windows and monotonic timestamps.
- Learn why a PID alone is not a durable process identity.
- Understand out-of-order event arrival and duplicate-alert suppression.
- Recognise the difference between temporal correlation and direct process attribution.
- Validate a multi-signal detector with unit tests and a controlled live workload.

## 1. What is event correlation?

Event correlation is the process of evaluating multiple events together to identify a pattern that may be more significant than any one event in isolation.

For example:
- A process starts.
- That same process sustains unusually high CPU usage.
- The monitored directory experiences rapid modifications.

Each event is a separate observation. When all three are observed within a defined time window, RDRS can raise a combined alert for investigation.

A single high-CPU event is not enough to identify ransomware. A rapid file-modification event is also not enough by itself. Combining independent signals can provide stronger investigative context.

## 2. Detection versus correlation versus verdict

These terms describe different stages:

| Term | Meaning in RDRS |
|---|---|
| Detection | An individual component identifies a condition, such as sustained high CPU or rapid file modifications. |
| Event | A normalized record describing that observation, including its type and relevant metadata. |
| Correlation | The correlator checks whether the required events belong together within the configured time window. |
| Alert | RDRS reports the combined evidence for investigation. |
| Verdict | An analyst or a more comprehensive decision process determines whether the activity is malicious. |

A correlated alert is not automatically a malware verdict. Legitimate software can produce high CPU usage and rapid file activity.

## 3. The three signals used by Day 09

### PROCESS_STARTED

The process tracker detects a process that appears after the initial process snapshot. The event includes process identity information, including PID and creation time.

The initial snapshot is a baseline. It does not generate a new-process event for every process already running when monitoring begins.

### SUSTAINED_HIGH_CPU

The CPU behaviour analyzer evaluates process-level CPU measurements over time. It emits a signal when the configured threshold and sustained-duration conditions are met.

The Day 09 controlled run reported an average CPU measurement of 98.75% for the test process. This is a measurement from the lab run, not a universal malicious-activity threshold.

### RAPID_FILE_MODIFICATION

The file activity detector aggregates distinct modified file paths within its own 60-second window. The controlled test reached the configured threshold of 20 distinct files.

The file detector reports aggregate activity in the monitored directory. It does not currently identify the process responsible for each modification.

## 4. Why use a correlation window?

Events do not necessarily arrive at exactly the same instant. Different monitoring components poll or receive callbacks on different schedules.

A correlation window defines how close in time the required observations must be to qualify as one pattern.

Day 09 uses:

```yaml
correlation:
  time_window_seconds: 15
```

This 15-second correlation window is separate from the file detector's 60-second aggregation window.

- The 60-second window answers: how many distinct files were modified within this period?
- The 15-second window answers: did the required process, CPU and file-activity signals occur close enough together to correlate?

These windows solve different problems and should not be confused.

## 5. Monotonic time versus wall-clock time

Wall-clock timestamps represent calendar time, such as a date and time shown in a log. They can be adjusted by clock synchronization or manual changes.

Monotonic time is designed for measuring elapsed time. It does not move backwards when the system clock is adjusted.

For correlation windows and elapsed durations, monotonic timestamps are appropriate because the correlator needs to compare intervals, not calendar dates.

A monotonic timestamp is meaningful within the running system's clock context; it should not be presented as a human-readable date/time without a separate wall-clock timestamp.

## 6. Why PID alone is not enough

A process ID identifies a running process at a particular time, but operating systems can reuse PIDs after a process exits.

Imagine:
1. Process A runs with PID 4000 and exits.
2. Later, Process B starts and receives PID 4000.
3. A delayed event from Process A is incorrectly matched to Process B if the system compares only PID.

RDRS uses a composite identity:

```text
(PID, process creation time)
```

Both values must match. The creation time helps distinguish two different process instances that happen to reuse the same PID.

## 7. Independent detectors and normalized events

Day 09 keeps the detectors independent:
- Process tracking remains responsible for process lifecycle events.
- CPU monitoring and behaviour analysis remain responsible for CPU signals.
- File activity detection remains responsible for file modification aggregation.

The integration layer in `src/main.py` normalizes the observations and forwards them to `EventCorrelator`.

This separation makes each detector easier to test and maintain. The correlator does not need to know how each detector collected its evidence; it evaluates the normalized event records.

## 8. Out-of-order events and buffering

Monitoring events can arrive in a different order from the order in which the underlying activity began.

For example, a file watcher callback may be processed before a CPU polling cycle emits its sustained-CPU event. A robust correlator should retain recent events and evaluate the available window when a new event arrives.

The Day 09 tests include a case where file activity events arrive before the process and CPU events. The correlator can still form the combined pattern when the remaining required events arrive within the valid window.

## 9. Duplicate-alert suppression

A file watcher may emit multiple modification callbacks while a burst is occurring. Without duplicate suppression, the same process-start and CPU episode could generate repeated correlated alerts.

The correlator uses a fingerprint based on the process identity and the relevant process-start and CPU event timestamps. This allows repeated file activity events from the same episode to be considered without repeatedly emitting the same correlation alert.

Deduplication should be designed carefully: suppressing duplicates must not hide a genuinely new process or a new CPU episode.

## 10. Temporal correlation is not direct attribution

This is one of the most important limitations in the current RDRS design.

The correlator can establish that:
- A process started.
- That same process identity produced a sustained high-CPU signal.
- Rapid file modification activity was observed in the monitored directory during the correlation window.

It cannot establish that the process itself modified those files, because the current file watcher records file activity but does not capture the responsible process identity.

Therefore, the alert explicitly states:

```text
File attribution: NOT_ATTRIBUTED_TO_PROCESS
```

This is more accurate than claiming that the process caused the file modifications. Direct attribution would require additional telemetry capable of linking file operations to a process.

## 11. Controlled live validation

The controlled validation tool, `tools/controlled_correlation_test.py`, performs harmless activity:
1. Starts as a normal Python process and prints its PID.
2. Generates bounded CPU activity.
3. Creates 20 temporary text files in the monitored directory.
4. Continues CPU activity briefly after file creation.
5. Waits for monitoring callbacks.
6. Removes only the temporary files created by the test.

The additional CPU period was important. An earlier attempt generated CPU activity for 12 seconds and then created the files, but the test process did not produce a sustained CPU signal in time. The adjusted test ran CPU activity for 13 seconds before file creation and continued for another 5 seconds afterwards.

### Successful live result

- Test process PID: 27784
- Average CPU: 98.75%
- Unique files: 20
- Correlation window: 15 seconds
- Evidence: `PROCESS_STARTED`, `SUSTAINED_HIGH_CPU`, `RAPID_FILE_MODIFICATION`
- File attribution: `NOT_ATTRIBUTED_TO_PROCESS`

The PID printed by the controlled script matched the PID in the correlated RDRS alert.

## 12. Automated test results

The full project test suite passed:

```text
59 passed in 5.35s
```

Python compilation also completed successfully for:
- `src/main.py`
- `app/detectors/event_correlator.py`
- `tools/controlled_correlation_test.py`

Automated tests validate deterministic logic. The separate controlled live run validates the integrated monitoring path under the tested conditions. Both forms of validation are useful, but neither alone proves production readiness.

## 13. Limitations and future improvements

- The correlation window and detection thresholds are experimental.
- High CPU and rapid file activity can occur during legitimate software operations.
- The current file activity telemetry does not attribute modifications to a process.
- Processes already present in the initial snapshot do not produce a new-process event.
- Polling and filesystem callbacks can have timing delays.
- A correlated alert should support investigation, not trigger an automatic malware verdict without additional safeguards.
- Future improvements could add process-aware file operation telemetry, richer process context, configurable correlation rules and tests for boundary conditions around the time window.

## Key takeaway

Event correlation combines independent observations into a more useful security alert. In Day 09, RDRS successfully correlated process start, sustained high CPU and rapid file modification activity for the controlled process within a 15-second window. The result is stronger investigative evidence, but it is not proof that the process directly modified the files or that the process is ransomware.

## Revision questions

1. What is the difference between an individual detection signal and a correlated alert?
2. Why does RDRS use separate 60-second file aggregation and 15-second correlation windows?
3. Why is monotonic time useful for measuring event windows?
4. Why does RDRS match both PID and process creation time?
5. How can a correlator handle events that arrive out of order?
6. Why is duplicate-alert suppression needed?
7. What does `NOT_ATTRIBUTED_TO_PROCESS` mean?
8. Why is a correlated alert not automatically a ransomware verdict?
9. What did the controlled Day 09 workload validate?
10. What additional telemetry would be needed to attribute file modifications directly to a process?
