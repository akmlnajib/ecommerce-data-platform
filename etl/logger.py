from pathlib import Path
from loguru import logger

Path("logs").mkdir(exist_ok=True)

logger.remove()

logger.add(
    "logs/etl.log",
    level="INFO",
    rotation="10 MB",
    retention="14 days",
    enqueue=True,
    encoding="utf-8"
)