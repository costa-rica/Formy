"""
Logging configuration using Loguru — follows LOGGING_PYTHON_V05.md.

Modes:
  development — terminal only, DEBUG level, no rotation
  testing     — terminal + file, INFO level, with rotation
  production  — file only, INFO level, with rotation

Call configure_logging() once at application startup.
"""

from __future__ import annotations

import sys
import atexit
from pathlib import Path
from loguru import logger

from src.app.utilities import config


def configure_logging() -> None:
    """Remove default Loguru sink and set up sinks per RUN_ENVIRONMENT."""
    logger.remove()

    env = config.RUN_ENVIRONMENT
    app_name = config.NAME_APP

    is_dev = env == "development"
    is_file_env = env in {"testing", "production"}

    # ------------------------------------------------------------------
    # Console format (development)
    # ------------------------------------------------------------------
    console_format = (
        "<green>{time:HH:mm:ss.SSS}</green> | "
        "<level>{level: <8}</level> | "
        "<cyan>{module}</cyan>:<cyan>{function}</cyan>:<cyan>{line}</cyan> | "
        "<level>{message}</level>"
    )

    # ------------------------------------------------------------------
    # File format (testing / production)
    # ------------------------------------------------------------------
    file_format = (
        "{time:YYYY-MM-DD HH:mm:ss.SSS} | "
        "{level: <8} | "
        "{module}:{function}:{line} | "
        "{message}"
    )

    # ------------------------------------------------------------------
    # Console sink
    # ------------------------------------------------------------------
    if is_dev or env == "testing":
        logger.add(
            sys.stdout,
            format=console_format,
            level="DEBUG" if is_dev else "INFO",
            colorize=True,
            backtrace=True,
            diagnose=True,
            enqueue=not is_dev,
        )

    # ------------------------------------------------------------------
    # File sink
    # ------------------------------------------------------------------
    if is_file_env:
        if not config.PATH_TO_LOGS:
            print(
                "FATAL: PATH_TO_LOGS is required for testing/production logging.",
                file=sys.stderr,
            )
            sys.exit(1)

        log_dir = Path(config.PATH_TO_LOGS)
        log_dir.mkdir(parents=True, exist_ok=True)
        log_file = log_dir / f"{app_name}.log"

        max_size_mb = f"{config.LOG_MAX_SIZE} MB"

        logger.add(
            str(log_file),
            format=file_format,
            level="INFO",
            rotation=max_size_mb,
            retention=config.LOG_MAX_FILES,
            backtrace=True,
            diagnose=True,
            enqueue=True,
        )

    # ------------------------------------------------------------------
    # Uncaught exception handler
    # ------------------------------------------------------------------
    def _handle_exception(exc_type, exc_value, exc_traceback):
        if issubclass(exc_type, KeyboardInterrupt):
            sys.__excepthook__(exc_type, exc_value, exc_traceback)
            return
        logger.opt(exception=(exc_type, exc_value, exc_traceback)).critical(
            "Uncaught exception"
        )

    sys.excepthook = _handle_exception

    # ------------------------------------------------------------------
    # Flush logs on exit
    # ------------------------------------------------------------------
    atexit.register(logger.complete)

    logger.info(f"{app_name} logging initialised | environment={env}")
