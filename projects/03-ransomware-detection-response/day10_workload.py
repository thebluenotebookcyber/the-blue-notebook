
import threading
import time
from pathlib import Path

folder = Path("monitored_files")
folder.mkdir(exist_ok=True)

stop_event = threading.Event()


def modify_test_files():
    """Repeatedly modify harmless test files."""

    while not stop_event.is_set():
        for i in range(25):
            file_path = folder / f"day10_test_{i}.txt"

            file_path.write_text(
                f"Controlled modification {time.time()} {i}"
            )

        time.sleep(0.2)


print("Starting controlled workload...")

# Create 25 harmless files.
for i in range(25):
    (folder / f"day10_test_{i}.txt").write_text(
        f"Initial test content {i}"
    )

print("Created 25 test files.")

# Run file modifications in a separate thread.
file_thread = threading.Thread(
    target=modify_test_files,
    daemon=True
)

file_thread.start()

print("Generating sustained CPU workload for 15 seconds...")

try:
    start = time.monotonic()

    # Sustained CPU activity in this Python process.
    while time.monotonic() - start < 15:
        sum(x * x for x in range(10000))

finally:
    stop_event.set()
    file_thread.join()

print("Controlled workload completed.")
