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


## Day 03 – Integrating monitoring, entropy and logging

### 1. Why keep application settings in `config.yaml` instead of hardcoding them in `main.py`?

**Answer:**
It separates configuration from application logic. I can change settings such as the monitored folder, entropy sample size or threshold without editing the monitoring code. It also keeps the settings together and makes the application easier to maintain.

### 2. What is Watchdog's role in RDRS?

**Answer:**
Watchdog is the Python library used to monitor filesystem activity. I schedule an Observer on the folders listed in `config.yaml`. The Observer delivers filesystem notifications to my `FileActivityHandler`, which processes create, modify, delete and move events. For modification events, the handler also calculates file entropy.

### 3. What is Shannon entropy, and why calculate it when a file is modified?

**Answer:**
Shannon entropy measures uncertainty or unpredictability in data. In RDRS, I calculate entropy from the bytes in a sample of a modified file because encrypted data often has high entropy. This can be a useful suspicious signal, but it is not proof of ransomware because compressed and legitimate encrypted files can also have high entropy.

### 4. What is the purpose of the configured sample size of 65,536 bytes?

**Answer:**
It limits the entropy calculation to the first 65,536 bytes, or 64 KiB, instead of reading the whole file. This makes the check lighter and faster, especially for large files. The trade-off is that the sample may not represent the entire file and could miss changes elsewhere in it.

### 5. Why use Loguru instead of only using `print()`?

**Answer:**
Loguru provides severity levels, file logging, category-based routing and log management. In RDRS, I route system messages, file events, alerts, errors and audit-related records into separate files. This makes activity easier to review and troubleshoot than relying only on temporary terminal output.

### 6. Why catch `OSError` and `ValueError` during entropy analysis?

**Answer:**
A file may disappear or become inaccessible between the filesystem event and the read operation, which can raise an `OSError`. An invalid value, such as a non-positive sample size, can raise a `ValueError`. I catch these exceptions and record them using Loguru's `.exception()` method, which includes traceback information, rather than allowing that file-analysis failure to go unhandled.

### 7. What does `recursive=True` do when scheduling the Watchdog Observer?

**Answer:**
It tells Watchdog to monitor the selected folder and its nested subdirectories. If I used `recursive=False`, the Observer would monitor only the selected directory itself, so activity inside its subfolders would not be covered by that Observer.

### 8. Why can one file save produce multiple modification events? Is it necessarily a bug?

**Answer:**
No. An application may write a file in multiple steps, and the operating system can report more than one filesystem notification during a save. Watchdog reports those notifications, so multiple modification events do not necessarily mean multiple user actions or an attack. RDRS does not yet implement event debouncing or duplicate-event suppression.

### 9. Are the `time_window_seconds` and `modified_files_threshold` settings currently used?

**Answer:**
No. They are present in `config.yaml` as planned settings for a later behavioural-detection phase. The Day 03 monitor analyses each modified file's entropy, but it does not yet count unique modified files within a time window. The configured values should not be described as active detection logic.

### 10. Why combine file activity monitoring with entropy analysis?

**Answer:**
Entropy tells me how unpredictable the sampled file data is, while file activity monitoring tells me what files are changing and how frequently. A single high-entropy file may be normal, but many files changing rapidly with high entropy can be a stronger suspicious pattern. Combining signals can improve detection, although it still does not prove ransomware and must be tested to manage false positives.

### 11. How did you verify the Day 03 integration?

**Answer:**
I started the monitor from the project root with `python -m src.main` and used harmless files inside `monitored_files`. I verified file creation, modification, entropy calculation, a high-entropy warning using synthetic byte data, rename/move and deletion. I checked both the live terminal and the log files. The final existing pytest suite also passed all six entropy tests. Those six tests are unit tests for entropy functions, not a complete integration-test suite for the Watchdog handler.

### 12. What are the main limitations after Day 03?

**Answer:**
The monitor does not yet use the configured time window or modified-file threshold, identify the process responsible for file changes, or calculate a combined threat score. It also has no event debouncing, database, quarantine or response action yet. Entropy checks use only the first configured sample of each modified file, and high entropy can create false positives. These are planned areas for later development, not completed features.


## Day 04 – Sliding-window detection and alert deduplication

### 1. What is a sliding time window?

**Answer:**
A sliding time window is a moving time range that includes only recent events. In RDRS, the current window is 60 seconds. Each time a file modification is recorded, the detector removes records older than that window and analyses the remaining activity. This helps identify bursts of file changes instead of counting every change since the application started.

### 2. Why did you use a deque in the activity detector?

**Answer:**
I used Python's `collections.deque` to store modification timestamps and file paths in the order they arrive. New records are appended at the end, and expired records are removed from the front with `popleft()`. Since the events are stored in time order, a deque is suitable for maintaining this simple sliding window.

### 3. Why use `time.monotonic()` instead of `time.time()`?

**Answer:**
The detector needs to measure elapsed time, not display calendar timestamps. `time.monotonic()` moves forward steadily and is not affected by wall-clock changes such as time synchronization. That makes it suitable for checking whether an event is older than the configured 60-second window.

### 4. What is the difference between event count and unique-file count?

**Answer:**
Event count is the number of modification records in the current window. Unique-file count is the number of distinct file-path strings in that same window. One file can produce multiple modification notifications, so the event count may be higher than the unique-file count. RDRS uses the unique-file count for its current activity threshold to reduce inflation from repeated notifications for the same path.

### 5. How does RDRS count unique files?

**Answer:**
The detector builds a Python set from the file paths stored in the recent event queue. A set keeps only unique values, so if the same path appears several times, it contributes only once to the unique-file count. The current implementation compares the path strings as received; it does not yet normalize path case or alternate path representations.

### 6. What is the current rapid-file-activity threshold?

**Answer:**
The current experimental configuration is 20 distinct file paths within 60 seconds. When the count reaches or exceeds 20, the detector marks the activity as suspicious. This is a starting heuristic for the learning project, not a validated ransomware-detection rule.

### 7. Does reaching the threshold prove that ransomware is running?

**Answer:**
No. It only means that many distinct paths were modified within the configured time window. Legitimate activity such as backups, synchronization, software updates or bulk file operations can produce a similar pattern. The alert should prompt investigation, not be treated as a confirmed ransomware verdict.

### 8. What is the difference between `suspicious` and `alert_triggered`?

**Answer:**
`suspicious` describes the current detection state: it is true while the unique-file count meets or exceeds the threshold. `alert_triggered` indicates that the current event caused a new threshold crossing and should produce an alert. Separating these values lets RDRS remain in a suspicious state without writing the same warning for every additional file modification.

### 9. How does alert deduplication work in your implementation?

**Answer:**
The detector maintains an `alert_active` boolean. It triggers an alert only when the activity is suspicious and an alert is not already active. Once the threshold is crossed, further modifications do not produce another rapid-activity warning while the detector remains in that state. The main file handler checks `alert_triggered` before logging the warning.

### 10. When does the alert state reset?

**Answer:**
The detector recalculates its sliding window when a new modification event is recorded. If expired records are removed and the unique-file count falls below the threshold, the alert state resets. The current implementation is event-driven, so it does not automatically reset during a completely idle period. A future improvement could add scheduled expiry or separate state management for automatic idle-time reset.

### 11. How did you test time-window expiry without waiting in real time?

**Answer:**
I used pytest's `monkeypatch` to replace the detector module's `time.monotonic()` function with a controlled value. The test advances that value directly, allowing old records to expire deterministically. This makes the test fast and repeatable.

### 12. What do the 13 passing tests cover?

**Answer:**
The test suite contains six entropy tests and seven activity-detector tests. The activity tests cover event counting, threshold detection, expiry of old records, behaviour below the threshold, repeated modifications to one path, alert deduplication and triggering a new alert after the detector resets. The tests verify these functions, but they do not prove the accuracy of the heuristic against real ransomware.

### 13. How did you verify alert deduplication in the running application?

**Answer:**
I started RDRS with `python -m src.main` and created 25 harmless synthetic text files in the monitored folder. The live unique-file count increased from 1 to 25. The application logged one rapid-file-modification warning when the count reached 20 and did not log duplicate rapid-activity warnings for files 21 to 25. The alert log confirmed one new warning for that run. The test files had entropy around 4.26 to 4.32, below the configured high-entropy threshold, and were removed after the test.

### 14. Does the rapid-activity detector replace entropy analysis?

**Answer:**
No. They are separate signals. The activity detector measures how many distinct paths are modified within a time window. Entropy analysis measures how unpredictable the sampled file bytes are. A normal text-file burst can trigger the activity signal without triggering a high-entropy warning. Combining multiple signals may provide better context, but neither signal alone proves ransomware.

### 15. What are the main limitations of the current activity detector?

**Answer:**
The threshold is experimental and can produce false positives from legitimate bulk file operations. The detector counts exact path strings and does not normalize equivalent paths. It stores every modification record in memory, even when several records refer to the same path. Its alert state resets only when a later modification event causes the count to fall below the threshold; it does not reset automatically while idle. It also does not yet correlate file activity with process metadata, database records, threat scoring or response actions.

### 16. What did you complete on Day 04, and what remains planned?

**Answer:**
I implemented a sliding-window activity detector, unique-file counting, threshold evaluation and alert deduplication. I integrated it with the Watchdog-based monitor, added seven focused activity-detector tests and passed all 13 tests in the complete suite. I also verified the live behaviour using 25 harmless synthetic files. Process identification, persistent event storage, combined threat scoring, incident response, API, dashboard and reports are still planned features and should not be described as completed.



## Day 05 – Process monitoring and metadata collection

### 1. What is the difference between a program and a process?

**Answer:**
A program is a set of instructions stored on disk, usually as an executable. A process is a running instance of that program. For example, `chrome.exe` is the executable, while each running Chrome process is an active instance managed by the operating system.

### 2. What is a PID?

**Answer:**
PID stands for Process ID. It is a numeric identifier assigned to a running process by the operating system. It helps identify and inspect a process while it is running, but it is not a permanent identity because the operating system can reuse PIDs after processes exit.

### 3. What is a PPID, and why is it useful?

**Answer:**
PPID stands for Parent Process ID. It identifies the process's reported parent. Parent-child relationships help build a process tree and provide context about how a process may have been launched. A process relationship is an investigation clue, not proof of malicious activity.

### 4. Why can one application have multiple processes?

**Answer:**
Applications such as Chrome and Visual Studio Code use multiple processes to separate tasks. This can improve stability, isolation and resource management. Multiple processes with the same executable name are not automatically suspicious.

### 5. What is psutil?

**Answer:**
psutil is a Python library for retrieving information about running processes and system resource usage. RDRS uses it to enumerate processes and collect selected metadata such as PID, PPID, name, executable path, username, creation time and memory information.

### 6. Why did you use psutil.process_iter()?

**Answer:**
I used `psutil.process_iter()` to iterate over running processes and request only the attributes needed by the collector. This provides a straightforward way to build process records without manually querying each process through separate operating-system commands.

### 7. What process fields does RDRS currently collect?

**Answer:**
The collector returns `pid`, `ppid`, `name`, `executable`, `username`, `create_time` and `memory_rss`. The RSS value comes from psutil's `memory_info().rss` and is stored in bytes. The collector does not currently request command-line arguments.

### 8. What is RSS memory?

**Answer:**
RSS means Resident Set Size. It represents the physical memory currently resident for a process. psutil returns this value in bytes. It can be converted to MiB by dividing by 1,048,576. A high RSS value alone does not prove that a process is malicious.

### 9. Why does the collector handle NoSuchProcess and AccessDenied?

**Answer:**
A process can exit while enumeration is taking place, which can raise `psutil.NoSuchProcess`. The current user may also lack permission to inspect a process, causing `psutil.AccessDenied`. The collector catches these expected conditions and skips the affected record instead of allowing the entire snapshot to fail.

### 10. Why does the collector also handle ZombieProcess?

**Answer:**
psutil can raise `ZombieProcess` when a process is in a zombie state on systems that expose that condition. The collector handles it alongside process-disappearance and access errors so one unusual process state does not interrupt collection.

### 11. Why collect a process creation timestamp?

**Answer:**
PIDs can be reused after a process exits. A creation timestamp adds context about which process instance was observed. A combination such as PID and creation time can be a stronger process-instance reference than PID alone. RDRS currently stores these as separate fields and does not yet generate a combined identity key.

### 12. Why does RDRS not collect command-line arguments?

**Answer:**
Command-line arguments can contain sensitive information such as passwords, tokens or API keys. The current collector avoids requesting them to reduce unnecessary exposure of secrets. If command-line telemetry is added later, it should include appropriate access controls and redaction.

### 13. Is RDRS continuously monitoring processes?

**Answer:**
No. The current implementation collects one process snapshot when the application starts. It logs the number of collected processes and the snapshot timestamp. It does not refresh the snapshot periodically or detect process starts and exits over time.

### 14. Does the process snapshot identify which process modified a file?

**Answer:**
No. The snapshot lists processes that were running at startup, but it does not link a process to a specific filesystem event. If RDRS observes a burst of modified files, the current snapshot cannot prove which process caused those changes. File-to-process attribution would require additional process/file event telemetry and a correlation design.

### 15. What do the four process-monitor tests verify?

**Answer:**
The tests check that the collector returns a list, that records contain the expected metadata fields, that RSS is either `None` or an integer, and that an empty process iterator returns an empty list. They verify basic collector behaviour and output structure, not malware detection accuracy or file-to-process attribution.

### 16. What did you complete on Day 05, and what remains planned?

**Answer:**
I installed and verified psutil, learned how to inspect process information in PowerShell and Python, created `app/monitoring/process_monitor.py`, and integrated a one-time process snapshot into application startup. I added four process-monitor tests and passed all 17 tests in the complete suite. Persistent process storage, periodic refresh, process start/stop monitoring, file-to-process attribution, combined threat scoring and incident response remain future work.



## Day 06 – Process lifecycle monitoring and polling

### 1. Why was the one-time process snapshot from Day 05 insufficient?

**Answer:**
A one-time snapshot only describes processes visible when the collection runs. It cannot show processes that start or disappear later. On Day 06, I added repeated snapshot collection and comparison so RDRS can observe process changes over time.

### 2. What is polling-based process monitoring?

**Answer:**
Polling means collecting process information at regular intervals and comparing each collection with the previous one. RDRS currently polls approximately every one second using psutil. This is a straightforward approach, but it can miss short-lived processes that start and terminate between snapshots.

### 3. What is the responsibility of ProcessMonitor versus ProcessTracker?

**Answer:**
ProcessMonitor collects process metadata from the operating system using psutil. ProcessTracker compares the current process records with the previous complete snapshot and identifies newly observed or missing process identities. Separating collection from comparison keeps each component focused on one responsibility.

### 4. What does PROCESS_STARTED mean in RDRS?

**Answer:**
It means a process identity is present in the current snapshot but was not present in the previous baseline. It is a newly observed process. Because this is polling-based detection, the event does not tell me the exact time the process started.

### 5. What does PROCESS_MISSING mean? Does it prove that a process terminated?

**Answer:**
PROCESS_MISSING means a process identity was present in the previous snapshot but is absent from the current snapshot. It does not prove the exact reason or time it disappeared. It could have terminated, or collection conditions may have changed. That is why the event is named PROCESS_MISSING rather than treating it as definitive termination evidence.

### 6. Why does ProcessTracker use (PID, create_time) instead of PID alone?

**Answer:**
Operating systems can reuse PIDs after processes exit. If I compared only PIDs, a new process could be confused with an earlier process that used the same PID. Combining PID with process creation time helps distinguish process instances.

### 7. Why does the first snapshot not generate PROCESS_STARTED events?

**Answer:**
The first complete snapshot establishes the baseline. There is no previous snapshot to compare it with, so the tracker cannot determine which processes are newly observed. It starts reporting differences from later snapshots.

### 8. Why should an incomplete process snapshot not replace the previous baseline?

**Answer:**
If some processes cannot be inspected, an incomplete snapshot may omit processes that are still running. Replacing the previous baseline with that partial result could make RDRS incorrectly report those processes as missing. The tracker therefore ignores incomplete snapshots and preserves the last complete baseline.

### 9. What does the process collector return after the Day 06 changes?

**Answer:**
It returns a dictionary with three fields: processes, skipped_count and is_complete. The processes field contains the collected process records, skipped_count records how many processes were skipped due to handled per-process exceptions, and is_complete indicates whether any such exceptions were caught during collection.

### 10. Does is_complete guarantee that the snapshot is perfectly accurate and atomic?

**Answer:**
No. It only indicates that the collector did not catch the handled per-process exceptions while collecting the records. Processes can still start or stop during enumeration, and the snapshot is not an atomic view of the operating system. It is a practical completeness indicator, not a guarantee of perfect coverage.

### 11. Why use time.monotonic() for the polling schedule?

**Answer:**
The polling schedule measures elapsed time between checks. time.monotonic() is designed for measuring durations and is not affected by normal wall-clock adjustments. This makes it more suitable than time.time() for deciding when the next polling interval has elapsed.

### 12. What is the main limitation of one-second polling?

**Answer:**
A process can start and terminate entirely between two snapshots. If it is absent from both snapshots, RDRS may never observe it. A shorter interval can reduce the observation gap but increases collection overhead and still cannot guarantee detection of every short-lived process.

### 13. How can event-based monitoring complement polling on Windows?

**Answer:**
Windows Security Event ID 4688 can record process creation when the relevant audit policy is enabled, and Event ID 4689 can record process termination when configured. Sysmon Event ID 1 records process creation and Event ID 5 records process termination when Sysmon is installed and configured. These sources can improve visibility into short-lived processes, but RDRS has not yet implemented event-log ingestion.

### 14. How did you validate process lifecycle monitoring?

**Answer:**
I ran the application using python -m src.main and observed the initial process snapshot and polling configuration. During a controlled live run, RDRS logged newly observed process instances including OpenConsole.exe, powershell.exe, chrome.exe and python.exe instances. It also logged missing process instances, including a previous Chrome PID and the temporary Python processes. The application shut down cleanly with Ctrl+C.

### 15. What were the Day 06 automated test results?

**Answer:**
The focused process-tracker suite passed all eight tests. The full project test suite passed all 28 tests, covering the activity detector, entropy functions, process monitor and process tracker. The live run separately demonstrated that the integrated application logged process snapshot differences.

### 16. Does detecting a newly observed process mean RDRS has detected malware?

**Answer:**
No. New processes are normal during everyday computer use. RDRS currently logs process lifecycle observations as context. It does not classify a process as malicious based only on its appearance or disappearance. Further investigation and correlation with other telemetry would be required.

### 17. Does process lifecycle monitoring identify which process modified a file?

**Answer:**
No. The current implementation observes process snapshot differences separately from Watchdog file events. It does not attribute a specific file modification to a particular process. That would require additional process/file telemetry and a correlation design.

### 18. What did you complete on Day 06, and what remains planned?

**Answer:**
I implemented snapshot comparison with ProcessTracker, added PID and creation-time identity, handled incomplete snapshots, integrated approximately one-second polling into main.py and logged newly observed and missing processes. The tracker tests passed 8 out of 8, the full suite passed 28 tests, and a live Windows run produced process lifecycle log entries. Event-log ingestion, configurable polling, persistent lifecycle-event storage and file-to-process attribution remain future improvements.



## Day 07 – Process behaviour analysis and CPU monitoring

### 1. Why did you add CPU monitoring to RDRS?

**Answer:**
CPU usage can provide process-behaviour context during an investigation. Some suspicious workloads may consume sustained CPU resources, so RDRS now collects per-process CPU measurements and checks for sustained high usage. CPU is only an indicator: legitimate applications can also use high CPU, and a high reading alone does not prove ransomware.

### 2. What is the difference between system-wide CPU usage and per-process CPU usage?

**Answer:**
System-wide CPU usage describes processor utilization across the system, while per-process CPU usage estimates the processor time attributed to an individual process. A process can report more than 100% when it uses multiple CPU cores. That does not automatically mean the measurement is invalid.

### 3. Why does the first call to psutil's process cpu_percent() not provide a useful reading?

**Answer:**
With non-blocking sampling using interval=None, the first call initializes the measurement baseline. A later call calculates CPU usage over the elapsed time since the previous measurement. RDRS therefore initializes a measurement for a newly observed process and uses subsequent calls to collect readings.

### 4. Why did you use interval=None?

**Answer:**
It allows CPU measurements to be collected without blocking the main monitoring loop for a specified sampling duration. RDRS polls approximately once per second and uses successive measurements to evaluate CPU behaviour.

### 5. Why does the CPU monitor identify processes using PID and create_time?

**Answer:**
Operating systems can reuse PIDs after a process exits. Using the pair (PID, create_time) helps distinguish different process instances that may have used the same PID. This prevents CPU history from one process instance being incorrectly associated with another.

### 6. What information does CPUProcessMonitor collect?

**Answer:**
The CPU monitor enumerates processes with psutil and collects the PID, process creation time, process name and CPU percentage. It returns the available samples along with a skipped-process count and a completeness indicator. It also retains process objects so later non-blocking CPU measurements can use successive samples.

### 7. What does an incomplete CPU collection mean?

**Answer:**
It means one or more processes could not be measured, for example because access was denied or a process exited during collection. It does not mean every collected sample is invalid. The main application logs the incomplete-collection warning and still evaluates the valid measurements, while making the skipped-process count visible.

### 8. Why does RDRS exclude PID 0 from CPU analysis on Windows?

**Answer:**
PID 0 represents the Windows System Idle Process. Its CPU percentage represents idle processor time rather than an ordinary application consuming CPU. Including it in normal process behaviour analysis could create misleading signals, so the integration excludes PID 0.

### 9. What does CPUBehaviourAnalyzer do?

**Answer:**
It maintains a separate CPU measurement history for each process instance. It checks whether measurements remain at or above the configured threshold for the required observation duration. If the condition is met, it emits a SUSTAINED_HIGH_CPU signal containing the process identity, threshold, duration and average CPU measurement.

### 10. What CPU thresholds are currently configured in the application?

**Answer:**
The current experimental application settings are an 80% CPU threshold, a 10-second sustained duration and a maximum sample gap of 2 seconds. These are lab values used to exercise the logic. They are not validated production thresholds or universal indicators of ransomware.

### 11. Why is one high CPU reading insufficient to trigger a sustained CPU signal?

**Answer:**
A short spike can be caused by normal activity such as compiling software, rendering media or installing updates. The analyzer requires observations spanning the configured duration and checks the measurements in that observation window. This reduces the chance of treating a temporary spike as sustained behaviour.

### 12. How does the analyzer handle sampling gaps?

**Answer:**
It compares the current observation timestamp with the previous timestamp for that process instance. If the gap exceeds the configured maximum sample gap, it clears the previous sustained observation and resets the active alert state. This prevents widely separated measurements from being treated as a continuous observation.

### 13. How does CPU alert deduplication work?

**Answer:**
The analyzer keeps an active-alert set keyed by process identity. Once it emits a sustained CPU signal for a process instance, it does not emit the same signal again while that condition remains active. A below-threshold measurement or a qualifying sampling gap clears the active state so a later sustained condition can generate a new signal.

### 14. What happens when CPU usage falls below the configured threshold?

**Answer:**
The analyzer clears that process instance's current CPU history and active-alert state. It does not generate a recovery alert in the current implementation. If high CPU is observed again for the required duration, a new sustained CPU signal can be emitted.

### 15. Does sustained high CPU prove that a process is ransomware?

**Answer:**
No. Many legitimate applications can consume high CPU for extended periods. The signal is an investigative clue, not a malware verdict. It should be considered alongside other evidence such as rapid file modifications, high entropy in modified files and process context.

### 16. How is CPU monitoring integrated into the RDRS application?

**Answer:**
In main.py, I initialize CPUProcessMonitor and CPUBehaviourAnalyzer and poll CPU measurements approximately once per second inside the existing main monitoring loop. I exclude Windows PID 0, log incomplete collection warnings, evaluate available samples and write new sustained CPU signals through the alert logger. The integration does not automatically terminate processes.

### 17. How did you test the CPU components?

**Answer:**
I added four tests for CPUProcessMonitor and eleven tests for CPUBehaviourAnalyzer. The analyzer tests cover temporary spikes, sustained high CPU, below-threshold measurements, separate process histories, PID reuse, invalid configuration, negative readings, duplicate-alert suppression, sampling gaps, recovery and duplicate timestamps. All 15 CPU-focused tests passed.

### 18. What were the full project test results after CPU integration?

**Answer:**
The full pytest suite passed all 43 tests: seven activity-detector tests, eleven CPU-analyzer tests, four CPU-monitor tests, six entropy tests, seven process-monitor tests and eight process-tracker tests. The full suite was run after the main application integration.

### 19. What did the live application validation demonstrate?

**Answer:**
I ran the application on Windows using python -m src.main. The final validation run collected an initial process snapshot of 296 processes, started filesystem monitoring and continued process lifecycle monitoring. CPU monitoring ran without a reported runtime error, and the application shut down cleanly with Ctrl+C. No sustained CPU alert appeared during normal use. I have not yet demonstrated an end-to-end CPU alert using a controlled high-CPU workload.

### 20. What are the current limitations of CPU monitoring in RDRS?

**Answer:**
The thresholds are experimental, polling can miss short-lived behaviour, and CPU usage is not proof of malicious activity. The CPU signal is not yet correlated with a specific file modification or combined with the existing entropy and file-activity signals into a validated detection rule. The complete application still needs a controlled end-to-end test that produces and logs a sustained CPU alert.

### 21. What did you complete on Day 07?

**Answer:**
I implemented per-process CPU collection, process-instance tracking, sustained CPU behaviour analysis, sampling-gap validation and alert deduplication. I integrated the components into the existing monitoring loop, excluded Windows System Idle Process from CPU analysis and handled partial collections by evaluating valid samples. The CPU-focused tests passed 15 out of 15, the complete project suite passed 43 out of 43, and the application completed a normal live run with clean shutdown. Controlled end-to-end high-CPU alert validation remains future work.



## Day 08 – Controlled CPU load testing and detection validation

### 1. Why did you create a controlled CPU workload?

**Answer:**
Unit tests can verify analyzer logic using prepared measurements, but they do not prove that the live monitoring path can observe a real operating-system process. I created a harmless, time-limited CPU worker so I could generate real process activity, collect it with psutil and validate the detector without using malware or modifying files.

### 2. How does the CPU load generator work?

**Answer:**
The lab script uses Python multiprocessing to start a separate worker process. The worker repeatedly performs a small calculation until its time limit expires. The parent waits for the worker and includes a timeout-based termination fallback so the test remains bounded.

### 3. Why does the first call to process.cpu_percent(interval=None) not give the measurement used for detection?

**Answer:**
The first non-blocking call initializes the CPU measurement baseline. A later call calculates CPU usage over the elapsed time since that baseline. The live test therefore initializes the measurement before collecting subsequent readings.

### 4. What is the difference between per-process CPU percentage and system-wide CPU percentage?

**Answer:**
System-wide CPU percentage describes processor utilization across the machine. Per-process CPU percentage describes CPU time attributed to one process. They use different denominators and should not be compared as if they were the same measurement. Depending on the number of logical CPUs used, a process reading can exceed 100%.

### 5. Why does RDRS require sustained high CPU instead of alerting on one high reading?

**Answer:**
A temporary spike can be normal—for example, when compiling software, installing updates or processing media. RDRS checks whether the readings remain above the configured threshold over the required observation duration. This reduces alerts caused by short-lived spikes, although it does not eliminate false positives.

### 6. Which settings were used in the Day 08 CPU validation?

**Answer:**
The experimental settings were an 80% per-process CPU threshold, a 10-second sustained duration and a maximum sample gap of 2 seconds. These values were used to validate the lab logic. They have not been established as production thresholds or universal ransomware indicators.

### 7. Why is a maximum sample gap important?

**Answer:**
If two CPU readings are separated by a long gap, the detector should not automatically assume that high CPU continued throughout the missing interval. The maximum sample gap prevents widely separated observations from being treated as one continuous sustained period.

### 8. What regression issue did you find during Day 08?

**Answer:**
A regression test using irregularly spaced timestamps showed that the analyzer could trim older samples before calculating the initial observed duration. That meant the duration calculation could lose the earlier part of the observation window. I changed the logic to calculate the initial observed span before trimming history, and the focused analyzer tests then passed.

### 9. How did you validate the standalone CPU detection path?

**Answer:**
I ran a controlled worker and sampled its CPU usage with psutil once per second. I passed those live measurements to CPUBehaviourAnalyzer. The script produced a SUSTAINED_HIGH_CPU signal after the readings met the configured threshold and duration. This validated the live measurement-to-analyzer path outside the full application.

### 10. How did you prove that the full RDRS application detected the test worker?

**Answer:**
I started the actual application using python -m src.main in one terminal, then launched the CPU load generator in another terminal. The generator printed worker PID 28860. The RDRS application logged a SUSTAINED HIGH CPU SIGNAL for the same PID, with an average CPU measurement of 98.27%, an 80.0% threshold and a 10.0-second duration. Matching the PID in both terminals confirmed that the application alert corresponded to the controlled worker.

### 11. What were the full automated test results after Day 08?

**Answer:**
The complete pytest suite passed all 44 tests in 4.67 seconds. This included the existing project tests and the CPU analyzer regression coverage. The live controlled-workload test was a separate integration validation; it should not be confused with the automated test count.

### 12. The application logged another sustained CPU signal for PID 3152. What does that mean?

**Answer:**
The application logged an additional signal for PID 3152 with an average CPU measurement of 91.34%. I did not establish that process's cause during the test. It could be a legitimate background workload or something requiring investigation. I should not label it malicious or a false positive without collecting and reviewing more context.

### 13. What does “CPU collection incomplete” mean?

**Answer:**
It means one or more processes could not be measured during that collection cycle, for example because a process exited or access was unavailable. The application logged the skipped-process count and continued evaluating the measurements it did collect. The warning is important because it tells an analyst that the telemetry for that cycle was partial.

### 14. Does a sustained high-CPU alert prove that the process is ransomware?

**Answer:**
No. Many legitimate applications can consume high CPU for an extended period. The alert is a behavioural signal that can help prioritise investigation. It should be correlated with other evidence, such as unusual file modification activity, file entropy changes and process context, before drawing conclusions.

### 15. What did you complete on Day 08, and what remains to be done?

**Answer:**
I created a bounded CPU workload generator, built a live psutil sampling test, added a regression test for irregular sampling, corrected the analyzer's initial duration calculation and validated the full application with a controlled workload. The worker PID matched the PID in the application's sustained CPU alert, and all 44 automated tests passed. The CPU thresholds still need broader baseline testing, the additional alert requires investigation, and CPU signals are not yet combined with file activity and entropy into a validated multi-signal ransomware verdict.


## Day 09 – Multi-signal event correlation and live validation

### 1. What is event correlation in a security monitoring system?

**Answer:**

Event correlation is the process of evaluating multiple related events together to identify a pattern that is more meaningful than an individual event. In RDRS, process-start, sustained high-CPU and rapid file-modification signals are evaluated within a configurable time window. When all required signals are present and the process identity matches, RDRS emits a correlated suspicious-activity alert for investigation.

### 2. Why did you keep the process, CPU and file detectors independent?

**Answer:**

Each detector has a separate responsibility and can be tested independently. The process tracker reports lifecycle changes, the CPU behaviour analyzer identifies sustained CPU activity, and the file activity detector aggregates modified files. The integration layer normalizes their outputs and forwards them to EventCorrelator. This separation makes the system easier to maintain and avoids coupling the correlation logic to the internal implementation of every detector.

### 3. Which events are required for the Day 09 correlation rule?

**Answer:**

The rule requires three event types: PROCESS_STARTED, SUSTAINED_HIGH_CPU and RAPID_FILE_MODIFICATION. The process-start and sustained-CPU events must refer to the same process identity. All three events must fall within the configured correlation window.

### 4. What is the difference between the file activity window and the correlation window?

**Answer:**

The file activity detector uses a 60-second window to count distinct modified file paths and determine whether the configured file threshold has been reached. The correlator uses a separate 15-second window to decide whether the process, CPU and file-activity signals occurred close enough together to form one combined alert. The two windows answer different questions.

### 5. Why did you use monotonic timestamps for correlation?

**Answer:**

The correlator measures elapsed time between events. A monotonic clock is designed for measuring elapsed intervals and does not move backwards when the system wall clock is adjusted. This makes it suitable for enforcing a time-based correlation window. Monotonic values are not calendar timestamps and should not be interpreted as human-readable date/time values.

### 6. Why does RDRS identify a process using both PID and creation time?

**Answer:**

Operating systems can reuse a PID after a process exits. If RDRS matched events using only PID, a delayed event from an older process could be confused with a newer process that received the same PID. Combining PID with process creation time creates a more reliable identity for the lifetime of that process instance.

### 7. How can events arrive out of order, and how does the correlator handle that?

**Answer:**

Different components observe activity through polling and filesystem callbacks, so their events may be processed in a different order from the underlying activity. For example, file activity may reach the correlator before the sustained CPU event. RDRS retains recent events in its correlation window and evaluates the available evidence when new events arrive. A regression test verifies a case where file events arrive before process and CPU events.

### 8. Why is duplicate-alert suppression necessary?

**Answer:**

A burst of file modifications can produce multiple callbacks. If every callback caused the same process-start and CPU episode to be evaluated as a new incident, RDRS could generate repeated identical alerts. The correlator uses a fingerprint based on process identity and the relevant process-start and CPU event timestamps to suppress duplicate alerts for the same episode while allowing a new episode to be considered separately.

### 9. What does NOT_ATTRIBUTED_TO_PROCESS mean in the correlated alert?

**Answer:**

It means RDRS observed rapid file modifications in the monitored directory during the same correlation window as the process and CPU signals, but the current file watcher does not identify which process performed each modification. The alert therefore establishes temporal correlation, not direct process-to-file attribution. I include this limitation explicitly rather than claiming evidence the system does not collect.

### 10. How did you validate event correlation end to end?

**Answer:**

I started the RDRS application in one terminal and launched a harmless controlled workload in another. The workload printed its PID, generated CPU activity, created 20 temporary text files in the monitored directory and continued CPU activity briefly after file creation. The application detected the process start, emitted a sustained high-CPU signal for the same PID and detected the rapid file-modification threshold. It then generated a correlated alert containing all three evidence types.

### 11. What was the successful Day 09 live correlation result?

**Answer:**

The controlled workload PID was 27784. RDRS reported an average CPU measurement of 98.75%, 20 unique modified files and a 15-second correlation window. The alert contained PROCESS_STARTED, SUSTAINED_HIGH_CPU and RAPID_FILE_MODIFICATION, and explicitly reported NOT_ATTRIBUTED_TO_PROCESS for file attribution. The PID printed by the workload matched the PID in the correlated alert.

### 12. Why did the first controlled correlation attempt not produce an alert?

**Answer:**

The first attempt generated CPU activity for 12 seconds and created the files afterwards. Although process tracking and file activity detection worked, the controlled process did not produce its sustained CPU signal in time for the expected correlation. I adjusted the validation workload to generate CPU activity for 13 seconds before file creation and continue CPU activity for another 5 seconds afterwards. The next live run produced the expected correlated alert. This was a test-timing adjustment, not a change to the correlation rule.

### 13. What automated verification did you complete on Day 09?

**Answer:**

The full project test suite passed 59 tests in 5.35 seconds. I also ran Python compilation checks for src/main.py, app/detectors/event_correlator.py and tools/controlled_correlation_test.py; the command completed without errors. Separately, the controlled live test produced the expected correlated alert. Automated tests and live integration validation provide different kinds of evidence.

### 14. Does the correlated alert prove that the process is ransomware?

**Answer:**

No. It means that the required process, CPU and file-activity signals were observed together within the configured window. Legitimate applications can also use high CPU and modify many files. The alert is an investigative signal, not a definitive malware verdict. More context and additional telemetry are needed before classifying activity as malicious.

### 15. What would be needed to attribute file modifications directly to a process?

**Answer:**

RDRS would need process-aware file-operation telemetry that records the process identity responsible for each relevant file operation. The current watcher records file paths and modification activity but not the responsible PID and process creation time. Without that evidence, the correct description is temporal correlation rather than direct attribution.

### 16. What did you commit and push after Day 09?

**Answer:**

I committed the event correlator, correlation configuration, main application integration, correlation tests and controlled live validation tool. The commit was 14968fe with the message "Add multi-signal event correlation and live validation". Git confirmed that main was pushed successfully to origin/main.



## Day 10 – Alert enrichment, risk scoring and investigation context

### 1. What is alert enrichment in RDRS?

**Answer:**

Alert enrichment is the process of adding useful context to an alert after event correlation. In RDRS, the AlertEnricher adds a unique alert ID, risk score, severity, risk factors, an evidence summary, investigation recommendations and process-related context. This makes the alert easier to investigate without changing the underlying evidence or claiming that suspicious activity is confirmed ransomware.

### 2. What is the difference between event correlation and alert enrichment?

**Answer:**

Event correlation checks whether separate observations belong together within the configured time window. In Day 09, RDRS correlated process start, sustained high CPU and rapid file modification. Alert enrichment happens after correlation and adds a score, severity, explanation and recommended investigation steps. Correlation identifies the combined pattern; enrichment makes the resulting alert more informative.

### 3. Why did you add risk scoring?

**Answer:**

Risk scoring helps prioritise alerts for investigation. Different levels of CPU behaviour and file activity contribute different point values, so an analyst can see which configured signals influenced the alert's priority. The score is a rule-based investigation-priority indicator, not a probability that ransomware is present.

### 4. Does a risk score of 70/100 mean there is a 70% chance of ransomware?

**Answer:**

No. The score is calculated by adding configured points for observed CPU and file activity. It is not statistically calibrated and does not represent a probability or confidence percentage. A score of 70 means the configured rules assigned 70 points to the evidence. It does not mean ransomware has a 70% likelihood.

### 5. Which signals contribute points to the Day 10 risk score?

**Answer:**

The current scoring model assigns points based on average CPU usage and the number of unique modified files. The process-start event is required context for correlation, but it does not add points because starting a process is normal operating-system behaviour and should not increase risk by itself.

### 6. What are the current CPU risk-scoring thresholds?

**Answer:**

The configurable CPU rules assign 20 points at or above 80%, 35 points at or above 90%, and 50 points at or above 95%. The implementation checks the critical threshold first, followed by high and moderate, so only the highest applicable point value is returned. These are experimental lab settings, not validated production thresholds.

### 7. What are the current file-activity risk-scoring thresholds?

**Answer:**

The file-activity rules assign 20 points for at least 20 unique modified files, 35 points for at least 40, and 50 points for at least 100. The count represents unique file paths reported by the activity detector, not the total number of filesystem callbacks. These values are configurable and require broader validation.

### 8. How is the combined risk score calculated?

**Answer:**

RDRS adds the CPU points and file-activity points. For example, if CPU usage contributes 50 points and 20 unique modified files contribute 20 points, the total is 70. The current configuration has a maximum of 50 points from each signal, so the intended score range is 0 to 100.

### 9. How does RDRS classify severity?

**Answer:**

The configured severity minimums are 40 for LOW, 60 for MEDIUM and 80 for HIGH. The implementation checks HIGH first, then MEDIUM, and otherwise returns LOW. Therefore, scores below 40 are also returned as LOW by the current code, even though 40 is the configured LOW minimum. I would describe the actual implementation accurately rather than claim it has a separate informational severity.

### 10. Why are the scoring rules stored in config.yaml?

**Answer:**

Keeping thresholds and point values in config.yaml separates policy settings from the scoring implementation. It makes the rules easier to inspect, adjust and test. It also avoids hardcoding every threshold inside the Python logic. The values still need validation before they are used in a production environment.

### 11. Why can a per-process CPU measurement exceed 100%?

**Answer:**

Per-process CPU usage can exceed 100% when a process uses more than one logical CPU core. It is not the same measurement as system-wide CPU utilisation. During Day 10 validation, the controlled process reported approximately 100.60%, which is possible for a multi-core process measurement.

### 12. What information does an enriched RDRS alert contain?

**Answer:**

It contains a unique alert ID, risk score, severity, risk factors, evidence summary, investigation recommendations and investigation context. The context includes the PID, process creation time, file-attribution status and correlation window. The original correlated alert fields are preserved as well.

### 13. Why did you include risk factors in the alert?

**Answer:**

Risk factors explain how the score was calculated. Instead of showing only a number, the alert identifies which CPU measurement and file count contributed points. This makes the score more transparent and helps an analyst understand why the alert received its severity.

### 14. What investigation recommendations does the enricher provide?

**Answer:**

The current recommendations include inspecting the process identity, executable path and command line; reviewing endpoint telemetry; examining the modified-file timeline; checking whether the activity matches an authorised workload; and verifying whether the file activity is related to the process. These are guidance for an analyst, not automated response actions.

### 15. Why does the enriched alert preserve NOT_ATTRIBUTED_TO_PROCESS?

**Answer:**

The file watcher observes file modifications in the monitored directory but does not identify the process responsible for each modification. RDRS can correlate file activity in time with a process and its CPU signal, but it cannot prove that the process modified those files. Keeping NOT_ATTRIBUTED_TO_PROCESS makes that limitation explicit and avoids claiming unsupported attribution.

### 16. Why does the AlertEnricher validate its input?

**Answer:**

The scoring logic expects a dictionary containing a valid finite CPU measurement and a non-negative integer file count. It rejects missing, negative, boolean, string, NaN and infinite CPU values, as well as invalid file counts. This prevents malformed telemetry from producing misleading scores or unexpected runtime behaviour. Booleans are explicitly rejected because Python treats bool as a subclass of int.

### 17. How did you test the AlertEnricher?

**Answer:**

I added 19 dedicated tests in tests/test_alert_enricher.py. They cover combined scoring, severity classification, configurable thresholds, process-start context without points, preservation of original alert fields, unique IDs, risk factors, investigation recommendations, attribution context and invalid input handling.

### 18. What did the Day 10 controlled live validation demonstrate?

**Answer:**

I ran a harmless workload while the RDRS application monitored the configured directory. The application correlated process-start, sustained high-CPU and rapid file-modification signals, then enriched the resulting alert. The live alert had ID 45f4361e6776, PID 3564, average CPU of approximately 100.60%, 20 unique modified files, a risk score of 70/100 and MEDIUM severity. It also included investigation recommendations and retained NOT_ATTRIBUTED_TO_PROCESS. This validated the integrated pipeline under the tested conditions, not detection of actual ransomware.

### 19. What were the automated test results after Day 10?

**Answer:**

The dedicated alert-enrichment tests passed 19 out of 19, and the complete project regression suite passed 78 tests. The automated tests validate component and regression behaviour. The controlled workload was a separate live integration test.

### 20. Does a MEDIUM enriched alert mean the activity is malicious?

**Answer:**

No. It means the configured rules assigned a score in the MEDIUM range. Legitimate applications can produce high CPU usage and modify many files. An analyst must review process context, endpoint telemetry, file timelines and whether the activity is authorised before reaching a verdict.

### 21. What is the difference between a risk score and severity?

**Answer:**

The risk score is the numerical total produced by the configured scoring rules. Severity is the category assigned to that score using configured boundaries, such as LOW, MEDIUM or HIGH. The score shows the point total; severity provides a simpler priority label. Neither is a probability or a confirmed malware verdict.

### 22. What are the main limitations of the Day 10 scoring model?

**Answer:**

The thresholds and point weights are experimental and have not been calibrated against a labelled dataset. CPU and rapid file activity can occur in legitimate workloads, and the file watcher does not attribute modifications to a process. The score is not a probability and the system does not independently confirm ransomware execution. More diverse benign workload testing, richer telemetry and score calibration would be needed before considering production use.

### 23. What did you complete on Day 10?

**Answer:**

I implemented configurable risk scoring and alert enrichment, integrated it into the existing event-correlation flow, added evidence summaries and investigation recommendations, and validated input handling. I created a harmless controlled workload and observed a live MEDIUM alert with a score of 70/100. The dedicated enrichment tests passed 19 out of 19 and the full regression suite passed 78 tests. The implementation was committed as 593f1c3 and pushed to the repository's main branch.

## Day 11 – Alert persistence and historical records

### 1. Why did you add alert persistence to RDRS?

**Answer:**

Before Day 11, RDRS could generate an enriched alert and write information to its logs, but it did not have a dedicated structured store for retrieving alert records later. I added persistence so enriched alerts can be saved in a local database and queried after the monitoring application stops. This creates a basic historical record for investigation and testing.

### 2. Why did you choose SQLite?

**Answer:**

SQLite is a lightweight relational database that stores data in a local file and does not require a separate database server. Python provides the `sqlite3` module in its standard library, so I could add structured persistence without introducing another external dependency. It is appropriate for this local project stage, although a larger multi-endpoint deployment may need a central database or SIEM.

### 3. Where does persistence happen in the RDRS alert pipeline?

**Answer:**

Persistence happens after event correlation and alert enrichment. The correlator first checks whether the process-start, sustained-high-CPU and rapid-file-modification events form the required pattern. The alert enricher then adds the unique alert ID, risk score, severity, evidence summary and investigation recommendations. The storage component saves that enriched alert so the database retains the full investigation context.

### 4. What information does the alerts table store?

**Answer:**

The verified `alerts` table contains `alert_id`, `severity`, `risk_score`, `pid`, `created_at` and `alert_data`. The alert ID is the primary key. The PID is nullable because not every alert necessarily has a process identity. The `alert_data` column stores the complete enriched alert as JSON text, including nested evidence, risk factors and investigation recommendations.

### 5. Why is alert_id the primary key instead of PID?

**Answer:**

A process can generate more than one alert, and operating systems can reuse process IDs after a process exits. PID therefore does not uniquely identify an alert record. RDRS assigns each enriched alert its own unique alert ID and uses that value as the primary key. PID remains useful investigation context.

### 6. Why store both individual columns and the full JSON payload?

**Answer:**

The individual columns make common fields such as severity, risk score, PID and creation time easier to query. The JSON payload preserves the complete enriched alert, including nested evidence lists, risk factors, recommendations and investigation context. This gives the database both convenient structured fields and the original alert detail.

### 7. What is the purpose of a database transaction?

**Answer:**

A transaction groups database operations into a unit of work. If the operations complete successfully, the transaction is committed. If an error occurs, the incomplete work can be rolled back. RDRS uses transaction context management so a save operation is handled consistently, and it explicitly closes database connections after use.

### 8. How does RDRS behave if alert persistence fails?

**Answer:**

The application logs persistence errors and continues its monitoring flow rather than allowing an optional storage failure to stop detection. This improves monitoring availability, but it also means the failed alert may not be available in the historical database. Storage errors therefore still need to be reviewed and addressed.

### 9. Why does RDRS store a UTC creation timestamp as well as a monotonic event timestamp?

**Answer:**

The monotonic timestamp is used to measure elapsed time and enforce the event-correlation window. It is not a calendar date or time. The database creation timestamp is stored as an ISO 8601 UTC value so an analyst can understand when the alert was created and compare it with other records. These timestamps serve different purposes.

### 10. How did you verify that an alert was actually persisted?

**Answer:**

I started RDRS with persistence enabled and ran a harmless controlled workload. The application logged that an enriched alert was persisted successfully. I then queried the SQLite database by the alert ID and retrieved the row. Finally, I parsed and inspected the stored JSON payload to verify that the evidence, risk factors, investigation recommendations and context were preserved. The query returned exactly one record for that alert ID.

### 11. What was the successful Day 11 live persistence result?

**Answer:**

The retrieved alert ID was `84c64f984c10`. It contained PID `15108`, average CPU of approximately `100.23%`, 20 unique modified files, a 15-second correlation window, a risk score of 70/100 and MEDIUM severity. The evidence list contained PROCESS_STARTED, SUSTAINED_HIGH_CPU and RAPID_FILE_MODIFICATION. The stored record retained `NOT_ATTRIBUTED_TO_PROCESS` and the investigation recommendations. This was a benign controlled workload and validated the persistence pipeline, not actual ransomware detection.

### 12. Why is the SQLite database excluded from Git?

**Answer:**

The database is generated runtime data, not source code. It can change every time the application runs and may eventually contain endpoint information that should not be published. I added `data/*.db` to the project `.gitignore` so the local database remains available for testing but is not included in normal source-control changes. The storage implementation, configuration and tests remain version-controlled.

### 13. What automated tests did you run after Day 11 integration?

**Answer:**

The dedicated alert-store test module passed 23 tests. After integrating persistence into the application and completing cleanup, the full regression suite passed 101 tests. I also ran Python compilation checks and `git diff --check`. Separately, I performed live validation by saving an enriched alert to SQLite and retrieving its complete payload.

### 14. Does storing an alert in SQLite prove that ransomware was detected?

**Answer:**

No. Persistence proves that RDRS saved the alert record. The alert itself represents suspicious activity based on correlated process, CPU and file-modification signals. The controlled workload was benign, and the alert explicitly states that it requires investigation rather than confirming ransomware. Storage preserves the system's findings; it does not strengthen the underlying evidence or turn a suspicion into a verdict.

### 15. What are the current limitations of the Day 11 storage implementation?

**Answer:**

The current implementation provides local SQLite persistence. It does not yet provide a centralised multi-endpoint store, retention and rotation policies, automated backups, schema migration management, a historical-alert user interface or production-grade access controls. The file activity also remains temporally correlated rather than directly attributed to the process. These are potential future improvements rather than capabilities I would claim are already implemented.

### 16. What did you complete on Day 11?

**Answer:**

I added configurable SQLite alert persistence, implemented the alert storage component and integrated it after alert enrichment. I verified the database schema, ran the application with a harmless controlled workload, retrieved alert `84c64f984c10` and inspected its complete JSON payload. The dedicated storage tests passed 23 tests and the full regression suite passed 101 tests. I also excluded the generated database from Git and removed temporary CPU diagnostic logging.

## Day 12 – Configuration validation and reliability

### 1. Why did you add configuration validation to RDRS?

**Answer:**

The application depends on configuration values for monitoring paths, entropy analysis, detection windows, event correlation, risk scoring and alert persistence. If those values are missing or have unexpected types or ranges, the application can behave incorrectly. I added validation during configuration loading so invalid settings are rejected before the monitoring pipeline uses them.

### 2. What happens when RDRS loads its configuration?

**Answer:**

The `load_config()` function checks that the YAML file exists, opens it using UTF-8, parses it with `yaml.safe_load()`, verifies that the root value is a dictionary, calls `_validate_config()` and returns the configuration only if validation succeeds. A missing file raises `FileNotFoundError`, while an empty or invalid root raises `ValueError`. Invalid YAML syntax raises a YAML parser error.

### 3. Which configuration sections are required?

**Answer:**

The required top-level sections are `app`, `monitoring`, `entropy`, `detection`, `correlation` and `risk_scoring`. Each must be a dictionary. The validator also checks required nested values, such as the application name, simulation-mode Boolean, monitoring paths and the risk-scoring subsections.

### 4. Why does the numeric validation helper explicitly reject Booleans?

**Answer:**

In Python, `bool` is a subclass of `int`. That means `isinstance(True, int)` returns true. If I only checked whether a value was an integer or number, a Boolean could accidentally be accepted as a numeric threshold or point value. The helper checks the numeric type and separately rejects Boolean values.

### 5. Why does the validator reject NaN and infinity?

**Answer:**

NaN and infinity are non-finite floating-point values. They can produce unexpected comparison behaviour and are not meaningful values for the project's thresholds. I use `math.isfinite()` in the numeric helper so only finite integers and floats are accepted.

### 6. What ranges are enforced for entropy and timing settings?

**Answer:**

The entropy sample size must be a positive integer, and the high-entropy threshold must be a finite number between 0 and 8. Detection and correlation time windows must be positive finite numbers. The modified-file threshold must be a positive integer. These checks reject zero, negative values and invalid types.

### 7. How do you validate the risk-scoring configuration?

**Answer:**

For both CPU and file-activity scoring, moderate, high and critical thresholds must be finite, non-negative and strictly increasing. CPU thresholds cannot exceed 100. The associated risk points must be non-negative integers and must not decrease from moderate to critical. I also calculate the maximum possible CPU points plus file-activity points and reject a configuration if the combined maximum exceeds 100.

### 8. How are severity thresholds validated?

**Answer:**

The low, medium and high minimum values must each be finite numbers between 0 and 100. They must also be strictly increasing. This validates the configured severity boundaries without changing the existing severity-mapping logic or adding a new severity category.

### 9. How does configuration validation handle alert persistence?

**Answer:**

The `alert_persistence` section is optional. If it exists, it must be a dictionary and its `enabled` value must be a Boolean. If persistence is enabled, a non-empty `database_path` is required. If persistence is disabled, the validator does not require a database path.

### 10. How did you test configuration validation?

**Answer:**

I added `tests/test_config.py` with a valid configuration fixture and tests for successful loading, missing files, empty YAML, invalid YAML syntax, invalid root types, missing sections, invalid values, risk-threshold ordering, CPU limits, negative and Boolean risk points, maximum risk-score limits, severity thresholds and persistence settings. I used parameterised tests for groups of invalid values and deep copies so mutations in one test do not affect another.

### 11. What was the final Day 12 test result?

**Answer:**

After adding the configuration validation tests, I ran the full project test suite with `python -m pytest -q`. It passed 135 tests. I also called `load_config()` directly using the real application configuration, and it printed `Configuration validation successful`. This verified both the regression suite and the actual configured startup-loading path.

### 12. Does configuration validation make RDRS more accurate at detecting ransomware?

**Answer:**

Not directly. Configuration validation improves reliability by rejecting malformed or inconsistent settings before they are used. It does not change the detection algorithms, prove that a suspicious event is ransomware, or establish which process modified a file. It helps ensure that the existing components receive configuration values that meet the defined constraints.

### 13. What are the current limitations of the configuration validator?

**Answer:**

The validator enforces the structure and constraints explicitly implemented in `config.py`. It does not yet perform every possible operational check, such as confirming that all monitoring paths exist and are accessible, detecting duplicate paths, or providing a complete schema migration mechanism. More granular reporting of multiple validation errors could also be added later.

### 14. What did you complete on Day 12?

**Answer:**

I added startup-time configuration validation in `app/core/config.py` and created `tests/test_config.py`. The validator checks required sections, data types, finite numeric values, entropy and timing ranges, risk-scoring order and limits, severity boundaries and optional persistence settings. The full regression suite passed 135 tests, and the actual application configuration loaded successfully.
