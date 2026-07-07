from loguru import logger

def load(dataframe, table_name, engine):

    dataframe.to_sql(
        name=table_name,
        con=engine,
        schema="raw",
        if_exists="replace",
        index=False,
        chunksize=10000,
        method="multi"
    )

    logger.success(f"Loaded raw.{table_name}")