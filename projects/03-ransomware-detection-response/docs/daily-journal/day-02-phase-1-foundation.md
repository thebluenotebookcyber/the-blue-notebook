# Day 02 – Phase 1: Project Foundation

## What I worked on

Today, I continued building the Ransomware Detection and Response System (RDRS).

The goal was to prepare the application foundation and build a few core components before connecting them to the existing file-monitoring program.

## 1. Project structure

Created a modular application structure to keep different parts of the project organised.

```text
app/
├── api/
├── core/
├── dashboard/
├── database/
├── detectors/
└── reports/

data/
tests/
config.yaml
```

The API, dashboard, database, detector and report folders are currently placeholders for later phases.

## 2. Configuration management

Created `config.yaml` to store application settings, including:

- Application name and simulation mode.
- Folder paths to monitor.
- Entropy sample size and threshold.
- Detection time window and modified-file threshold.

Created `app/core/config.py` to load these settings using PyYAML. The loader also checks whether the configuration file exists and whether the loaded YAML content is a dictionary.

## 3. Shannon entropy detector

Created `app/core/entropy.py`.

Implemented:

- Shannon entropy calculation for byte data.
- File entropy calculation.
- Binary file reading.
- Sample-size validation.

Tested the calculation with empty data, repeated bytes, normal text and evenly distributed byte values.

One important lesson: high entropy does not automatically mean ransomware. Encrypted and compressed files can also have high entropy, so entropy must be treated as one detection signal rather than a verdict.

## 4. Logging system

Created `app/core/logger.py` using Loguru.

Configured five log categories:

- `system.log`
- `events.log`
- `alerts.log`
- `errors.log`
- `audit.log`

Also configured:

- Log rotation at 5 MB.
- Retention for 10 days.
- ZIP compression for rotated logs.
- Category-based routing.

The category routing was tested and the five log files were created. The rotation, retention and compression settings are configured but have not yet been tested at their limits.

## 5. Automated testing

Created `tests/test_entropy.py` with six test cases covering:

- Empty data.
- Repeated data.
- High-entropy data.
- Normal text.
- File entropy calculation.
- Invalid sample size.

Ran the test suite using:

```powershell
python -m pytest -v
```

**Result: 6 tests passed.**

## What I learned

- How Shannon entropy measures uncertainty in byte data.
- Why files are read in binary mode for entropy calculation.
- How YAML settings can be loaded into Python objects.
- How Loguru separates and manages application logs.
- How pytest checks expected behaviour.
- Why ransomware detection needs multiple signals and careful testing.

## Current status

The Phase 1 foundation modules have been created and individually tested.

The earlier Watchdog-based file monitor in `src/main.py` is still a separate working implementation. The new configuration, entropy and logging modules have not yet been integrated into that monitor.

The database, behavioural detection engine, threat scoring, API, dashboard, reports and Docker deployment are still pending.

## Next steps

- Review and integrate the new modules with the existing file monitor.
- Add database storage.
- Build behavioural detection using a sliding time window.
- Add threat scoring and safe, simulation-first response handling.
- Continue testing with harmless files in the dedicated monitored folder.

**The Blue Notebook**

Learn → Understand → Practice → Document → Share.
