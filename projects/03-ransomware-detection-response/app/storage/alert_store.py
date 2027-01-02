import json
import sqlite3
from contextlib import closing, contextmanager
from datetime import datetime, timezone
from pathlib import Path


class AlertStore:
    """Persist enriched RDRS alerts in a local SQLite database."""

    def __init__(self, database_path):
        self.database_path = Path(database_path)
        self.database_path.parent.mkdir(parents=True, exist_ok=True)
        self._initialize_database()

    def _connect(self):
        connection = sqlite3.connect(
            self.database_path,
            timeout=10
        )
        connection.row_factory = sqlite3.Row
        connection.execute("PRAGMA busy_timeout = 10000")
        return connection

    @contextmanager
    def _connection(self):
        """Manage a database transaction and always close its connection."""
        with closing(self._connect()) as connection:
            with connection:
                yield connection

    def _initialize_database(self):
        with self._connection() as connection:
            connection.execute(
                """
                CREATE TABLE IF NOT EXISTS alerts (
                    alert_id TEXT PRIMARY KEY,
                    severity TEXT NOT NULL,
                    risk_score INTEGER NOT NULL,
                    pid INTEGER,
                    created_at TEXT NOT NULL,
                    alert_data TEXT NOT NULL
                )
                """
            )

    def save_alert(self, alert):
        if not isinstance(alert, dict):
            raise TypeError("Alert must be a dictionary.")

        required_fields = ("alert_id", "severity", "risk_score")
        missing_fields = [
            field for field in required_fields if field not in alert
        ]

        if missing_fields:
            raise ValueError(
                f"Alert is missing required fields: {', '.join(missing_fields)}"
            )

        if not isinstance(alert["alert_id"], str) or not alert["alert_id"].strip():
            raise ValueError("alert_id must be a non-empty string.")

        if not isinstance(alert["severity"], str) or not alert["severity"].strip():
            raise ValueError("severity must be a non-empty string.")

        if (
            isinstance(alert["risk_score"], bool)
            or not isinstance(alert["risk_score"], int)
            or not 0 <= alert["risk_score"] <= 100
        ):
            raise ValueError("risk_score must be an integer between 0 and 100.")

        stored_alert = dict(alert)
        created_at = datetime.now(timezone.utc).isoformat()
        stored_alert["created_at"] = created_at

        alert_data = json.dumps(stored_alert)

        with self._connection() as connection:
            connection.execute(
                """
                INSERT INTO alerts (
                    alert_id,
                    severity,
                    risk_score,
                    pid,
                    created_at,
                    alert_data
                )
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                (
                    stored_alert["alert_id"],
                    stored_alert["severity"],
                    stored_alert["risk_score"],
                    stored_alert.get("pid"),
                    created_at,
                    alert_data,
                ),
            )

        return stored_alert

    def get_alert(self, alert_id):
        with self._connection() as connection:
            row = connection.execute(
                "SELECT alert_data FROM alerts WHERE alert_id = ?",
                (alert_id,),
            ).fetchone()

        if row is None:
            return None

        return json.loads(row["alert_data"])

    def get_recent_alerts(self, limit=50):
        if isinstance(limit, bool) or not isinstance(limit, int) or limit <= 0:
            raise ValueError("limit must be a positive integer.")

        with self._connection() as connection:
            rows = connection.execute(
                """
                SELECT alert_data
                FROM alerts
                ORDER BY created_at DESC, rowid DESC
                LIMIT ?
                """,
                (limit,),
            ).fetchall()

        return [json.loads(row["alert_data"]) for row in rows]
