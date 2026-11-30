import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import warnings, os, glob, ast
from collections import Counter

warnings.filterwarnings('ignore')
pd.set_option('display.max_columns', 30)
pd.set_option('display.float_format', '{:.2f}'.format)

plt.rcParams.update({
    'figure.dpi': 120, 'figure.facecolor': 'white',
    'axes.facecolor': '#FAFAF9', 'axes.spines.top': False,
    'axes.spines.right': False, 'axes.grid': True,
    'grid.alpha': 0.4, 'grid.linestyle': '--',
    'axes.titlesize': 13, 'axes.titleweight': 'bold', 'axes.labelsize': 11,
})
PALETTE = ['#7F77DD','#1D9E75','#D85A30','#BA7517','#D4537E','#378ADD','#639922','#888780']
sns.set_palette(PALETTE)

os.makedirs('data/cleaned', exist_ok=True)
os.makedirs('reports/figures', exist_ok=True)
print('OK')

# --- Tự động tìm thư mục chứa dataset ---
def find_data_folder():
    candidates = ['sephora_data', 'archive', 'data/raw', '.']
    for folder in candidates:
        if os.path.exists(os.path.join(folder, 'product_info.csv')):
            print(f'Tim thay data trong: {folder}/')
            return folder
    raise FileNotFoundError(
        'Khong tim thay product_info.csv!\n'
        'Hay dat cac file CSV vao cung thu muc voi sephora_eda.py,\n'
        'hoac trong thu muc sephora_data/ hoac archive/'
    )

DATA_FOLDER = find_data_folder()

# Products
products = pd.read_csv(os.path.join(DATA_FOLDER, 'product_info.csv'))
print(f'Products: {products.shape[0]:,} rows x {products.shape[1]} cols')
products.head(2)

# Load & concat tat ca file reviews trong cung thu muc
review_files = sorted(glob.glob(os.path.join(DATA_FOLDER, 'reviews_*.csv')))
if not review_files:
    raise FileNotFoundError(f'Khong tim thay file reviews_*.csv trong {DATA_FOLDER}/')

dfs = []
for f in review_files:
    tmp = pd.read_csv(f, low_memory=False)
    print(f'  {os.path.basename(f):30s} -> {tmp.shape[0]:>7,} rows')
    dfs.append(tmp)

reviews = pd.concat(dfs, ignore_index=True)
if 'Unnamed: 0' in reviews.columns:
    reviews = reviews.drop(columns=['Unnamed: 0'])

print(f'\nTong Reviews: {reviews.shape[0]:,} rows x {reviews.shape[1]} cols')

print('PRODUCTS columns:')
products.info()
products.head(2)

print('REVIEWS columns:')
reviews.info()
reviews.head(2)

products[['loves_count','rating','reviews','price_usd']].describe().round(2)

def null_summary(df, name):
    s = df.isnull().sum()
    pct = (s / len(df) * 100).round(1)
    result = pd.DataFrame({'Null count': s, 'Null %': pct})
    result = result[result['Null count'] > 0].sort_values('Null %', ascending=False)
    print(f'\n{name} - Cot co null ({len(result)}/{len(df.columns)} cot):')
    print(result.to_string())
    return result

null_prod = null_summary(products, 'PRODUCTS')
null_rev  = null_summary(reviews,  'REVIEWS')

fig, axes = plt.subplots(1, 2, figsize=(15, 5))

for ax, null_df, title in zip(axes, [null_prod, null_rev], ['Products', 'Reviews']):
    if null_df.empty:
        ax.text(0.5, 0.5, 'Khong co null!', ha='center', va='center', transform=ax.transAxes)
    else:
        colors = ['#D85A30' if p > 50 else '#BA7517' if p > 20 else '#7F77DD'
                  for p in null_df['Null %']]
        bars = ax.barh(null_df.index, null_df['Null %'], color=colors, alpha=0.85)
        for bar, (_, row) in zip(bars, null_df.iterrows()):
            ax.text(bar.get_width() + 0.3, bar.get_y() + bar.get_height()/2,
                    f"{row['Null %']:.1f}%  ({int(row['Null count']):,})",
                    va='center', fontsize=8)
        ax.set_xlim(0, null_df['Null %'].max() * 1.4)
    ax.set_xlabel('% Null')
    ax.set_title(f'Missing Values - {title}')

plt.suptitle('Phan tich Null Values', fontsize=14, fontweight='bold')
plt.tight_layout()
plt.savefig('reports/figures/01_missing_values.png', bbox_inches='tight', dpi=150)
plt.show()

# 5.1 Rating
fig, axes = plt.subplots(1, 3, figsize=(16, 4))

axes[0].hist(products['rating'].dropna(), bins=25, color='#7F77DD', edgecolor='white')
axes[0].axvline(products['rating'].mean(), color='#D85A30', linestyle='--', linewidth=1.5,
                label=f"Mean: {products['rating'].mean():.2f}")
axes[0].axvline(products['rating'].median(), color='#1D9E75', linestyle='--', linewidth=1.5,
                label=f"Median: {products['rating'].median():.2f}")
axes[0].set_title('Rating san pham (product_info)')
axes[0].set_xlabel('Rating')
axes[0].legend(fontsize=9)

rc = reviews['rating'].value_counts().sort_index()
axes[1].bar(rc.index, rc.values, color=PALETTE[:5], edgecolor='white', width=0.7)
for x, y in zip(rc.index, rc.values):
    axes[1].text(x, y + 2000, f'{y:,}', ha='center', fontsize=9)
axes[1].set_title(f'Rating trong Reviews (n={len(reviews):,})')
axes[1].set_xlabel('Rating (1-5)')
axes[1].set_ylabel('So luong reviews')

rec = reviews['is_recommended'].dropna().value_counts()
labels = ['Recommend', 'Khong recommend']
axes[2].pie(rec.values, labels=labels, autopct='%1.1f%%',
            colors=['#1D9E75','#D85A30'], startangle=90,
            wedgeprops={'edgecolor': 'white', 'linewidth': 2})
axes[2].set_title('Ti le Recommend')

plt.suptitle('Phan tich Rating', fontsize=14, fontweight='bold')
plt.tight_layout()
plt.savefig('reports/figures/02_rating_distribution.png', bbox_inches='tight', dpi=150)
plt.show()
print(f"Recommend rate: {reviews['is_recommended'].mean()*100:.1f}%")

# 5.2 Gia san pham
fig, axes = plt.subplots(1, 2, figsize=(14, 4))
prices = products['price_usd'].dropna()

axes[0].hist(prices, bins=50, color='#1D9E75', edgecolor='white', linewidth=0.4)
axes[0].axvline(prices.median(), color='#D85A30', linestyle='--', linewidth=1.5,
                label=f'Median: ${prices.median():.0f}')
axes[0].axvline(prices.mean(), color='#7F77DD', linestyle='--', linewidth=1.5,
                label=f'Mean: ${prices.mean():.0f}')
axes[0].set_title('Phan phoi Gia san pham')
axes[0].set_xlabel('Gia (USD)')
axes[0].legend()

top_cats = products['primary_category'].value_counts().head(7).index
df_box = products[products['primary_category'].isin(top_cats)][['primary_category','price_usd']].dropna()
sns.boxplot(data=df_box, x='primary_category', y='price_usd', ax=axes[1],
            palette=PALETTE[:7], flierprops={'markersize': 3, 'alpha': 0.4})
axes[1].set_xticklabels(axes[1].get_xticklabels(), rotation=30, ha='right', fontsize=9)
axes[1].set_title('Gia theo Danh muc')
axes[1].set_xlabel('')
axes[1].set_ylabel('Gia (USD)')

plt.suptitle('Phan tich Gia', fontsize=14, fontweight='bold')
plt.tight_layout()
plt.savefig('reports/figures/03_price_distribution.png', bbox_inches='tight', dpi=150)
plt.show()
print(f"Gia: min=${prices.min():.2f}, median=${prices.median():.2f}, mean=${prices.mean():.2f}, max=${prices.max():.2f}")

# 5.3 Top Brands & Categories
fig, axes = plt.subplots(1, 2, figsize=(16, 5))

top_brands = products['brand_name'].value_counts().head(12)
axes[0].barh(top_brands.index[::-1], top_brands.values[::-1], color='#7F77DD', alpha=0.85)
for i, v in enumerate(top_brands.values[::-1]):
    axes[0].text(v + 0.3, i, str(v), va='center', fontsize=9)
axes[0].set_title('Top 12 Thuong hieu (so san pham)')
axes[0].set_xlabel('So san pham')

cat_counts = products['primary_category'].value_counts()
axes[1].barh(cat_counts.index[::-1], cat_counts.values[::-1],
             color=PALETTE[:len(cat_counts)], alpha=0.85)
for i, v in enumerate(cat_counts.values[::-1]):
    axes[1].text(v + 0.3, i, str(v), va='center', fontsize=9)
axes[1].set_title('So san pham theo Danh muc')
axes[1].set_xlabel('So san pham')

plt.suptitle('Brands & Categories', fontsize=14, fontweight='bold')
plt.tight_layout()
plt.savefig('reports/figures/04_brands_categories.png', bbox_inches='tight', dpi=150)
plt.show()
print(f"Tong brands: {products['brand_name'].nunique()} | Cat L1: {products['primary_category'].nunique()} | Cat L2: {products['secondary_category'].nunique()}")

# 5.4 Rating trung binh theo Brand (top 15, >= 5 sp)
brand_stats = (products.groupby('brand_name')
               .agg(avg_rating=('rating','mean'), n_products=('product_id','count'))
               .query('n_products >= 5')
               .sort_values('avg_rating', ascending=False)
               .head(15))

fig, ax = plt.subplots(figsize=(11, 5))
bars = ax.bar(brand_stats.index, brand_stats['avg_rating'], color='#1D9E75', alpha=0.85, width=0.6)
ax.axhline(products['rating'].mean(), color='#D85A30', linestyle='--', linewidth=1.2,
           label=f"Overall mean: {products['rating'].mean():.2f}")
for bar, (_, row) in zip(bars, brand_stats.iterrows()):
    ax.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.01,
            f"{row['avg_rating']:.2f}", ha='center', fontsize=8)
ax.set_xticklabels(brand_stats.index, rotation=35, ha='right', fontsize=9)
ax.set_ylim(0, 5.5)
ax.set_title('Top 15 Brands co Rating cao nhat (>=5 sp)')
ax.set_ylabel('Rating trung binh')
ax.legend()
plt.tight_layout()
plt.savefig('reports/figures/05_brand_rating.png', bbox_inches='tight', dpi=150)
plt.show()

# 5.5 Skin Type (tu Reviews)
fig, axes = plt.subplots(1, 2, figsize=(14, 4))

skin_dist = reviews['skin_type'].value_counts().dropna()
axes[0].bar(skin_dist.index, skin_dist.values, color=PALETTE[:len(skin_dist)], alpha=0.85)
for x, y in zip(skin_dist.index, skin_dist.values):
    axes[0].text(x, y + 500, f'{y:,}\n({y/len(reviews)*100:.1f}%)', ha='center', fontsize=8)
axes[0].set_title('Phan bo Loai da trong Reviews')
axes[0].set_xlabel('Loai da')
axes[0].set_ylabel('So reviews')

skin_rating = (reviews.groupby('skin_type')['rating']
               .agg(['mean','count'])
               .query('count >= 100')
               .sort_values('mean', ascending=False)
               .reset_index())
bars = axes[1].bar(skin_rating['skin_type'], skin_rating['mean'],
                   color=PALETTE[:len(skin_rating)], alpha=0.85)
axes[1].axhline(reviews['rating'].mean(), color='gray', linestyle='--', linewidth=1,
                label=f"Overall mean: {reviews['rating'].mean():.2f}")
for bar, row in zip(bars, skin_rating.itertuples()):
    axes[1].text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.02,
                 f'{row.mean:.2f}', ha='center', fontsize=9)
axes[1].set_ylim(0, 5.5)
axes[1].set_title('Rating trung binh theo Loai da')
axes[1].set_xlabel('Loai da')
axes[1].legend()

plt.suptitle('Phan tich Skin Type (tu Reviews)', fontsize=14, fontweight='bold')
plt.tight_layout()
plt.savefig('reports/figures/06_skin_type.png', bbox_inches='tight', dpi=150)
plt.show()

# 6.1 Parse highlights
def parse_list_col(series):
    result = []
    for val in series.dropna():
        try:
            parsed = ast.literal_eval(val)
            if isinstance(parsed, list):
                result.extend(parsed)
        except:
            result.append(str(val))
    return result

all_highlights = parse_list_col(products['highlights'])
hl_counts = Counter(all_highlights).most_common(20)
hl_df = pd.DataFrame(hl_counts, columns=['Highlight', 'Count'])

fig, ax = plt.subplots(figsize=(10, 6))
colors = plt.cm.RdPu(np.linspace(0.3, 0.85, len(hl_df)))
ax.barh(hl_df['Highlight'][::-1], hl_df['Count'][::-1], color=colors[::-1], alpha=0.9)
for i, v in enumerate(hl_df['Count'][::-1]):
    ax.text(v + 1, i, str(v), va='center', fontsize=9)
ax.set_title('Top 20 Highlights pho bien nhat', fontsize=13, fontweight='bold')
ax.set_xlabel('So san pham')
plt.tight_layout()
plt.savefig('reports/figures/07_highlights.png', bbox_inches='tight', dpi=150)
plt.show()
print(f'Tong so highlights unique: {len(set(all_highlights))}')

# 6.2 Key Ingredients
KEY_INGREDIENTS = {
    'Hyaluronic Acid': 'Duong am sau',
    'Niacinamide':     'Trang da / Thu lo chan long',
    'Retinol':         'Chong lao hoa',
    'Vitamin C':       'Sang da / Chong oxy hoa',
    'Salicylic Acid':  'Tri mun (BHA)',
    'Glycolic Acid':   'Tay te bao chet (AHA)',
    'Ceramide':        'Phuc hoi hang rao da',
    'Glycerin':        'Duong am co ban',
    'Peptides':        'Cang da / Chong nhan',
    'Zinc':            'Kiem soat dau',
    'Squalane':        'Duong am nhe',
    'Panthenol':       'Lam diu / B5',
}

def count_ing(df_col, ingredient):
    return df_col.dropna().str.contains(ingredient, case=False, regex=False).sum()

ing_data = [(ing, func, count_ing(products['ingredients'], ing))
            for ing, func in KEY_INGREDIENTS.items()]
ing_df = pd.DataFrame(ing_data, columns=['Ingredient','Function','Count'])
ing_df = ing_df.sort_values('Count', ascending=True)

fig, ax = plt.subplots(figsize=(10, 6))
colors = plt.cm.RdPu(np.linspace(0.25, 0.9, len(ing_df)))
bars = ax.barh(ing_df['Ingredient'], ing_df['Count'], color=colors, alpha=0.9)
for bar, (_, row) in zip(bars, ing_df.iterrows()):
    ax.text(bar.get_width() + 1, bar.get_y() + bar.get_height()/2,
            f"{row['Count']} sp  |  {row['Function']}",
            va='center', fontsize=8.5, color='#333')
ax.set_xlim(0, ing_df['Count'].max() * 1.6)
ax.set_title('Tan suat Key Ingredients trong san pham', fontsize=13, fontweight='bold')
ax.set_xlabel('So san pham')
plt.tight_layout()
plt.savefig('reports/figures/08_ingredients.png', bbox_inches='tight', dpi=150)
plt.show()
print(ing_df[['Ingredient','Function','Count']].sort_values('Count',ascending=False).to_string(index=False))

# 6.3 Heatmap: Ingredient x Skin Type
rev_prod = reviews.merge(products[['product_id','ingredients']], on='product_id', how='left')
skin_types_list = [s for s in reviews['skin_type'].value_counts().head(6).index if pd.notna(s)]
ing_list = list(KEY_INGREDIENTS.keys())

matrix = []
for skin in skin_types_list:
    subset = rev_prod[rev_prod['skin_type'] == skin]
    row = [count_ing(subset['ingredients'], ing) / len(subset) * 100
           if len(subset) > 0 else 0 for ing in ing_list]
    matrix.append(row)

heatmap_df = pd.DataFrame(matrix, index=skin_types_list, columns=ing_list)

fig, ax = plt.subplots(figsize=(14, 4))
sns.heatmap(heatmap_df.round(1), annot=True, fmt='.0f', cmap='RdPu',
            linewidths=0.5, linecolor='white', ax=ax,
            cbar_kws={'label': '% reviews co sp chua thanh phan'})
ax.set_title('% Reviews: Loai da x Thanh phan san pham', fontsize=13, fontweight='bold')
ax.set_xticklabels(ax.get_xticklabels(), rotation=30, ha='right', fontsize=9)
ax.set_ylabel('Loai da')
plt.tight_layout()
plt.savefig('reports/figures/09_ingredient_skintype_heatmap.png', bbox_inches='tight', dpi=150)
plt.show()

def iqr_bounds(series, name):
    Q1, Q3 = series.quantile(0.25), series.quantile(0.75)
    IQR = Q3 - Q1
    lo, hi = Q1 - 1.5*IQR, Q3 + 1.5*IQR
    n_out = ((series < lo) | (series > hi)).sum()
    print(f'{name:20s}: Q1={Q1:.1f}, Q3={Q3:.1f}, IQR={IQR:.1f} -> [{lo:.1f}, {hi:.1f}] -> {n_out} outliers ({n_out/len(series)*100:.1f}%)')
    return lo, hi

print('='*80)
p_lo, p_hi = iqr_bounds(products['price_usd'].dropna(), 'price_usd')
r_lo, r_hi = iqr_bounds(products['rating'].dropna(),    'rating')
l_lo, l_hi = iqr_bounds(products['loves_count'].dropna(),'loves_count')

fig, axes = plt.subplots(1, 4, figsize=(16, 4))
cols   = ['price_usd','rating','loves_count','reviews']
titles = ['Gia (USD)','Rating','Loves count','Reviews count']
colors = ['#1D9E75','#7F77DD','#D85A30','#BA7517']
for ax, col, title, color in zip(axes, cols, titles, colors):
    ax.boxplot(products[col].dropna(), vert=True, patch_artist=True,
               boxprops=dict(facecolor=color, alpha=0.5),
               medianprops=dict(color='#222', linewidth=2),
               flierprops=dict(marker='o', color=color, markersize=3, alpha=0.5))
    ax.set_title(title)
    ax.set_xticks([])
plt.suptitle('Outlier Detection - Boxplots', fontsize=14, fontweight='bold')
plt.tight_layout()
plt.savefig('reports/figures/10_outliers.png', bbox_inches='tight', dpi=150)
plt.show()

num_cols = ['price_usd','rating','reviews','loves_count','limited_edition',
            'new','online_only','out_of_stock','sephora_exclusive']
num_cols = [c for c in num_cols if c in products.columns]
corr = products[num_cols].corr()

fig, ax = plt.subplots(figsize=(9, 7))
mask = np.triu(np.ones_like(corr, dtype=bool))
sns.heatmap(corr, annot=True, fmt='.2f', cmap='RdPu', mask=mask, ax=ax,
            vmin=-1, vmax=1, linewidths=0.5, linecolor='white', square=True,
            cbar_kws={'shrink': 0.8})
ax.set_title('Ma tran tuong quan - Products', fontsize=13, fontweight='bold')
plt.tight_layout()
plt.savefig('reports/figures/11_correlation.png', bbox_inches='tight', dpi=150)
plt.show()

# ══════════ CLEAN PRODUCTS ══════════
print(f'Truoc clean - Products: {products.shape}')
df_prod = products.copy()

# B1: Duplicate theo product_id
n_dup = df_prod.duplicated(subset='product_id').sum()
df_prod = df_prod.drop_duplicates(subset='product_id', keep='first')
print(f'B1 - Xoa duplicate product_id: -{n_dup} dong')

# B2: Null rating & reviews -> fill median theo primary_category
for col in ['rating', 'reviews']:
    n_null = df_prod[col].isna().sum()
    df_prod[col] = df_prod.groupby('primary_category')[col].transform(
        lambda x: x.fillna(x.median())
    )
    df_prod[col] = df_prod[col].fillna(df_prod[col].median())
    print(f'B2 - Fill null {col}: {n_null} gia tri')

# B3: ingredients, highlights, category null
n_ing = df_prod['ingredients'].isna().sum()
df_prod['ingredients']        = df_prod['ingredients'].fillna('Unknown')
df_prod['highlights']         = df_prod['highlights'].fillna('[]')
df_prod['secondary_category'] = df_prod['secondary_category'].fillna('Other')
df_prod['tertiary_category']  = df_prod['tertiary_category'].fillna('Other')
print(f'B3 - Fill null ingredients ({n_ing}), highlights, categories')

# B4: Chuan hoa string
for col in ['brand_name','product_name','primary_category','secondary_category']:
    df_prod[col] = df_prod[col].str.strip()
print('B4 - Chuan hoa string (strip)')

# B5: Loai gia <= 0
n_zero = (df_prod['price_usd'] <= 0).sum()
df_prod = df_prod[df_prod['price_usd'] > 0]
print(f'B5 - Loai gia <= 0: -{n_zero} dong')

# B6: Feature Engineering
df_prod['price_range'] = pd.cut(
    df_prod['price_usd'],
    bins=[0, 20, 50, 100, float('inf')],
    labels=['Budget (<$20)', 'Mid ($20-50)', 'Premium ($50-100)', 'Luxury (>$100)']
)
df_prod['rating_tier'] = pd.cut(
    df_prod['rating'],
    bins=[0, 3.0, 4.0, 4.5, 5.01],
    labels=['Low (<3)', 'Average (3-4)', 'Good (4-4.5)', 'Excellent (>4.5)']
)

def parse_ingredients(raw):
    if raw == 'Unknown' or pd.isna(raw):
        return ''
    try:
        lst = ast.literal_eval(raw)
        combined = ', '.join(lst) if isinstance(lst, list) else str(raw)
    except:
        combined = str(raw)
    items = [i.strip().lower() for i in combined.split(',') if len(i.strip()) > 2]
    return ', '.join(items)

def parse_highlights(raw):
    try:
        lst = ast.literal_eval(raw)
        return ', '.join(lst) if isinstance(lst, list) else ''
    except:
        return ''

df_prod['ingredients_clean'] = df_prod['ingredients'].apply(parse_ingredients)
df_prod['highlights_clean']  = df_prod['highlights'].apply(parse_highlights)
df_prod['is_on_sale']        = df_prod['sale_price_usd'].notna().astype(int)
print('B6 - Feature engineering: price_range, rating_tier, ingredients_clean, highlights_clean, is_on_sale')

print(f'\nSau clean - Products: {df_prod.shape}')

# ══════════ CLEAN REVIEWS ══════════
print(f'Truoc clean - Reviews: {reviews.shape}')
df_rev = reviews.copy()

# B1: Duplicate
n_dup_r = df_rev.duplicated().sum()
df_rev = df_rev.drop_duplicates()
print(f'B1 - Xoa duplicate: -{n_dup_r} dong')

# B2: Rating hop le [1,5]
n_inv = (~df_rev['rating'].between(1, 5)).sum()
df_rev = df_rev[df_rev['rating'].between(1, 5)]
print(f'B2 - Loai rating ngoai [1,5]: -{n_inv} dong')

# B3: Chi giu reviews co product_id ton tai
valid_pids = set(df_prod['product_id'])
n_before = len(df_rev)
df_rev = df_rev[df_rev['product_id'].isin(valid_pids)]
print(f'B3 - Loc product_id hop le: -{n_before - len(df_rev)} dong')

# B4: Fill null
df_rev['review_text']  = df_rev['review_text'].fillna('')
df_rev['review_title'] = df_rev['review_title'].fillna('')
for col in ['skin_type','skin_tone','hair_color','eye_color']:
    df_rev[col] = df_rev[col].fillna('unknown').str.strip().str.lower()
df_rev['is_recommended'] = df_rev['is_recommended'].fillna(0).astype(int)
print('B4 - Fill null text va categorical')

# B5: Chuan hoa kieu du lieu
df_rev['submission_time'] = pd.to_datetime(df_rev['submission_time'], errors='coerce')
df_rev['author_id']       = df_rev['author_id'].astype(str)
print('B5 - Chuan hoa: submission_time -> datetime, author_id -> str')

print(f'\nSau clean - Reviews: {df_rev.shape}')
print(f'  Unique users   : {df_rev["author_id"].nunique():,}')
print(f'  Unique products: {df_rev["product_id"].nunique():,}')
print(f'  Rating mean    : {df_rev["rating"].mean():.2f}')

print('='*65)
print('      BAO CAO KET QUA EDA & DATA CLEANING')
print('='*65)
print(f"""
PRODUCTS
  Raw    : {products.shape[0]:>6,} rows x {products.shape[1]} cols
  Cleaned: {df_prod.shape[0]:>6,} rows x {df_prod.shape[1]} cols
  Brands : {df_prod['brand_name'].nunique()}
  Cat L1 : {df_prod['primary_category'].nunique()}
  Gia    : min=${df_prod['price_usd'].min():.0f}, median=${df_prod['price_usd'].median():.0f}, max=${df_prod['price_usd'].max():.0f}
  Rating : mean={df_prod['rating'].mean():.2f}, std={df_prod['rating'].std():.2f}

REVIEWS
  Raw    : {reviews.shape[0]:>7,} rows x {reviews.shape[1]} cols
  Cleaned: {df_rev.shape[0]:>7,} rows x {df_rev.shape[1]} cols
  Users  : {df_rev['author_id'].nunique():>7,}
  Products covered: {df_rev['product_id'].nunique():,}
  Rating : mean={df_rev['rating'].mean():.2f}, recommend={df_rev['is_recommended'].mean()*100:.1f}%

FEATURES MOI:
  price_range, rating_tier, ingredients_clean, highlights_clean, is_on_sale
""")
print('='*65)

df_prod.to_csv('data/cleaned/products_cleaned.csv', index=False)
df_rev.to_csv('data/cleaned/reviews_cleaned.csv', index=False)

print('Da export:')
print(f'  data/cleaned/products_cleaned.csv  ({df_prod.shape[0]:,} rows, {df_prod.shape[1]} cols)')
print(f'  data/cleaned/reviews_cleaned.csv   ({df_rev.shape[0]:,} rows, {df_rev.shape[1]} cols)')
print('\nFigures: reports/figures/')
for f in sorted(glob.glob('reports/figures/*.png')):
    print(f'  {os.path.basename(f)}')
print('\nTiep theo: 02_recommendation_model.ipynb')
