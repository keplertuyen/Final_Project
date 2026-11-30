import pandas as pd
import os
import re

backend_dir = "/Users/trucuyen/Documents/Final_Project/backend"
prod_path = os.path.join(backend_dir, "data", "products_cleaned.csv")
df = pd.read_csv(prod_path)

def search_with_relevance(query, sort_by="rating"):
    terms = [t.strip().lower() for t in query.split() if t.strip()]
    if not terms:
        return df.copy()
        
    # Filter first (AND logic)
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
        
    filtered_df = df[final_mask].copy()
    if filtered_df.empty:
        return filtered_df
        
    # Calculate relevance score for sorting
    q_lower = query.lower()
    scores = []
    for _, row in filtered_df.iterrows():
        score = 0
        p_name = str(row["product_name"]).lower()
        b_name = str(row["brand_name"]).lower()
        cat = str(row["primary_category"]).lower()
        ing = str(row["ingredients_clean"]).lower()
        
        # Check full query match
        if q_lower in p_name:
            score += 100
        if q_lower in b_name:
            score += 50
        if q_lower in cat:
            score += 30
            
        # Check individual terms
        for term in terms:
            if term in p_name:
                score += 10
            if term in b_name or term in cat:
                score += 5
            elif re.search(r'\b' + re.escape(term) + r'\b', ing):
                score += 1
                
        scores.append(score)
        
    filtered_df["relevance_score"] = scores
    
    # Sort
    # We want to sort by relevance_score descending first
    # Then by the chosen sort parameter
    sort_map = {
        "rating": "rating",
        "price_asc": "price_usd",
        "price_desc": "price_usd",
        "loves": "loves_count",
        "reviews": "reviews",
    }
    col = sort_map.get(sort_by, "rating")
    asc = sort_by == "price_asc"
    
    # Ensure columns are numeric for sorting
    if col in filtered_df.columns:
        if col == "price_usd":
            filtered_df[col] = pd.to_numeric(filtered_df[col], errors="coerce").fillna(0)
        elif col == "rating":
            filtered_df[col] = pd.to_numeric(filtered_df[col], errors="coerce").fillna(0)
        elif col == "loves_count":
            filtered_df[col] = pd.to_numeric(filtered_df[col], errors="coerce").fillna(0)
            
        # Sort by relevance_score DESC, then by target column
        filtered_df = filtered_df.sort_values(
            by=["relevance_score", col], 
            ascending=[False, asc]
        )
    else:
        filtered_df = filtered_df.sort_values(by="relevance_score", ascending=False)
        
    return filtered_df

# Test Taunt query
res = search_with_relevance("Taunt")
print("Taunt search results:")
for idx, row in res.iterrows():
    print(f"Name: {row['product_name']}, Brand: {row['brand_name']}, Score: {row['relevance_score']}, Rating: {row['rating']}")
