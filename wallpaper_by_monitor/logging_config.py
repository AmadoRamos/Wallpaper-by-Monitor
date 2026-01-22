import logging
import logging.handlers
import sys
from pathlib import Path
from typing import Optional
from datetime import datetime


LOG_FORMAT = "%(asctime)s | %(levelname)-8s | %(name)s:%(lineno)d | %(message)s"
LOG_DATE_FORMAT = "%Y-%m-%d %H:%M:%S"


def setup_logging(
    log_dir: Optional[Path] = None,
    level: int = logging.INFO,
    console: bool = True,
    file: bool = True,
    max_bytes: int = 1024 * 1024 * 5,
    backup_count: int = 3
) -> logging.Logger:
    root_logger = logging.getLogger()
    root_logger.setLevel(level)

    root_logger.handlers.clear()

    formatter = logging.Formatter(LOG_FORMAT, datefmt=LOG_DATE_FORMAT)

    if console:
        console_handler = logging.StreamHandler(sys.stdout)
        console_handler.setLevel(level)
        console_handler.setFormatter(formatter)
        root_logger.addHandler(console_handler)

    if file and log_dir:
        log_dir = Path(log_dir)
        log_dir.mkdir(parents=True, exist_ok=True)

        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        log_file = log_dir / f"wallpaper_by_monitor_{timestamp}.log"

        file_handler = logging.handlers.RotatingFileHandler(
            log_file,
            maxBytes=max_bytes,
            backupCount=backup_count,
            encoding='utf-8'
        )
        file_handler.setLevel(level)
        file_handler.setFormatter(formatter)
        root_logger.addHandler(file_handler)

    return root_logger


def get_logger(name: str) -> logging.Logger:
    return logging.getLogger(name)


def set_level(level: str | int) -> None:
    numeric_level = logging.INFO
    if isinstance(level, str):
        level_upper = level.upper()
        if level_upper == "DEBUG":
            numeric_level = logging.DEBUG
        elif level_upper == "INFO":
            numeric_level = logging.INFO
        elif level_upper == "WARNING":
            numeric_level = logging.WARNING
        elif level_upper == "ERROR":
            numeric_level = logging.ERROR
        elif level_upper == "CRITICAL":
            numeric_level = logging.CRITICAL
    else:
        numeric_level = level

    logging.getLogger().setLevel(numeric_level)


class LogContext:
    def __init__(self, logger: logging.Logger, **extra):
        self.logger = logger
        self.extra = extra

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        if exc_type:
            self.logger.error(
                f"Exception: {exc_type.__name__}: {exc_val}",
                extra=self.extra
            )
        return False


def log_execution(logger: logging.Logger, level: int = logging.INFO):
    def decorator(func):
        def wrapper(*args, **kwargs):
            logger.log(level, f"Starting {func.__name__}")
            result = func(*args, **kwargs)
            logger.log(level, f"Completed {func.__name__}")
            return result
        return wrapper
    return decorator
