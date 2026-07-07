import pandas as pd

from loguru import logger

from utils import file_exists


def extract(file_path: str):

    if not file_exists(file_path):
        raise FileNotFoundError(f"{file_path} tidak ditemukan")

    logger.info(f"Reading {file_path}")

    df = pd.read_csv(file_path)

    logger.info(f"{len(df)} rows extracted")

    return df