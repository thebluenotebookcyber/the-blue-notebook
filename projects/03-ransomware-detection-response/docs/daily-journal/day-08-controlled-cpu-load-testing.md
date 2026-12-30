# Day 08 – Controlled CPU Load Testing and Detection Validation

## Objective

Validate the CPU behaviour analyzer with a controlled workload, then confirm that the full RDRS application can detect and log the same workload.

## Work completed

1. Created a harmless CPU load generator under `tests/lab/cpu_load_generator.py`. It launches a separate worker process, performs bounded calculations and stops after its configured duration.
2. Created a live detection test under `tests/lab/cpu_detection_test.py`. It samples the worker using psutil and passes real measurements to `CPUBehaviourAnalyzer`.
3. Added a regression test for sustained high CPU under irregular sampling.
4. Corrected the analyzer's initial history-duration calculation so it checks the observed span before trimming the history.
5. Ran the complete automated test suite.
6. Started the actual RDRS application and launched the controlled worker from a second terminal.
7. Matched the worker PID from the generator output to the PID in the application's sustained CPU alert.

## Key implementation learning

The regression test exposed an edge case in the analyzer's history handling. The observed duration was being calculated after older samples had been removed, which could prevent the initial sustained interval from reaching the configured duration. The logic was changed to calculate the initial observed span before trimming history.

## Validation evidence

### Automated tests

```text
44 passed in 4.67s
```

### Controlled worker

```text
CPU test worker started.
Worker PID: 28860
Test duration: 15 seconds
CPU test worker completed successfully.
```

### Full application alert

```text
WARNING | SUSTAINED HIGH CPU SIGNAL:
PID: 28860
Average CPU: 98.27%
Threshold: 80.0%
Duration: 10.0 seconds
```

The worker PID matched exactly between the generator and the RDRS application log. This is the key end-to-end validation result.

### Additional observations

- The application also logged a sustained high-CPU signal for PID `3152` with an average of `91.34%`. Its cause was not investigated during this test; it must not be labelled malicious or a false positive without further evidence.
- One CPU collection cycle reported one skipped process. RDRS continued evaluating the available measurements.
- The application started with a complete initial snapshot of 295 processes and shut down cleanly.

## Outcome

**Day 08 validation completed.** The standalone live test and the full application integration test both produced sustained CPU detection. The exact PID match confirms that the integrated application detected the controlled worker. The full suite passed all 44 tests.

## Limitations and follow-up

- The 80% threshold and 10-second duration remain experimental lab settings.
- High CPU is a behavioural indicator, not a malware verdict.
- The extra alert for PID 3152 needs investigation before drawing conclusions.
- Partial CPU collection must remain visible in logs.
- CPU activity is not yet correlated into a validated multi-signal ransomware verdict with file activity and entropy.

## Daily reflection

Today I moved beyond unit tests and verified the actual monitoring application with a real, harmless workload. Matching PID `28860` in both terminals gave concrete evidence that the integrated CPU detection path works under the tested conditions.

