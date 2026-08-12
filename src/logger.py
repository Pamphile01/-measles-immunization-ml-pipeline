"""
logger.py
Job: provide one consistent, reusable logging setup for the whole
pipeline, so every script (extract, clean, load_raw, etc.) logs in
the same format, to the same place — console AND a log file on disk.
"""

import logging
from pathlib import Path


def get_logger(name):
    """
    Create (or retrieve) a logger configured to write timestamped
    messages both to the console and to logs/pipeline.log.

    Args:
        name: usually __name__ of the calling module, so log lines
              show which file they came from.

    Returns:
        A configured logging.Logger instance.
    """
    logger = logging.getLogger(name)

    # Avoid adding duplicate handlers if get_logger() is called
    # more than once for the same name (e.g. on re-import).
    if logger.handlers:
        return logger

    logger.setLevel(logging.INFO)

    log_format = logging.Formatter(
        "%(asctime)s %(levelname)s %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S"
    )

    # Console handler - prints to your terminal
    console_handler = logging.StreamHandler()
    console_handler.setFormatter(log_format)
    logger.addHandler(console_handler)

    # File handler - writes to logs/pipeline.log, creating the
    # logs/ folder first if it doesn't exist yet.
    log_dir = Path("logs")
    log_dir.mkdir(parents=True, exist_ok=True)
    file_handler = logging.FileHandler(log_dir / "pipeline.log")
    file_handler.setFormatter(log_format)
    logger.addHandler(file_handler)

    return logger