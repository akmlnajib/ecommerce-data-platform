from tqdm import tqdm
from loguru import logger

from config import load_config
from database import engine

from extract import extract
from transform import transform
from load import load
from save_processed import save_processed

config = load_config()

for table_name, info in tqdm(config.items()):

    try:

        dataframe = extract(info["path"])

        dataframe = transform(dataframe)

        save_processed(dataframe, table_name)

        load(dataframe, table_name, engine)

    except Exception as e:

        logger.exception(e)

logger.info("ETL process completed")