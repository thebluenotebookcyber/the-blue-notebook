# Ransomware Detection & Response System (RDRS)

The Ransomware Detection and Response System (RDRS) is a simulation-first learning project focused on monitoring file activity and identifying behaviour that may be suspicious for ransomware.

The project is being built in small, testable stages. Testing uses harmless sample files inside the dedicated `monitored_files` folder. Response actions remain in simulation mode while the system is being developed.

## Current status

### File monitoring, behavioural detection and process snapshot — integrated

The Watchdog-based monitor in `src/main.py` currently:

- Monitors configured folders and nested directories.
- Records file creation, modification, deletion and rename/move events.
- Calculates Shannon entropy for modified files using a configured sample.
- Routes system, event, alert and error messages through Loguru.
- Collects a one-time startup snapshot of process metadata with psutil and logs the process count and collection timestamp.
- Handles rapid file activity using a sliding time window.
- Counts distinct file-path strings rather than treating every modification notification as a separate file.
- Suppresses repeated rapid-activity alerts while the detector remains in the same suspicious state.

### Current detection settings

The current experimental configuration uses:

- Entropy sample size: 65,536 bytes (64 KiB).
- High-entropy threshold: 7.2.
- Rapid-activity window: 60 seconds.
- Rapid-activity threshold: 20 distinct file paths.

These values are starting heuristics for this learning project. They have not been validated against a representative dataset and are not proof of ransomware.

High entropy can occur in legitimate compressed or encrypted files. Rapid file changes can also be caused by backups, synchronization tools, updates or other normal bulk operations. The signals should prompt investigation, not an automatic malware verdict.

### Automated tests

The current test suite includes:

- `tests/test_entropy.py` — six entropy tests.
- `tests/test_activity_detector.py` — seven activity-detector tests.
- `tests/test_process_monitor.py` — four process-monitor tests.

Latest test result: **17 passed** (6 entropy, 7 activity-detector and 4 process-monitor tests).

Run the tests from the project root:

```powershell
python -m pytest -v
```

## Project structure

```text
03-ransomware-detection-response/
├── app/
│   ├── api/
│   ├── core/
│   │   ├── config.py
│   │   ├── entropy.py
│   │   └── logger.py
│   ├── dashboard/
│   ├── database/
│   ├── detectors/
│   │   └── activity_detector.py
│   ├── monitoring/
│   │   └── process_monitor.py
│   └── reports/
├── data/
├── docs/
│   ├── daily-journal/
│   ├── learning-notes/
│   └── interview-preparation/
├── logs/
├── monitored_files/
├── src/
│   └── main.py
├── tests/
│   ├── test_activity_detector.py
│   ├── test_entropy.py
│   └── test_process_monitor.py
├── config.yaml
├── .gitignore
├── README.md
└── requirements.txt
```

Some folders remain placeholders for later development.

## Requirements

- Python 3.12 or later.
- Dependencies listed in `requirements.txt`.

## Setup on Windows

Open PowerShell in this project folder and run:

```powershell
python -m venv venv
.\\venv\\Scripts\\Activate.ps1
python -m pip install -r requirements.txt
```

## Run RDRS

From the project root, activate the virtual environment and run:

```powershell
python -m src.main
```

The module invocation is used so Python can resolve the top-level `app` package in this project layout.

The application monitors the folder or folders configured in `config.yaml`. Use harmless test files only inside the dedicated monitored folder while testing.

Press `Ctrl+C` to stop the monitor.

## Safety and testing

- Use only harmless synthetic test files in the dedicated `monitored_files` folder.
- Do not run real ransomware or malware.
- Keep simulation mode enabled while developing and testing response features.
- Do not treat high entropy or rapid file activity alone as proof of ransomware.
- Review the detector's limitations and false-positive risks before interpreting an alert.

## Planned development

The following capabilities remain planned or under development:

- Periodic process-snapshot refresh and process start/stop monitoring.
- SQLite storage for filesystem events, process snapshots, alerts and incidents.
- Combined detection logic and weighted threat scoring.
- Safe evidence handling and simulation-first response workflows.
- REST API.
- Live dashboard.
- JSON and CSV reports.
- Broader integration testing and Docker deployment.

Only features that have been implemented and tested should be described as complete.

## Project documentation

- [Daily journal](docs/daily-journal/) – what was built, tested and completed each day.
- [Learning notes](docs/learning-notes/) – beginner-friendly explanations and revision material.
- [RDRS interview preparation](docs/interview-preparation/rdrs-interview-preparation.md) – cumulative project and technical interview questions with written answers.

### Latest development entries

- [Day 05 – Process monitoring and metadata collection](docs/daily-journal/day-05-process-monitoring-and-metadata.md)
- [Day 05 – Processes, PIDs and psutil learning notes](docs/learning-notes/day-05-processes-pids-and-psutil.md)

- [Day 03 – Phase 1 integration](docs/daily-journal/day-03-phase-1-integration.md)
- [Day 04 – Sliding-window detection and alert deduplication](docs/daily-journal/day-04-sliding-window-detection.md)
- [Day 03 – Monitoring, entropy and logging notes](docs/learning-notes/day-03-monitoring-entropy-and-logging.md)
- [Day 04 – Sliding-window and unique-file detection notes](docs/learning-notes/day-04-sliding-window-and-unique-file-detection.md)

**The Blue Notebook**

Learn → Understand → Practice → Document → Share.
