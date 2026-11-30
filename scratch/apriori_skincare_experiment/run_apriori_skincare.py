"""
Apriori Association Rule Mining — Skincare Products Experiment
Isolated experiment script operating on safe local copies in scratch/apriori_skincare_experiment/data_copy/
"""

import os
import json
import pandas as pd
from itertools import combinations
from collections import Counter

# Define paths to isolated copies
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, "data_copy")

PRODUCTS_FILE = os.path.join(DATA_DIR, "products_cleaned.csv")
REVIEWS_FILE = os.path.join(DATA_DIR, "reviews_user_2plus.csv")

OUTPUT_RULES_CSV = os.path.join(BASE_DIR, "apriori_skincare_rules.csv")
OUTPUT_SUMMARY_JSON = os.path.join(BASE_DIR, "apriori_summary.json")


def main():
    print("============================================================")
    print(" Apriori Association Rule Mining — Skincare Experiment")
    print("============================================================")

    # 1. Load isolated dataset copies
    print("\n[1/5] Loading data from isolated workspace copies...")
    products = pd.read_csv(PRODUCTS_FILE, low_memory=False)
    reviews = pd.read_csv(REVIEWS_FILE, low_memory=False)

    print(f"  - Total products loaded: {len(products):,}")
    print(f"  - Total user reviews loaded: {len(reviews):,}")

    # 2. Filter for Skincare category
    print("\n[2/5] Filtering for Skincare products (primary_category == 'Skincare')...")
    skincare_products = products[products["primary_category"] == "Skincare"]
    skincare_product_ids = set(skincare_products["product_id"])

    print(f"  - Total Skincare products: {len(skincare_product_ids):,}")

    # Filter reviews for Skincare products
    skincare_reviews = reviews[reviews["product_id"].isin(skincare_product_ids)]
    print(f"  - Total Skincare reviews: {len(skincare_reviews):,}")

    # 3. Create transactions / baskets by author_id
    print("\n[3/5] Building user transaction baskets for Skincare...")
    user_baskets = skincare_reviews.groupby("author_id")["product_id"].apply(lambda x: list(set(x)))
    
    # Filter baskets with >= 2 distinct Skincare products
    user_baskets = user_baskets[user_baskets.apply(len) >= 2]
    num_baskets = len(user_baskets)

    print(f"  - Total unique Skincare users with >= 2 products: {num_baskets:,}")

    # 4. Apriori Itemsets & Rule Mining
    print("\n[4/5] Mining frequent itemsets and association rules...")

    # Count single product support
    item_counts = Counter()
    for basket in user_baskets:
        for item in basket:
            item_counts[item] += 1

    min_support_count = 15  # Minimum support threshold
    freq_items = {k: v for k, v in item_counts.items() if v >= min_support_count}
    print(f"  - Frequent Skincare products (reviewed by >= {min_support_count} users): {len(freq_items):,}")

    # Count pair frequencies (itemset size 2)
    pair_counts = Counter()
    for basket in user_baskets:
        valid_items = [item for item in basket if item in freq_items]
        if len(valid_items) >= 2:
            for p1, p2 in combinations(sorted(valid_items), 2):
                pair_counts[(p1, p2)] += 1

    # Generate Rules (A -> B and B -> A)
    rules = []
    min_pair_count = 5
    min_confidence = 0.03
    min_lift = 1.1

    for (p1, p2), count in pair_counts.items():
        if count >= min_pair_count:
            # Rule 1: p1 -> p2
            sup_ab = count / num_baskets
            conf_1_2 = count / item_counts[p1]
            sup_2 = item_counts[p2] / num_baskets
            lift_1_2 = conf_1_2 / sup_2

            if conf_1_2 >= min_confidence and lift_1_2 >= min_lift:
                rules.append({
                    "antecedent_id": p1,
                    "consequent_id": p2,
                    "support": round(sup_ab, 5),
                    "confidence": round(conf_1_2, 4),
                    "lift": round(lift_1_2, 2),
                    "co_occurrence_count": count
                })

            # Rule 2: p2 -> p1
            conf_2_1 = count / item_counts[p2]
            sup_1 = item_counts[p1] / num_baskets
            lift_2_1 = conf_2_1 / sup_1

            if conf_2_1 >= min_confidence and lift_2_1 >= min_lift:
                rules.append({
                    "antecedent_id": p2,
                    "consequent_id": p1,
                    "support": round(sup_ab, 5),
                    "confidence": round(conf_2_1, 4),
                    "lift": round(lift_2_1, 2),
                    "co_occurrence_count": count
                })

    rules_df = pd.DataFrame(rules).sort_values(by="lift", ascending=False)
    print(f"  - Generated {len(rules_df):,} Skincare association rules!")

    # Map product metadata
    prod_dict = dict(zip(products["product_id"], products["product_name"]))
    brand_dict = dict(zip(products["product_id"], products["brand_name"]))
    cat_dict = dict(zip(products["product_id"], products["tertiary_category"]))
    price_dict = dict(zip(products["product_id"], products["price_usd"]))

    rules_df["antecedent_brand"] = rules_df["antecedent_id"].map(lambda x: brand_dict.get(x, ""))
    rules_df["antecedent_name"] = rules_df["antecedent_id"].map(lambda x: prod_dict.get(x, x))
    rules_df["antecedent_category"] = rules_df["antecedent_id"].map(lambda x: cat_dict.get(x, ""))
    rules_df["antecedent_price"] = rules_df["antecedent_id"].map(lambda x: price_dict.get(x, 0))

    rules_df["consequent_brand"] = rules_df["consequent_id"].map(lambda x: brand_dict.get(x, ""))
    rules_df["consequent_name"] = rules_df["consequent_id"].map(lambda x: prod_dict.get(x, x))
    rules_df["consequent_category"] = rules_df["consequent_id"].map(lambda x: cat_dict.get(x, ""))
    rules_df["consequent_price"] = rules_df["consequent_id"].map(lambda x: price_dict.get(x, 0))

    # 5. Export results
    print("\n[5/5] Saving experiment output...")
    rules_df.to_csv(OUTPUT_RULES_CSV, index=False)
    print(f"  [SAVED] Rules exported to: {OUTPUT_RULES_CSV}")

    summary_stats = {
        "total_skincare_products": len(skincare_product_ids),
        "total_skincare_reviews": len(skincare_reviews),
        "skincare_users_with_2plus_reviews": num_baskets,
        "frequent_products_min_sup_15": len(freq_items),
        "generated_rules_count": len(rules_df),
        "top_5_highest_lift_rules": rules_df[["antecedent_brand", "antecedent_name", "consequent_brand", "consequent_name", "support", "confidence", "lift"]].head(5).to_dict(orient="records")
    }

    with open(OUTPUT_SUMMARY_JSON, "w", encoding="utf-8") as f:
        json.dump(summary_stats, f, indent=2, ensure_ascii=False)
    print(f"  [SAVED] Summary JSON exported to: {OUTPUT_SUMMARY_JSON}")

    print("\n============================================================")
    print(" Top 5 Skincare Association Rules by Lift (Highest Co-occurrence Correlation)")
    print("============================================================")
    for idx, row in rules_df.head(5).iterrows():
        print(f"Rule: IF user reviews [{row['antecedent_brand']} - {row['antecedent_name']}] ({row['antecedent_category']})")
        print(f"      THEN user also reviews [{row['consequent_brand']} - {row['consequent_name']}] ({row['consequent_category']})")
        print(f"      -> Support: {row['support']}, Confidence: {row['confidence']}, Lift: {row['lift']}, Pair Count: {row['co_occurrence_count']}\n")

if __name__ == "__main__":
    main()
