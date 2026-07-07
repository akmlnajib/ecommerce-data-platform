from loguru import logger
import pandas as pd

def validate_dataframe(dataframe: pd.DataFrame, table_name: str) -> None:

    if dataframe.empty:
        raise ValueError(f"{table_name} is empty")

    if dataframe.columns.duplicated().any():
        raise ValueError(f"{table_name} has duplicated columns")

    logger.info(f"{table_name} validation passed")


def check_missing_values(dataframe: pd.DataFrame):

    missing = dataframe.isnull().sum()
    missing = missing[missing > 0]

    if not missing.empty:
        logger.warning(missing)


def check_duplicate_rows(dataframe: pd.DataFrame):

    duplicate = dataframe.duplicated().sum()

    if duplicate:
        logger.warning(f"{duplicate} duplicate rows")