import pandas as pd
from sqlalchemy import create_engine, URL
from getpass import getpass

# Database credentials
username = "postgres"
password = getpass("Enter PostgreSQL password: ")

# Create database URL
db_url = URL.create(
    drivername="postgresql+psycopg2",
    username=username,
    password=password,
    host="localhost",
    port=5432,
    database="retail_analytics"
)

# Create connection engine
engine = create_engine(db_url)

# Test connection
try:
    with engine.connect() as connection:
        print("PostgreSQL connection successful!")
except Exception as e:
    print("Connection failed:", e)