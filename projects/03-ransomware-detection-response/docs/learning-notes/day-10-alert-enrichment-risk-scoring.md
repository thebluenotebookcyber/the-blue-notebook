# Day 10 – Alert Enrichment, Risk Scoring and Investigation Context

## Learning objectives

- Understand what alert enrichment adds after event correlation.
- Distinguish a detection signal, correlated alert, enriched alert and analyst verdict.
- Understand transparent, configurable risk scoring.
- Calculate CPU and file-activity risk points using threshold rules.
- Interpret severity boundaries and combined scores.
- Explain why a risk score is not a probability of ransomware.
- Understand why process-start context does not automatically add risk points.
- Validate inputs and avoid misleading alert data.
- Understand the limits of current process-to-file attribution.
- Use evidence summaries and recommendations to support an investigation.

## 1. What is alert enrichment?

Alert enrichment is the process of adding useful context to an alert after the underlying event or events have been detected and correlated.

A basic alert may say that several suspicious signals occurred. An enriched alert adds information that helps an analyst understand and investigate the observation.

In RDRS, enrichment adds:

- A unique alert ID
- A numerical risk score
- A severity label
- The factors that contributed to the score
- A concise evidence summary
- Investigation recommendations
- Context such as PID, process creation time, attribution status and correlation window

Enrichment does not create new endpoint telemetry. It organises and interprets the evidence already available to the application.

## 2. Detection, correlation, enrichment and verdict

These stages have different responsibilities.

| Stage | Meaning in RDRS |
|---|---|
| Detection | An individual component identifies an observation, such as sustained high CPU or rapid file modification. |
| Correlation | The correlator checks whether the required observations form a related pattern within the configured time window. |
| Enrichment | The alert enricher adds risk, severity, evidence explanation and investigation context. |
| Investigation | An analyst reviews the alert, supporting telemetry and surrounding activity. |
| Verdict | A conclusion is reached using the available evidence and investigation process. |

A correlated and enriched alert is still not a confirmed ransomware verdict. Enrichment makes an alert more actionable; it does not make uncertain evidence certain.

## 3. Why use risk scoring?

Security monitoring systems can produce many alerts. A score can help an analyst decide which alerts deserve attention first.

In RDRS, CPU behaviour and file activity contribute configurable points. A stronger observed condition can contribute more points than a moderate condition.

The score is designed to communicate investigation priority based on the configured rules. It is not a machine-learning probability, a statistical confidence value or the percentage likelihood that ransomware is present.

A score of 70/100 means that the configured rules assigned 70 points to the observed evidence. It does not mean there is a 70% chance of ransomware.

## 4. Configurable scoring rules

The rules are stored in `config.yaml`, rather than being scattered through the alert-enrichment logic.

Current Day 10 configuration:

```yaml
risk_scoring:
  cpu:
    moderate_threshold: 80
    high_threshold: 90
    critical_threshold: 95
    moderate_points: 20
    high_points: 35
    critical_points: 50

  file_activity:
    moderate_threshold: 20
    high_threshold: 40
    critical_threshold: 100
    moderate_points: 20
    high_points: 35
    critical_points: 50

  severity:
    low_minimum: 40
    medium_minimum: 60
    high_minimum: 80
```

Keeping the thresholds and point values in configuration makes the rules easier to inspect and adjust. It also allows tests to use different configurations without rewriting the scoring implementation.

These values are experimental lab settings. They are not validated production thresholds.

## 5. CPU risk points

The CPU scoring function compares the average CPU measurement against the configured thresholds.

| Average CPU measurement | Points |
|---|---:|
| Below 80% | 0 |
| 80% to below 90% | 20 |
| 90% to below 95% | 35 |
| 95% or higher | 50 |

The rules are checked from the highest threshold down. This matters because a measurement of 96% also satisfies the lower thresholds. Checking the critical condition first ensures that the highest applicable point value is selected, rather than adding every tier together.

CPU usage is a behavioural observation, not proof of malicious activity. Compilers, media tools, games, scientific workloads and other legitimate programs can use substantial CPU resources.

### Why can process CPU exceed 100%?

A per-process CPU measurement can exceed 100% when a process uses more than one logical CPU core. It is not the same as a system-wide CPU percentage.

The Day 10 live test reported approximately 100.60% for the workload process. That value is possible in per-process measurements and should not automatically be treated as invalid.

## 6. File-activity risk points

The file scoring function uses the number of unique modified files reported by the correlated alert.

| Unique modified files | Points |
|---|---:|
| Below 20 | 0 |
| 20 to below 40 | 20 |
| 40 to below 100 | 35 |
| 100 or more | 50 |

The count is based on unique file paths in the detector's aggregation window, not the total number of filesystem callbacks.

Rapid file modification can be relevant to ransomware investigation, but many legitimate activities also modify many files. Examples include extracting archives, synchronising folders, software updates and batch processing.

The file count therefore contributes to investigation priority; it does not establish malicious intent.

## 7. Why process start adds no risk points

The process-start event is required context in the Day 09 correlation rule. It helps establish that a process instance was observed starting and allows the CPU event to be matched to that process identity.

However, a new process starting is normal operating-system behaviour. Assigning points merely because a process started could inflate scores for ordinary activity.

For Day 10, process start contributes context but zero risk points. CPU and file-activity strengths determine the numerical score.

This is an example of separating evidence required for correlation from evidence selected for scoring.

## 8. Calculating the combined risk score

The current scoring model adds the CPU points and file-activity points:

```text
Risk score = CPU points + File-activity points
```

Examples:

| CPU points | File points | Total | Severity |
|---:|---:|---:|---|
| 20 | 20 | 40 | LOW |
| 35 | 20 | 55 | LOW |
| 35 | 35 | 70 | MEDIUM |
| 50 | 50 | 100 | HIGH |

The maximum configured contribution is 50 points from CPU plus 50 points from file activity, giving a maximum score of 100.

The implementation validates the resulting range. If a future configuration permits point values that could exceed 100, that configuration should be reviewed rather than silently presenting an out-of-range score.

## 9. Severity classification

The configured severity minimums are:

| Score | Classification |
|---|---|
| 0–39 | Below LOW classification |
| 40–59 | LOW |
| 60–79 | MEDIUM |
| 80–100 | HIGH |

The severity function checks the HIGH threshold first, then MEDIUM, and otherwise returns LOW. The current implementation therefore labels scores below 40 as LOW as well; the table's “below LOW classification” wording describes the intended score band, not a separate severity string emitted by the code.

This distinction is important when documenting actual code behaviour. If a future requirement introduces an explicit informational or unclassified severity below 40, both the implementation and tests must be updated.

## 10. Risk factors and evidence summary

An enriched alert explains which configured signals contributed points.

For example, a risk factor can state that an average CPU measurement of 100.60% contributed 50 points, while 20 unique modified files contributed 20 points.

The evidence summary describes the observations that were correlated: process start, sustained high CPU and rapid file modification.

A useful evidence summary must remain factual. It should say that the combination requires investigation, not that ransomware has been confirmed.

This helps prevent an alert's severity label from being mistaken for a malware verdict.

## 11. Investigation recommendations

RDRS adds recommendations to guide the next investigation steps.

The current recommendations include:

1. Inspect the process identity, executable path and command line.
2. Review endpoint telemetry for related process activity.
3. Examine the modified-file timeline and affected files.
4. Check whether the activity matches an authorised workload.
5. Verify whether file activity is related to the process when attribution is not established.

These are investigation suggestions, not actions automatically performed by RDRS. The application does not terminate the process or quarantine files as part of this enrichment feature.

## 12. Why preserve NOT_ATTRIBUTED_TO_PROCESS?

The file watcher observes modifications in the monitored directory, but the current telemetry does not identify the process responsible for each modification.

The correlator can establish that process, CPU and file-activity signals occurred within the configured time window. It cannot prove that the process itself modified the files.

Therefore, the enriched alert preserves:

```text
file_activity_attribution = NOT_ATTRIBUTED_TO_PROCESS
```

This is a deliberate accuracy safeguard. A security alert should distinguish what the system observed from what it cannot establish.

Direct attribution would require process-aware file-operation telemetry that records the responsible process identity for each operation.

## 13. Input validation

Risk scoring depends on numerical inputs. Invalid values can cause incorrect results or runtime errors.

The alert enricher rejects invalid CPU measurements such as:

- Missing values
- Negative values
- Boolean values
- Strings that look like numbers
- NaN and infinity

It also rejects file counts that are negative, non-integer, missing or boolean.

Booleans need explicit rejection in Python because `bool` is a subclass of `int`. Without that check, `True` could be accepted as a file count of 1.

Finite-number validation also matters because NaN and infinity are numeric floating-point values but are not valid measurements for this scoring model.

## 14. Controlled live validation

The Day 10 validation script, `day10_workload.py`, generates harmless CPU activity and repeated modifications to temporary text files.

The script was run while the RDRS application monitored the configured directory. The goal was to exercise the integrated process, CPU, file-activity, correlation and enrichment path.

### Successful enriched alert

- Alert ID: `45f4361e6776`
- PID: `3564`
- Average CPU: approximately `100.60%`
- Unique modified files: `20`
- CPU points: `50`
- File-activity points: `20`
- Total risk score: `70/100`
- Severity: `MEDIUM`

The evidence contained:

```text
PROCESS_STARTED
SUSTAINED_HIGH_CPU
RAPID_FILE_MODIFICATION
```

The alert also preserved `NOT_ATTRIBUTED_TO_PROCESS` and included investigation recommendations.

The workload was benign. This test validates the expected pipeline behaviour under the tested conditions; it is not a test against actual ransomware.

## 15. Automated tests and regression verification

Day 10 added 19 dedicated tests in `tests/test_alert_enricher.py`.

Coverage included:

- Combined risk-score calculation
- Severity classification
- Configurable severity boundaries
- Process-start context without additional points
- Preservation of original alert fields
- Unique alert IDs
- Risk factors and investigation recommendations
- Attribution context
- Invalid CPU values
- Invalid file counts
- Invalid alert objects

The full project regression suite passed:

```text
78 passed
```

The dedicated tests validate the enrichment component's logic. The controlled live workload separately validates the integrated monitoring path under the conditions tested.

## 16. Limitations and future improvements

- The scoring thresholds and point weights are experimental.
- The score is not calibrated against a labelled dataset and is not a probability.
- CPU and file activity can be high during legitimate workloads.
- The current file watcher cannot attribute each modification to a process.
- The system does not independently confirm ransomware execution.
- More diverse benign workloads are needed to evaluate false-positive behaviour.
- Future work could add richer process context, process-aware file telemetry, baseline-aware scoring, score calibration and additional evidence sources.

## Key takeaway

Alert enrichment turns a correlated event into a more useful investigation record by adding a score, severity, explanation and recommended next steps. In Day 10, RDRS generated a MEDIUM alert with a score of 70/100 during a harmless controlled workload, and all 78 automated tests passed.

The score communicates how the configured rules prioritise the observed activity. It does not prove ransomware, establish process-to-file attribution or replace analyst investigation.

## Revision questions

1. What is alert enrichment, and how is it different from event correlation?
2. Why is a risk score useful to an analyst?
3. Why must a score of 70/100 not be described as a 70% probability of ransomware?
4. Which two signals contribute points in the current Day 10 scoring model?
5. Why does PROCESS_STARTED provide context but no risk points?
6. How many points are assigned for an average CPU measurement of 92%?
7. How many points are assigned for 20 unique modified files?
8. What score and severity result from 35 CPU points plus 35 file-activity points?
9. Why are scoring thresholds stored in config.yaml?
10. Why can a per-process CPU measurement exceed 100%?
11. Why does the alert retain NOT_ATTRIBUTED_TO_PROCESS?
12. Why does the enricher reject NaN, infinity and boolean CPU values?
13. What investigation steps are recommended by the enriched alert?
14. What did the Day 10 controlled workload validate, and what did it not validate?
15. What additional telemetry would help establish process-to-file attribution?
