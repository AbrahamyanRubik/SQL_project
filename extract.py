import pandas as pd
import json
from pathlib import Path
import logging

log = logging.getLogger(__name__)

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data" / "archive"


def extract_products() -> pd.DataFrame:
    log.info("Extracting products.csv ...")
    return pd.read_csv(DATA_DIR / "products.csv")


def extract_product_details() -> list:
    log.info("Extracting product_details.jsonl ...")
    data = []
    with open(DATA_DIR / "product_details.jsonl", "r", encoding="utf-8") as f:
        for line in f:
            if line.strip():
                data.append(json.loads(line))
    return data
