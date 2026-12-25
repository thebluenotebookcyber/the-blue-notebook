from collections import deque
import time


class ActivityDetector:

    def __init__(self, time_window_seconds, modified_files_threshold):
        self.time_window_seconds = time_window_seconds
        self.modified_files_threshold = modified_files_threshold
        self.recent_events = deque()
        self.alert_active = False

    def record_modification(self, file_path):
        current_time = time.monotonic()

        self.recent_events.append((current_time, file_path))
        self._remove_old_events(current_time)

        unique_files = {
            path for timestamp, path in self.recent_events
        }

        file_count = len(unique_files)
        suspicious = file_count >= self.modified_files_threshold

        # Trigger an alert only when crossing the threshold.
        alert_triggered = suspicious and not self.alert_active

        # Update alert state.
        self.alert_active = suspicious

        return {
            "event_count": len(self.recent_events),
            "unique_file_count": file_count,
            "threshold": self.modified_files_threshold,
            "suspicious": suspicious,
            "alert_triggered": alert_triggered,
            "time_window_seconds": self.time_window_seconds,
        }

    def _remove_old_events(self, current_time):
        while self.recent_events:
            oldest_timestamp, _ = self.recent_events[0]

            if current_time - oldest_timestamp <= self.time_window_seconds:
                break

            self.recent_events.popleft()