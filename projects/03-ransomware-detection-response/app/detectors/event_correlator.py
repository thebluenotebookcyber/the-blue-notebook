
from math import isfinite
from time import monotonic


class EventCorrelator:
    """Correlate related security events within a time window."""

    SUPPORTED_EVENTS = {
        "PROCESS_STARTED",
        "SUSTAINED_HIGH_CPU",
        "RAPID_FILE_MODIFICATION",
    }

    def __init__(self, time_window_seconds=15.0):
        if (
            isinstance(time_window_seconds, bool)
            or not isinstance(time_window_seconds, (int, float))
            or not isfinite(time_window_seconds)
            or time_window_seconds <= 0
        ):
            raise ValueError(
                "Correlation time window must be a positive number."
            )

        self.time_window_seconds = float(time_window_seconds)

        # Store events in timestamp order.
        self.recent_events = []

        # Track combinations already reported.
        self.emitted_correlations = set()

        # Highest timestamp received so far.
        self.latest_timestamp = None

    @staticmethod
    def _valid_timestamp(timestamp):
        """Check whether a timestamp is a valid finite number."""

        return (
            isinstance(timestamp, (int, float))
            and not isinstance(timestamp, bool)
            and isfinite(timestamp)
        )

    @staticmethod
    def _valid_process_identity(pid, create_time):
        """Validate the identity of a process."""

        return (
            isinstance(pid, int)
            and not isinstance(pid, bool)
            and pid > 0
            and EventCorrelator._valid_timestamp(create_time)
        )

    def add_event(self, event):
        """Add an event and identify newly completed correlations."""

        if not isinstance(event, dict):
            return []

        event_type = event.get("event_type")

        if event_type not in self.SUPPORTED_EVENTS:
            return []

        timestamp = event.get("timestamp", monotonic())

        if not self._valid_timestamp(timestamp):
            return []

        # Validate the process identity for process and CPU events.
        if event_type == "PROCESS_STARTED":
            process = event.get("process")

            if not isinstance(process, dict):
                return []

            if not self._valid_process_identity(
                process.get("pid"),
                process.get("create_time"),
            ):
                return []

        elif event_type == "SUSTAINED_HIGH_CPU":
            if not self._valid_process_identity(
                event.get("pid"),
                event.get("create_time"),
            ):
                return []

        elif event_type == "RAPID_FILE_MODIFICATION":
            file_count = event.get("unique_file_count")

            if (
                not isinstance(file_count, int)
                or isinstance(file_count, bool)
                or file_count < 0
            ):
                return []

        normalized_event = {
            **event,
            "timestamp": float(timestamp),
        }

        # Reject events that are already outside the active window.
        if self.latest_timestamp is not None:
            if (
                timestamp
                < self.latest_timestamp - self.time_window_seconds
            ):
                return []

        # Update the highest timestamp received.
        if (
            self.latest_timestamp is None
            or timestamp > self.latest_timestamp
        ):
            self.latest_timestamp = float(timestamp)

        self.recent_events.append(normalized_event)

        # Sort because events can arrive from different threads.
        self.recent_events.sort(key=lambda item: item["timestamp"])

        self._remove_old_events()

        return self._evaluate_correlations()

    def _remove_old_events(self):
        """Remove events and alert fingerprints outside the window."""

        if self.latest_timestamp is None:
            return

        cutoff = self.latest_timestamp - self.time_window_seconds

        self.recent_events = [
            event
            for event in self.recent_events
            if event["timestamp"] >= cutoff
        ]

        # Keep deduplication records only while their events are relevant.
        self.emitted_correlations = {
            fingerprint
            for fingerprint in self.emitted_correlations
            if max(fingerprint[1:]) >= cutoff
        }

    def _evaluate_correlations(self):
        """Find process, CPU and file events within one time window."""

        process_events = [
            event for event in self.recent_events
            if event["event_type"] == "PROCESS_STARTED"
        ]

        cpu_events = [
            event for event in self.recent_events
            if event["event_type"] == "SUSTAINED_HIGH_CPU"
        ]

        file_events = [
            event for event in self.recent_events
            if event["event_type"] == "RAPID_FILE_MODIFICATION"
        ]

        signals = []

        for cpu_event in cpu_events:
            pid = cpu_event["pid"]
            create_time = cpu_event["create_time"]

            matching_processes = [
                event
                for event in process_events
                if event["process"]["pid"] == pid
                and event["process"]["create_time"] == create_time
            ]

            for process_event in matching_processes:
                for file_event in file_events:

                    timestamps = (
                        process_event["timestamp"],
                        cpu_event["timestamp"],
                        file_event["timestamp"],
                    )

                    # All three events must fit in the same window.
                    if max(timestamps) - min(timestamps) > (
                        self.time_window_seconds
                    ):
                        continue

                    process_key = (pid, create_time)

                    fingerprint = (
    process_key,
    process_event["timestamp"],
    cpu_event["timestamp"],
)

                    # Do not report the same combination twice.
                    if fingerprint in self.emitted_correlations:
                        continue

                    self.emitted_correlations.add(fingerprint)

                    signals.append({
                        "event_type": "CORRELATED_SUSPICIOUS_ACTIVITY",
                        "pid": pid,
                        "create_time": create_time,
                        "average_cpu_percent": cpu_event.get(
                            "average_cpu_percent"
                        ),
                        "unique_file_count": file_event[
                            "unique_file_count"
                        ],
                        "correlation_window_seconds": (
                            self.time_window_seconds
                        ),
                        "file_activity_attribution": (
                            "NOT_ATTRIBUTED_TO_PROCESS"
                        ),
                        "evidence": [
                            "PROCESS_STARTED",
                            "SUSTAINED_HIGH_CPU",
                            "RAPID_FILE_MODIFICATION",
                        ],
                        "timestamp": max(timestamps),
                    })

        return signals
