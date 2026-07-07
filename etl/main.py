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

        df = extract(info["path"])

        df = transform(df)

        save_processed(df, table_name)

        load(df, table_name, engine)

    except Exception as e:

        logger.exception(e)

logger.info("ETL process completed")