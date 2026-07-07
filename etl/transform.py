from logger import logger


def transform(df):

    before = len(df)

    df = df.drop_duplicates()

    df = df.dropna(how="all")

    after = len(df)

    logger.info(f"Removed {before-after} duplicate rows")

    return df