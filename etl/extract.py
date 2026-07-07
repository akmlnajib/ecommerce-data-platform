import pandas as pd
from loguru import logger
from etl.utils import file_exists

def extract(file_path: str) -> pd.DataFrame:

    if not file_exists(file_path):
        raise FileNotFoundError(f"{file_path} not found")

    logger.info(f"Reading {file_path}")
    dataframe = pd.read_csv(file_path)
    logger.info(f"{len(dataframe)} rows extracted")

    return dataframe