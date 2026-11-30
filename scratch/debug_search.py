import pandas as pd
import os
import re

backend_dir = "/Users/trucuyen/Documents/Final_Project/backend"
prod_path = os.path.join(backend_dir, "data", "products_cleaned.csv")
df = pd.read_csv(prod_path)

def search_test(query):
    terms = [t.strip().lower() for t in query.split() if t.strip()]
    if not terms:
        return df.copy()
        
    final_mask = pd.Series(True, index=df.index)
    for term in terms:
        term_escaped = re.escape(term)
        pattern = r'\b' + term_escaped + r'\b'
        
        term_mask = (
            df["product_name"].str.lower().str.contains(term_escaped, na=False) |
            df["brand_name"].str.lower().str.contains(term_escaped, na=False) |
            df["primary_category"].str.lower().str.contains(term_escaped, na=False) |
            df["ingredients_clean"].str.lower().str.contains(pattern, regex=True, na=False)
        )
        final_mask = final_mask & term_mask
    return df[final_mask]

# Test queries
for q in ["dry", "face", "face cream", "laundry"]:
    res = search_test(q)
    print(f"Query '{q}' matches: {len(res)} products")
    if len(res) > 0:
        print("Sample matches:", res["product_name"].head(3).tolist())
        print("---")
