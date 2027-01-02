
from pathlib import Path
from threading import Lock
import time
import sqlite3

from watchdog.events import FileSystemEventHandler
from watchdog.observers import Observer

from app.core.config import load_config
from app.core.entropy import calculate_file_entropy
from app.core.logger import setup_logging, get_logger

from app.detectors.activity_detector import ActivityDetector
from app.detectors.cpu_analyzer import CPUBehaviourAnalyzer
from app.detectors.event_correlator import EventCorrelator
from app.detectors.alert_enricher import AlertEnricher
from app.storage.alert_store import AlertStore

from app.monitoring.process_monitor import ProcessMonitor
from app.monitoring.process_tracker import ProcessTracker
from app.monitoring.cpu_monitor import CPUProcessMonitor


PROJECT_ROOT = Path(__file__).resolve().parent.parent


def submit_correlation_event(
    correlator,
    correlation_lock,
    event,
    alert_logger,
    alert_enricher,
    alert_store=None
):
    """Correlate events, enrich alerts and log investigation context."""

    with correlation_lock:
        correlated_signals = correlator.add_event(event)

    for signal in correlated_signals:
        enriched_alert = alert_enricher.enrich(signal)

        if alert_store is not None:
            try:
                alert_store.save_alert(enriched_alert)
                alert_logger.info(
                    "Alert persisted successfully: {}",
                    enriched_alert["alert_id"]
                )
            except (sqlite3.Error, TypeError, ValueError) as error:
                alert_logger.error(
                    "ALERT PERSISTENCE FAILED: {} | {}",
                    enriched_alert["alert_id"],
                    error
                )

        alert_logger.warning(
            "ENRICHED SECURITY ALERT: ID: {} | "
            "Severity: {} | Risk Score: {}/100 | "
            "PID: {} | Average CPU: {} | "
            "Unique files: {} | Evidence: {} | "
            "File attribution: {}",
            enriched_alert["alert_id"],
            enriched_alert["severity"],
            enriched_alert["risk_score"],
            enriched_alert["pid"],
            enriched_alert["average_cpu_percent"],
            enriched_alert["unique_file_count"],
            enriched_alert["evidence"],
            enriched_alert["file_activity_attribution"]
        )

        alert_logger.warning(
            "ALERT INVESTIGATION CONTEXT: {}",
            enriched_alert["evidence_summary"]
        )

        for recommendation in enriched_alert[
            "investigation_recommendations"
        ]:
            alert_logger.info(
                "INVESTIGATION RECOMMENDATION: {}",
                recommendation
            )


class FileActivityHandler(FileSystemEventHandler):

    def __init__(
        self,
        event_logger,
        alert_logger,
        sample_size,
        entropy_threshold,
        activity_detector,
        event_correlator,
        correlation_lock,
        alert_enricher,
        alert_store=None
    ):
        super().__init__()

        self.event_logger = event_logger
        self.alert_logger = alert_logger
        self.sample_size = sample_size
        self.entropy_threshold = entropy_threshold
        self.activity_detector = activity_detector
        self.event_correlator = event_correlator
        self.correlation_lock = correlation_lock
        self.alert_enricher = alert_enricher
        self.alert_store = alert_store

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
            activity_result = self.activity_detector.record_modification(
                event.src_path
            )

            if activity_result["suspicious"]:
                submit_correlation_event(
                    self.event_correlator,
                    self.correlation_lock,
                    {
                        "event_type": "RAPID_FILE_MODIFICATION",
                        "unique_file_count": activity_result[
                            "unique_file_count"
                        ],
                        "timestamp": time.monotonic()
                    },
                    self.alert_logger,
                    self.alert_enricher,
                    self.alert_store
                )

            self.event_logger.info(
                "FILE ACTIVITY: {} | Unique files in window: {}",
                event.src_path,
                activity_result["unique_file_count"]
            )

            if activity_result["alert_triggered"]:
                self.alert_logger.warning(
                    "RAPID FILE MODIFICATION SIGNAL: {} distinct files "
                    "modified within {} seconds. Threshold: {}",
                    activity_result["unique_file_count"],
                    activity_result["time_window_seconds"],
                    activity_result["threshold"]
                )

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

        except (OSError, ValueError) as error:
            self.event_logger.error(
                "FILE MONITORING ERROR: {} | {}",
                event.src_path,
                error
            )

    def on_deleted(self, event):
        if not event.is_directory:
            self.alert_logger.warning(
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

    # Load application configuration.
    config = load_config()

    # Initialize alert enrichment.
    alert_enricher = AlertEnricher(config["risk_scoring"])

    # Initialize logging.
    setup_logging()

    system_logger = get_logger("system")
    event_logger = get_logger("events")
    alert_logger = get_logger("alerts")

    # Initialize alert persistence.
    persistence_config = config.get("alert_persistence", {})
    alert_store = None

    if persistence_config.get("enabled", False):
        database_path = PROJECT_ROOT / persistence_config.get(
            "database_path", "data/rdrs_alerts.db"
        )
        try:
            alert_store = AlertStore(database_path)
            system_logger.info(
                "Alert persistence enabled: {}", database_path
            )
        except (sqlite3.Error, OSError, ValueError) as error:
            system_logger.error(
                "Alert persistence initialization failed: {}", error
            )
    else:
        system_logger.info("Alert persistence disabled.")

    # Initialize event correlation.
    correlation_window = config["correlation"]["time_window_seconds"]

    event_correlator = EventCorrelator(
        time_window_seconds=correlation_window
    )

    correlation_lock = Lock()

    system_logger.info(
        "Event correlation enabled: {} seconds",
        correlation_window
    )

    # Initialize process lifecycle tracking.
    process_tracker = ProcessTracker()

    # Initialize CPU process monitoring.
    cpu_monitor = CPUProcessMonitor()

    # Initialize CPU behaviour analysis.
    cpu_analyzer = CPUBehaviourAnalyzer(
        cpu_threshold=80.0,
        sustained_duration=10.0,
        max_sample_gap=4.0
    )

    # Configure CPU monitoring interval.
    cpu_poll_interval = 1.0
    last_cpu_poll = 0.0

    # Configure process polling interval.
    process_poll_interval = 1.0
    last_process_poll = 0.0

    # Collect the initial process snapshot.
    process_result = ProcessMonitor.collect_processes()

    process_snapshot = process_result["processes"]
    snapshot_complete = process_result["is_complete"]

    process_tracker.update(
        process_snapshot,
        is_complete=snapshot_complete
    )

    system_logger.info(
        "Initial process snapshot collected: {} processes | Complete: {}",
        len(process_snapshot),
        snapshot_complete
    )

    if not snapshot_complete:
        system_logger.warning(
            "Initial process snapshot is incomplete. "
            "The tracker will establish its baseline after a complete snapshot."
        )

    # Read monitoring configuration.
    watch_paths = config["monitoring"]["watch_paths"]

    # Read entropy configuration.
    sample_size = config["entropy"]["sample_size"]
    entropy_threshold = config["entropy"]["high_entropy_threshold"]

    # Read activity detection configuration.
    time_window_seconds = config["detection"]["time_window_seconds"]
    modified_files_threshold = config["detection"]["modified_files_threshold"]

    # Initialize activity detector.
    activity_detector = ActivityDetector(
        time_window_seconds=time_window_seconds,
        modified_files_threshold=modified_files_threshold
    )

    # Initialize filesystem observer.
    observer = Observer()

    for watch_path in watch_paths:
        folder = PROJECT_ROOT / watch_path
        folder.mkdir(parents=True, exist_ok=True)

        handler = FileActivityHandler(
            event_logger,
            alert_logger,
            sample_size,
            entropy_threshold,
            activity_detector,
            event_correlator,
            correlation_lock,
            alert_enricher,
            alert_store
        )

        observer.schedule(
            handler,
            str(folder),
            recursive=True
        )

        system_logger.info("Monitoring folder: {}", folder)

    system_logger.info("Application started.")

    system_logger.info(
        "Simulation mode: {}",
        config["app"]["simulation_mode"]
    )

    system_logger.info(
        "Activity detection: {} distinct files within {} seconds",
        modified_files_threshold,
        time_window_seconds
    )

    system_logger.info(
        "Process lifecycle monitoring interval: {} seconds",
        process_poll_interval
    )

    system_logger.info("Press Ctrl+C to stop.")

    observer.start()

    try:
        while True:
            current_time = time.monotonic()

            # Poll process information.
            if current_time - last_process_poll >= process_poll_interval:
                last_process_poll = current_time

                process_result = ProcessMonitor.collect_processes()

                current_processes = process_result["processes"]
                snapshot_complete = process_result["is_complete"]

                if not snapshot_complete:
                    system_logger.warning(
                        "Process snapshot incomplete. Skipped processes: {}. "
                        "Previous baseline preserved.",
                        process_result["skipped_count"]
                    )

                else:
                    process_events = process_tracker.update(
                        current_processes,
                        is_complete=True
                    )

                    for process_event in process_events:
                        event_type = process_event["event_type"]
                        process = process_event["process"]

                        if event_type == "PROCESS_STARTED":
                            event_logger.info(
                                "PROCESS STARTED: PID: {} | Name: {} | "
                                "Executable: {} | Username: {}",
                                process["pid"],
                                process["name"],
                                process["executable"],
                                process["username"]
                            )

                            submit_correlation_event(
                                event_correlator,
                                correlation_lock,
                                {
                                    "event_type": "PROCESS_STARTED",
                                    "process": {
                                        "pid": process["pid"],
                                        "create_time": process["create_time"]
                                    },
                                    "timestamp": time.monotonic()
                                },
                                alert_logger,
                                alert_enricher,
                                alert_store
                            )

                        elif event_type == "PROCESS_MISSING":
                            event_logger.info(
                                "PROCESS MISSING: PID: {} | Name: {} | "
                                "Executable: {}",
                                process["pid"],
                                process["name"],
                                process["executable"]
                            )

            # Poll CPU usage.
            if current_time - last_cpu_poll >= cpu_poll_interval:
                last_cpu_poll = current_time

                cpu_result = cpu_monitor.collect_cpu_usage()

                if not cpu_result["is_complete"]:
                    system_logger.warning(
                        "CPU collection incomplete. Skipped processes: {}. "
                        "Evaluating available measurements.",
                        cpu_result["skipped_count"]
                    )

                cpu_samples = [
                    sample
                    for sample in cpu_result["samples"]
                    if sample["pid"] != 0
                ]

                cpu_sample_time = time.monotonic()

                cpu_signals = cpu_analyzer.evaluate(
                    cpu_samples,
                    timestamp=cpu_sample_time
                )

                for signal in cpu_signals:
                    alert_logger.warning(
                        "SUSTAINED HIGH CPU SIGNAL: PID: {} | "
                        "Process creation time: {} | "
                        "Average CPU: {:.2f}% | Threshold: {}% | "
                        "Duration: {} seconds",
                        signal["pid"],
                        signal["create_time"],
                        signal["average_cpu_percent"],
                        signal["cpu_threshold"],
                        signal["sustained_duration"]
                    )

                    submit_correlation_event(
                        event_correlator,
                        correlation_lock,
                        {
                            "event_type": "SUSTAINED_HIGH_CPU",
                            "pid": signal["pid"],
                            "create_time": signal["create_time"],
                            "average_cpu_percent": signal[
                                "average_cpu_percent"
                            ],
                            "timestamp": time.monotonic()
                        },
                        alert_logger,
                        alert_enricher,
                        alert_store
                    )

            time.sleep(0.1)

    except KeyboardInterrupt:
        system_logger.info("Stopping monitor...")

    finally:
        observer.stop()
        observer.join()

        system_logger.info("Monitor stopped.")


if __name__ == "__main__":
    main()
