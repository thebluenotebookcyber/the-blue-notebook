# Ransomware Detection & Response System

This project is being built to monitor file activity and identify changes that could be suspicious.

The first stage is a basic file activity monitor. Later stages will add detection logic, alerts, and safe response features.

## Current status

**Stage 1: Basic file monitoring — working**

The current program detects:
- File creation
- File modification
- File deletion
- File renaming or moving

It writes events to the terminal and to `logs/activity.log`.

**Important:** This version is a file activity monitor. It does not detect ransomware yet.

## Requirements

- Python 3.10 or later
- Watchdog 7.1.1

## Setup on Windows

Open a terminal in this project folder and run:

```powershell
python -m venv venv
.\venv\Scripts\python.exe -m pip install -r requirements.txt
```

## Run

```powershell
.\venv\Scripts\python.exe src/main.py
```

The program monitors the `monitored_files` folder. Keep it running, then create, edit, rename, or delete a test file inside that folder.

Press `Ctrl+C` to stop the monitor.

## Project structure

```text
03-ransomware-detection-response/
├── docs/
│   └── daily-journal/
├── logs/
├── monitored_files/
├── src/
│   └── main.py
├── tests/
├── .gitignore
├── README.md
└── requirements.txt
```

## What's next

- Study normal file activity and how ransomware-like behaviour can differ.
- Add a simple rule to identify unusually frequent file changes.
- Test the rule with harmless test files.
- Add alerts and carefully scoped response actions.
- Document each stage and its test results.

All testing will be done in the dedicated `monitored_files` folder using harmless sample files.