import sys
from pathlib import Path

from loguru import logger


PROJECT_ROOT = Path(__file__).resolve().parents[2]
LOG_FOLDER = PROJECT_ROOT / "logs"

LOG_TYPES = [
    "system",
    "events",
    "alerts",
    "errors",
    "audit",
]


def setup_logging():
    """Configure rotating application log files."""

    LOG_FOLDER.mkdir(parents=True, exist_ok=True)

    # Remove Loguru's default handler.
    logger.remove()

    # Display application messages in the terminal.
    logger.add(
        sys.stderr,
        level="INFO",
        format="{time:YYYY-MM-DD HH:mm:ss} | {level} | {message}",
    )

    # Create a separate rotating log file for each category.
    for log_type in LOG_TYPES:
        logger.add(
            LOG_FOLDER / f"{log_type}.log",
            level="DEBUG",
            rotation="5 MB",
            retention="10 days",
            compression="zip",
            filter=lambda record, category=log_type:
                record["extra"].get("log_type") == category,
            format=(
                "{time:YYYY-MM-DD HH:mm:ss} | "
                "{level} | {message}"
            ),
        )

    return logger


def get_logger(log_type: str):
    """Return a logger for a specific category."""

    if log_type not in LOG_TYPES:
        raise ValueError(f"Invalid log category: {log_type}")

    return logger.bind(log_type=log_type)
