# Day 1 – Project Setup and File Monitoring

## What I did

- Set up the project using Python.
- Created a Python virtual environment.
- Installed the Watchdog library.
- Built a basic file activity monitor.
- Configured logging to save file events.
- Tested the monitor by creating, modifying and deleting a sample text file.

## What I learned

Watchdog is a Python library that can monitor changes in files and folders.

It can report events such as:
- File creation
- File modification
- File deletion
- File renaming or moving

The monitor currently watches the `monitored_files` folder and writes activity to `logs/activity.log`.

## Testing and observations

I ran the monitor and tested it with `test.txt`.

The program correctly reported:
- File created
- File modified
- File deleted

I also checked `logs/activity.log` and confirmed that the events were saved.

Saving a file can produce multiple modification events. This can happen because of how Windows and applications handle file saves. We need to account for duplicate events when building detection logic.

## Understanding the first detection idea

Ransomware may modify or encrypt many files in a short period.

One possible warning sign is an unusually high number of different files being modified within a short time window.

For our first experiment, we plan to start with:
- Time window: 10 seconds
- Initial threshold: More than 20 unique files modified
- Expected result: Generate a suspicious activity alert

This is only an initial test rule. High file activity does not prove that ransomware is running. Legitimate applications can also modify many files quickly, so we will test and adjust the threshold.

## Current status

Basic file activity monitoring is working, and the log file has been verified.

Ransomware detection logic and response features have not been implemented yet.

## Next step

Build and test the first file activity detection rule using harmless test files.
