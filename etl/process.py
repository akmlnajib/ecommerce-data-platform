from loguru import logger
from etl.extract import extract
from etl.validation import (
    validate_dataframe,
    check_missing_values,
    check_duplicate_rows,
)
from etl.profile import profile_dataframe
from etl.transform import transform
from etl.save_processed import save_processed
from etl.load import load

def process_dataset(table_name: str, file_path: str, engine):

    logger.info(f"Processing {table_name}")

    dataframe = extract(file_path)
from etl.ge_validation import validate_dataframe
        validate_dataframe(
        table_name,
        dataframe
    )
    validate_dataframe(dataframe, table_name)
    check_missing_values(dataframe)
    check_duplicate_rows(dataframe)
    profile_dataframe(dataframe, table_name)
    dataframe = transform(dataframe)
    save_processed(dataframe, table_name)
    load(dataframe, table_name, engine)

    logger.success(f"{table_name} completed")