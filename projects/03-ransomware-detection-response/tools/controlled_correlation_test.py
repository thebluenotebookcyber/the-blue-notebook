
import os
import time
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parent.parent
MONITORED_DIR = PROJECT_ROOT / "monitored_files"

CPU_DURATION_SECONDS = 13
POST_FILE_CPU_SECONDS = 5
TEST_FILE_COUNT = 20
FILE_PREFIX = "correlation_test_"


def generate_cpu_load(duration):
    """Generate bounded CPU activity in this process."""

    deadline = time.monotonic() + duration
    value = 1

    while time.monotonic() < deadline:
        value = (value * 3 + 7) % 1000003


def create_test_files():
    """Create harmless files to simulate rapid file activity."""

    created_files = []

    for index in range(TEST_FILE_COUNT):
        file_path = MONITORED_DIR / (
            f"{FILE_PREFIX}{index:02d}.txt"
        )

        with file_path.open("w", encoding="utf-8") as file:
            file.write(
                f"RDRS controlled correlation test file {index}\n"
            )

        created_files.append(file_path)

    return created_files


def cleanup_test_files():
    """Remove only files belonging to this test."""

    for index in range(TEST_FILE_COUNT):
        file_path = MONITORED_DIR / (
            f"{FILE_PREFIX}{index:02d}.txt"
        )

        if file_path.exists():
            file_path.unlink()


def main():
    MONITORED_DIR.mkdir(parents=True, exist_ok=True)

    print("RDRS controlled correlation test started.")
    print(f"Test process PID: {os.getpid()}")

    try:
        print(
            f"Generating CPU load for {CPU_DURATION_SECONDS} seconds..."
        )
        generate_cpu_load(CPU_DURATION_SECONDS)

        print("Initial CPU workload finished.")
        print(f"Creating {TEST_FILE_COUNT} harmless text files...")

        created_files = create_test_files()
        print(f"Created {len(created_files)} files.")

        print(
            f"Continuing CPU activity for {POST_FILE_CPU_SECONDS} seconds..."
        )
        generate_cpu_load(POST_FILE_CPU_SECONDS)

        print("CPU workload completed.")
        print("Waiting 5 seconds for filesystem monitoring...")
        time.sleep(5)

        print("Controlled test completed.")

    finally:
        cleanup_test_files()
        print("Temporary test files cleaned up.")


if __name__ == "__main__":
    main()
