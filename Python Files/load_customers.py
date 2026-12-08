import pandas as pd
from sqlalchemy import create_engine, URL
from getpass import getpass

# Database connection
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

# Extract
df = pd.read_csv("C:\\Road_to_Rewamp\\Retail Sales Data Analyzer\\Output\\cleaned_customers.csv")

print("Extracted records:", len(df))

# Load
df.to_sql(
    name="customers",
    con=engine,
    if_exists="append",
    index=False
)

print("Customer data loaded successfully!")

engine.dispose()