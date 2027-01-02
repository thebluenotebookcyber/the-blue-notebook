# RDRS System Architecture

## 1. Purpose of this document

This document explains how the current Ransomware Detection and Response System (RDRS) is structured, how its components communicate, and what happens from application startup through suspicious-activity alert generation and storage.

It is written as both an engineering reference and an interview-preparation resource. The goal is not only to name the libraries used, but to explain the responsibility of each module and the reason it exists.

> **Implementation accuracy:** This document describes the code currently integrated in the repository. RDRS identifies and correlates suspicious behaviour; it does not currently confirm that an endpoint is infected, attribute file changes to a specific process, quarantine files, terminate processes, or perform automated containment.

## 2. Project overview

RDRS is a Python-based, simulation-first endpoint monitoring and suspicious-behaviour detection project. It observes configured folders, periodically collects process information and CPU measurements, evaluates selected behavioural patterns, correlates related events, enriches resulting alerts with risk context, and optionally stores those alerts in SQLite.

The project uses multiple signals because a single observation is not enough to establish malicious activity:

- **File activity:** a high number of distinct file paths modified within a configured time window.
- **File entropy:** Shannon entropy calculated from the first configured sample of a modified file.
- **Process lifecycle:** processes newly observed between complete process snapshots.
- **CPU behaviour:** sustained high CPU usage observed for an individual process instance.
- **Correlation:** a process-start event, sustained-high-CPU event, and rapid-file-modification event occurring within the configured correlation window.

The current correlation rule produces an alert only when all three supported event types match. Entropy is currently logged as a separate signal; it is not an input to the event correlator or risk score.

## 3. Technology and component responsibilities

| Technology / component | Responsibility |
|---|---|
| Python | Application language and runtime |
| Watchdog | Receives filesystem notifications for configured directories |
| psutil | Collects process metadata and per-process CPU measurements |
| PyYAML | Loads the YAML configuration file |
| Loguru | Routes terminal and categorized rotating log output |
| SQLite | Persists enriched alert records locally |
| pytest | Runs automated unit and integration-oriented tests |

### Application entry point

`src/main.py` is the application composition layer. It loads configuration, creates the detectors and monitoring components, starts the filesystem observer, runs periodic process and CPU collection, and connects generated events to correlation, enrichment, logging, and persistence.

The entry point coordinates components; the individual modules contain most of the focused logic.

### Core modules

- `app/core/config.py`: loads `config.yaml` and validates required sections, types, numeric ranges, threshold ordering, risk-point rules, and optional persistence settings.
- `app/core/entropy.py`: calculates Shannon entropy for byte data and for a bounded sample read from a file.
- `app/core/logger.py`: configures Loguru terminal output and separate rotating log files.

### Monitoring modules

- `app/monitoring/process_monitor.py`: collects metadata for currently running processes.
- `app/monitoring/process_tracker.py`: compares complete process snapshots to identify newly observed and missing process instances.
- `app/monitoring/cpu_monitor.py`: obtains successive non-blocking CPU measurements for tracked process instances.

### Detection and alert modules

- `app/detectors/activity_detector.py`: tracks file modifications in a sliding time window and counts distinct paths.
- `app/detectors/cpu_analyzer.py`: detects sustained high CPU usage for an individual process instance.
- `app/detectors/event_correlator.py`: matches process-start, CPU, and rapid-file-modification events within a time window.
- `app/detectors/alert_enricher.py`: assigns configurable risk points and severity, creates an alert identifier, and adds evidence and investigation recommendations.

### Storage

- `app/storage/alert_store.py`: initializes the SQLite alerts table and provides alert save and retrieval operations.

## 4. High-level architecture

The following diagram shows the main data flow. File entropy is deliberately shown as a separate branch because it is not currently fed into correlation.

```mermaid
flowchart TD
    A[config.yaml] --> B[Configuration loader and validator]
    B --> C[src/main.py]

    C --> D[Watchdog filesystem observer]
    C --> E[ProcessMonitor and ProcessTracker]
    C --> F[CPUProcessMonitor and CPUBehaviourAnalyzer]

    D --> G[ActivityDetector]
    D --> H[Shannon entropy calculation]
    H --> I[High-entropy log signal]

    G --> J[RAPID_FILE_MODIFICATION event]
    E --> K[PROCESS_STARTED event]
    F --> L[SUSTAINED_HIGH_CPU event]

    J --> M[EventCorrelator]
    K --> M
    L --> M

    M --> N[Correlated suspicious-activity signal]
    N --> O[AlertEnricher]
    O --> P[Enriched alert]
    P --> Q[Loguru alert and investigation logs]
    P --> R[SQLite AlertStore]
```

This is a logical architecture diagram, not a claim that every signal is combined. In particular, the entropy branch currently ends at logging.

## 5. Application startup sequence

When the application is started with:

```powershell
python -m src.main
```

the following sequence takes place:

1. **Load and validate configuration.** `load_config()` reads the project configuration. Invalid required settings cause configuration loading to fail before monitoring starts.
2. **Create the alert enricher.** The risk-scoring configuration is passed to `AlertEnricher`.
3. **Initialize logging.** Loguru is configured for terminal output and categorized files under `logs/`.
4. **Initialize optional persistence.** If `alert_persistence.enabled` is true, the configured database path is resolved relative to the project root and an `AlertStore` is initialized. Initialization errors are logged.
5. **Initialize event correlation.** `EventCorrelator` receives the configured correlation window. A thread lock protects calls that add events to the shared correlator.
6. **Initialize process and CPU components.** The process tracker, CPU monitor, and CPU behaviour analyzer are created.
7. **Collect the initial process snapshot.** The first complete snapshot establishes the process-tracker baseline; it does not generate process-start events for every process already running.
8. **Create the file activity detector and filesystem observer.** Configured watch directories are created if necessary, and Watchdog is scheduled to monitor them recursively.
9. **Start monitoring.** The observer starts, then the main loop periodically refreshes process and CPU observations.

The main loop sleeps briefly between checks. Process and CPU collection each use a one-second polling interval in the current implementation.

## 6. Filesystem monitoring and entropy

### 6.1 Filesystem events

`FileActivityHandler` receives Watchdog callbacks:

- `on_created`: logs file creation.
- `on_modified`: processes file modification activity, evaluates the activity window, calculates entropy, and logs relevant signals.
- `on_deleted`: logs file deletion as a warning.
- `on_moved`: logs rename or move activity.

Directory callbacks are ignored by the file-specific handlers.

### 6.2 Sliding-window activity detection

`ActivityDetector` stores modification observations in a deque. Each observation contains a monotonic timestamp and a file-path string.

For each modification it:

1. Adds the current observation.
2. Removes observations older than the configured window.
3. Builds a set of paths still represented in the window.
4. Counts the distinct paths.
5. Marks the activity suspicious when the count is at least the configured threshold.

The current configuration uses **20 distinct paths within 60 seconds**. Repeated modification notifications for one path do not count as multiple distinct files. The detector triggers its threshold-crossing notification once while the suspicious state remains active; it can trigger again after the count falls below the threshold and later crosses it again.

A suspicious result is submitted to the event correlator as `RAPID_FILE_MODIFICATION`.

### 6.3 Entropy analysis

`calculate_file_entropy()` reads at most the configured sample size from the beginning of a file. The current sample size is **65,536 bytes (64 KiB)**.

Shannon entropy is calculated from the byte-frequency distribution:

`H(X) = -Σ p(x) log₂ p(x)`

The theoretical range for byte entropy is 0 to 8 bits per byte. The current high-entropy logging threshold is **7.2**.

High entropy can be associated with encrypted or compressed content, but it is not proof of ransomware. Legitimate archives, media, and encrypted files can also have high entropy. In the current application, a high-entropy result is logged as a standalone signal; it does not create a correlated event and does not contribute risk points.

## 7. Process lifecycle monitoring

### 7.1 Process metadata collection

`ProcessMonitor.collect_processes()` uses `psutil.process_iter()` to collect available metadata, including:

- PID and parent PID
- Process name and executable path
- Username
- Process creation time
- Resident memory usage, when available

Processes that disappear during collection or cannot be accessed are counted as skipped. The result includes an `is_complete` flag.

### 7.2 Snapshot comparison

`ProcessTracker` compares successive complete snapshots. It identifies a process instance using the pair:

`(pid, create_time)`

Using creation time as well as PID helps distinguish separate process instances if an operating system reuses a PID.

The initial complete snapshot establishes a baseline. Later complete snapshots can produce:

- `PROCESS_STARTED`: a process instance is present in the new snapshot but not the previous one.
- `PROCESS_MISSING`: a previously observed process instance is absent from the new snapshot.

Incomplete snapshots are ignored so that a partial collection does not incorrectly replace the previous baseline. The current process polling interval is one second.

A limitation of polling is that a process that starts and exits between snapshots may not be observed.

## 8. CPU behaviour monitoring

### 8.1 CPU measurement collection

`CPUProcessMonitor` uses psutil's non-blocking `cpu_percent(interval=None)` measurements. The first call initializes a measurement for a process; subsequent calls provide a measurement based on the interval since the previous call.

Tracked process objects are keyed by `(pid, create_time)`. Process objects are removed from the tracking map only after a complete collection, avoiding cleanup based on a partial view of the process list.

The application polls CPU usage once per second and excludes PID 0 from the samples passed to the analyzer.

### 8.2 Sustained high CPU analysis

`CPUBehaviourAnalyzer` keeps a time-ordered history for each process instance. The current application configuration passed directly by `main.py` is:

- CPU threshold: **80%**
- Sustained duration: **10 seconds**
- Maximum sample gap: **4 seconds**

The analyzer requires observations to remain at or above the threshold for the sustained duration. A sample below the threshold clears the observation history. A gap greater than the configured maximum also resets the observation, because the system should not assume continuous high CPU activity when measurements are missing for too long.

When the condition is met, the analyzer emits `SUSTAINED_HIGH_CPU` with the process identity, average CPU measurement, threshold, and duration. It suppresses repeated emissions for the same process while the alert remains active.

The analyzer class has a default maximum sample gap of two seconds, but `main.py` explicitly passes four seconds. The integrated application therefore uses four seconds.

## 9. Event correlation

The `EventCorrelator` accepts three event types:

- `PROCESS_STARTED`
- `SUSTAINED_HIGH_CPU`
- `RAPID_FILE_MODIFICATION`

The configured correlation window is **15 seconds**.

For a correlated signal, the correlator requires:

1. A process-start event.
2. A sustained-high-CPU event for the same process identity, matched by PID and creation time.
3. A rapid-file-modification event.
4. All three event timestamps to fit within the same correlation window.

Events can arrive from different execution contexts, so the correlator sorts retained events by timestamp and rejects events that are already outside the active window. A lock in `main.py` protects calls that add events to the shared correlator.

When all three signals match, the correlator emits `CORRELATED_SUSPICIOUS_ACTIVITY`. The output includes the PID, process creation time, average CPU, distinct modified-file count, correlation window, evidence labels, and latest event timestamp.

### Important attribution limitation

The file activity event contains a count of distinct paths, not a verified process identity. The current system therefore sets:

`file_activity_attribution = "NOT_ATTRIBUTED_TO_PROCESS"`

The process-start and CPU signals refer to the same process instance, but the file changes are only temporally correlated. The implementation does **not** prove that this process modified those files.

The current deduplication fingerprint is based on process identity, process-event timestamp, and CPU-event timestamp. It does not include the file-event timestamp. This is an implementation detail to consider when improving correlation behaviour.

## 10. Alert enrichment and risk scoring

When the correlator emits a completed suspicious-activity signal, `submit_correlation_event()` passes it to `AlertEnricher`.

The enricher validates the CPU measurement and file count, then calculates points using the configured CPU and file-activity rules.

Current configured rules:

| Signal | Moderate | High | Critical |
|---|---:|---:|---:|
| Average CPU threshold | 80% | 90% | 95% |
| CPU points | 20 | 35 | 50 |
| Distinct file count threshold | 20 | 40 | 100 |
| File activity points | 20 | 35 | 50 |

The CPU points and file-activity points are added to produce a risk score from 0 to 100. The validator checks that configured points are non-negative and non-decreasing and that the combined maximum does not exceed 100.

Severity is assigned by the current implementation as follows:

- **HIGH:** risk score is at least 80.
- **MEDIUM:** risk score is at least 60 but below 80.
- **LOW:** risk score is below 60.

Although `low_minimum` is present in the YAML configuration and validated, the current `_determine_severity()` method does not use it. It returns LOW for every score below the medium threshold. This behaviour should be kept in mind when explaining or revising the scoring design.

The enriched alert includes a generated alert ID, risk score, severity, risk factors, an evidence summary, investigation recommendations, and investigation context. Its wording explicitly states that the correlated signals are suspicious and require investigation; they do not confirm ransomware.

Process-start context is used for correlation but does not independently add risk points.

## 11. Alert logging and SQLite persistence

### 11.1 Logging

`logger.py` configures Loguru to write INFO-level messages to the terminal and categorized log files under `logs/`:

- `system.log`
- `events.log`
- `alerts.log`
- `errors.log`
- `audit.log`

File logs rotate at 5 MB, are retained for 10 days, and are compressed. The application uses separate logger bindings for system, event, and alert messages.

### 11.2 SQLite storage

When persistence is enabled, `AlertStore` initializes the local SQLite database and creates an `alerts` table if it does not already exist.

The table stores:

- `alert_id`: primary key
- `severity`
- `risk_score`
- `pid`
- `created_at`: UTC ISO-formatted timestamp
- `alert_data`: JSON representation of the enriched alert

The store validates required alert fields and risk-score bounds before saving. SQL values are passed using parameterized queries. Connections are managed with context managers, and the SQLite connection uses a ten-second timeout / busy timeout.

The store supports saving an alert, retrieving one alert by ID, and retrieving recent alerts with a configurable positive limit.

If saving an alert fails with a handled SQLite or data-validation error, the application logs the persistence failure and continues processing the alert. Persistence is optional and can be disabled in configuration.

The database file is local runtime data and should not be committed as source code.

## 12. Configuration and reliability

The application reads settings from `config.yaml`. The configuration loader validates required sections and values before the monitoring components are started.

Validation includes:

- Required application, monitoring, entropy, detection, correlation, and risk-scoring sections.
- Correct types for strings, booleans, lists, and positive integers.
- Finite numeric values; booleans are not accepted as numeric values.
- Entropy threshold bounds from 0 through 8.
- Positive detection and correlation windows.
- Strictly increasing risk thresholds and severity thresholds.
- Non-negative, non-decreasing risk points and a maximum combined score of 100.
- Optional alert-persistence settings and a non-empty database path when persistence is enabled.

The process monitor and CPU monitor report incomplete collections rather than silently treating missing process data as a complete view. The process tracker preserves its previous baseline when a process snapshot is incomplete. CPU tracking similarly avoids pruning tracked process objects after incomplete collection.

These safeguards reduce incorrect conclusions from partial telemetry, but they do not eliminate missed events or operating-system access limitations.

## 13. Current boundaries: what RDRS does and does not do

### Implemented in the current application

- Recursive monitoring of configured directories.
- Logging of file create, modify, delete, and move events.
- Sample-based Shannon entropy calculation and high-entropy logging.
- Sliding-window detection based on distinct modified paths.
- Periodic process metadata collection and process lifecycle comparison.
- Per-process CPU sampling and sustained high-CPU analysis.
- Time-window correlation of process-start, CPU, and rapid-file-modification signals.
- Risk scoring, severity assignment, evidence summaries, and investigation recommendations.
- Categorized rotating logs.
- Optional SQLite persistence and historical alert retrieval.
- Configuration validation and automated tests.

### Not implemented or not established by current telemetry

- Confirmed ransomware or malware classification.
- Direct attribution of modified files to a specific process.
- Entropy-based event correlation or entropy-based risk points.
- File-content recovery or backup restoration.
- Process termination, file quarantine, network isolation, or other automated containment.
- A production endpoint agent, central management service, or distributed event pipeline.
- A web dashboard or REST API.
- Detection effectiveness validated against a representative ransomware dataset.

The `simulation_mode` setting is currently logged during startup. It does not activate a response engine; no automated response action is implemented.

## 14. How to explain RDRS in an interview

### A concise project explanation

"RDRS is a Python-based endpoint monitoring and suspicious-behaviour detection project. It monitors configured directories with Watchdog, evaluates rapid file modifications using a sliding time window, and calculates sample-based file entropy as an additional logged signal. In parallel, it uses psutil to collect process snapshots and CPU measurements. It tracks process instances using PID and creation time, detects sustained high CPU usage, and correlates process-start, CPU, and rapid-file-modification events within a configurable time window. When those signals match, the system enriches the result with a risk score, severity, evidence, and investigation recommendations, then logs and optionally stores the alert in SQLite. The current version is detection and investigation focused: it does not prove file-to-process attribution or perform automated containment."

### If asked why the project uses multiple signals

"Each individual signal has benign explanations. High entropy can occur in compressed files, rapid file changes can come from legitimate bulk operations, and high CPU can be caused by normal workloads. Correlating independent observations in a time window can provide stronger investigation context than relying on one heuristic alone. Even then, the result is treated as suspicious activity, not proof of ransomware."

### If asked how process identity is handled

"I use both PID and process creation time as the process-instance key. A PID can be reused after a process exits, so PID alone is not a sufficiently stable identity for comparing snapshots or matching CPU events."

### If asked whether the system automatically stops ransomware

"No. The current version focuses on monitoring, behavioural signals, correlation, alert enrichment, and persistence. Automated containment is not implemented. Keeping response actions out of the current build avoids claiming that a detection signal is a confirmed malware verdict."

## 15. Suggested next technical documents

The architecture document is the entry point for the deeper module-by-module explanations. The next documents should cover:

1. File monitoring and entropy.
2. Process monitoring and lifecycle tracking.
3. CPU monitoring and sustained-behaviour analysis.
4. Event correlation and process identity.
5. Alert enrichment and risk scoring.
6. SQLite alert persistence.
7. Configuration validation, logging, and reliability.

Each document should explain the relevant code, design decisions, data structures, edge cases, tests, limitations, and interview questions with written answers.

---

**Project:** The Blue Notebook — Ransomware Detection & Response System  
**Documentation type:** Technical architecture and interview reference  
**Implementation scope:** Current integrated repository code
