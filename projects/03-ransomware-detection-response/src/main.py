from pathlib import Path
import logging
import time

from watchdog.events import FileSystemEventHandler
from watchdog.observers import Observer


PROJECT_ROOT = Path(__file__).resolve().parent.parent
WATCH_FOLDER = PROJECT_ROOT / "monitored_files"
LOG_FOLDER = PROJECT_ROOT / "logs"
LOG_FILE = LOG_FOLDER / "activity.log"


def configure_logging():
    LOG_FOLDER.mkdir(exist_ok=True)

    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s | %(levelname)s | %(message)s",
        handlers=[
            logging.FileHandler(LOG_FILE, encoding="utf-8"),
            logging.StreamHandler()
        ]
    )


class FileActivityHandler(FileSystemEventHandler):

    def on_created(self, event):
        if not event.is_directory:
            logging.info("FILE CREATED: %s", event.src_path)

    def on_modified(self, event):
        if not event.is_directory:
            logging.info("FILE MODIFIED: %s", event.src_path)

    def on_deleted(self, event):
        if not event.is_directory:
            logging.warning("FILE DELETED: %s", event.src_path)

    def on_moved(self, event):
        if not event.is_directory:
            logging.info(
                "FILE RENAMED/MOVED: %s -> %s",
                event.src_path,
                event.dest_path
            )


def main():
    WATCH_FOLDER.mkdir(exist_ok=True)
    configure_logging()

    event_handler = FileActivityHandler()
    observer = Observer()

    observer.schedule(
        event_handler,
        str(WATCH_FOLDER),
        recursive=True
    )

    logging.info("File activity monitor started.")
    logging.info("Monitoring folder: %s", WATCH_FOLDER)
    logging.info("Press Ctrl+C to stop.")

    observer.start()

    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        logging.info("Stopping monitor...")
        observer.stop()

    observer.join()
    logging.info("Monitor stopped.")


if __name__ == "__main__":
    main()
