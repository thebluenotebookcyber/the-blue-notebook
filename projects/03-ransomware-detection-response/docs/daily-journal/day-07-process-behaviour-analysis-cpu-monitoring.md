# Day 07 – Daily Development Journal

**Date:** 30 December 2026  
**Project:** Ransomware Detection & Response System (RDRS)

## Today's objective

Add per-process CPU monitoring and sustained CPU behaviour analysis, integrate both components into the existing application loop, and validate that the existing project tests continue to pass.

## Work completed

1. Created `app/monitoring/cpu_monitor.py` using psutil to collect non-blocking per-process CPU measurements.
2. Used PID plus process creation time to distinguish process instances and avoid confusing reused PIDs.
3. Added `tests/test_cpu_monitor.py` and verified four CPU monitor tests.
4. Created `app/detectors/cpu_analyzer.py` to track CPU history separately for each process instance.
5. Added sustained high CPU evaluation with experimental threshold and duration settings.
6. Improved the analyzer with duplicate-alert suppression, sampling-gap validation and recovery handling.
7. Added seven initial analyzer tests and four additional tests for the new behaviours. All 11 analyzer tests passed.
8. Integrated CPU collection and analysis into the existing `src/main.py` monitoring loop.
9. Excluded Windows PID 0 (System Idle Process) from CPU detection signals.
10. Adjusted incomplete-collection handling so valid samples are still evaluated while skipped-process warnings remain visible.

## Validation results

- CPU monitor tests: **4 passed**.
- CPU analyzer tests: **11 passed**.
- Full project test suite after integration: **43 passed**.
- Python compilation check for `src/main.py`: completed without an error.
- Live application validation: initial snapshot contained 296 processes and was marked complete; filesystem monitoring and process lifecycle monitoring started; final run produced no CPU collection warnings or runtime errors and shut down cleanly with Ctrl+C.

An earlier live run showed one skipped process during CPU collection. This was handled as a partial-collection condition rather than a fatal error.

## What I learned

- Process CPU percentages can exceed 100% when a process uses multiple CPU cores.
- The first non-blocking CPU measurement initializes a baseline; a later sample is needed for a useful reading.
- PID alone is not a reliable long-lived process identity because PIDs can be reused.
- High CPU usage is an indicator, not proof of malicious activity.
- Sustained observations are more meaningful than one isolated spike, but polling gaps must be considered.
- Duplicate-alert suppression helps prevent repeated warnings for one continuing condition.
- Windows System Idle Process must not be interpreted as an ordinary high-CPU application.

## Issues encountered and resolved

The first integration attempt produced an `IndentationError` because the CPU initialization block was outside the `main()` function while subsequent statements remained indented. The block was re-indented, then compilation and the full test suite passed.

During live validation, one CPU collection reported a skipped process. The integration was improved to retain the warning but still analyze successfully collected process samples.

## Honest project status

The CPU monitor and analyzer are integrated and unit-tested. The application completed a normal live run. No real sustained-high-CPU alert was observed through the complete live application during today's validation, so end-to-end alert generation under a controlled high-CPU workload remains to be tested.

CPU thresholds are experimental lab settings. RDRS does not automatically terminate processes or perform destructive response actions.

## Next session

- Design a safe, controlled CPU-load validation.
- Verify that the integrated application logs one sustained CPU signal and suppresses duplicates.
- Begin correlating CPU behaviour with existing file activity and entropy signals only after validating the individual signals.
