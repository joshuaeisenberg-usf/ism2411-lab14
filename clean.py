"""
Course: ISM 2411
Lab: Lab 14 — Clean a Messy Sales CSV
Student Name: Joshua Eisenberg

Self-Assessment Questions:
1. Dropping rows feels the most ambiguous because deleting a record permanently removes valid revenue or product data just because one field is missing. Before dropping rows on real business data, I would want to know whether missing customer IDs come from guest checkouts and whether missing dates can be recovered from payment timestamps or order logs.

2. Yes, every comment explains the business reason behind the cleaning step—such as filling small numeric gaps with the mean to preserve valid sales rows, dropping rows without order IDs or dates because they cannot be audited, and removing quantity 9,999 rows because they are placeholder entries rather than real purchases.

3. The most unexpected finding from describe() was seeing extreme placeholder values like quantity_sold equal to 9,999 alongside negative unit prices and revenues down to -$3,268.00, which skew the average order metrics way above the median until placeholder entries are separated from legitimate customer returns.
"""

import pandas as pd

print("--- Exercise 1 ---")
df = pd.read_csv('data/messy_sales.csv')
print(df.info())
print(df.isnull().sum())

"""
Data Quality Issues Observed (out of 4,800 rows):
1. Unit Price has dtype object instead of float64 because values include "$" signs and commas.
2. Order Date has dtype object instead of datetime64, and 25 rows (0.52%) are missing.
3. Quantity Sold is stored as float64 instead of int64 and has 94 missing values (1.96%).
4. Customer ID is missing in 362 rows (7.54%), Region is missing in 111 rows (2.31%), and Order ID is missing in 31 rows (0.65%).
"""

print("--- Exercise 2 ---")
df.columns = df.columns.str.lower().str.replace(' ', '_')
print(df.columns.tolist())

print("--- Exercise 3 ---")
print(df.shape)
# Fill missing quantity_sold values with the column mean so we preserve valid revenue records instead of losing rows over a small gap
df['quantity_sold'] = df['quantity_sold'].fillna(df['quantity_sold'].mean())
# Drop rows missing order_id or order_date because orders cannot be uniquely tracked or placed on a timeline without those identifiers
df = df.dropna(subset=['order_id', 'order_date'])
print(df.shape)
print(df.isnull().sum())

print("--- Exercise 4 ---")
df['order_date'] = pd.to_datetime(df['order_date'], errors='coerce')
print(df['order_date'].isnull().sum())
df['unit_price'] = df['unit_price'].str.replace('$', '', regex=False).str.replace(',', '', regex=False).astype(float)
df['quantity_sold'] = df['quantity_sold'].astype(int)
df['revenue'] = (df['unit_price'] * df['quantity_sold']).round(2)
print(df.dtypes)

print("--- Exercise 5 ---")
print(df.duplicated().sum())
df = df.drop_duplicates()
print(df.shape)

print("--- Exercise 6 ---")
print(df.describe())

"""
Suspicious Statistics in describe():
1. quantity_sold has a max of 9,999 while the 75th percentile is only 7, pulling the mean (11.56) far above the median (3.0). Business explanation: 9,999 is a manual system placeholder or test entry rather than a real customer purchase.
2. revenue has a minimum of -$3,268.00 and unit_price has a minimum of -$1,774.99, while mean revenue ($440.97) is much higher than median revenue ($145.49). Business explanation: Negative amounts represent customer returns and refunds, while bulk corporate orders pull the average revenue above the typical order.
"""

# Drop rows where quantity_sold is 9,999 because it is an artificial placeholder code that distorts total sales volume and revenue
df = df[df['quantity_sold'] != 9999]
print(df.shape)

print("--- Exercise 7 ---")
df.to_csv('data/clean_sales.csv', index=False)
df_check = pd.read_csv('data/clean_sales.csv')
print(df_check.info())
df_clean = pd.read_csv('data/clean_sales.csv', parse_dates=['order_date'])
print(df_clean.info())