
import multiprocessing
import time
import sys
from pathlib import Path

import psutil

# Add the RDRS project root to Python's module search path.
PROJECT_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(PROJECT_ROOT))

from app.detectors.cpu_analyzer import CPUBehaviourAnalyzer


def generate_cpu_load(duration):
    """Generate CPU activity for a limited duration."""

    end_time = time.monotonic() + duration

    while time.monotonic() < end_time:
        sum(number * number for number in range(1000))


def main():
    duration = 15

    analyzer = CPUBehaviourAnalyzer(
        cpu_threshold=80.0,
        sustained_duration=10.0,
        max_sample_gap=2.0,
    )

    worker = multiprocessing.Process(
        target=generate_cpu_load,
        args=(duration,),
        name="RDRS-CPU-Test-Worker",
    )

    worker.start()

    print(f"Worker PID: {worker.pid}")
    print("Collecting CPU measurements...")

    try:
        process = psutil.Process(worker.pid)

        # Initialize the CPU measurement baseline.
        process.cpu_percent(interval=None)

        while worker.is_alive():
            time.sleep(1)

            try:
                cpu_percent = process.cpu_percent(interval=None)

                timestamp = time.monotonic()

                sample = {
                    "pid": process.pid,
                    "create_time": process.create_time(),
                    "cpu_percent": cpu_percent,
                }

                print(f"CPU usage: {cpu_percent:.2f}%")

                signals = analyzer.evaluate(
                    [sample],
                    timestamp=timestamp,
                )

                for signal in signals:
                    print("DETECTION SIGNAL:", signal)

            except psutil.NoSuchProcess:
                break

    finally:
        worker.join(timeout=2)

        if worker.is_alive():
            worker.terminate()
            worker.join()

    print("CPU detection test completed.")


if __name__ == "__main__":
    main()
