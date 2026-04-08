# app/core/logging.py
import sys
import os
from contextvars import ContextVar
from loguru import logger
from app.core.config import settings

trace_id_var: ContextVar[str] = ContextVar("trace_id", default="N/A")


def setup_logging() -> None:
    logger.remove()

    # 1️⃣ Консоль (цветная, для разработки)
    logger.add(
        sys.stdout,
        format="<green>{time:YYYY-MM-DD HH:mm:ss}</green> | <level>{level: <8}</level> | <cyan>{extra[name]}</cyan>: {message}",
        level=getattr(settings, "LOG_LEVEL", "INFO"),
        colorize=True,
        backtrace=True,
        diagnose=True,
    )

    # 2️⃣ Файл (берётся из .env, без цветов, с ротацией)
    log_file = getattr(settings, "LOG_FILE", None)
    if log_file:
        # Создаём папку logs/, если её ещё нет
        os.makedirs(os.path.dirname(log_file), exist_ok=True)

        logger.add(
            log_file,
            format="{time:YYYY-MM-DD HH:mm:ss} | {level: <8} | {extra[name]}: {message}",
            level=getattr(settings, "LOG_LEVEL", "INFO"),
            rotation="10 MB",
            retention="7 days",
            encoding="utf-8",
            backtrace=True,
            diagnose=True,
        )


def get_logger(name: str):
    return logger.bind(name=name)