import pandas as pd
from sqlalchemy import create_engine
import logging

log = logging.getLogger(__name__)

DB_USER = "root"
DB_PASSWORD = "your_password_here"
DB_HOST = "localhost"
DB_PORT = "3306"
DB_NAME = "AmazonAnalytics"


def get_db_engine():
    connection_string = (
        f"mysql+pymysql://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}"
        "?charset=utf8mb4"
    )
    return create_engine(connection_string, pool_pre_ping=True)


def push_table(df: pd.DataFrame, table_name: str, engine):
    log.info(f"Pushing {len(df)} rows to '{table_name}' ...")
    try:
        df.to_sql(table_name, con=engine, if_exists="append", index=False)
        log.info(f"  -> {table_name} loaded successfully.")
    except Exception as e:
        log.error(f"  -> Error loading {table_name}: {e}")
