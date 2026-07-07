from logger import logger


def load(dataframe, table_name, engine):

    logger.info(f"Loading {table_name}")

    dataframe.to_sql(
        table_name,
        engine,
        if_exists="replace",
        index=False,
        chunksize=10000
    )

    logger.info(f"{table_name} loaded successfully")