# Day 02 – Learning Notes: RDRS Foundation

These notes cover the concepts I worked with while building the first foundation modules of the Ransomware Detection and Response System (RDRS).

## 1. Configuration files

A configuration file keeps settings separate from the application code. In this project, `config.yaml` stores settings such as:

- The application name and simulation mode.
- Which folder should be monitored.
- The sample size and threshold used for entropy checks.
- The detection time window and modified-file threshold.

The Python module `app/core/config.py` uses PyYAML to read this file.

### Important Python detail

`yaml.safe_load(file)` parses YAML data into normal Python objects such as dictionaries, lists, strings, numbers and booleans. We use `safe_load` rather than the unrestricted YAML loader.

The loader also checks that the file exists and that the loaded result is a dictionary.

## 2. Shannon entropy

Entropy is a way to measure uncertainty or randomness in data.

For byte data, Shannon entropy is calculated as:

\[
H(X) = -\sum_{i=1}^{n} p_i \log_2(p_i)
\]

Here, each (p_i) is the probability of a byte value appearing in the sample.

- A sample containing only one repeated byte has entropy 0.
- A sample with byte values distributed evenly has entropy close to 8 bits per byte.
- Ordinary text often has a lower value than compressed or encrypted data.

Our implementation in `app/core/entropy.py` counts byte frequencies, calculates each byte's probability and applies the formula.

### Why read files in binary mode?

Entropy is calculated from byte values, not decoded characters. Opening a file with `rb` reads its raw bytes and avoids text-decoding assumptions.

### Why use a sample size?

Reading only the first configured number of bytes limits the amount of data read for a quick check. It is more lightweight, but it also means the sample may not represent the entire file.

### Important detection limitation

High entropy is not proof of ransomware. Compressed files, encrypted files, archives and some legitimate formats can also have high entropy. It should be combined with other behavioural signals.

## 3. Logging

Logs are records of what an application does. They help developers investigate behaviour, errors and events.

Our `app/core/logger.py` uses Loguru and defines five categories:

- `system` – application lifecycle and system messages.
- `events` – observed file or application events.
- `alerts` – detection alerts.
- `errors` – failures and exceptions.
- `audit` – records of important actions.

The logger writes each category to its own file. It is configured to rotate at 5 MB, retain logs for 10 days and compress rotated files into ZIP archives.

The category routing and creation of the five log files were tested. The rotation, retention and compression limits are configured but have not yet been tested at their limits.

## 4. Automated testing with pytest

Automated tests check whether code behaves as expected.

Our `tests/test_entropy.py` currently checks:

1. Empty input returns 0 entropy.
2. Repeated bytes return 0 entropy.
3. Evenly distributed byte values produce high entropy.
4. A normal text sample produces a lower value.
5. File entropy can be calculated from a file.
6. An invalid sample size raises a `ValueError`.

Run the tests from the project root:

```powershell
python -m pytest -v
```

The latest run completed with **6 passed**.

## 5. What is implemented and what is not

Implemented and individually tested:

- YAML configuration loader.
- Shannon entropy functions.
- Category-based logging setup.
- Six entropy unit tests.

Not yet integrated or implemented:

- Connecting these modules to the existing Watchdog monitor.
- Database storage.
- Behaviour-based detection.
- Threat scoring and incident response.
- REST API, dashboard, reports and Docker deployment.

## Quick revision

| Concept | Remember |
|---|---|
| YAML | Human-readable format for application settings |
| `yaml.safe_load()` | Parses YAML into Python objects safely |
| Shannon entropy | Measures uncertainty in byte data |
| Binary mode (`rb`) | Reads raw bytes from a file |
| Loguru | Python logging library used in this project |
| Log rotation | Starts a new log file after a configured limit |
| pytest | Runs automated tests |
| High entropy | A useful signal, not proof of ransomware |

**The Blue Notebook** – Learn → Understand → Practice → Document → Share.
