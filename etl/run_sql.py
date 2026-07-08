from pathlib import Path
from sqlalchemy import text
import etl.logger
from loguru import logger
from etl.database import engine

SQL_FOLDERS = [
    "sql/raw",
    "sql/staging",
    "sql/warehouse",
    "sql/analytics",
]

def execute_sql_file(sql_file: Path):

    logger.info(f"Executing {sql_file}")
    sql = sql_file.read_text(encoding="utf-8")
    with engine.begin() as connection:
        connection.execute(text(sql))

    logger.success(f"{sql_file.name} completed")

def main():

    for folder in SQL_FOLDERS:
        path = Path(folder)
        if not path.exists():
            continue
        for sql_file in sorted(path.glob("*.sql")):
            execute_sql_file(sql_file)

    logger.success("All SQL files executed")

if __name__ == "__main__":
    main()