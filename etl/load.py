from loguru import logger


def load(df, table_name, engine):

    logger.info(f"Loading {table_name}")

    df.to_sql(
        table_name,
        engine,
        if_exists="replace",
        index=False,
        chunksize=10000
    )

    logger.info(f"{table_name} berhasil dimasukkan ke PostgreSQL")