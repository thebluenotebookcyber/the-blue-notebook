
class ProcessTracker:
    """Track changes between successive process snapshots."""

    def __init__(self):
        self.previous_processes = None

    @staticmethod
    def _build_process_map(processes):
        process_map = {}

        for process in processes:
            pid = process.get("pid")

            if pid is None:
                continue

            create_time = process.get("create_time")
            process_key = (pid, create_time)

            process_map[process_key] = process

        return process_map

    def update(self, current_processes, is_complete=True):
        """Compare snapshots only when collection is complete."""

        # Ignore incomplete snapshots.
        if not is_complete:
            return []

        current_map = self._build_process_map(current_processes)

        # First snapshot establishes the baseline.
        if self.previous_processes is None:
            self.previous_processes = current_map
            return []

        events = []

        # Identify newly observed processes.
        for key, process in current_map.items():
            if key not in self.previous_processes:
                events.append({
                    "event_type": "PROCESS_STARTED",
                    "process": process,
                })

        # Identify processes missing from the current snapshot.
        for key, process in self.previous_processes.items():
            if key not in current_map:
                events.append({
                    "event_type": "PROCESS_MISSING",
                    "process": process,
                })

        # Store the latest complete snapshot.
        self.previous_processes = current_map

        return events
