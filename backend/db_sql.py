import os
from sqlalchemy import (
    create_engine, Column, String, Float, Integer, Text,
    DateTime, ForeignKey, Index, CheckConstraint
)
from sqlalchemy.orm import declarative_base, relationship, sessionmaker
from datetime import datetime, timezone
from dotenv import load_dotenv

env_path = os.path.join(os.path.dirname(__file__), ".env")
if os.path.exists(env_path):
    load_dotenv(env_path)
else:
    load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL")
if not DATABASE_URL:
    DATABASE_URL = "sqlite:///./beautyai_fallback.db"

engine = create_engine(DATABASE_URL, pool_pre_ping=True)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


# ─────────────────────────────────────────────────────────────
# users — Tài khoản người dùng
# ─────────────────────────────────────────────────────────────
class User(Base):
    __tablename__ = "users"

    id            = Column(String, primary_key=True)
    name          = Column(String(100), nullable=False)
    email         = Column(String(255), unique=True, nullable=False, index=True)
    password_hash = Column(String, nullable=False)
    role          = Column(String(20), default="user",
                           server_default="user")
    gender        = Column(String(20),  default="")
    skin_type     = Column(String(50),  default="")
    avatar_url    = Column(String(500), default="")
    created_at    = Column(DateTime, default=lambda: datetime.now(timezone.utc))

    # Relationships
    cart_items     = relationship("CartItem",     back_populates="user",
                                  cascade="all, delete-orphan")
    wishlist_items = relationship("WishlistItem", back_populates="user",
                                  cascade="all, delete-orphan")
    orders         = relationship("Order",        back_populates="user",
                                  cascade="all, delete-orphan")

    __table_args__ = (
        CheckConstraint("role IN ('user','admin')", name="ck_users_role"),
        Index("ix_users_email", "email"),
    )


# ─────────────────────────────────────────────────────────────
# cart_items — Giỏ hàng
# ─────────────────────────────────────────────────────────────
class CartItem(Base):
    __tablename__ = "cart_items"

    id         = Column(Integer, primary_key=True, autoincrement=True)
    user_id    = Column(String, ForeignKey("users.id", ondelete="CASCADE"),
                        nullable=False)
    product_id = Column(String(100), nullable=False)   # ref tới RAM/CSV
    quantity   = Column(Integer, default=1)

    user = relationship("User", back_populates="cart_items")

    __table_args__ = (
        Index("ix_cart_user_id",    "user_id"),
        Index("ix_cart_product_id", "product_id"),
        CheckConstraint("quantity > 0", name="ck_cart_qty_positive"),
    )


# ─────────────────────────────────────────────────────────────
# wishlist_items — Danh sách yêu thích
# ─────────────────────────────────────────────────────────────
class WishlistItem(Base):
    __tablename__ = "wishlist_items"

    id         = Column(Integer, primary_key=True, autoincrement=True)
    user_id    = Column(String, ForeignKey("users.id", ondelete="CASCADE"),
                        nullable=False)
    product_id = Column(String(100), nullable=False)   # ref tới RAM/CSV

    user = relationship("User", back_populates="wishlist_items")

    __table_args__ = (
        Index("ix_wishlist_user_id",    "user_id"),
        Index("ix_wishlist_product_id", "product_id"),
    )


# ─────────────────────────────────────────────────────────────
# orders — Đơn hàng
# ─────────────────────────────────────────────────────────────
class Order(Base):
    __tablename__ = "orders"

    order_id   = Column(String, primary_key=True)
    user_id    = Column(String, ForeignKey("users.id", ondelete="SET NULL"),
                        nullable=True)
    items_json = Column(Text, nullable=False)   # JSON: [{product_id, name, qty, price}]
    total      = Column(Float, nullable=False)
    status     = Column(String(30), default="confirmed")
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))

    user = relationship("User", back_populates="orders")

    __table_args__ = (
        Index("ix_orders_user_id",   "user_id"),
        Index("ix_orders_created_at","created_at"),
        CheckConstraint("total >= 0", name="ck_orders_total_nonneg"),
        CheckConstraint(
            "status IN ('pending','confirmed','shipped','delivered','cancelled')",
            name="ck_orders_status"
        ),
    )


# ─────────────────────────────────────────────────────────────
# Helpers
# ─────────────────────────────────────────────────────────────
def init_db():
    """Tạo tất cả bảng nếu chưa tồn tại (idempotent)."""
    Base.metadata.create_all(bind=engine)


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
