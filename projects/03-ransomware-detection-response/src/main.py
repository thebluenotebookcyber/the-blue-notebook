
from pathlib import Path
import time

from watchdog.events import FileSystemEventHandler
from watchdog.observers import Observer

from app.core.config import load_config
from app.core.entropy import calculate_file_entropy
from app.core.logger import setup_logging, get_logger


PROJECT_ROOT = Path(__file__).resolve().parent.parent


class FileActivityHandler(FileSystemEventHandler):

    def __init__(
        self,
        event_logger,
        alert_logger,
        sample_size,
        entropy_threshold
    ):
        self.event_logger = event_logger
        self.alert_logger = alert_logger
        self.sample_size = sample_size
        self.entropy_threshold = entropy_threshold

    def on_created(self, event):
        if not event.is_directory:
            self.event_logger.info(
                "FILE CREATED: {}",
                event.src_path
            )

    def on_modified(self, event):
        if event.is_directory:
            return

        try:
            entropy = calculate_file_entropy(
                event.src_path,
                sample_size=self.sample_size
            )

            self.event_logger.info(
                "FILE MODIFIED: {} | Entropy: {:.4f}",
                event.src_path,
                entropy
            )

            if entropy >= self.entropy_threshold:
                self.alert_logger.warning(
                    "HIGH ENTROPY SIGNAL: {} | Entropy: {:.4f}",
                    event.src_path,
                    entropy
                )

        except (OSError, ValueError):
            get_logger("errors").exception(
                "Could not analyse file: {}",
                event.src_path
            )

    def on_deleted(self, event):
        if not event.is_directory:
            self.event_logger.warning(
                "FILE DELETED: {}",
                event.src_path
            )

    def on_moved(self, event):
        if not event.is_directory:
            self.event_logger.info(
                "FILE RENAMED/MOVED: {} -> {}",
                event.src_path,
                event.dest_path
            )


def main():
    config = load_config()

    setup_logging()

    system_logger = get_logger("system")
    event_logger = get_logger("events")
    alert_logger = get_logger("alerts")

    watch_paths = config["monitoring"]["watch_paths"]
    sample_size = config["entropy"]["sample_size"]
    entropy_threshold = config["entropy"]["high_entropy_threshold"]

    observer = Observer()

    for watch_path in watch_paths:
        folder = PROJECT_ROOT / watch_path
        folder.mkdir(parents=True, exist_ok=True)

        observer.schedule(
            FileActivityHandler(
                event_logger,
                alert_logger,
                sample_size,
                entropy_threshold
            ),
            str(folder),
            recursive=True
        )

        system_logger.info("Monitoring folder: {}", folder)

    system_logger.info("Application started.")
    system_logger.info(
        "Simulation mode: {}",
        config["app"]["simulation_mode"]
    )

    system_logger.info("Press Ctrl+C to stop.")

    observer.start()

    try:
        while True:
            time.sleep(1)

    except KeyboardInterrupt:
        system_logger.info("Stopping monitor...")
        observer.stop()

    observer.join()

    system_logger.info("Monitor stopped.")


if __name__ == "__main__":
    main()
