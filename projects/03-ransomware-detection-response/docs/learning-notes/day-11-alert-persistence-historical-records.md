# Day 11 – Alert Persistence and Historical Records

## Learning objectives

- Explain why security alerts need durable storage.
- Understand the role of SQLite in a small endpoint-monitoring project.
- Distinguish structured database columns from a JSON payload.
- Understand primary keys and why alert IDs should be unique.
- Explain how alert persistence fits after correlation and enrichment.
- Understand transaction and connection lifecycle management.
- Retrieve and inspect a stored alert.
- Separate runtime database files from version-controlled source code.
- Recognise the limitations of local SQLite persistence.

## 1. Why persist security alerts?

A detection system that only writes alerts to a console or log can lose convenient access to structured alert details when the process stops or logs rotate.

Persistence means saving records to durable storage so the application or an analyst can retrieve them later.

In RDRS, the pipeline now has these stages:

1. Detection components observe individual behaviours.
2. Event correlation checks whether the required signals form a pattern.
3. Alert enrichment adds a unique ID, risk score, severity and investigation context.
4. Alert persistence stores the enriched record.
5. Retrieval makes previously stored alerts available for later inspection.

Persistence does not make an alert more accurate. It preserves the evidence and context that the system generated.

## 2. Why SQLite?

SQLite is a lightweight relational database engine. It stores a database in a local file and does not require a separate database server process.

Python includes the `sqlite3` module in its standard library, so RDRS can use SQLite without adding a third-party database dependency.

SQLite is suitable for this stage because RDRS is a local learning project and needs straightforward structured storage. A larger multi-endpoint deployment may require a central database or event platform with stronger concurrency, access-control, availability and operational features.

## 3. Database, table, row and column

A database is an organised collection of data. In this project the database file is:

```text
data/rdrs_alerts.db
```

The database contains a table named `alerts`. A table stores records in rows, with each column representing a field.

The verified schema is:

| Column | Purpose |
|---|---|
| `alert_id` | Unique identifier for the alert; primary key |
| `severity` | Enriched severity label |
| `risk_score` | Numeric rule-based risk score |
| `pid` | Process ID when available |
| `created_at` | ISO 8601 UTC creation timestamp |
| `alert_data` | Complete enriched alert serialised as JSON text |

The schema uses `NOT NULL` constraints for required values and permits `pid` to be null because some alert types may not have a process ID.

## 4. What is a primary key?

A primary key uniquely identifies each row in a table. In RDRS, `alert_id` is the primary key.

This prevents two rows from having the same alert ID. It also gives the application a stable value to use when retrieving a particular alert.

A process ID is not a suitable alert primary key: a process can generate more than one alert, and operating systems can reuse PIDs. The alert ID identifies the alert record, while PID is supporting investigation context.

## 5. Structured columns and JSON payload

RDRS stores selected fields in dedicated columns and also stores the complete enriched alert in `alert_data` as JSON text.

This hybrid approach has two benefits:

- Common fields such as alert ID, severity, risk score and PID are straightforward to filter or display.
- The JSON payload preserves nested information such as evidence lists, risk factors, investigation recommendations and investigation context.

JSON is a data-interchange format that represents objects, arrays, strings, numbers, booleans and null values. Python's `json` module can serialise a Python dictionary to JSON text and parse JSON text back into Python data.

The JSON payload is not a separate database table. It is text stored in the `alert_data` column.

## 6. Where persistence belongs in the pipeline

Persistence is performed after alert enrichment.

The correlator first determines whether the required observations form a suspicious pattern. The enricher then adds the alert ID, score, severity and investigation context. Saving the enriched object means the database retains the complete alert rather than only an individual raw event.

This order also keeps responsibilities separate: detectors observe behaviour, the correlator combines signals, the enricher adds context, and the storage component handles database operations.

## 7. SQLite transactions

A transaction groups database operations into a unit of work. When the transaction completes successfully, it is committed. If an error occurs during the transaction, the database can roll back the incomplete work.

Using transaction context management helps prevent partially applied writes. RDRS also manages connection closure explicitly so connections do not remain open unnecessarily.

A connection and a transaction are related but different concepts:

- A connection represents the application's interaction with the database.
- A transaction represents a group of operations that should succeed or fail together.

## 8. Why handle persistence errors?

Storage can fail because of filesystem permissions, unavailable paths, database locks, malformed data or other SQLite errors.

The monitoring application should not necessarily stop collecting security telemetry just because optional alert persistence is temporarily unavailable. RDRS logs persistence failures while keeping the main monitoring flow running.

This is a deliberate availability trade-off. It also means an analyst must notice storage errors: an alert that could not be saved will not be available in historical database queries.

## 9. Timestamps: wall clock versus monotonic time

RDRS uses monotonic timestamps to measure elapsed time for event correlation. A monotonic clock is appropriate for comparing intervals because it is not intended to represent calendar time.

A database record also needs a human-readable creation time. RDRS stores an ISO 8601 UTC timestamp in `created_at`.

These timestamps serve different purposes:

| Timestamp | Purpose |
|---|---|
| Monotonic timestamp | Compare event timing and enforce the correlation window |
| UTC wall-clock timestamp | Record when the alert was created in a calendar timeline |

A monotonic value should not be displayed as if it were a date or time.

## 10. Retrieving and inspecting a record

A parameterised SQL query can retrieve a record by its alert ID:

```python
row = connection.execute(
    "SELECT * FROM alerts WHERE alert_id = ?",
    (alert_id,)
).fetchone()
```

The question mark is a parameter placeholder. Passing the alert ID separately keeps data values separate from SQL syntax and avoids building a query by string concatenation.

The stored JSON text can then be parsed:

```python
import json

alert = json.loads(row["alert_data"])
```

A retrieval test should verify not only that a row exists, but also that important fields and the nested payload can be read correctly.

## 11. Live validation result

The Day 11 controlled live validation produced and persisted this enriched alert:

| Field | Retrieved value |
|---|---|
| Alert ID | `84c64f984c10` |
| PID | `15108` |
| Average CPU | `100.23%` |
| Unique modified files | `20` |
| Correlation window | `15 seconds` |
| Risk score | `70/100` |
| Severity | `MEDIUM` |
| Attribution | `NOT_ATTRIBUTED_TO_PROCESS` |

The JSON payload contained all three evidence types:

```text
PROCESS_STARTED
SUSTAINED_HIGH_CPU
RAPID_FILE_MODIFICATION
```

The database query returned exactly one record for the alert ID. The retrieved payload also included the risk factors, evidence summary, investigation recommendations and investigation context.

The workload was benign. This validates alert creation, persistence and retrieval under the tested conditions; it does not demonstrate detection of actual ransomware.

## 12. Why preserve the attribution limitation?

The file watcher detects rapid modifications in the monitored directory but does not identify the process responsible for each file operation.

The system can therefore correlate file activity with process and CPU observations in time, but it cannot prove that the process modified the files. The stored alert retains `NOT_ATTRIBUTED_TO_PROCESS` so historical records do not overstate what the telemetry establishes.

Persisting an alert should preserve its limitations as well as its positive evidence.

## 13. Runtime data and Git

The SQLite database is generated while the application runs. It is useful for local testing, but it should not be committed as source code.

The project `.gitignore` contains:

```gitignore
# Runtime database
data/*.db
```

This excludes generated SQLite database files while keeping the storage implementation and tests available for version control.

A database can contain operational or sensitive endpoint information in a real deployment. Access, retention, backup and protection policies would need to be designed before storing real endpoint data.

## 14. Testing strategy

The dedicated alert-store tests cover storage behaviour, while the full project suite checks that persistence integration does not break existing detection, correlation or enrichment behaviour.

Day 11 verification results:

- Dedicated alert-store tests: 23 passed.
- Full regression suite: 101 passed.
- Python compilation checks: successful.
- Live SQLite insertion and retrieval: successful.
- Retrieved record count for alert ID `84c64f984c10`: 1.

Automated tests and live integration validation provide different evidence. Passing tests do not replace a controlled end-to-end run, and a successful live run does not replace regression testing.

## 15. Limitations and future improvements

The current implementation is a local persistence layer, not a production-grade central logging platform.

Potential future improvements include:

- Alert retention and cleanup policies.
- Database backup and recovery.
- Schema migrations as the alert format evolves.
- Stronger access controls and protection of stored endpoint data.
- Export or forwarding to a central SIEM.
- Querying, filtering and presenting historical alerts.
- Monitoring storage failures and database health.

## Key takeaways

- Persistence allows alerts to be retrieved after the monitoring process stops.
- SQLite provides a lightweight local relational database.
- A primary key gives each alert record a stable unique identity.
- Dedicated columns support common queries; JSON preserves the complete enriched object.
- Parameterised queries separate data values from SQL syntax.
- Transactions and explicit connection closure help manage database operations safely.
- Monotonic time and UTC wall-clock time have different purposes.
- Runtime databases should be excluded from source control.
- Stored alerts must preserve evidence limitations and must not be described as proof of ransomware.
