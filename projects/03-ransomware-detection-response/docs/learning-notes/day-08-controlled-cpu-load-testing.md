# Day 08 – Controlled CPU Load Testing and Detection Validation

## Learning objectives

- Generate a controlled, time-limited CPU workload for safe testing.
- Measure CPU usage for an individual process with psutil.
- Understand why a single CPU reading is not enough for sustained-behaviour detection.
- Validate the configured CPU threshold and observation duration.
- Confirm that the real RDRS application produces an alert for the test process.
- Distinguish a detection signal from a malware verdict.

## 1. Why controlled workload testing matters

Unit tests can verify the logic of a detector using prepared samples. A live workload test adds another layer: it creates a real operating-system process, collects its CPU measurements and passes those measurements into the analyzer.

The workload used in this lab is a harmless Python calculation loop. It runs in a separate child process for a fixed period and then exits. It does not encrypt, modify or delete files.

## 2. Generating CPU activity safely

The lab script `tests/lab/cpu_load_generator.py` starts a multiprocessing worker. The worker repeatedly performs a small calculation until its time limit is reached. The parent process waits for it and has a timeout-based termination fallback.

A time limit is important: test workloads should be bounded and should not continue consuming resources after validation.

## 3. Measuring per-process CPU usage

RDRS uses psutil to collect process-level CPU measurements. With non-blocking sampling (`cpu_percent(interval=None)`), the first call establishes a baseline; a later call provides a measurement over the elapsed interval.

A process CPU percentage is not the same as total system CPU percentage. Process readings can exceed 100% on systems where a process uses more than one logical CPU. Interpret the value according to the measurement type rather than assuming that values above 100% are invalid.

## 4. Sustained behaviour versus a short spike

A single high reading may be caused by ordinary activity such as software compilation, updates or media processing. The RDRS analyzer therefore checks whether CPU readings remain at or above the configured threshold over an observation period.

The current experimental application settings used in this validation were:
- CPU threshold: 80%.
- Sustained observation duration: 10 seconds.
- Maximum sample gap: 2 seconds.

These values are lab configuration, not production-ready thresholds or universal ransomware indicators.

## 5. Why sampling gaps matter

A detector should not treat widely separated readings as proof of continuous high CPU activity. RDRS uses a maximum sample-gap setting to avoid joining observations across an excessive gap. Day 08 also added a regression test for irregular sampling to ensure that the initial observed duration is evaluated before old history is trimmed.

## 6. Live validation layers

The validation was performed in two stages:

1. **Standalone analyzer validation:** a controlled worker was sampled with psutil, and the measurements were passed to `CPUBehaviourAnalyzer`.
2. **Full application validation:** the actual RDRS application was started in one terminal, and the controlled worker was launched from a second terminal. The application's integrated monitoring loop detected the worker and logged a sustained CPU alert.

The matching worker PID is important evidence that the application alert corresponded to the controlled test process.

## 7. Recorded validation results

- The controlled worker ran for 15 seconds and completed successfully.
- The standalone test produced live CPU readings around the configured threshold and emitted a `SUSTAINED_HIGH_CPU` signal.
- The full application logged a sustained CPU signal for worker PID `28860`.
- The application reported an average CPU measurement of `98.27%`, against an `80.0%` threshold over `10.0` seconds.
- The worker script independently reported PID `28860`, confirming the end-to-end match.
- The full automated test suite passed: **44 passed in 4.67 seconds**.

The application also logged a separate sustained high-CPU signal for PID `3152`. Its relationship to the controlled worker was not established, so it should be treated as an additional observation requiring investigation—not automatically labelled malicious or a false positive.

The application reported one skipped process during a CPU collection cycle and continued evaluating the measurements it could collect. Processes can exit or become inaccessible during enumeration; partial collection should be visible in logs and should not be mistaken for complete telemetry.

## 8. Important limitations

- High CPU usage is not proof of ransomware or malware.
- Legitimate workloads can remain CPU-intensive.
- The configured threshold and duration are experimental and require broader baseline testing.
- Polling can miss short-lived activity between collection cycles.
- The CPU signal is not yet a validated combined verdict correlated with file modifications and file entropy.
- A partial collection means some process measurements were unavailable.

## 9. Key takeaway

Day 08 validated the full CPU detection path using a harmless controlled workload: workload generation, process-level measurement, sustained-duration analysis, alert generation and matching the alert PID to the test worker. The result demonstrates that the integrated RDRS application can detect this configured behaviour in a lab. It does not establish malware classification accuracy or production readiness.

## Revision questions

1. Why is a controlled workload useful when testing a detector?
2. Why is the first non-blocking `cpu_percent()` call treated as a baseline?
3. Why should a short CPU spike not trigger a sustained-behaviour alert?
4. What does the maximum sample gap protect against?
5. Why is a sustained high-CPU signal not a malware verdict?
6. What evidence confirmed that RDRS detected the controlled worker?

