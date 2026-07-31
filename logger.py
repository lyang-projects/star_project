"""Reusable logging setup for the Star Project.

get_logger() is the single entry point every module should use to obtain a
configured logger. All log records are written to logs/star_project.log and
mirrored to the console.
"""

import logging
from logging.handlers import RotatingFileHandler
from pathlib import Path

# Directory all log files are written to. Named here so the location is
# configurable in one place rather than hardcoded in every module.
LOG_DIRECTORY = Path(__file__).resolve().parent / "logs"

# File that collects all application log records.
LOG_FILE_NAME = "star_project.log"

# Default level applied to loggers returned by get_logger().
DEFAULT_LOG_LEVEL = logging.INFO

# Rotate the log file once it reaches this size, keeping a bounded number of
# backups so logs/ does not grow without limit.
MAX_LOG_FILE_BYTES = 1_000_000
BACKUP_FILE_COUNT = 3

LOG_MESSAGE_FORMAT = "%(asctime)s [%(levelname)s] %(name)s: %(message)s"


def _build_file_handler():
    """Create the rotating file handler that writes into LOG_DIRECTORY."""
    LOG_DIRECTORY.mkdir(parents=True, exist_ok=True)
    log_file_path = LOG_DIRECTORY / LOG_FILE_NAME
    file_handler = RotatingFileHandler(
        log_file_path, maxBytes=MAX_LOG_FILE_BYTES, backupCount=BACKUP_FILE_COUNT
    )
    file_handler.setFormatter(logging.Formatter(LOG_MESSAGE_FORMAT))
    return file_handler


def _build_console_handler():
    """Create the console handler so log output is also visible in the terminal."""
    console_handler = logging.StreamHandler()
    console_handler.setFormatter(logging.Formatter(LOG_MESSAGE_FORMAT))
    return console_handler


def get_logger(logger_name, log_level=DEFAULT_LOG_LEVEL):
    """Return a configured logger that writes to logs/ and the console.

    Safe to call repeatedly with the same logger_name: handlers are only
    attached once per logger to avoid duplicate log lines.
    """
    logger = logging.getLogger(logger_name)
    logger.setLevel(log_level)

    if not logger.handlers:
        logger.addHandler(_build_file_handler())
        logger.addHandler(_build_console_handler())

    return logger
