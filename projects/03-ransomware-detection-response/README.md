# Ransomware Detection & Response System

The Ransomware Detection and Response System (RDRS) is a learning project focused on monitoring file activity and identifying behaviour that may be suspicious.

The project is being built in small stages. Testing will use harmless sample files inside the dedicated `monitored_files` folder. Response actions will remain in simulation mode while the system is being developed.

## Current status

### Basic file monitoring — working

The initial Watchdog-based program in `src/main.py` detects:

- File creation
- File modification
- File deletion
- File renaming or moving

It writes activity to the terminal and `logs/activity.log`.

**This initial program is a file activity monitor. It does not detect ransomware by itself.**

### Phase 1 foundation — implemented and individually tested

The following modules have been created:

- `config.yaml` — application and detection settings.
- `app/core/config.py` — loads settings from YAML.
- `app/core/entropy.py` — calculates Shannon entropy for byte data and files.
- `app/core/logger.py` — configures category-based logging with rotation, retention and compression.
- `tests/test_entropy.py` — automated tests for entropy calculations.

The latest test run completed successfully: **6 tests passed**.

These new foundation modules have not yet been integrated into the existing file-monitoring program.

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
│   └── reports/
├── data/
├── docs/
│   └── daily-journal/
├── logs/
├── monitored_files/
├── src/
│   └── main.py
├── tests/
│   └── test_entropy.py
├── config.yaml
├── .gitignore
├── README.md
└── requirements.txt
```

Some folders are placeholders for later development.

## Requirements

- Python 3.12 or later
- Dependencies listed in `requirements.txt`

## Setup on Windows

Open PowerShell in this project folder and run:

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

## Run the initial file monitor

```powershell
python src/main.py
```

The program monitors the `monitored_files` folder. Keep it running, then create, edit, rename or delete a harmless test file inside that folder.

Press `Ctrl+C` to stop the monitor.

## Run the tests

```powershell
python -m pytest -v
```

## Safety and testing

- Use only harmless test files in the dedicated `monitored_files` folder.
- Do not run real ransomware or malware.
- Keep simulation mode enabled while developing and testing response features.
- High entropy or high file activity alone does not prove ransomware. These signals need to be considered together and tested against normal activity.

## Next steps

- Integrate the Phase 1 modules with the existing file monitor.
- Add database storage for events and alerts.
- Build behavioural detection using a sliding time window.
- Add threat scoring and safe, simulation-first response handling.
- Develop the REST API, dashboard and reports.
- Add automated integration tests and Docker deployment.

## Project journal

Development notes are recorded in `docs/daily-journal/`.

**The Blue Notebook**

Learn → Understand → Practice → Document → Share.


## Learning and interview preparation

The project documentation is being maintained alongside development:

- [Daily journal](docs/daily-journal/) – what was built, tested and completed each day.
- [Learning notes](docs/learning-notes/) – concepts explained in beginner-friendly language, with revision points.
- [RDRS interview preparation](docs/interview-preparation/rdrs-interview-preparation.md) – project and technical interview questions with answers, expanded as each phase is completed.

The interview guide is a separate, cumulative document. New day-wise questions and answers will be added as the project grows.
