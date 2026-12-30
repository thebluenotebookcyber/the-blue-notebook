
from collections import defaultdict, deque
from time import monotonic


class CPUBehaviourAnalyzer:
    """Identify sustained high CPU usage for individual processes."""

    def __init__(
        self,
        cpu_threshold=80.0,
        sustained_duration=10.0,
        max_sample_gap=2.0,
    ):
        if cpu_threshold <= 0:
            raise ValueError("CPU threshold must be greater than zero.")

        if sustained_duration <= 0:
            raise ValueError("Sustained duration must be greater than zero.")

        if max_sample_gap <= 0:
            raise ValueError("Maximum sample gap must be greater than zero.")

        self.cpu_threshold = cpu_threshold
        self.sustained_duration = sustained_duration
        self.max_sample_gap = max_sample_gap

        self.cpu_history = defaultdict(deque)
        self.active_alerts = set()

    def evaluate(self, samples, timestamp=None):
        """Evaluate CPU measurements and return new detection signals."""

        if timestamp is None:
            timestamp = monotonic()

        signals = []

        for sample in samples:
            pid = sample.get("pid")
            create_time = sample.get("create_time")
            cpu_percent = sample.get("cpu_percent")

            if pid is None or create_time is None:
                continue

            if not isinstance(cpu_percent, (int, float)):
                continue

            if cpu_percent < 0:
                continue

            process_key = (pid, create_time)
            history = self.cpu_history[process_key]

            # Reject out-of-order or duplicate timestamps.
            if history and timestamp <= history[-1][0]:
                continue

            # A sampling gap breaks the sustained observation.
            if (
                history
                and timestamp - history[-1][0] > self.max_sample_gap
            ):
                history.clear()
                self.active_alerts.discard(process_key)

            if cpu_percent < self.cpu_threshold:
                history.clear()
                self.active_alerts.discard(process_key)
                continue

            
            history.append((timestamp, cpu_percent))

            # Calculate the observed duration before trimming old samples.
            observed_duration = history[-1][0] - history[0][0]

            if observed_duration < self.sustained_duration:
                continue

            # Maintain a rolling history after an alert is active.
            if process_key in self.active_alerts:
                cutoff = timestamp - self.sustained_duration

                while history and history[0][0] < cutoff:
                    history.popleft()

                continue


            average_cpu = sum(
                value for _, value in history
            ) / len(history)

            signals.append({
                "event_type": "SUSTAINED_HIGH_CPU",
                "pid": pid,
                "create_time": create_time,
                "cpu_threshold": self.cpu_threshold,
                "sustained_duration": self.sustained_duration,
                "average_cpu_percent": average_cpu,
            })

            self.active_alerts.add(process_key)

        return signals
