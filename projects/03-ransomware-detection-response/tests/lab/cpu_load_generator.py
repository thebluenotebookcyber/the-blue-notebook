
import multiprocessing
import os
import time


def generate_cpu_load(duration):
    """Generate controlled CPU activity for a limited duration."""

    end_time = time.monotonic() + duration

    while time.monotonic() < end_time:
        # Perform a small calculation to keep the CPU busy.
        sum(number * number for number in range(1000))


if __name__ == "__main__":
    duration = 15

    worker = multiprocessing.Process(
        target=generate_cpu_load,
        args=(duration,),
        name="RDRS-CPU-Test-Worker",
    )

    worker.start()

    print(f"CPU test worker started.")
    print(f"Worker PID: {worker.pid}")
    print(f"Test duration: {duration} seconds")

    worker.join(timeout=duration + 5)

    if worker.is_alive():
        worker.terminate()
        worker.join()
        print("Worker exceeded time limit and was stopped.")
    else:
        print("CPU test worker completed successfully.")
