# Day 10 – Alert Enrichment, Risk Scoring and Investigation Context

## Objective

Extend the multi-signal correlation system by enriching correlated alerts with a unique alert ID, configurable risk score, severity classification, evidence summary and investigation recommendations.

The objective was to make correlated alerts more useful for investigation without treating suspicious activity as confirmed ransomware.

## Work completed

1. Added configurable risk-scoring rules to `config.yaml` for CPU behaviour and file activity.
2. Implemented `AlertEnricher` in `app/detectors/alert_enricher.py`.
3. Added CPU-based risk points:
   - Moderate: 80% CPU – 20 points
   - High: 90% CPU – 35 points
   - Critical: 95% CPU – 50 points
4. Added file-activity risk points:
   - Moderate: 20 unique files – 20 points
   - High: 40 unique files – 35 points
   - Critical: 100 unique files – 50 points
5. Implemented severity classification:
   - LOW: 40–59
   - MEDIUM: 60–79
   - HIGH: 80–100
6. Generated a unique alert ID for each enriched alert.
7. Added risk factors explaining which signals contributed to the score.
8. Added an evidence summary and investigation recommendations.
9. Preserved the file-attribution limitation as `NOT_ATTRIBUTED_TO_PROCESS`.
10. Integrated alert enrichment into the existing event-correlation flow in `src/main.py`.
11. Added input validation to reject invalid CPU measurements and file counts.
12. Created `day10_workload.py` to perform harmless controlled CPU and file-activity validation.
13. Added 19 dedicated alert-enrichment tests.
14. Ran the full regression suite and verified the live alert output.

## Risk-scoring logic

The alert enricher evaluates the average CPU measurement and unique modified-file count from a correlated alert.

Each signal contributes points according to its configured threshold. The points are added together to produce a score between 0 and 100.

The process-start event provides investigation context but does not contribute risk points.

### Severity classification

| Risk score | Severity |
|---|---|
| 0–59 | LOW |
| 60–79 | MEDIUM |
| 80–100 | HIGH |

Note: `low_minimum: 40` is present in configuration, but the current `_determine_severity()` implementation returns LOW for every score below the MEDIUM threshold. Therefore, scores from 0–39 are also labelled LOW. The configured low minimum is not currently used to produce a separate severity category.

The score is an investigation-priority indicator. It is not a probability, confidence percentage or definitive malware verdict.

The thresholds are experimental lab settings and require further validation against legitimate and suspicious workloads.

## Alert enrichment

Each correlated alert is enriched with:

- Unique alert ID
- Risk score
- Severity
- Risk factors
- Evidence summary
- Investigation recommendations
- Investigation context, including PID, process creation time, file-attribution status and correlation window

The recommendations guide an analyst to inspect process identity, executable path, command line, endpoint telemetry, modified-file timelines and whether the activity matches an authorised workload.

The system also explicitly warns that current telemetry does not establish process-to-file attribution.

## Live validation

A harmless controlled workload was executed while the RDRS application monitored the configured directory.

The workload generated CPU activity and repeated modifications to temporary text files. This allowed the application to observe the process, sustained CPU activity and rapid file modifications.

### Successful enriched alert

- Alert ID: `45f4361e6776`
- Process PID: `3564`
- Average CPU: `100.60%`
- Unique modified files: `20`
- Risk score: `70/100`
- Severity: `MEDIUM`

### Correlated evidence

```text
PROCESS_STARTED
SUSTAINED_HIGH_CPU
RAPID_FILE_MODIFICATION
```

### Attribution

```text
NOT_ATTRIBUTED_TO_PROCESS
```

The alert included an evidence summary explaining that the observed combination represented suspicious activity requiring investigation, not confirmation of ransomware.

Investigation recommendations were also generated successfully.

The CPU measurement exceeded 100%. This is possible because per-process CPU measurements can exceed 100% when a process uses multiple CPU cores.

The controlled workload was benign. Its successful detection demonstrates that the correlation and enrichment pipeline operated as expected; it does not demonstrate detection of actual ransomware.

## Automated verification

Dedicated alert-enrichment tests:

```text
19 passed
```

Full regression suite:

```text
78 passed
```

The tests covered risk scoring, severity classification, unique alert IDs, preservation of original alert fields, investigation recommendations and invalid input handling.

## Git verification

Implementation commit:

```text
593f1c3
Add alert enrichment and risk scoring
```

The implementation was pushed successfully to the repository's `main` branch.

The Day 10 documentation is being added in a separate documentation update.

## Outcome

**Day 10 implementation completed.** RDRS successfully enriched a correlated alert with a risk score of 70/100, MEDIUM severity, supporting evidence and investigation recommendations during controlled live validation.

All 78 automated tests passed.

## Limitations and next considerations

- Risk scores are prioritisation indicators, not probabilities of malicious activity.
- The current CPU and file-activity thresholds are experimental.
- The file watcher does not establish which process modified the observed files.
- High CPU and rapid file modifications can occur during legitimate workloads.
- The current system does not independently confirm ransomware execution.
- Further validation against diverse benign workloads is necessary to assess false-positive behaviour.
- Future improvements can include richer process context, improved attribution telemetry, baseline-aware detection and further score calibration.

## Daily reflection

Today I learned that detecting suspicious activity is only one part of a security monitoring system. An alert also needs context so an analyst can understand why it was generated and what to investigate next.

Implementing risk scoring helped me understand how multiple signals can contribute different levels of risk. I also learned why a score should not be presented as a probability of an attack.

The live validation demonstrated the complete flow from event correlation to alert enrichment. Most importantly, I preserved the distinction between observed evidence and conclusions that the available telemetry cannot prove.
