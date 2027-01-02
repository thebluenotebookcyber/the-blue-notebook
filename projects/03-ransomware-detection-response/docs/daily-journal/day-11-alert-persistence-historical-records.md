# Day 11 – Alert Persistence and Historical Records

## Objective

Add durable storage for enriched RDRS alerts so that alerts remain available after the monitoring application stops. Use Python's built-in SQLite support, keep persistence configurable, and verify that a live enriched alert can be saved and retrieved.

## Work completed

1. Added an `alert_persistence` configuration section to `config.yaml`:
   - Persistence enabled/disabled setting.
   - Configurable database path: `data/rdrs_alerts.db`.
2. Implemented `AlertStore` in `app/storage/alert_store.py`.
3. Created the SQLite `alerts` table with:
   - `alert_id` as the primary key.
   - `severity`, `risk_score`, and nullable `pid` fields.
   - UTC `created_at` timestamp.
   - `alert_data` containing the complete enriched alert as JSON text.
4. Integrated alert persistence into the correlated-alert submission flow after enrichment.
5. Added startup initialization using the configured database path.
6. Kept persistence failures from stopping the monitoring application; storage errors are logged.
7. Added database connection and transaction lifecycle handling so connections are closed reliably.
8. Added dedicated alert-store tests covering persistence and retrieval behaviour.
9. Added a Git ignore rule for the runtime SQLite database so local generated data is not committed.
10. Removed temporary CPU sampling diagnostic logging after completing live troubleshooting.

## Database design

The database is stored at:

```text
data/rdrs_alerts.db
```

The verified table schema is:

```sql
CREATE TABLE alerts (
    alert_id TEXT PRIMARY KEY,
    severity TEXT NOT NULL,
    risk_score INTEGER NOT NULL,
    pid INTEGER,
    created_at TEXT NOT NULL,
    alert_data TEXT NOT NULL
);
```

The individual columns make important alert attributes available for querying. The JSON payload preserves the full enriched alert, including evidence, risk factors, recommendations and investigation context.

The timestamp is stored as an ISO 8601 UTC value. The monotonic timestamp used for event correlation remains an elapsed-time measurement and is not used as the human-readable creation time.

## Live validation

The application was started with alert persistence enabled. A harmless controlled workload generated process, CPU and file-activity observations. RDRS correlated the three required event types, enriched the alert and saved it to SQLite.

### Retrieved alert

- Alert ID: `84c64f984c10`
- Process PID: `15108`
- Average CPU: `100.23%`
- Unique modified files: `20`
- Correlation window: `15 seconds`
- Risk score: `70/100`
- Severity: `MEDIUM`
- Database table: `alerts`
- Database record count for this alert ID: `1`

### Stored evidence

```text
PROCESS_STARTED
SUSTAINED_HIGH_CPU
RAPID_FILE_MODIFICATION
```

### Attribution limitation

```text
NOT_ATTRIBUTED_TO_PROCESS
```

The retrieved JSON contained the original correlated event details, risk factors, evidence summary, investigation recommendations and investigation context. It explicitly stated that the activity required investigation and was not confirmation of ransomware.

The database record's `created_at` value was:

```text
2027-01-02T15:31:41.966927+00:00
```

This is a UTC timestamp. The live validation used a benign workload; it demonstrated persistence of a generated alert, not detection of actual ransomware.

## Automated verification

Dedicated alert-store tests:

```text
23 passed
```

Full project regression suite after integration and cleanup:

```text
101 passed
```

Python compilation checks for the application and storage module completed successfully. `git diff --check` was also rerun after removing trailing whitespace. Git displayed an LF-to-CRLF conversion notice for `config.yaml`; this was a line-ending notice, not a test failure.

## Runtime data handling

The SQLite database is generated runtime data. It is retained locally for testing and excluded from Git with:

```gitignore
# Runtime database
data/*.db
```

The source implementation, configuration, tests and documentation remain part of the project. The database itself should not be committed as a generated local artifact.

## Outcome

**Day 11 implementation and live persistence validation completed.** RDRS successfully detected and correlated the tested activity, enriched the resulting alert, saved the complete record to SQLite and retrieved that record by alert ID. The full regression suite passed 101 tests.

## Limitations and next considerations

- SQLite persistence provides local historical storage; it is not a centralised or tamper-resistant security event store.
- The current alert is a suspicious-activity finding, not a confirmed ransomware verdict.
- File activity remains temporally correlated and is not directly attributed to the process.
- Database retention, rotation, backup, access control and migration strategy have not yet been implemented.
- The scoring thresholds remain experimental lab settings.
- The generated database is intentionally excluded from version control.

## Daily reflection

Today I learned that generating an alert is not enough if the information disappears when an application stops. Persisting enriched alerts gives the system a basic historical record that can be queried later.

I also learned to separate runtime data from source code in version control. The most important validation was not just seeing a successful log message: I queried SQLite and retrieved the complete alert payload, including its evidence and investigation context.

The live test used a harmless workload. It demonstrated the persistence pipeline while preserving the distinction between suspicious behaviour and proof of ransomware.
