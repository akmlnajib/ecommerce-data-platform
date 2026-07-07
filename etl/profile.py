from loguru import logger

def profile_dataframe(dataframe, table_name):

    logger.info("=" * 40)
    logger.info(f"TABLE : {table_name}")
    logger.info(f"Rows : {len(dataframe)}")
    logger.info(f"Columns : {len(dataframe.columns)}")
    logger.info(
        f"Memory : {round(dataframe.memory_usage().sum()/1024/1024,2)} MB"
    )
    logger.info("=" * 40)