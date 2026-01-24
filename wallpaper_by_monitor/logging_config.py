"""Logging configuration module for Wallpaper-by-Monitor application."""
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
    """
    Configures and returns the root logger with optional console and file handlers.
    Args:
        log_dir (Optional[Path]): Directory where log files will be stored. Required if file logging is enabled.
        level (int): Logging level (e.g., logging.INFO, logging.DEBUG).
        console (bool): If True, enables logging to the console (stdout).
        file (bool): If True, enables logging to a file in the specified log_dir.
        max_bytes (int): Maximum size in bytes for each log file before rotation.
        backup_count (int): Number of backup log files to keep after rotation.
    Returns:
        logging.Logger: The configured root logger instance.
    Raises:
        OSError: If the log directory cannot be created when file logging is enabled.
    Notes:
        - Existing handlers on the root logger are cleared before new handlers are added.
        - Log files are named with a timestamp to avoid overwriting.
    """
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
    """
    Returns a logger instance with the specified name.
    Args:
        name (str): The name of the logger to retrieve.
    Returns:
        logging.Logger: A logger object with the given name.
    """
    return logging.getLogger(name)


def set_level(level: str | int) -> None:
    """
    Set the logging level for the root logger.
    Args:
        level (str | int): The desired logging level. Can be a string
            ("DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL") or a corresponding
            integer value from the logging module.
    Notes:
        - If a string is provided, it is case-insensitive.
        - If an unrecognized string is provided, defaults to INFO level.
        - If an integer is provided, it is used directly as the logging level.
    """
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
    """
    A context manager for logging exceptions with additional contextual information.
    Args:
        logger (logging.Logger): The logger instance to use for logging errors.
        **extra: Arbitrary keyword arguments to include as extra context in log records.
    Usage:
        with LogContext(logger, user_id=123):
            # code block
            ...
    If an exception occurs within the context, it is logged with the provided logger and extra context.
    """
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
    """
    A decorator factory that logs the execution of a function using the provided logger.
    Args:
        logger (logging.Logger): The logger instance to use for logging messages.
        level (int, optional): The logging level to use for the log messages. Defaults to logging.INFO.
    Returns:
        Callable: A decorator that wraps the target function, logging a message before and after its execution.
    Example:
        @log_execution(logger)
        def my_function():
            pass
    """
    def decorator(func):
        def wrapper(*args, **kwargs):
            logger.log(level, f"Starting {func.__name__}")
            result = func(*args, **kwargs)
            logger.log(level, f"Completed {func.__name__}")
            return result
        return wrapper
    return decorator
