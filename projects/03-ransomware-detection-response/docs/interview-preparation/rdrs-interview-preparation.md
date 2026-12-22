# RDRS Interview Preparation

This is the main interview-preparation document for the Ransomware Detection and Response System (RDRS). We will add questions and answers as each part of the project is learned and implemented.

Answers must always reflect the actual project status. Do not describe planned features as completed features.


## Day 01 – Project setup and file monitoring

### 1. What did you build on the first day of RDRS?

**Answer:**
I set up the Python project and built a basic file activity monitor using the Watchdog library. It watches a dedicated folder and reports file creation, modification, deletion and move events. It writes the activity to the terminal and to `logs/activity.log`. This first version is a monitor, not a complete ransomware detector.

### 2. What is Watchdog?

**Answer:**
Watchdog is a Python library used to monitor filesystem events. It can notify an application when files or directories are created, modified, deleted or moved. In RDRS, I use it to observe activity inside the `monitored_files` folder.

### 3. What is the role of the Observer in Watchdog?

**Answer:**
The Observer is responsible for watching the selected directory and delivering filesystem events to the event handler. In my code, I create an Observer, schedule it on the monitored folder and start it.

### 4. What is a FileSystemEventHandler?

**Answer:**
It is a Watchdog base class for handling filesystem events. I created my own `FileActivityHandler` class by inheriting from it, then implemented methods such as `on_created`, `on_modified`, `on_deleted` and `on_moved`. Watchdog calls these methods when the corresponding events occur.

### 5. What is a callback method?

**Answer:**
A callback is a function or method that is called when a particular event or condition occurs. In this project, Watchdog calls methods such as `on_created()` when it detects a file creation event.

### 6. What does recursive monitoring mean?

**Answer:**
Recursive monitoring means watching the selected folder and its subfolders, not just files directly inside the top-level folder. I enabled it by passing `recursive=True` when scheduling the Observer.

### 7. Why do you check `event.is_directory`?

**Answer:**
The first version is intended to report file activity, so I check whether the event refers to a directory and ignore it if it does. This prevents directory events from being logged as file events.

### 8. How does the application log file activity?

**Answer:**
I used Python's built-in `logging` module. The `configure_logging()` function creates the logs folder and configures a FileHandler for `logs/activity.log` and a StreamHandler for terminal output. Each message includes a timestamp, severity level and description.

### 9. What is the difference between FileHandler and StreamHandler?

**Answer:**
A FileHandler writes log messages to a file, while a StreamHandler writes them to a stream, which is normally the terminal in this application. I configured both so I can see events live and review them later in the log file.

### 10. Why did you use a Python virtual environment?

**Answer:**
A virtual environment keeps the packages for this project separate from packages used by other Python projects. It helps avoid dependency conflicts and makes it easier to recreate the project's environment using its requirements file.

### 11. Why did you use pathlib?

**Answer:**
I used `pathlib.Path` to construct and manage project paths, such as the monitored folder and log file. It makes path handling clearer and avoids manually joining path strings.

### 12. Why did you use `observer.join()` when stopping the monitor?

**Answer:**
The Observer runs its monitoring work in a separate thread. After asking it to stop, `join()` waits for that thread to finish before the program exits. This helps the monitor shut down cleanly.

### 13. Why might one file save produce multiple modification events?

**Answer:**
An application may write a file in several steps, and the operating system can report more than one filesystem event during a save. Therefore, multiple modification events do not necessarily mean that a user changed the file multiple times or that an attack is happening. Detection logic may need to group or de-duplicate events.

### 14. How could rapid file modifications help identify possible ransomware activity?

**Answer:**
Ransomware may modify or encrypt many files in a short period. Monitoring the number of unique files changed within a time window can provide a behavioural signal. In Day 01, I proposed an initial experiment using a 10-second window and more than 20 unique modified files. This is only a starting heuristic, not a validated rule or proof of ransomware.

### 15. Can this first version detect ransomware?

**Answer:**
No. It only reports filesystem activity. It does not yet analyse entropy, identify the responsible process, correlate events, calculate a threat score or respond to incidents. Those capabilities are planned for later phases.

### 16. How did you test the file monitor?

**Answer:**
I started the program and used a harmless `test.txt` file inside the monitored folder. I created it, modified it and deleted it. The monitor reported those events in the terminal and saved them in `logs/activity.log`. I also stopped the monitor using `Ctrl+C` and checked that it shut down cleanly.

### 17. Why should the monitor use a dedicated test folder?

**Answer:**
A dedicated folder keeps testing controlled and reduces the chance of interfering with personal or important files. For this project, I use `monitored_files` and harmless test data. We should not test response features against real personal files or real malware.

### 18. What would you improve after the first version?

**Answer:**
I would integrate configuration loading and structured logging, then add event storage, process context and behavioural analysis. I would also handle duplicate or closely spaced events carefully. These improvements are part of the later project phases and should only be described as completed after they are implemented and tested.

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
