# Day 1 – Project Setup and File Monitoring

## What I did

- Set up the project using Python.
- Created a virtual environment.
- Installed the Watchdog library.
- Built a basic file activity monitor.
- Set up logging so file events can be saved.

## What I learned

Watchdog is a Python library that can monitor changes in files and folders.

It can report events such as:
- File creation
- File modification
- File deletion
- File renaming or moving

## Testing

I tested the monitor with a sample text file inside the `monitored_files` folder.

The program reported the file being created, modified, renamed, and deleted.

## Observation

Saving a file can produce multiple modification events. This is normal for some applications and is something to account for when building detection logic.

## Current status

Basic file activity monitoring is working.

This is not ransomware detection yet. Detection rules and response features are still to be built.
