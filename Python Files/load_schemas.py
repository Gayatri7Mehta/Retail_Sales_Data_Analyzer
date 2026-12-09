
import pandas as pd
from sqlalchemy import create_engine, URL, text
from getpass import getpass

# ---------------- DATABASE CONNECTION ----------------

password = getpass("Enter PostgreSQL password: ")

db_url = URL.create(
    drivername="postgresql+psycopg2",
    username="postgres",
    password=password,
    host="localhost",
    port=5432,
    database="retail_analytics"
)

engine = create_engine(db_url)


# ---------------- DATASET PATHS ----------------

datasets = {
    "customers": "C:/Road_to_Rewamp/Retail Sales Data Analyzer/Output/cleaned_customers.csv",
    "products": "C:/Road_to_Rewamp/Retail Sales Data Analyzer/Data/products.csv",
    "orders": "C:/Road_to_Rewamp/Retail Sales Data Analyzer/Data/orders.csv",
    "order_items": "C:/Road_to_Rewamp/Retail Sales Data Analyzer/Data/order_items.csv"
}


# ---------------- DATA LOADING FUNCTION ----------------

def load_data(table_name, file_path):

    try:
        df = pd.read_csv(file_path)

        print(f"\nExtracted {len(df)} records from {table_name}")

        df.to_sql(
            name=table_name,
            con=engine,
            if_exists="append",
            index=False
        )

        print(f"{table_name} loaded successfully!")

    except Exception as e:
        print(f"Error loading {table_name}: {e}")


# ---------------- DATA VERIFICATION ----------------

def verify_data():

    with engine.connect() as connection:

        for table_name in datasets:

            result = connection.execute(
                text(f"SELECT COUNT(*) FROM {table_name}")
            )

            print(f"{table_name}: {result.scalar()} records")


# ---------------- MAIN EXECUTION ----------------

if __name__ == "__main__":

    try:
        print("\nStarting ETL pipeline...")

        # Customers already loaded, so skip them
        for table_name, file_path in datasets.items():

            if table_name == "customers":
                continue

            load_data(table_name, file_path)

        print("\nDatabase verification:")
        verify_data()

        print("\nETL pipeline completed!")

    finally:
        engine.dispose()
