import numpy as np
import pandas as pd

df=pd.read_csv('C:\\Road_to_Rewamp\\Retail Sales Data Analyzer\\Data\\customers_raw.csv')

#FIRST 10 RECORDS
#print(df.head(10))

#NO OF ROWS AND COLUMNS
#print(df.shape) 

#DATATYPES
#print(df.info())

#COUNT,FREQUENCY
#print(df.describe(include="all"))

# Check missing values

print(df.isnull().sum()) #Catch isnull() only considers NaN values not empty string or whitespaces

df_check = df.copy()

df_check = df_check.replace(r'^\s*$', np.nan, regex=True)

print("\nActual missing values after standardization:")
print(df_check.isnull().sum())



# Check duplicate records
#print(df.duplicated().sum())

# Check column names
#print(df.columns)

# Check data types
#print(df.dtypes)

df_clean = df.copy()

# Remove leading and trailing whitespaces
df_clean['customer_name'] = df_clean['customer_name'].str.strip()

df_clean['city'] = df_clean['city'].str.strip()

# standardize case format
df_clean['customer_name'] = df_clean['customer_name'].str.title()

df_clean['city'] = df_clean['city'].str.title()

#print(df_clean)

df_clean = df_clean.replace(r'^\s*$', np.nan, regex=True)


df_valid = df_clean.dropna(subset=['customer_id', 'customer_name', 'city'])

df_invalid = df_clean[df_clean.isnull().any(axis=1)]

#print("Valid records:", len(df_valid))
#print("Invalid records:", len(df_invalid))

#print("\nInvalid customer records:")
#print(df_invalid)

#print("\nMissing values in valid records:")
#print(df_valid.isnull().sum())

df_duplicates = df_valid.copy()
#print(df_duplicates.duplicated().sum())
df_duplicates = df_duplicates.drop_duplicates()
#print(df_duplicates.duplicated().sum())
duplicate_ids = df_duplicates[
    df_duplicates.duplicated(subset=['customer_id'], keep=False)
]

#print(duplicate_ids)

print(
    duplicate_ids.sort_values('customer_id')
)


df_review = df_duplicates.copy()
duplicate_ids = df_duplicates[
    df_duplicates.duplicated(subset=['customer_id'], keep=False)
]

df_unique = df_duplicates[
    ~df_duplicates['customer_id'].isin(duplicate_ids['customer_id'])
]

#print(df_review) #containing duplicate with whole dataset
#print(df_unique) #only unique records,both duplicate removed


#REPORT

print("Original records:", len(df))

print("Valid records:", len(df_valid))

print("Unique customer records:", len(df_unique))

print("Records requiring review:", len(df_review))

print("\nMissing values in clean data:")
print(df_unique.isnull().sum())

print("\nDuplicate IDs in clean data:")
print(df_unique['customer_id'].duplicated().sum())


df_unique.to_csv(
    '../cleaned_customers.csv',
    index=False
)

df_invalid.to_csv(
    '../invalid_customers.csv',
    index=False
)

df_review.to_csv(
    '../review_customers.csv',
    index=False
)


#VISUALIZATION
import matplotlib.pyplot as plt
import seaborn as sns

# Count customers city-wise
city_counts = df_unique['city'].value_counts()

print(city_counts)
plt.figure(figsize=(10, 5))

sns.barplot(
    x=city_counts.index,
    y=city_counts.values
)

plt.title("Customer Distribution by City")
plt.xlabel("City")
plt.ylabel("Number of Customers")
plt.xticks(rotation=45)

plt.tight_layout()
plt.show()



df2 = pd.read_csv("C:/Road_to_Rewamp/Retail Sales Data Analyzer/Data/products.csv")
print(df2)
print(df2.head())
print(df2.info())
print(df2.describe())
print(df2.isnull().sum())
print(df2.duplicated().sum())

'''
df=pd.read_csv('C:\\Road_to_Rewamp\\Retail Sales Data Analyzer\\Output\\cleaned_customers.csv')
df3 = pd.read_csv("C:/Road_to_Rewamp/Retail Sales Data Analyzer/Data/orders.csv")
print(df3)
print(df3.head())
print(df3.info())
print(df3.describe())
print(df3.isnull().sum())
print(df3.duplicated().sum())

invalid_orders = df3[
    ~df3['customer_id'].isin(df['customer_id'])
]

print(invalid_orders)

# Remove exact duplicate rows
df3 = df3.drop_duplicates()

# Check duplicate order IDs
duplicate_orders = df3[
    df3.duplicated(subset=['order_id'], keep=False)
]

# Convert order_date to datetime
df3['order_date'] = pd.to_datetime(
    df3['order_date'],
    errors='coerce'
)

# Check invalid dates
invalid_dates = df3[df3['order_date'].isna()]

# Check missing values
print(df3.isnull().sum())

# Check invalid customer references
invalid_orders = df3[
    ~df3['customer_id'].isin(df['customer_id'])
]

print(invalid_dates)
print(invalid_orders)
print(df3['order_date'])
'''