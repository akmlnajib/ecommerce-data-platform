from loguru import logger

from etl.core.utils import ensure_directory

ensure_directory("logs")

logger.remove()

logger.add(
    "logs/etl.log",
    level="INFO",
    rotation="10 MB",
    retention="30 days",
    enqueue=True,
    format="{time:YYYY-MM-DD HH:mm:ss} | {level} | {message}"
)