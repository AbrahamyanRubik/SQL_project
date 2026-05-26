import pandas as pd
import logging

log = logging.getLogger(__name__)

MIN_REVIEWS = 10
MIN_YEAR = 2015


def transform_products(raw_products: pd.DataFrame) -> pd.DataFrame:
    log.info("Transforming products ...")
    df = raw_products.copy()

    df["first_available"] = pd.to_datetime(df["first_available"], errors="coerce")
    df["release_year"] = df["first_available"].dt.year
    df["price"] = pd.to_numeric(df["price"], errors="coerce").fillna(0.0)
    df["list_price"] = pd.to_numeric(df["list_price"], errors="coerce").fillna(0.0)
    df["discount_pct"] = (
        ((df["list_price"] - df["price"]) / df["list_price"].replace(0, pd.NA))
        .fillna(0.0)
        .clip(lower=0.0, upper=1.0)
        * 100
    ).round(2)

    before = len(df)
    df = df[
        (df["rating_count"] >= MIN_REVIEWS) & (df["release_year"] >= MIN_YEAR)
    ]
    log.info(f"Products filtered: {before} -> {len(df)} rows")

    return df.reset_index(drop=True)


def build_dim_products(products: pd.DataFrame) -> pd.DataFrame:
    cols = [
        "product_id", "title", "main_category", "price",
        "list_price", "discount_pct", "rating", "rating_count",
        "first_available", "is_prime",
    ]
    return products[cols]


def build_dim_customers(raw_customers: pd.DataFrame) -> pd.DataFrame:
    log.info("Building dim_customers ...")
    df = raw_customers.copy()
    df["total_orders"] = pd.to_numeric(df["total_orders"], errors="coerce").fillna(0).astype(int)
    df["total_reviews"] = pd.to_numeric(df["total_reviews"], errors="coerce").fillna(0).astype(int)
    df["account_age_days"] = pd.to_numeric(df["account_age_days"], errors="coerce").fillna(0).astype(int)
    return df[["customer_id", "total_orders", "total_reviews", "account_age_days"]].drop_duplicates(subset=["customer_id"])


def process_product_details(raw_details: list, valid_product_ids: set):
    log.info("Parsing product details JSON for categories ...")

    detail_df = pd.DataFrame(raw_details)
    detail_df = detail_df[detail_df["product_id"].isin(valid_product_ids)]

    exploded = detail_df[["product_id", "categories"]].explode("categories").dropna()
    exploded = exploded.rename(columns={"categories": "category_name"})

    unique_categories = (
        exploded[["category_name"]]
        .drop_duplicates()
        .reset_index(drop=True)
    )
    unique_categories["category_id"] = unique_categories.index + 1

    bridge = pd.merge(exploded, unique_categories, on="category_name", how="left")
    bridge_product_categories = bridge[["product_id", "category_id"]]

    log.info(
        f"Generated {len(unique_categories)} unique categories "
        f"and {len(bridge_product_categories)} bridge connections."
    )

    return unique_categories, bridge_product_categories


def transform_reviews_chunk(
    chunk: pd.DataFrame, valid_product_ids: set, sample_rate: float = 0.15
) -> pd.DataFrame:
    df = chunk[chunk["product_id"].isin(valid_product_ids)].copy()
    if len(df) == 0:
        return df

    df = df.sample(frac=sample_rate, random_state=42)

    df["review_date"] = pd.to_datetime(df["review_date"], errors="coerce")
    df["rating"] = pd.to_numeric(df["rating"], errors="coerce").clip(1, 5)
    df["helpful_votes"] = pd.to_numeric(df["helpful_votes"], errors="coerce").fillna(0).astype(int)
    df["verified_purchase"] = df["verified_purchase"].astype(bool)
    df["sentiment"] = df["rating"].apply(
        lambda r: "Positive" if r >= 4 else ("Neutral" if r == 3 else "Negative")
    )

    return (
        df.rename(columns={"rating": "review_rating"})[
            [
                "review_id", "customer_id", "product_id",
                "review_rating", "review_date", "sentiment",
                "helpful_votes", "verified_purchase",
            ]
        ]
        .reset_index(drop=True)
    )
