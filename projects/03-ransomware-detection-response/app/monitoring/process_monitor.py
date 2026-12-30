
import psutil


class ProcessMonitor:
    """Collect metadata about currently running processes."""

    @staticmethod
    def collect_processes():
        processes = []
        skipped_count = 0

        for process in psutil.process_iter(
            [
                "pid",
                "ppid",
                "name",
                "exe",
                "username",
                "create_time",
                "memory_info",
            ]
        ):
            try:
                info = process.info

                memory_rss = None

                if info["memory_info"]:
                    memory_rss = info["memory_info"].rss

                process_data = {
                    "pid": info["pid"],
                    "ppid": info["ppid"],
                    "name": info["name"],
                    "executable": info["exe"],
                    "username": info["username"],
                    "create_time": info["create_time"],
                    "memory_rss": memory_rss,
                }

                processes.append(process_data)

            except (
                psutil.NoSuchProcess,
                psutil.AccessDenied,
                psutil.ZombieProcess,
            ):
                skipped_count += 1
                continue

        return {
            "processes": processes,
            "skipped_count": skipped_count,
            "is_complete": skipped_count == 0,
        }
