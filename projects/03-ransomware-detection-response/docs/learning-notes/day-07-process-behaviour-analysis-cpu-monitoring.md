# Day 07 – Process Behaviour Analysis and CPU Monitoring

**Date:** 30 December 2026  
**Project:** Ransomware Detection & Response System (RDRS)

## Day 07 objective

Extend RDRS process monitoring with CPU usage measurements and a behaviour analyzer that can identify sustained high CPU activity. CPU usage is treated as an investigative signal, not proof of ransomware.

## Concepts learned

### 1. CPU usage is a behavioural indicator

CPU usage describes how much processor time a process or the system is consuming. A short spike can be normal: applications may compile code, render media, install updates or perform other intensive work.

A single high reading should not automatically trigger a malware verdict or process termination. RDRS evaluates repeated measurements over time and should correlate CPU activity with other signals, such as rapid file modification and high file entropy.

### 2. System CPU versus process CPU

System-wide CPU usage and per-process CPU usage are different measurements. With psutil, a process can report more than 100% because it may use multiple CPU cores. This is not necessarily invalid.

On Windows, PID 0 is the System Idle Process. Its reported CPU percentage represents idle processor time and must not be treated as a normal application process signal. The integration excludes PID 0 from CPU behaviour analysis.

### 3. Non-blocking CPU sampling

The CPU monitor uses psutil's process CPU percentage measurement with `interval=None`. The first call initializes the measurement baseline; a later call provides a measurement based on the elapsed time between calls. This avoids blocking the main monitoring loop for a sampling interval.

The monitor retains process objects and identifies process instances using `(pid, create_time)`, rather than PID alone, because operating systems can reuse PIDs.

### 4. CPUProcessMonitor

File: `app/monitoring/cpu_monitor.py`

Responsibilities:
- Enumerate running processes using `psutil.process_iter()`.
- Request PID, process name and creation time.
- Initialize the first CPU measurement for each process instance.
- Collect later CPU measurements.
- Handle expected process-access and lifecycle exceptions.
- Return samples together with `skipped_count` and `is_complete`.

An incomplete collection means one or more processes could not be measured. It does not mean every collected sample is invalid. The main application logs the incomplete-collection warning but still evaluates the valid samples.

### 5. CPUBehaviourAnalyzer

File: `app/detectors/cpu_analyzer.py`

The analyzer maintains a separate measurement history for each process instance. Its experimental defaults in the application are:
- CPU threshold: 80%.
- Sustained duration: 10 seconds.
- Maximum sample gap: 2 seconds.

The analyzer requires observations spanning the configured duration and checks that retained measurements meet the threshold. A sampling gap greater than the configured maximum resets the sustained observation. A below-threshold measurement clears the process history and active alert state.

The analyzer emits a `SUSTAINED_HIGH_CPU` signal once while the condition remains active. It suppresses duplicate alerts for that process instance and permits a later alert after recovery or a qualifying sampling gap.

These values are lab settings, not production thresholds or validated ransomware signatures. Sampling only provides observations at particular times; it cannot prove that CPU stayed continuously high between measurements.

### 6. Alert interpretation

A sustained high CPU signal is a reason to investigate the process, not to declare it malicious. Legitimate applications can use high CPU. Stronger context may come from correlated behaviours such as:
- Many distinct files modified in a short time.
- High entropy in modified file samples.
- Unusual process lifecycle or parent-child context.
- Additional endpoint telemetry.

RDRS currently logs the CPU signal. It does not automatically terminate processes, quarantine files or perform a destructive response.

## Implementation summary

### CPU monitor

Added `CPUProcessMonitor` to collect per-process CPU measurements with non-blocking sampling and process-instance tracking.

### CPU behaviour analyzer

Added `CPUBehaviourAnalyzer` to track sustained high CPU measurements, validate sampling continuity, suppress duplicate signals and reset after recovery.

### Main application integration

Updated `src/main.py` to:
1. Import and initialize the CPU monitor and analyzer.
2. Poll CPU measurements approximately once per second inside the existing monitoring loop.
3. Exclude Windows PID 0 from CPU analysis.
4. Log incomplete collection warnings while still evaluating available samples.
5. Write newly generated sustained CPU signals to the alert logger.

The application continues to use its existing process lifecycle polling and filesystem observer.

## Validation

### Automated tests

The Day 07 CPU-focused tests passed:
- CPU process monitor: 4 tests.
- CPU behaviour analyzer: 11 tests.

The full project suite passed **43 tests**:
- Activity detector: 7.
- CPU behaviour analyzer: 11.
- CPU process monitor: 4.
- Entropy: 6.
- Process monitor: 7.
- Process tracker: 8.

The full suite was run after integration and passed: **43 passed**.

### Live application validation

Ran `python -m src.main` on Windows. The application:
- Collected an initial process snapshot of 296 processes, marked complete.
- Started filesystem monitoring.
- Continued process lifecycle polling.
- Ran the CPU monitoring loop without a runtime error in the final validation run.
- Stopped cleanly with Ctrl+C.

An earlier run reported one skipped process during CPU collection. The integration was then adjusted to evaluate valid samples even when a collection is incomplete, while logging the skipped-process count.

No sustained CPU alert was observed during the final normal-use run. This is expected and does not demonstrate an end-to-end high-CPU alert scenario. The analyzer's detection behaviour is currently verified by unit tests.

## Limitations and next improvements

- CPU thresholds and timing values are experimental and require tuning against benign workloads and controlled test scenarios.
- A CPU signal alone is not a ransomware verdict.
- Polling can miss short-lived behaviour between samples.
- The monitor does not yet correlate a CPU signal with a specific file modification.
- PID 0 is excluded; other operating-system processes may still need explicit classification or filtering.
- The current live validation did not produce a real sustained-high-CPU alert through the complete application.
- Future work should test controlled benign CPU load, verify end-to-end alert logging, and correlate CPU activity with file activity and entropy before considering any combined scoring.

## Key takeaway

Day 07 adds a tested CPU behaviour signal to RDRS. The system now collects process CPU measurements and identifies sustained high usage without treating a single spike as proof of malware. The next engineering step is stronger end-to-end validation and correlation with the existing file activity and entropy signals.
