from logger import logger


def transform(dataframe):

    before = len(dataframe)
    dataframe = dataframe.drop_duplicates()
    dataframe = dataframe.dropna(how="all")
    after = len(dataframe)

    logger.info(f"Removed {before-after} duplicate rows")

    return dataframe