from loguru import logger
from etl.utils import ensure_directory

ensure_directory("logs")

logger.add(
    "logs/etl.log",
    rotation="10 MB",
    retention="14 days",
    level="INFO",
    enqueue=True
)