import os
import json
import pandas as pd
from sqlalchemy import text
from db_sql import init_db, engine, SessionLocal, User, CartItem, WishlistItem, Order

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, "data")
DB_JSON_PATH = os.path.join(BASE_DIR, "db.json")

def migrate():
    print("Bắt đầu quá trình Migration lên Supabase...")
    
    # 1. Khởi tạo các bảng đã định nghĩa trong SQLAlchemy
    print("1. Đang tạo các bảng...")
    init_db()
    
    db = SessionLocal()
    
    # 2. Đọc db.json và import Users, Carts, Wishlists, Orders
    print("2. Đang import dữ liệu từ db.json...")
    if os.path.exists(DB_JSON_PATH):
        with open(DB_JSON_PATH, "r", encoding="utf-8") as f:
            data = json.load(f)
            
            # Import Users
            users_data = data.get("users", {})
            for uid, udata in users_data.items():
                if not db.query(User).filter(User.id == uid).first():
                    user = User(
                        id=uid,
                        name=udata.get("name"),
                        email=udata.get("email"),
                        password_hash=udata.get("password_hash"),
                        role=udata.get("role", "user"),
                        gender=udata.get("gender", ""),
                        skin_type=udata.get("skin_type", ""),
                        avatar_url=udata.get("avatar_url", "")
                    )
                    db.add(user)
            
            # Import Carts
            carts_data = data.get("carts", {})
            for uid, items in carts_data.items():
                # Xóa cart cũ để tránh trùng lặp nếu chạy lại
                db.query(CartItem).filter(CartItem.user_id == uid).delete()
                for item in items:
                    cart_item = CartItem(
                        user_id=uid,
                        product_id=str(item.get("product_id")),
                        quantity=item.get("quantity", 1)
                    )
                    db.add(cart_item)
                    
            # Import Wishlists
            wishlists_data = data.get("wishlists", {})
            for uid, pids in wishlists_data.items():
                db.query(WishlistItem).filter(WishlistItem.user_id == uid).delete()
                for pid in pids:
                    wl_item = WishlistItem(
                        user_id=uid,
                        product_id=str(pid)
                    )
                    db.add(wl_item)
                    
            # Import Orders
            orders_data = data.get("orders", {})
            for uid, order_list in orders_data.items():
                for odata in order_list:
                    oid = odata.get("order_id")
                    if not db.query(Order).filter(Order.order_id == oid).first():
                        order = Order(
                            order_id=oid,
                            user_id=uid,
                            items_json=json.dumps(odata.get("items", [])),
                            total=float(odata.get("total", 0)),
                            status=odata.get("status", "confirmed")
                        )
                        db.add(order)
            
            db.commit()
            print("Xong db.json")
    
    db.close()
    
    # 3. Import Products từ CSV
    products_csv = os.path.join(DATA_DIR, "products_cleaned.csv")
    if os.path.exists(products_csv):
        print(f"3. Đang import {products_csv} (có thể mất chút thời gian)...")
        df_prod = pd.read_csv(products_csv, low_memory=False)
        # Bỏ đi các cột không cần thiết nếu muốn, nhưng ở đây đẩy toàn bộ lên
        df_prod.to_sql("products", engine, if_exists="replace", index=False, chunksize=1000)
        
        # Thêm Primary Key
        with engine.connect() as conn:
            try:
                conn.execute(text("ALTER TABLE products ADD PRIMARY KEY (product_id);"))
                conn.commit()
            except Exception as e:
                print("Lưu ý:", e)
        print("Xong Products")

    # 4. Import Reviews từ CSV (giới hạn 50,000 dòng để tránh nặng DB free)
    reviews_csv = os.path.join(DATA_DIR, "reviews_cleaned.csv")
    if os.path.exists(reviews_csv):
        print(f"4. Đang import {reviews_csv} (giới hạn 50,000 dòng)...")
        try:
            df_rev = pd.read_csv(reviews_csv, nrows=50000, low_memory=False)
            df_rev.to_sql("reviews", engine, if_exists="replace", index=False, chunksize=1000)
            
            with engine.connect() as conn:
                try:
                    conn.execute(text("ALTER TABLE reviews ADD PRIMARY KEY (id);"))
                except:
                    # Cột id có thể không có sẵn trong CSV, hoặc đã có tên khác.
                    pass
                # Thêm index cho product_id để query nhanh
                try:
                    conn.execute(text("CREATE INDEX idx_reviews_product_id ON reviews (product_id);"))
                    conn.commit()
                except Exception as e:
                    print("Lưu ý:", e)
            print("Xong Reviews")
        except Exception as e:
            print(f"Lỗi khi import reviews: {e}")

    print("MIGRATION HOÀN TẤT THÀNH CÔNG!")

if __name__ == "__main__":
    migrate()
