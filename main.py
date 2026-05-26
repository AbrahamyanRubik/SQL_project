import logging
import pandas as pd
import extract
import transform
import load

logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")
log = logging.getLogger(__name__)


def run_pipeline():
    log.info("STARTING AMAZON DATA PIPELINE...")

    raw_products = extract.extract_products()
    raw_details = extract.extract_product_details()

    clean_products = transform.transform_products(raw_products)
    dim_products = transform.build_dim_products(clean_products)
    valid_products = set(dim_products["product_id"])

    dim_categories, bridge_product_categories = transform.process_product_details(
        raw_details, valid_product_ids=valid_products
    )

    engine = load.get_db_engine()

    load.push_table(dim_products, "dim_products", engine)
    load.push_table(dim_categories, "dim_categories", engine)
    load.push_table(bridge_product_categories, "bridge_product_categories", engine)

    log.info("STARTING CUSTOMERS STREAM IN CHUNKS (1,000,000 CHUNK SIZE)...")

    customer_chunk_size = 1_000_000
    total_customers_pushed = 0

    for j, c_chunk in enumerate(
        pd.read_csv(extract.DATA_DIR / "customers.csv", chunksize=customer_chunk_size)
    ):
        dim_customers_chunk = transform.build_dim_customers(c_chunk)
        if len(dim_customers_chunk) > 0:
            load.push_table(dim_customers_chunk, "dim_customers", engine)
            total_customers_pushed += len(dim_customers_chunk)
        log.info(
            f"Processed customer chunk {j + 1} ... "
            f"Total customers pushed to MySQL so far: {total_customers_pushed}"
        )

    log.info("STARTING MASSIVE REVIEWS STREAM (15% SAMPLE)...")

    review_chunk_size = 200_000
    total_reviews_pushed = 0

    for i, chunk in enumerate(
        pd.read_csv(extract.DATA_DIR / "reviews.csv", chunksize=review_chunk_size)
    ):
        clean_chunk = transform.transform_reviews_chunk(
            chunk, valid_products, sample_rate=0.15
        )
        if len(clean_chunk) > 0:
            load.push_table(clean_chunk, "fact_reviews", engine)
            total_reviews_pushed += len(clean_chunk)
        log.info(
            f"Processed review chunk {i + 1} ... "
            f"Total reviews pushed to MySQL so far: {total_reviews_pushed}"
        )

    log.info(
        f"BOOM! PIPELINE COMPLETE. "
        f"Total Customers: {total_customers_pushed} | "
        f"Total Reviews: {total_reviews_pushed}"
    )


if __name__ == "__main__":
    run_pipeline()
