"""
Database layer — Kết nối PostgreSQL (Supabase) + local fallback
"""
import os
import json
import pandas as pd
from typing import Dict, List, Optional, Any
import logging

# Import db connection và models
from db_sql import engine, SessionLocal, User, CartItem, WishlistItem, Order

logger = logging.getLogger(__name__)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.abspath(os.path.join(BASE_DIR, "..", "data", "cleaned"))
PROCESSED_DIR = os.path.abspath(os.path.join(BASE_DIR, "..", "data", "processed"))
DB_FILE = os.path.join(BASE_DIR, "db.json")

DEFAULT_USD_VND_RATE = 25400.0

# ─────────────────────────────────────────────
# In-memory + JSON persistence store (Legacy & fallback)
# ─────────────────────────────────────────────
class JsonStore:
    def __init__(self, path: str):
        self.path = path
        self._data: Dict = {}
        self._load()

    def _load(self):
        if os.path.exists(self.path):
            try:
                with open(self.path, "r", encoding="utf-8") as f:
                    self._data = json.load(f)
            except Exception as e:
                logger.error(f"Error loading db.json: {e}")
                self._data = {"users": {}, "carts": {}, "wishlists": {}, "orders": {}, "reviews_extra": {}, "contacts": []}
        else:
            self._data = {"users": {}, "carts": {}, "wishlists": {}, "orders": {}, "reviews_extra": {}, "contacts": []}

    def save(self):
        try:
            with open(self.path, "w", encoding="utf-8") as f:
                json.dump(self._data, f, ensure_ascii=False, indent=2, default=str)
        except Exception as e:
            logger.error(f"Error saving db.json: {e}")

    def get(self, collection: str) -> Dict:
        return self._data.get(collection, {})

    def set(self, collection: str, data: Dict):
        self._data[collection] = data
        self.save()

    def update_item(self, collection: str, key: str, value: Any):
        if collection not in self._data:
            self._data[collection] = {}
        self._data[collection][key] = value
        self.save()

    def delete_item(self, collection: str, key: str):
        if collection in self._data and key in self._data[collection]:
            del self._data[collection][key]
            self.save()


# Singleton store for legacy contacts and fallback data
_store = JsonStore(DB_FILE)


# ─────────────────────────────────────────────
# Products & Reviews DataFrames (Cached)
# ─────────────────────────────────────────────
_products_df: Optional[pd.DataFrame] = None
_reviews_df: Optional[pd.DataFrame] = None


def get_products_df() -> pd.DataFrame:
    global _products_df
    if _products_df is None:
        # Ưu tiên nạp từ Tầng 3 (data/processed/products_ready.csv), fallback về Tầng 2 (data/cleaned/products_cleaned.csv)
        ready_path = os.path.join(PROCESSED_DIR, "products_ready.csv")
        clean_path = os.path.join(DATA_DIR, "products_cleaned.csv")
        path = ready_path if os.path.exists(ready_path) else clean_path
        if os.path.exists(path):
            _products_df = pd.read_csv(path, low_memory=False)
            for col in ["ingredients", "highlights"]:
                if col not in _products_df.columns:
                    _products_df[col] = ""
            _products_df = _products_df.fillna("")
            logger.info(f"Products loaded from CSV ({os.path.basename(path)}): {len(_products_df)}")
        else:
            logger.error(f"Products CSV not found at {ready_path} or {clean_path}")
            _products_df = pd.DataFrame()
    return _products_df


def get_reviews_df() -> pd.DataFrame:
    global _reviews_df
    if _reviews_df is None:
        # Ưu tiên nạp từ Tầng 3 (data/processed/reviews_user_2plus.csv), fallback về Tầng 2 (data/cleaned/reviews_cleaned.csv)
        ready_rev_path = os.path.join(PROCESSED_DIR, "reviews_user_2plus.csv")
        clean_rev_path = os.path.join(DATA_DIR, "reviews_cleaned.csv")
        path = ready_rev_path if os.path.exists(ready_rev_path) else clean_rev_path
        if os.path.exists(path):
            _reviews_df = pd.read_csv(path, low_memory=False).fillna("")
            logger.info(f"Reviews loaded from CSV ({os.path.basename(path)}): {len(_reviews_df)}")
        else:
            logger.error(f"Reviews CSV not found at {ready_rev_path} or {clean_rev_path}")
            _reviews_df = pd.DataFrame()
    return _reviews_df


# ─────────────────────────────────────────────
# Currency & App Settings (Dual Currency VND / USD)
# ─────────────────────────────────────────────
def get_app_settings() -> Dict[str, Any]:
    settings = _store.get("settings")
    if not settings or not isinstance(settings, dict):
        settings = {
            "usd_vnd_rate": DEFAULT_USD_VND_RATE,
            "default_currency": "VND",
            "supported_currencies": ["VND", "USD"],
        }
    if "usd_vnd_rate" not in settings:
        settings["usd_vnd_rate"] = DEFAULT_USD_VND_RATE
    return settings


def update_app_settings(updates: Dict[str, Any]) -> Dict[str, Any]:
    settings = get_app_settings()
    settings.update(updates)
    _store.set("settings", settings)
    return settings


def convert_usd_to_vnd(price_usd: float, rate: Optional[float] = None) -> int:
    r = float(rate if rate is not None else get_app_settings().get("usd_vnd_rate", DEFAULT_USD_VND_RATE))
    raw_vnd = float(price_usd or 0) * r
    return int(round(raw_vnd, -3))


ACTIVE_INGREDIENT_PATTERNS = {
    "niacinamide": r"niacinamide",
    "bha": r"salicylic acid|betaine salicylate|willow bark",
    "salicylic acid": r"salicylic acid|betaine salicylate",
    "aha": r"glycolic acid|lactic acid|mandelic acid",
    "glycolic acid": r"glycolic acid",
    "retinol": r"retinol|retinal|retinyl|bakuchiol",
    "hyaluronic acid": r"hyaluronic acid|sodium hyaluronate|hydrolyzed hyaluronic",
    "ha": r"hyaluronic acid|sodium hyaluronate|hydrolyzed hyaluronic",
    "vitamin c": r"ascorbic acid|ascorbyl|vitamin c|tetrahexyldecyl ascorbate",
    "centella": r"centella asiatica|madecassoside|asiaticoside|cica",
    "centella asiatica": r"centella asiatica|madecassoside|asiaticoside",
    "ceramide": r"ceramide",
    "peptide": r"peptide|palmitoyl|copper tripeptide|acetyl hexapeptide",
}


# ─────────────────────────────────────────────
# Product search and helper functions
# ─────────────────────────────────────────────
def search_products(
    query: str = "",
    category: str = "",
    brand: str = "",
    min_price: float = 0,
    max_price: float = 99999,
    min_rating: float = 0,
    skin_type: str = "",
    sort_by: str = "rating",
    page: int = 1,
    per_page: int = 20,
    highlights_filter: str = "",
    free_from: str = "",
    active_ingredients: str = "",
) -> Dict:
    df = get_products_df().copy()
    if df.empty:
        return {"total": 0, "page": page, "per_page": per_page, "total_pages": 0, "products": []}

    # Filter by search query
    if query:
        q = query.lower()
        mask = (
            df["product_name"].str.lower().str.contains(q, na=False, regex=False) |
            df["brand_name"].str.lower().str.contains(q, na=False, regex=False) |
            df["primary_category"].str.lower().str.contains(q, na=False, regex=False) |
            df["ingredients"].str.lower().str.contains(q, na=False, regex=False)
        )
        df = df[mask]

    if category:
        df = df[df["primary_category"].str.lower() == category.lower()]

    if brand:
        df = df[df["brand_name"].str.lower().str.contains(brand.lower(), na=False, regex=False)]

    if skin_type:
        st = skin_type.lower().strip()
        df = df[df["highlights"].str.lower().str.contains(st, na=False, regex=False)]

    # FR-04.1: Smart Filter — Certifications / Highlights (Vegan, Cruelty-Free, Clean at Sephora)
    if highlights_filter:
        certs = [c.strip().lower() for c in highlights_filter.split(",") if c.strip()]
        for cert in certs:
            df = df[df["highlights"].str.lower().str.contains(cert, na=False, regex=False)]

    # FR-04.2: Smart Filter — Free-From Exclusions (Fragrance-Free, Paraben-Free, Alcohol-Free, Sulfate-Free)
    if free_from:
        exclusions = [e.strip().lower() for e in free_from.split(",") if e.strip()]
        hl_lower = df["highlights"].str.lower()
        ing_lower = df["ingredients"].str.lower()
        has_ing = ing_lower.str.len() > 5
        for exc in exclusions:
            if exc in ("fragrance_free", "fragrance", "without fragrance"):
                cond = hl_lower.str.contains("without fragrance|fragrance free", na=False, regex=True) | (
                    has_ing & ~ing_lower.str.contains("fragrance|parfum", na=False, regex=True)
                )
                df = df[cond]
            elif exc in ("paraben_free", "parabens", "without parabens"):
                cond = hl_lower.str.contains("without parabens|paraben free", na=False, regex=True) | (
                    has_ing & ~ing_lower.str.contains("paraben", na=False, regex=False)
                )
                df = df[cond]
            elif exc in ("alcohol_free", "alcohol", "alcohol free"):
                cond = hl_lower.str.contains("alcohol free|without alcohol", na=False, regex=True) | (
                    has_ing & ~ing_lower.str.contains("alcohol denat|sd alcohol|isopropyl alcohol", na=False, regex=True)
                )
                df = df[cond]
            elif exc in ("sulfate_free", "sulfates", "without sulfates"):
                cond = hl_lower.str.contains("without sulfates|sulfate free|sls & sles free", na=False, regex=True) | (
                    has_ing & ~ing_lower.str.contains("sodium lauryl sulfate|sodium laureth sulfate", na=False, regex=True)
                )
                df = df[cond]
            elif exc in ("silicone_free", "silicones", "without silicones"):
                cond = hl_lower.str.contains("without silicones|silicone free", na=False, regex=True) | (
                    has_ing & ~ing_lower.str.contains("dimethicone|cyclopentasiloxane|cyclohexasiloxane", na=False, regex=True)
                )
                df = df[cond]
            hl_lower = df["highlights"].str.lower()
            ing_lower = df["ingredients"].str.lower()
            has_ing = ing_lower.str.len() > 5

    # FR-04.3: Smart Filter — Active Ingredients (Niacinamide, BHA, AHA, Retinol, HA, Vitamin C, Centella...)
    if active_ingredients:
        actives = [a.strip().lower() for a in active_ingredients.split(",") if a.strip()]
        for act in actives:
            pattern = ACTIVE_INGREDIENT_PATTERNS.get(act, act)
            cond = (
                df["ingredients"].str.lower().str.contains(pattern, na=False, regex=True) |
                df["highlights"].str.lower().str.contains(pattern, na=False, regex=True)
            )
            df = df[cond]

    df["price_usd"] = pd.to_numeric(df["price_usd"], errors="coerce").fillna(0)
    df = df[(df["price_usd"] >= min_price) & (df["price_usd"] <= max_price)]

    df["rating"] = pd.to_numeric(df["rating"], errors="coerce").fillna(0)
    df = df[df["rating"] >= min_rating]

    # Sort
    sort_map = {
        "rating": "rating",
        "price_asc": "price_usd",
        "price_desc": "price_usd",
        "loves": "loves_count",
        "reviews": "reviews",
    }
    if sort_by in sort_map:
        asc = sort_by == "price_asc"
        col = sort_map[sort_by]
        if col in df.columns:
            df = df.sort_values(col, ascending=asc)

    total = len(df)
    start = (page - 1) * per_page
    end = start + per_page
    page_df = df.iloc[start:end].copy()

    rate = float(get_app_settings().get("usd_vnd_rate", DEFAULT_USD_VND_RATE))
    if not page_df.empty and "price_usd" in page_df.columns:
        page_df["price_vnd"] = (page_df["price_usd"] * rate).round(-3).astype(int)

    return {
        "total": total,
        "page": page,
        "per_page": per_page,
        "total_pages": (total + per_page - 1) // per_page,
        "exchange_rate": rate,
        "products": page_df.to_dict(orient="records"),
    }


def get_product_by_id(product_id) -> Optional[Dict]:
    df = get_products_df()
    if df.empty:
        return None
    # Try as-is first
    rows = df[df["product_id"] == product_id]
    if rows.empty:
        # Try numeric conversion
        try:
            pid_int = int(product_id)
            rows = df[df["product_id"] == pid_int]
        except (ValueError, TypeError):
            pass
    if rows.empty:
        # Try string conversion
        rows = df[df["product_id"].astype(str) == str(product_id)]
    if rows.empty:
        return None
    prod = rows.iloc[0].to_dict()
    prod["price_vnd"] = convert_usd_to_vnd(prod.get("price_usd", 0))
    return prod


def get_categories() -> List[str]:
    df = get_products_df()
    if df.empty:
        return []
    return sorted(df["primary_category"].dropna().unique().tolist())


def get_brands() -> List[str]:
    df = get_products_df()
    if df.empty:
        return []
    return sorted(df["brand_name"].dropna().unique().tolist())


# ─────────────────────────────────────────────
# Reviews
# ─────────────────────────────────────────────
def get_reviews_for_product(product_id, page: int = 1, per_page: int = 10) -> Dict:
    from sqlalchemy import text
    offset = (page - 1) * per_page
    
    try:
        with engine.connect() as conn:
            total = conn.execute(
                text("SELECT COUNT(*) FROM reviews WHERE product_id = :product_id"),
                {"product_id": str(product_id)}
            ).scalar()
            
            result = conn.execute(
                text(
                    """
                    SELECT author_id, rating, review_title, review_text, skin_type, is_recommended, submission_time
                    FROM reviews 
                    WHERE product_id = :product_id 
                    ORDER BY id DESC
                    LIMIT :limit OFFSET :offset
                    """
                ),
                {"product_id": str(product_id), "limit": per_page, "offset": offset}
            )
            
            reviews = []
            for row in result:
                m = row._mapping
                reviews.append({
                    "product_id": product_id,
                    "author_id": m.get("author_id"),
                    "rating": m.get("rating"),
                    "review_title": m.get("review_title") or "",
                    "review_text": m.get("review_text") or "",
                    "skin_type": m.get("skin_type") or "",
                    "is_recommended": int(m.get("is_recommended") or 1),
                    "submission_time": str(m.get("submission_time")) if m.get("submission_time") else ""
                })
        return {
            "reviews": reviews,
            "total": total,
            "page": page,
            "per_page": per_page
        }
    except Exception as e:
        logger.error(f"Error getting reviews from SQL: {e}")
        # Fallback to local dataframe
        df = get_reviews_df()
        if df.empty:
            return {"reviews": [], "total": 0}
        product_reviews = df[df["product_id"].astype(str) == str(product_id)].copy()
        extra = _store.get("reviews_extra")
        extra_list = extra.get(str(product_id), [])

        total = len(product_reviews)
        start = (page - 1) * per_page
        end = start + per_page
        page_revs = product_reviews.iloc[start:end].to_dict(orient="records")

        return {
            "reviews": extra_list + page_revs,
            "total": total + len(extra_list),
            "page": page,
            "per_page": per_page,
        }


def add_review(product_id: str, review_data: Dict) -> Dict:
    from sqlalchemy import text
    global _reviews_df
    _reviews_df = None  # Invalidate reviews cache
    
    try:
        with engine.connect() as conn:
            conn.execute(
                text(
                    """
                    INSERT INTO reviews (
                        product_id, author_id, rating, review_title, review_text, skin_type, is_recommended, submission_time
                    ) VALUES (
                        :product_id, :author_id, :rating, :review_title, :review_text, :skin_type, :is_recommended, :submission_time
                    )
                    """
                ),
                {
                    "product_id": str(product_id),
                    "author_id": review_data.get("author_name") or review_data.get("author_id") or "Anonymous",
                    "rating": float(review_data.get("rating", 5)),
                    "review_title": review_data.get("review_title", ""),
                    "review_text": review_data.get("review_text", ""),
                    "skin_type": review_data.get("skin_type", ""),
                    "is_recommended": int(review_data.get("is_recommended", 1)),
                    "submission_time": review_data.get("submission_time")
                }
            )
            conn.commit()
    except Exception as e:
        logger.error(f"Error adding review to SQL: {e}")
        # Fallback to json store
        extra = _store.get("reviews_extra")
        if product_id not in extra:
            extra[product_id] = []
        review_data["product_id"] = product_id
        extra[product_id].insert(0, review_data)
        _store.set("reviews_extra", extra)
    return review_data


# ─────────────────────────────────────────────
# Users
# ─────────────────────────────────────────────
def get_user(user_id: str) -> Optional[Dict]:
    try:
        db = SessionLocal()
        user = db.query(User).filter(User.id == user_id).first()
        if not user:
            db.close()
            return None
        res = {
            "user_id": user.id,
            "id": user.id,
            "name": user.name,
            "email": user.email,
            "password_hash": user.password_hash,
            "role": user.role,
            "gender": user.gender,
            "skin_type": user.skin_type,
            "avatar_url": user.avatar_url,
            "created_at": user.created_at.isoformat() if user.created_at else None
        }
        db.close()
        return res
    except Exception as e:
        logger.error(f"Error getting user from SQL: {e}")
        return _store.get("users").get(user_id)


def get_user_by_email(email: str) -> Optional[Dict]:
    try:
        db = SessionLocal()
        user = db.query(User).filter(User.email == email).first()
        if not user:
            db.close()
            return None
        res = {
            "user_id": user.id,
            "id": user.id,
            "name": user.name,
            "email": user.email,
            "password_hash": user.password_hash,
            "role": user.role,
            "gender": user.gender,
            "skin_type": user.skin_type,
            "avatar_url": user.avatar_url,
            "created_at": user.created_at.isoformat() if user.created_at else None
        }
        db.close()
        return res
    except Exception as e:
        logger.error(f"Error getting user by email from SQL: {e}")
        users = _store.get("users")
        for uid, udata in users.items():
            if udata.get("email") == email:
                return udata
        return None


def create_user(user_id: str, user_data: Dict):
    try:
        db = SessionLocal()
        user = User(
            id=user_id,
            name=user_data.get("name"),
            email=user_data.get("email"),
            password_hash=user_data.get("password_hash"),
            role=user_data.get("role", "user"),
            gender=user_data.get("gender", ""),
            skin_type=user_data.get("skin_type", ""),
            avatar_url=user_data.get("avatar_url", "")
        )
        db.add(user)
        db.commit()
        db.close()
    except Exception as e:
        logger.error(f"Error creating user in SQL: {e}")
        _store.update_item("users", user_id, user_data)


def update_user(user_id: str, updates: Dict):
    try:
        db = SessionLocal()
        user = db.query(User).filter(User.id == user_id).first()
        if user:
            if "user_id" in updates and "id" not in updates:
                updates["id"] = updates["user_id"]
            for k, v in updates.items():
                field = "id" if k == "user_id" else k
                if hasattr(user, field):
                    setattr(user, field, v)
            db.commit()
        db.close()
    except Exception as e:
        logger.error(f"Error updating user in SQL: {e}")
        users = _store.get("users")
        if user_id in users:
            users[user_id].update(updates)
            _store.set("users", users)


# ─────────────────────────────────────────────
# Cart
# ─────────────────────────────────────────────
def get_cart(user_id: str) -> List[Dict]:
    try:
        db = SessionLocal()
        items = db.query(CartItem).filter(CartItem.user_id == user_id).all()
        res = [{"product_id": item.product_id, "quantity": item.quantity} for item in items]
        db.close()
        return res
    except Exception as e:
        logger.error(f"Error getting cart from SQL: {e}")
        return _store.get("carts").get(user_id, [])


def update_cart(user_id: str, cart: List[Dict]):
    try:
        db = SessionLocal()
        db.query(CartItem).filter(CartItem.user_id == user_id).delete()
        for item in cart:
            cart_item = CartItem(
                user_id=user_id,
                product_id=str(item.get("product_id")),
                quantity=item.get("quantity", 1)
            )
            db.add(cart_item)
        db.commit()
        db.close()
    except Exception as e:
        logger.error(f"Error updating cart in SQL: {e}")
        carts = _store.get("carts")
        carts[user_id] = cart
        _store.set("carts", carts)


# ─────────────────────────────────────────────
# Wishlist
# ─────────────────────────────────────────────
def get_wishlist(user_id: str) -> List[str]:
    try:
        db = SessionLocal()
        items = db.query(WishlistItem).filter(WishlistItem.user_id == user_id).all()
        res = [item.product_id for item in items]
        db.close()
        return res
    except Exception as e:
        logger.error(f"Error getting wishlist from SQL: {e}")
        return _store.get("wishlists").get(user_id, [])


def toggle_wishlist(user_id: str, product_id: str) -> bool:
    try:
        db = SessionLocal()
        existing = db.query(WishlistItem).filter(
            WishlistItem.user_id == user_id,
            WishlistItem.product_id == str(product_id)
        ).first()
        if existing:
            db.delete(existing)
            added = False
        else:
            new_item = WishlistItem(user_id=user_id, product_id=str(product_id))
            db.add(new_item)
            added = True
        db.commit()
        db.close()
        return added
    except Exception as e:
        logger.error(f"Error toggling wishlist in SQL: {e}")
        wishlists = _store.get("wishlists")
        wl = wishlists.get(user_id, [])
        if product_id in wl:
            wl.remove(product_id)
            added = False
        else:
            wl.append(product_id)
            added = True
        wishlists[user_id] = wl
        _store.set("wishlists", wishlists)
        return added


# ─────────────────────────────────────────────
# Orders
# ─────────────────────────────────────────────
def create_order(user_id: str, order_data: Dict) -> str:
    import uuid
    from datetime import datetime, timezone
    order_id = str(uuid.uuid4())[:8].upper()
    rate = float(order_data.get("exchange_rate") or get_app_settings().get("usd_vnd_rate", DEFAULT_USD_VND_RATE))
    currency = order_data.get("currency", "VND")
    total_usd = float(order_data.get("total_usd") if order_data.get("total_usd") is not None else order_data.get("total", 0))
    total_vnd = int(round(total_usd * rate, -3))

    order_data["currency"] = currency
    order_data["exchange_rate"] = rate
    order_data["total_usd"] = round(total_usd, 2)
    order_data["total_vnd"] = total_vnd
    order_data["total"] = round(total_usd, 2)

    try:
        db = SessionLocal()
        order = Order(
            order_id=order_id,
            user_id=user_id,
            items_json=json.dumps(order_data.get("items", [])),
            total=round(total_usd, 2),
            status="confirmed",
            created_at=datetime.now(timezone.utc)
        )
        db.add(order)
        db.commit()
        db.close()
        # Lưu kèm snapshot tỷ giá vào local store để truy xuất đầy đủ
        meta = _store.get("orders_meta")
        meta[order_id] = {
            "currency": currency,
            "exchange_rate": rate,
            "total_usd": round(total_usd, 2),
            "total_vnd": total_vnd,
        }
        _store.set("orders_meta", meta)
        return order_id
    except Exception as e:
        logger.error(f"Error creating order in SQL: {e}")
        orders = _store.get("orders")
        if user_id not in orders:
            orders[user_id] = []
        order_data["order_id"] = order_id
        order_data["created_at"] = datetime.now().isoformat()
        order_data["status"] = "confirmed"
        orders[user_id].insert(0, order_data)
        _store.set("orders", orders)
        return order_id


def get_orders(user_id: str) -> List[Dict]:
    meta = _store.get("orders_meta")
    default_rate = float(get_app_settings().get("usd_vnd_rate", DEFAULT_USD_VND_RATE))
    try:
        db = SessionLocal()
        orders = db.query(Order).filter(Order.user_id == user_id).order_by(Order.created_at.desc()).all()
        res = []
        for o in orders:
            om = meta.get(o.order_id, {})
            rate = float(om.get("exchange_rate", default_rate))
            total_usd = float(o.total or 0)
            total_vnd = int(om.get("total_vnd") or round(total_usd * rate, -3))
            res.append({
                "order_id": o.order_id,
                "user_id": o.user_id,
                "items": json.loads(o.items_json),
                "total": total_usd,
                "total_usd": total_usd,
                "total_vnd": total_vnd,
                "currency": om.get("currency", "VND"),
                "exchange_rate": rate,
                "status": o.status,
                "created_at": o.created_at.isoformat() if o.created_at else None
            })
        db.close()
        return res
    except Exception as e:
        logger.error(f"Error getting orders from SQL: {e}")
        raw_orders = _store.get("orders").get(user_id, [])
        for ro in raw_orders:
            rate = float(ro.get("exchange_rate", default_rate))
            t_usd = float(ro.get("total_usd") if ro.get("total_usd") is not None else ro.get("total", 0))
            ro.setdefault("total_usd", t_usd)
            ro.setdefault("total_vnd", int(round(t_usd * rate, -3)))
            ro.setdefault("exchange_rate", rate)
            ro.setdefault("currency", "VND")
        return raw_orders
