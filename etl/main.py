from tqdm import tqdm
from loguru import logger
import etl.logger
from etl.config import load_config
from etl.database import engine
from etl.process import process_dataset

def main():

    config = load_config()
    for table_name, info in tqdm(
        config.items(),
        desc="Processing datasets"
    ):

        try:
            process_dataset(
                table_name=table_name,
                file_path=info["path"],
                engine=engine,
            )
        except Exception:
            logger.exception(f"Failed processing {table_name}")

    logger.success("ETL Pipeline Completed")

if __name__ == "__main__":
    main()