import pandas as pd
import os

backend_dir = "/Users/trucuyen/Documents/Final_Project/backend"
prod_path = os.path.join(backend_dir, "data", "products_cleaned.csv")
rev_path = os.path.join(backend_dir, "data", "reviews_cleaned.csv")

print("Checking files...")
if os.path.exists(prod_path):
    df_p = pd.read_csv(prod_path, low_memory=False)
    print(f"Products: {len(df_p)} rows")
    print("Product columns:", list(df_p.columns))
    print("Sample product IDs:", df_p["product_id"].head(5).tolist())
else:
    print("No products_cleaned.csv found")

if os.path.exists(rev_path):
    # read first 10000 rows to see sample matching
    df_r = pd.read_csv(rev_path, low_memory=False, nrows=10000)
    print(f"Sample reviews read: {len(df_r)}")
    print("Reviews columns:", list(df_r.columns))
    print("Sample review product IDs:", df_r["product_id"].head(5).tolist())
    
    # check intersection using full files if memory allows, or just check if product IDs match
    df_r_all = pd.read_csv(rev_path, usecols=["product_id"])
    print(f"Total reviews: {len(df_r_all)}")
    
    # Convert both to string for matching
    p_ids = set(df_p["product_id"].astype(str))
    r_ids = set(df_r_all["product_id"].astype(str))
    
    intersect = p_ids.intersection(r_ids)
    print(f"Product IDs count: {len(p_ids)}")
    print(f"Review Product IDs count: {len(r_ids)}")
    print(f"Intersection count (matched products): {len(intersect)}")
    
    # List top matched product IDs
    counts = df_r_all["product_id"].astype(str).value_counts()
    print("Top matched products in reviews:")
    print(counts.head(10))
