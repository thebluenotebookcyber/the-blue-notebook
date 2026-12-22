# RDRS Interview Preparation

This is the main interview-preparation document for the Ransomware Detection and Response System (RDRS). We will add questions and answers as each part of the project is learned and implemented.

Answers must always reflect the actual project status. Do not describe planned features as completed features.

## Day 02 – Project foundation

### 1. What is the purpose of this project?

**Answer:**
RDRS is a learning project that aims to monitor file activity and identify behaviour that may be suspicious for ransomware. The plan is to combine signals such as file activity patterns, file entropy and process information, then generate alerts and support safe, simulation-first response actions. The project is being developed in stages, so not all planned features are implemented yet.

### 2. What is Shannon entropy?

**Answer:**
Shannon entropy measures the uncertainty or randomness in data. In this project, we calculate it from the frequency of byte values in a file sample. A higher value can indicate data that is more random, which may happen with encrypted or compressed files. However, high entropy alone does not mean a file is malicious.

### 3. Why are you checking file entropy in a ransomware detection project?

**Answer:**
Some ransomware encrypts files, and encrypted data often has high entropy. Checking entropy can therefore provide one useful signal when investigating file changes. It cannot be used alone because legitimate compressed and encrypted files can also have high entropy. We plan to combine it with behavioural signals.

### 4. What is the maximum Shannon entropy for byte data?

**Answer:**
The maximum is 8 bits per byte. A byte has 256 possible values, and entropy reaches 8 when all 256 values occur with equal probability in the sample.

### 5. Why do you open files in binary mode for entropy calculation?

**Answer:**
Entropy is calculated using byte frequencies. Binary mode (`rb`) reads the raw bytes without trying to decode them as text, so it works with text files as well as binary formats.

### 6. Why does the entropy function use a sample size?

**Answer:**
Reading a limited sample helps keep the operation lightweight, especially when monitoring many files. The trade-off is that the sample may not represent the whole file. The sample size is configurable, and the current implementation reads from the beginning of the file.

### 7. What is the purpose of `config.yaml`?

**Answer:**
It keeps settings outside the Python source code. In RDRS it stores values such as the monitored folder, simulation mode, entropy sample size and detection thresholds. This makes settings easier to change without editing the application logic.

### 8. What does `yaml.safe_load()` do?

**Answer:**
It reads YAML content and converts it into Python objects such as dictionaries, lists, strings and numbers. We use the safe loader to avoid the unrestricted object-construction behaviour of a general YAML loader.

### 9. Why did you create a separate configuration module?

**Answer:**
I placed configuration loading in `app/core/config.py` so other parts of the application can use one shared function instead of repeating file-reading and validation logic. It also keeps configuration handling separate from monitoring and detection code.

### 10. What is application logging, and why is it useful?

**Answer:**
Logging records important events and errors while an application runs. It helps with troubleshooting, understanding application behaviour and reviewing what happened during a test. RDRS uses Loguru to route different categories of messages into separate log files.

### 11. Which log categories have you configured?

**Answer:**
The current logger defines system, events, alerts, errors and audit categories. Each category is routed to its own log file. The routing and file creation were tested; the configured rotation, retention and compression limits have not yet been tested at their limits.

### 12. What is log rotation?

**Answer:**
Log rotation means starting a new log file when the current file reaches a configured size or condition. In this project, rotation is configured at 5 MB so a single log file does not grow indefinitely.

### 13. What is pytest, and how did you use it?

**Answer:**
pytest is a Python testing framework. I used it to write unit tests for the entropy functions, including empty data, repeated bytes, high-entropy samples, normal text, file reading and invalid sample sizes. The latest test run passed all six tests.

### 14. Does passing six entropy tests mean the ransomware detector is complete?

**Answer:**
No. Those tests only verify the current entropy functions. They do not prove that the full ransomware detection system works. The foundation modules still need to be integrated with the file monitor, and the database, behavioural detection, scoring, response, API, dashboard and other features are still pending.

### 15. What is the current project status after Day 02?

**Answer:**
The initial Watchdog-based file monitor exists separately in `src/main.py`. The Phase 1 foundation modules—configuration loading, entropy calculation and logging—have been created and individually tested. They have not yet been integrated into the monitor. The entropy test suite currently has six passing tests.

### 16. Why should high entropy not automatically trigger a ransomware verdict?

**Answer:**
Because legitimate files can also contain high-entropy data. For example, compressed archives and encrypted documents may have high entropy. Treating entropy as proof would create false positives. It should be evaluated with other signals, such as unusual file modification patterns and process context.

## Interview practice rule

Try answering each question in your own words before reading the written answer. The goal is to understand and explain the implementation, not memorise paragraphs.

## Future sections

New day-wise questions and answers will be added here as the project develops. At the end, this document will serve as the consolidated RDRS interview-preparation guide.
