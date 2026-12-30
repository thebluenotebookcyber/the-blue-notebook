# Day 09 – Multi-Signal Event Correlation and Live Validation

## Objective

Connect the independently operating process, CPU and file-activity detectors through a correlation layer. Validate that RDRS can combine related signals observed within a configurable time window and produce one evidence-based alert.

## Work completed

1. Added a configurable correlation window to `config.yaml`:
   - `correlation.time_window_seconds: 15`
   - Kept this separate from the file-activity detector's 60-second aggregation window.
2. Implemented `EventCorrelator` in `app/detectors/event_correlator.py`.
3. Kept process lifecycle, CPU behaviour and file activity detection independent. `src/main.py` normalizes their outputs and forwards events to the correlator.
4. Correlated three event types:
   - `PROCESS_STARTED`
   - `SUSTAINED_HIGH_CPU`
   - `RAPID_FILE_MODIFICATION`
5. Matched process identity using both PID and process creation time to reduce the risk of confusing different processes after PID reuse.
6. Used monotonic timestamps for elapsed-time correlation.
7. Added validation and regression tests, including a case where file activity events arrive before the process and CPU events.
8. Added a harmless controlled workload at `tools/controlled_correlation_test.py` to generate CPU activity and 20 temporary text files from the same process.
9. Ran the full automated test suite, Python compilation checks and a live end-to-end test.
10. Committed and pushed the implementation to the repository's `main` branch.

## Correlation logic

A correlated alert is generated when the correlator has all three required event types within the configured 15-second window and the process-start and sustained-CPU events refer to the same process identity.

The file activity signal is an aggregate observation from the monitored directory. The current file watcher does not identify which process performed each file modification. Therefore, the alert explicitly records:

`file_activity_attribution = NOT_ATTRIBUTED_TO_PROCESS`

This is an important limitation and prevents RDRS from claiming direct process-to-file attribution that its telemetry does not establish.

## Live validation

The first controlled attempt confirmed process-start and file-activity monitoring, but did not produce a sustained CPU signal for the workload PID. The workload timing was adjusted so CPU activity continued after the test files were created. This gave the CPU analyzer additional observation time while keeping the signals within the correlation window.

### Successful controlled workload

- Test process PID: `27784`
- Initial CPU workload: 13 seconds
- Temporary files created: 20
- Additional CPU workload after file creation: 5 seconds
- Temporary files were removed by the test script after validation.

### Correlated application alert

The RDRS application produced the following live result:

```text
CORRELATED SUSPICIOUS ACTIVITY:
PID: 27784
Average CPU: 98.75
Unique files: 20
Correlation window: 15.0 seconds
File attribution: NOT_ATTRIBUTED_TO_PROCESS
Evidence: [
    'PROCESS_STARTED',
    'SUSTAINED_HIGH_CPU',
    'RAPID_FILE_MODIFICATION'
]
```

The process PID printed by the workload matched the PID in the correlated alert. The alert included all three expected evidence types.

The application also logged a separate sustained high-CPU signal for PID `5860` with an average of `92.65%`. Its cause was not investigated as part of this controlled test; it must not be classified as malicious or benign without further evidence.

## Automated verification

Full test suite:

```text
59 passed in 5.35s
```

Python compilation check:

```powershell
python -m py_compile src\main.py app\detectors\event_correlator.py tools\controlled_correlation_test.py
```

The command completed without syntax errors.

## Git verification

Commit:

```text
14968fe
Add multi-signal event correlation and live validation
```

Push confirmation:

```text
bf0c361..14968fe  main -> main
```

The implementation files, configuration, tests and controlled validation tool were pushed successfully to `main`.

## Outcome

**Day 09 completed.** RDRS successfully combined process-start, sustained high-CPU and rapid file-modification signals into a single correlated alert during a controlled live test. All 59 automated tests passed, compilation checks succeeded and the code was pushed to GitHub.

## Limitations and next considerations

- Correlation is evidence aggregation, not a definitive ransomware verdict.
- File modifications are not directly attributed to the process in the current implementation.
- The 15-second correlation window and CPU/file thresholds are experimental lab settings and need broader validation.
- A process that was already running in the initial process snapshot is part of the baseline; a `PROCESS_STARTED` event is generated for processes observed starting after monitoring begins.
- High CPU can be legitimate. Additional process context and further detection signals are needed before response actions.
- The separate high-CPU alert for PID `5860` remains an observation requiring investigation.

## Daily reflection

Today I connected multiple independent detection components without merging their responsibilities. The live alert demonstrated how separate pieces of telemetry can become more meaningful when evaluated together. I also learned to distinguish temporal correlation from direct attribution: the process was active during the file-activity burst, but the current watcher cannot prove that it modified those files.
