
import psutil


class CPUProcessMonitor:
    """Collect non-blocking CPU usage measurements for running processes."""

    def __init__(self):
        # Keep Process objects so CPU measurements can use successive samples.
        self.tracked_processes = {}

    def collect_cpu_usage(self):
        """Collect CPU usage for processes with initialized measurements."""

        samples = []
        skipped_count = 0
        observed_keys = set()

        for process in psutil.process_iter(
            attrs=["pid", "name", "create_time"]
        ):
            try:
                info = process.info

                pid = info.get("pid")
                create_time = info.get("create_time")

                if pid is None or create_time is None:
                    skipped_count += 1
                    continue

                # Identify a process instance, not just its PID.
                process_key = (pid, create_time)
                observed_keys.add(process_key)

                tracked_process = self.tracked_processes.get(process_key)

                if tracked_process is None:
                    # First call initializes CPU measurement.
                    process.cpu_percent(interval=None)
                    self.tracked_processes[process_key] = process
                    continue

                # Subsequent calls return the measured CPU percentage.
                cpu_percent = tracked_process.cpu_percent(interval=None)

                samples.append({
                    "pid": pid,
                    "create_time": create_time,
                    "name": info.get("name"),
                    "cpu_percent": cpu_percent,
                })

            except (
                psutil.NoSuchProcess,
                psutil.AccessDenied,
                psutil.ZombieProcess,
            ):
                skipped_count += 1

        # Remove stale process objects only after a complete collection.
        if skipped_count == 0:
            self.tracked_processes = {
                key: process
                for key, process in self.tracked_processes.items()
                if key in observed_keys
            }

        return {
            "samples": samples,
            "skipped_count": skipped_count,
            "is_complete": skipped_count == 0,
        }
