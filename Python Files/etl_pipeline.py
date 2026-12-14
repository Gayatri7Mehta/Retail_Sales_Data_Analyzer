
import pandas as pd
import logging

from sqlalchemy import MetaData, Table
from sqlalchemy.dialects.postgresql import insert

from pathlib import Path
from sqlalchemy import text

from db_connection import engine


# ==========================================
# 1. PROJECT CONFIGURATION
# ==========================================

PROJECT_DIR = Path(__file__).resolve().parent.parent

DATA_DIR = PROJECT_DIR / "Data"
OUTPUT_DIR = PROJECT_DIR / "Output"

REJECTED_DIR = OUTPUT_DIR / "rejected_records"
LOG_DIR = PROJECT_DIR / "logs"

REJECTED_DIR.mkdir(parents=True, exist_ok=True)
LOG_DIR.mkdir(parents=True, exist_ok=True)


DATASETS = {
    "customers": OUTPUT_DIR / "cleaned_customers.csv",
    "products": DATA_DIR / "products.csv",
    "orders": DATA_DIR / "orders.csv",
    "order_items": DATA_DIR / "order_items.csv"
}


# ==========================================
# 2. LOGGING CONFIGURATION
# ==========================================

logging.basicConfig(
    filename=LOG_DIR / "etl_pipeline.log",
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
    encoding="utf-8"
)

logger = logging.getLogger(__name__)


# ==========================================
# 3. EXTRACT
# ==========================================

def extract_data(file_path):

    try:

        df = pd.read_csv(file_path)

        logger.info(
            f"Extracted {len(df)} records from {file_path.name}"
        )

        print(f"Extracted {len(df)} records from {file_path.name}")

        return df

    except Exception:

        logger.exception(f"Extraction failed: {file_path}")

        raise


def extract_all():

    extracted_data = {}

    for table_name, file_path in DATASETS.items():

        print(f"\nExtracting {table_name}...")

        extracted_data[table_name] = extract_data(file_path)

    return extracted_data


# ==========================================
# 4. TRANSFORM - COMMON CLEANING
# ==========================================

def clean_strings(df):

    df = df.copy()

    string_columns = df.select_dtypes(
        include=["object", "string"]
    ).columns

    for column in string_columns:

        df[column] = (
            df[column]
            .astype("string")
            .str.strip()
            .replace("", pd.NA)
        )

    return df


# ==========================================
# 5. COMMON VALIDATION FUNCTION
# ==========================================

def validate_records(df, checks):

    reasons = pd.Series(
        "",
        index=df.index,
        dtype="object"
    )

    for condition, message in checks:

        condition = condition.fillna(False)

        reasons.loc[condition] = reasons.loc[
            condition
        ].apply(
            lambda old: f"{old}; {message}" if old else message
        )

    invalid_mask = reasons != ""

    valid_df = df.loc[~invalid_mask].copy()

    rejected_df = df.loc[invalid_mask].copy()

    rejected_df["rejection_reason"] = reasons.loc[invalid_mask]

    return valid_df, rejected_df


# ==========================================
# 6. TRANSFORM CUSTOMERS
# ==========================================

def transform_customers(df):

    df = clean_strings(df)

    checks = [

        (
            df[
                ["customer_id", "customer_name", "city"]
            ].isna().any(axis=1),

            "Missing required customer fields"
        ),

        (
            df.duplicated(
                subset=["customer_id"],
                keep="first"
            ),

            "Duplicate customer_id"
        )

    ]

    return validate_records(df, checks)


# ==========================================
# 7. TRANSFORM PRODUCTS
# ==========================================

def transform_products(df):

    df = clean_strings(df)

    df["price"] = pd.to_numeric(
        df["price"],
        errors="coerce"
    )

    checks = [

        (
            df[
                ["product_id", "product_name", "category", "price"]
            ].isna().any(axis=1),

            "Missing or invalid product fields"
        ),

        (
            df["price"] <= 0,

            "Invalid product price"
        ),

        (
            df.duplicated(
                subset=["product_id"],
                keep="first"
            ),

            "Duplicate product_id"
        )

    ]

    return validate_records(df, checks)


# ==========================================
# 8. TRANSFORM ORDERS
# ==========================================

def transform_orders(df, valid_customers):

    df = clean_strings(df)

    df["order_date"] = pd.to_datetime(
        df["order_date"],
        errors="coerce"
    )

    checks = [

        (
            df[
                ["order_id", "customer_id", "order_date"]
            ].isna().any(axis=1),

            "Missing or invalid order fields"
        ),

        (
            ~df["customer_id"].isin(
                valid_customers["customer_id"]
            ),

            "Invalid customer_id reference"
        ),

        (
            df.duplicated(
                subset=["order_id"],
                keep="first"
            ),

            "Duplicate order_id"
        )

    ]

    return validate_records(df, checks)


# ==========================================
# 9. TRANSFORM ORDER ITEMS
# ==========================================

def transform_order_items(
    df,
    valid_orders,
    valid_products
):

    df = clean_strings(df)

    df["quantity"] = pd.to_numeric(
        df["quantity"],
        errors="coerce"
    )

    df["unit_price"] = pd.to_numeric(
        df["unit_price"],
        errors="coerce"
    )

    checks = [

        (
            df[
                [
                    "order_item_id",
                    "order_id",
                    "product_id",
                    "quantity",
                    "unit_price"
                ]
            ].isna().any(axis=1),

            "Missing or invalid order item fields"
        ),

        (
            df["quantity"] <= 0,

            "Invalid quantity"
        ),

        (
            df["unit_price"] <= 0,

            "Invalid unit price"
        ),

        (
            ~df["order_id"].isin(
                valid_orders["order_id"]
            ),

            "Invalid order_id reference"
        ),

        (
            ~df["product_id"].isin(
                valid_products["product_id"]
            ),

            "Invalid product_id reference"
        ),

        (
            df.duplicated(
                subset=["order_item_id"],
                keep="first"
            ),

            "Duplicate order_item_id"
        )

    ]

    return validate_records(df, checks)


# ==========================================
# 10. TRANSFORM ALL DATASETS
# ==========================================

def transform_all(data):

    transformed = {}
    rejected = {}

    # Customers
    customers, rejected["customers"] = transform_customers(
        data["customers"]
    )

    transformed["customers"] = customers

    # Products
    products, rejected["products"] = transform_products(
        data["products"]
    )

    transformed["products"] = products

    # Orders
    orders, rejected["orders"] = transform_orders(
        data["orders"],
        customers
    )

    transformed["orders"] = orders

    # Order Items
    order_items, rejected["order_items"] = transform_order_items(
        data["order_items"],
        orders,
        products
    )

    transformed["order_items"] = order_items

    return transformed, rejected


# ==========================================
# 11. SAVE REJECTED RECORDS
# ==========================================

def save_rejected_records(rejected):

    for table_name, df in rejected.items():

        file_path = REJECTED_DIR / f"{table_name}_rejected.csv"

        df.to_csv(
            file_path,
            index=False
        )

        logger.info(
            f"{len(df)} rejected records saved for {table_name}"
        )

        print(
            f"{table_name}: {len(df)} rejected records"
        )


# ==========================================
# 12. LOAD INTO POSTGRESQL
# ==========================================

'''
def load_data(data):

    load_order = [
        "customers",
        "products",
        "orders",
        "order_items"
    ]

    with engine.begin() as connection:

        # FULL REFRESH
        connection.execute(
            text("""
                TRUNCATE TABLE
                    order_items,
                    orders,
                    products,
                    customers
                RESTART IDENTITY CASCADE
            """)
        )

        for table_name in load_order:

            df = data[table_name]

            if df.empty:

                logger.warning(
                    f"No valid records to load into {table_name}"
                )

                continue

            df.to_sql(
                name=table_name,
                con=connection,
                if_exists="append",
                index=False,
                chunksize=1000,
                method="multi"
            )

            logger.info(
                f"Loaded {len(df)} records into {table_name}"
            )

            print(
                f"Loaded {len(df)} records into {table_name}"
            )
'''


def load_data(data):

    load_order = [
        "customers",
        "products",
        "orders",
        "order_items"
    ]

    primary_keys = {
        "customers": "customer_id",
        "products": "product_id",
        "orders": "order_id",
        "order_items": "order_item_id"
    }

    metadata = MetaData()

    with engine.begin() as connection:

        for table_name in load_order:

            df = data[table_name]

            if df.empty:
                logger.warning(
                    f"No records to load into {table_name}"
                )
                continue

            # Get existing PostgreSQL table structure
            table = Table(
                table_name,
                metadata,
                autoload_with=connection
            )

            records = df.to_dict(orient="records")

            # Insert records, skipping existing primary keys
            stmt = insert(table).values(records)

            stmt = stmt.on_conflict_do_nothing(
                index_elements=[primary_keys[table_name]]
            )

            result = connection.execute(stmt)

            inserted_count = result.rowcount

            skipped_count = len(records) - inserted_count

            print(
                f"{table_name}: "
                f"{inserted_count} inserted, "
                f"{skipped_count} skipped"
            )

            logger.info(
                f"{table_name}: {inserted_count} inserted, "
                f"{skipped_count} skipped"
            )
            


# ==========================================
# 13. VERIFY DATABASE RECORDS
# ==========================================

def verify_data():

    tables = [
        "customers",
        "products",
        "orders",
        "order_items"
    ]

    print("\nDATABASE VERIFICATION")

    with engine.connect() as connection:

        for table_name in tables:

            count = connection.execute(
                text(f"SELECT COUNT(*) FROM {table_name}")
            ).scalar_one()

            print(
                f"{table_name}: {count} records"
            )

            logger.info(
                f"Verified {table_name}: {count} records"
            )


# ==========================================
# 14. MAIN ETL PIPELINE
# ==========================================

def run_etl():

    try:

        logger.info("ETL Pipeline Started")

        print("\n========== ETL PIPELINE STARTED ==========")

        # EXTRACT
        print("\n--- EXTRACT ---")

        extracted_data = extract_all()

        # TRANSFORM
        print("\n--- TRANSFORM ---")

        transformed_data, rejected_data = transform_all(
            extracted_data
        )

        # SAVE REJECTED RECORDS
        print("\n--- REJECTED RECORDS ---")

        save_rejected_records(rejected_data)

        # LOAD
        print("\n--- LOAD ---")

        load_data(transformed_data)

        # VERIFY
        print("\n--- VERIFY ---")

        verify_data()

        logger.info("ETL Pipeline Completed Successfully")

        print("\n========== ETL PIPELINE COMPLETED ==========")

    except Exception:

        logger.exception("ETL Pipeline Failed")

        print("\nETL Pipeline Failed. Check the log file.")

        raise

    finally:

        engine.dispose()

        print("\nDatabase connection closed.")


# ==========================================
# 15. EXECUTION
# ==========================================

if __name__ == "__main__":

    run_etl()
