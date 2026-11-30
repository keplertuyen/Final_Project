#!/usr/bin/env python3
"""
scripts/export_frontend_beautyai.py
Generates a complete, beautiful, standalone HTML/CSS/JS export of all BeautyAI frontend pages
into the folder 'frontend_beautyai/'.

All pages can be opened directly in any browser (file:///... or via localhost) with working
cross-page navigation, currency toggling (USD/VND), cart drawer, auth modal, and interactive widgets.
"""

import os
import json
import re
import pandas as pd

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUTPUT_DIR = os.path.join(PROJECT_ROOT, "frontend_beautyai")
CSS_DIR = os.path.join(OUTPUT_DIR, "css")
JS_DIR = os.path.join(OUTPUT_DIR, "js")
ASSETS_DIR = os.path.join(OUTPUT_DIR, "assets")

os.makedirs(CSS_DIR, exist_ok=True)
os.makedirs(JS_DIR, exist_ok=True)
os.makedirs(ASSETS_DIR, exist_ok=True)

# ── 1. COMBINE AND ENRICH CSS ──────────────────────────────────────────────────
print("[1/4] Generating combined and enriched CSS...")

css_sources = [
    'frontend/src/index.css',
    'frontend/src/components/Navbar.css',
    'frontend/src/components/Footer.css',
    'frontend/src/components/CartDrawer.css',
    'frontend/src/components/AuthModal.css',
    'frontend/src/pages/Home.css',
    'frontend/src/pages/Products.css',
    'frontend/src/pages/ProductDetail.css',
    'frontend/src/pages/SkinQuiz.css',
    'frontend/src/pages/IngredientAnalyzer.css',
    'frontend/src/pages/Profile.css',
    'frontend/src/pages/ExpertConsult.css',
    'frontend/src/pages/SupportCenter.css',
    'frontend/src/pages/AdminDashboard.css'
]

combined_css = []
for rel_path in css_sources:
    full_path = os.path.join(PROJECT_ROOT, rel_path)
    if os.path.exists(full_path):
        with open(full_path, "r", encoding="utf-8") as f:
            combined_css.append(f"/* ═══ Source: {rel_path} ═══ */\n" + f.read())

# Additional standalone utilities for pure HTML/JS operation
extra_css = """
/* ═══ STANDALONE EXPORT ADDITIONS & OVERRIDES ═══ */
body {
  margin: 0;
  padding: 0;
  font-family: 'DM Sans', -apple-system, BlinkMacSystemFont, sans-serif;
  background-color: var(--bg-primary, #FAF7F2);
  color: var(--text-primary, #1E1712);
  overflow-x: hidden;
}

.main-content {
  padding-top: 80px;
  min-height: calc(100vh - 400px);
}

/* Toast container */
.toast-container {
  position: fixed;
  bottom: 24px;
  right: 24px;
  z-index: 9999;
  display: flex;
  flex-direction: column;
  gap: 10px;
  pointer-events: none;
}

.toast {
  background: #1E1712;
  color: #FFFFFF;
  padding: 12px 20px;
  border-radius: 12px;
  box-shadow: 0 10px 25px rgba(0,0,0,0.2);
  display: flex;
  align-items: center;
  gap: 12px;
  font-size: 0.95rem;
  font-weight: 500;
  animation: slideInToast 0.3s cubic-bezier(0.16, 1, 0.3, 1) forwards;
  pointer-events: auto;
}

@keyframes slideInToast {
  from { opacity: 0; transform: translateY(20px) scale(0.95); }
  to { opacity: 1; transform: translateY(0) scale(1); }
}

/* Dropdown styling */
.nav-dropdown {
  position: relative;
}

.dropdown-menu {
  display: none;
  position: absolute;
  top: 100%;
  left: 0;
  min-width: 260px;
  background: #FFFFFF;
  border: 1px solid var(--border-subtle, rgba(74, 55, 40, 0.08));
  border-radius: 16px;
  box-shadow: 0 12px 36px rgba(74, 55, 40, 0.12);
  padding: 12px;
  margin-top: 8px;
  z-index: 1000;
}

.nav-dropdown:hover .dropdown-menu,
.nav-dropdown:focus-within .dropdown-menu {
  display: block;
}

.dropdown-item {
  display: flex;
  align-items: flex-start;
  gap: 12px;
  padding: 10px 12px;
  border-radius: 10px;
  text-decoration: none;
  color: var(--text-primary, #1E1712);
  transition: all 0.2s ease;
}

.dropdown-item:hover {
  background: var(--bg-secondary, #F2ECE2);
}

.dropdown-item-title {
  font-weight: 600;
  font-size: 0.95rem;
  display: block;
}

.dropdown-item-desc {
  font-size: 0.8rem;
  color: var(--text-muted, #887A70);
  display: block;
  margin-top: 2px;
}

/* Active Currency Switcher Button */
.currency-btn {
  background: none;
  border: 1px solid var(--border-subtle, rgba(74, 55, 40, 0.15));
  border-radius: 20px;
  padding: 4px 12px;
  font-size: 0.85rem;
  font-weight: 600;
  cursor: pointer;
  color: var(--text-secondary);
  transition: all 0.2s ease;
  display: flex;
  align-items: center;
  gap: 4px;
}

.currency-btn:hover {
  border-color: var(--primary);
  color: var(--primary);
}

.currency-btn.active {
  background: var(--primary);
  color: #FFFFFF;
  border-color: var(--primary);
}

/* Cart Drawer and Auth Modal overlays */
.modal-overlay {
  position: fixed;
  inset: 0;
  background: rgba(30, 23, 18, 0.5);
  backdrop-filter: blur(4px);
  z-index: 2000;
  opacity: 0;
  visibility: hidden;
  transition: all 0.3s ease;
  display: flex;
  align-items: center;
  justify-content: center;
}

.modal-overlay.open {
  opacity: 1;
  visibility: visible;
}

.cart-drawer-panel {
  position: fixed;
  top: 0;
  right: -450px;
  width: 100%;
  max-width: 420px;
  height: 100%;
  background: #FFFFFF;
  box-shadow: -10px 0 30px rgba(0,0,0,0.15);
  z-index: 2010;
  transition: right 0.35s cubic-bezier(0.16, 1, 0.3, 1);
  display: flex;
  flex-direction: column;
}

.cart-drawer-panel.open {
  right: 0;
}

/* Conflict banner styling */
.conflict-banner {
  background: #FFF7ED;
  border: 1px solid #FDBA74;
  border-left: 5px solid #EA580C;
  border-radius: 12px;
  padding: 16px;
  margin-bottom: 24px;
  display: flex;
  gap: 14px;
  align-items: flex-start;
}

.conflict-banner-icon {
  color: #EA580C;
  font-size: 1.4rem;
  flex-shrink: 0;
}

.conflict-banner h4 {
  margin: 0 0 4px 0;
  color: #9A3412;
  font-size: 1rem;
}

.conflict-banner p {
  margin: 0;
  font-size: 0.9rem;
  color: #7C2D12;
  line-height: 1.5;
}
"""

combined_css.append(extra_css)

with open(os.path.join(CSS_DIR, "style.css"), "w", encoding="utf-8") as f:
    f.write("\n\n".join(combined_css))

print(f"  [OK] Saved style.css ({len(combined_css)} sections)")

# ── 2. GENERATE JAVASCRIPT LOGIC ──────────────────────────────────────────────
print("[2/4] Generating client-side main.js...")

main_js_content = """/**
 * main.js — BeautyAI Frontend Interactivity Engine
 * Supports Currency Toggle (USD/VND), Cart Drawer, Auth Modal, Tabs, Toasts
 */

const EXCHANGE_RATE = 25400; // 1 USD = 25,400 VND
let currentCurrency = localStorage.getItem('beautyai_currency') || 'VND';
let cartItems = JSON.parse(localStorage.getItem('beautyai_cart')) || [
  {
    id: 'P427417',
    name: 'Niacinamide 10% + Zinc 1% Oil Control Serum',
    brand: 'The Ordinary',
    price_usd: 10.80,
    qty: 1,
    img: 'https://www.sephora.com/productimages/sku/s2031391-main-zoom.jpg'
  },
  {
    id: 'P442563',
    name: 'AHA 30% + BHA 2% Exfoliating Peeling Solution',
    brand: 'The Ordinary',
    price_usd: 9.50,
    qty: 1,
    img: 'https://www.sephora.com/productimages/sku/s2210722-main-zoom.jpg'
  }
];

// ── FORMAT PRICE ──
function formatPrice(usd) {
  usd = parseFloat(usd) || 0;
  if (currentCurrency === 'VND') {
    const vnd = Math.round((usd * EXCHANGE_RATE) / 1000) * 1000;
    return new Intl.NumberFormat('vi-VN').format(vnd) + '₫';
  } else {
    return '$' + usd.toFixed(2);
  }
}

// ── UPDATE ALL PRICES ON PAGE ──
function updateAllPrices() {
  document.querySelectorAll('[data-price-usd]').forEach(el => {
    const usd = parseFloat(el.getAttribute('data-price-usd'));
    el.textContent = formatPrice(usd);
  });
  
  // Update currency toggle button UI
  document.querySelectorAll('.currency-toggle-btn').forEach(btn => {
    if (btn.getAttribute('data-curr') === currentCurrency) {
      btn.classList.add('active');
    } else {
      btn.classList.remove('active');
    }
  });

  updateCartDrawerUI();
}

function setCurrency(curr) {
  currentCurrency = curr;
  localStorage.setItem('beautyai_currency', curr);
  updateAllPrices();
  showToast('Đã đổi tiền tệ sang: ' + curr + (curr === 'VND' ? ' (1$ ≈ 25.400đ)' : ''));
}

// ── TOAST NOTIFICATIONS ──
function showToast(message) {
  let container = document.querySelector('.toast-container');
  if (!container) {
    container = document.createElement('div');
    container.className = 'toast-container';
    document.body.appendChild(container);
  }
  
  const toast = document.createElement('div');
  toast.className = 'toast';
  toast.innerHTML = '<span>✨</span><span>' + message + '</span>';
  container.appendChild(toast);
  
  setTimeout(() => {
    toast.style.opacity = '0';
    toast.style.transform = 'translateY(10px)';
    toast.style.transition = 'all 0.3s ease';
    setTimeout(() => toast.remove(), 300);
  }, 2800);
}

// ── CART DRAWER ──
function openCartDrawer() {
  const overlay = document.getElementById('cartDrawerOverlay');
  const panel = document.getElementById('cartDrawerPanel');
  if (overlay && panel) {
    overlay.classList.add('open');
    panel.classList.add('open');
    document.body.style.overflow = 'hidden';
  }
}

function closeCartDrawer() {
  const overlay = document.getElementById('cartDrawerOverlay');
  const panel = document.getElementById('cartDrawerPanel');
  if (overlay && panel) {
    overlay.classList.remove('open');
    panel.classList.remove('open');
    document.body.style.overflow = '';
  }
}

function updateCartBadge() {
  const count = cartItems.reduce((acc, it) => acc + it.qty, 0);
  document.querySelectorAll('.cart-badge-count').forEach(el => {
    el.textContent = count;
    el.style.display = count > 0 ? 'flex' : 'none';
  });
}

function updateCartDrawerUI() {
  const container = document.getElementById('cartDrawerItemsList');
  const totalEl = document.getElementById('cartDrawerSubtotal');
  if (!container) return;

  updateCartBadge();

  if (cartItems.length === 0) {
    container.innerHTML = '<div style="text-align:center; padding: 40px 20px; color: var(--text-muted);"><p style="font-size:2rem; margin:0 0 10px 0;">🛍️</p><p>Giỏ hàng của bạn đang trống</p></div>';
    if (totalEl) totalEl.textContent = formatPrice(0);
    return;
  }

  let subtotal = 0;
  let html = '';
  cartItems.forEach((item, index) => {
    const itemTotal = item.price_usd * item.qty;
    subtotal += itemTotal;
    html += `
      <div style="display:flex; gap:14px; padding:16px 0; border-bottom:1px solid var(--border-subtle); align-items:center;">
        <img src="${item.img}" alt="${item.name}" style="width:60px; height:60px; object-fit:cover; border-radius:10px; background:#F2ECE2;">
        <div style="flex:1;">
          <div style="font-size:0.75rem; text-transform:uppercase; color:var(--text-muted);">${item.brand}</div>
          <a href="product-detail.html" style="font-size:0.88rem; font-weight:600; color:var(--text-primary); text-decoration:none; display:-webkit-box; -webkit-line-clamp:1; -webkit-box-orient:vertical; overflow:hidden;">${item.name}</a>
          <div style="font-size:0.9rem; font-weight:700; color:var(--primary); margin-top:4px;">${formatPrice(item.price_usd)}</div>
          <div style="display:flex; align-items:center; gap:8px; margin-top:6px;">
            <button onclick="changeCartQty(${index}, -1)" style="width:24px; height:24px; border:1px solid #DDD; border-radius:6px; background:#FFF; cursor:pointer;">-</button>
            <span style="font-size:0.85rem; font-weight:600;">${item.qty}</span>
            <button onclick="changeCartQty(${index}, 1)" style="width:24px; height:24px; border:1px solid #DDD; border-radius:6px; background:#FFF; cursor:pointer;">+</button>
          </div>
        </div>
        <button onclick="removeCartItem(${index})" style="background:none; border:none; color:#B85D3B; cursor:pointer; font-size:1.1rem; padding:4px;" title="Xóa">✕</button>
      </div>
    `;
  });

  container.innerHTML = html;
  if (totalEl) totalEl.textContent = formatPrice(subtotal);
}

function addToCart(id, name, brand, price_usd, img) {
  const existing = cartItems.find(it => it.id === id);
  if (existing) {
    existing.qty += 1;
  } else {
    cartItems.push({ id, name, brand, price_usd: parseFloat(price_usd), qty: 1, img });
  }
  localStorage.setItem('beautyai_cart', JSON.stringify(cartItems));
  updateCartDrawerUI();
  openCartDrawer();
  showToast('Đã thêm "' + name + '" vào giỏ hàng! 🛒');
}

function changeCartQty(index, delta) {
  if (cartItems[index]) {
    cartItems[index].qty += delta;
    if (cartItems[index].qty <= 0) {
      cartItems.splice(index, 1);
    }
    localStorage.setItem('beautyai_cart', JSON.stringify(cartItems));
    updateCartDrawerUI();
  }
}

function removeCartItem(index) {
  cartItems.splice(index, 1);
  localStorage.setItem('beautyai_cart', JSON.stringify(cartItems));
  updateCartDrawerUI();
  showToast('Đã xóa sản phẩm khỏi giỏ hàng');
}

// ── AUTH MODAL ──
function openAuthModal(tab = 'login') {
  const overlay = document.getElementById('authModalOverlay');
  if (overlay) {
    overlay.classList.add('open');
    switchAuthTab(tab);
    document.body.style.overflow = 'hidden';
  }
}

function closeAuthModal() {
  const overlay = document.getElementById('authModalOverlay');
  if (overlay) {
    overlay.classList.remove('open');
    document.body.style.overflow = '';
  }
}

function switchAuthTab(tab) {
  document.querySelectorAll('.auth-tab-btn').forEach(btn => {
    btn.classList.toggle('active', btn.getAttribute('data-tab') === tab);
  });
  const loginForm = document.getElementById('authLoginForm');
  const registerForm = document.getElementById('authRegisterForm');
  if (loginForm && registerForm) {
    loginForm.style.display = tab === 'login' ? 'block' : 'none';
    registerForm.style.display = tab === 'register' ? 'block' : 'none';
  }
}

// ── INITIALIZE ON LOAD ──
document.addEventListener('DOMContentLoaded', () => {
  // Sticky Navbar
  const navbar = document.querySelector('.navbar');
  window.addEventListener('scroll', () => {
    if (navbar) {
      if (window.scrollY > 20) {
        navbar.classList.add('navbar-scrolled');
      } else {
        navbar.classList.remove('navbar-scrolled');
      }
    }
  });

  // Mobile menu toggle
  const mobileToggle = document.getElementById('mobileMenuToggle');
  const mobileMenu = document.getElementById('mobileMenu');
  if (mobileToggle && mobileMenu) {
    mobileToggle.addEventListener('click', () => {
      mobileMenu.classList.toggle('open');
    });
  }

  // Cart Drawer open/close triggers
  document.querySelectorAll('.cart-open-trigger').forEach(btn => {
    btn.addEventListener('click', (e) => {
      e.preventDefault();
      openCartDrawer();
    });
  });

  const cartCloseBtn = document.getElementById('cartDrawerCloseBtn');
  if (cartCloseBtn) cartCloseBtn.addEventListener('click', closeCartDrawer);

  const cartOverlay = document.getElementById('cartDrawerOverlay');
  if (cartOverlay) cartOverlay.addEventListener('click', (e) => {
    if (e.target === cartOverlay) closeCartDrawer();
  });

  // Auth Modal triggers
  document.querySelectorAll('.auth-open-trigger').forEach(btn => {
    btn.addEventListener('click', (e) => {
      e.preventDefault();
      openAuthModal();
    });
  });

  const authCloseBtn = document.getElementById('authModalCloseBtn');
  if (authCloseBtn) authCloseBtn.addEventListener('click', closeAuthModal);

  const authOverlay = document.getElementById('authModalOverlay');
  if (authOverlay) authOverlay.addEventListener('click', (e) => {
    if (e.target === authOverlay) closeAuthModal();
  });

  // Update initial prices & cart UI
  updateAllPrices();
});
"""

with open(os.path.join(JS_DIR, "main.js"), "w", encoding="utf-8") as f:
    f.write(main_js_content)

print("  [OK] Saved main.js")

# ── 3. HTML TEMPLATES AND HELPERS ─────────────────────────────────────────────
print("[3/4] Preparing HTML layout builders...")

def render_header(current_page=""):
    return f"""
    <!-- ══ NAVBAR ══ -->
    <header class="navbar">
      <div class="navbar-inner">
        <!-- Logo -->
        <a href="index.html" class="navbar-logo">
          <span style="font-size:1.4rem;">✨</span>
          <span class="logo-text">Beauty<span class="logo-accent">AI</span></span>
        </a>

        <!-- Desktop Navigation -->
        <nav class="nav-links" style="display:flex; align-items:center; gap:24px; margin-left:24px;">
          <a href="products.html" class="nav-link {'active' if current_page == 'products' else ''}">Sản phẩm</a>
          
          <!-- Dropdown: Khám phá -->
          <div class="nav-dropdown">
            <a href="#" class="nav-link" style="display:flex; align-items:center; gap:4px;">
              Khám phá <span style="font-size:0.7rem;">▼</span>
            </a>
            <div class="dropdown-menu">
              <a href="skin-quiz.html" class="dropdown-item">
                <span style="font-size:1.2rem;">🧪</span>
                <div>
                  <span class="dropdown-item-title">Skin Quiz</span>
                  <span class="dropdown-item-desc">Chẩn đoán da & xây dựng routine</span>
                </div>
              </a>
              <a href="ingredient-analyzer.html" class="dropdown-item">
                <span style="font-size:1.2rem;">🔬</span>
                <div>
                  <span class="dropdown-item-title">Phân tích thành phần</span>
                  <span class="dropdown-item-desc">Đọc vị INCI, an toàn & bít tắc</span>
                </div>
              </a>
              <a href="compare.html" class="dropdown-item">
                <span style="font-size:1.2rem;">⚖️</span>
                <div>
                  <span class="dropdown-item-title">So sánh sản phẩm</span>
                  <span class="dropdown-item-desc">Đối chiếu trực quan side-by-side</span>
                </div>
              </a>
            </div>
          </div>

          <!-- Dropdown: Hỗ trợ -->
          <div class="nav-dropdown">
            <a href="#" class="nav-link" style="display:flex; align-items:center; gap:4px;">
              Hỗ trợ <span style="font-size:0.7rem;">▼</span>
            </a>
            <div class="dropdown-menu">
              <a href="expert-consult.html" class="dropdown-item">
                <span style="font-size:1.2rem;">💬</span>
                <div>
                  <span class="dropdown-item-title">Tư vấn chuyên gia AI</span>
                  <span class="dropdown-item-desc">Trợ lý Lumi tư vấn cá nhân hóa</span>
                </div>
              </a>
              <a href="support.html" class="dropdown-item">
                <span style="font-size:1.2rem;">🛟</span>
                <div>
                  <span class="dropdown-item-title">Trung tâm hỗ trợ</span>
                  <span class="dropdown-item-desc">Chính sách & câu hỏi thường gặp</span>
                </div>
              </a>
            </div>
          </div>
        </nav>

        <!-- Right action icons -->
        <div style="margin-left:auto; display:flex; align-items:center; gap:16px;">
          <!-- Currency Toggle -->
          <div style="display:flex; background:rgba(74,55,40,0.06); padding:3px; border-radius:20px; gap:2px;">
            <button onclick="setCurrency('VND')" class="currency-toggle-btn currency-btn" data-curr="VND">₫ VND</button>
            <button onclick="setCurrency('USD')" class="currency-toggle-btn currency-btn" data-curr="USD">$ USD</button>
          </div>

          <!-- Search icon -->
          <a href="products.html" class="nav-icon-btn" title="Tìm kiếm" style="color:var(--text-primary); text-decoration:none; font-size:1.1rem;">
            🔍
          </a>

          <!-- Wishlist icon -->
          <a href="wishlist.html" class="nav-icon-btn" title="Yêu thích" style="color:var(--text-primary); text-decoration:none; font-size:1.1rem; position:relative;">
            ❤️
            <span style="position:absolute; top:-6px; right:-8px; background:var(--accent); color:#FFF; font-size:0.65rem; font-weight:700; width:16px; height:16px; border-radius:50%; display:flex; align-items:center; justify-content:center;">3</span>
          </a>

          <!-- Cart Drawer trigger -->
          <button class="cart-open-trigger nav-icon-btn" title="Giỏ hàng" style="background:none; border:none; cursor:pointer; color:var(--text-primary); font-size:1.1rem; position:relative;">
            🛍️
            <span class="cart-badge-count" style="position:absolute; top:-6px; right:-8px; background:var(--primary); color:#FFF; font-size:0.65rem; font-weight:700; width:16px; height:16px; border-radius:50%; display:flex; align-items:center; justify-content:center;">2</span>
          </button>

          <!-- User Menu -->
          <div class="nav-dropdown">
            <button class="nav-icon-btn" style="background:none; border:none; cursor:pointer; font-size:1.1rem;" title="Tài khoản">
              👤
            </button>
            <div class="dropdown-menu" style="left:auto; right:0;">
              <a href="profile.html" class="dropdown-item">
                <span>📋</span>
                <div>
                  <span class="dropdown-item-title">Hồ sơ & Digital Skin ID</span>
                  <span class="dropdown-item-desc">Loại da, dị ứng, lịch sử đơn</span>
                </div>
              </a>
              <a href="admin.html" class="dropdown-item">
                <span>📊</span>
                <div>
                  <span class="dropdown-item-title">Admin Dashboard</span>
                  <span class="dropdown-item-desc">Thống kê doanh thu & tỷ giá</span>
                </div>
              </a>
              <div style="border-top:1px solid var(--border-subtle); margin:6px 0;"></div>
              <a href="#" class="dropdown-item auth-open-trigger">
                <span>🔑</span>
                <div>
                  <span class="dropdown-item-title">Đăng nhập / Đăng ký</span>
                </div>
              </a>
            </div>
          </div>
        </div>
      </div>
    </header>

    <!-- ══ CART DRAWER OVERLAY ══ -->
    <div id="cartDrawerOverlay" class="modal-overlay"></div>
    <div id="cartDrawerPanel" class="cart-drawer-panel">
      <div style="padding:20px; border-bottom:1px solid var(--border-subtle); display:flex; justify-content:space-between; align-items:center;">
        <h3 style="margin:0; font-size:1.2rem; display:flex; align-items:center; gap:8px;">
          <span>🛍️</span> Giỏ hàng của bạn
        </h3>
        <button id="cartDrawerCloseBtn" style="background:none; border:none; font-size:1.3rem; cursor:pointer; color:var(--text-muted);">✕</button>
      </div>
      
      <div id="cartDrawerItemsList" style="flex:1; overflow-y:auto; padding:0 20px;">
        <!-- Dynamic items via main.js -->
      </div>

      <div style="padding:20px; border-top:1px solid var(--border-subtle); background:#FAFAFA;">
        <div style="display:flex; justify-content:space-between; font-weight:600; font-size:1rem; margin-bottom:16px;">
          <span>Tạm tính:</span>
          <span id="cartDrawerSubtotal" style="color:var(--primary); font-size:1.15rem;">0₫</span>
        </div>
        <div style="display:flex; flex-direction:column; gap:10px;">
          <a href="checkout.html" class="btn btn-primary" style="text-align:center; text-decoration:none; padding:12px; font-weight:600; border-radius:10px; background:var(--primary); color:#FFF; display:block;">
            Tiến hành thanh toán →
          </a>
          <a href="cart.html" style="text-align:center; font-size:0.9rem; color:var(--text-secondary); text-decoration:none; padding:6px;">
            Xem chi tiết giỏ hàng & áp voucher
          </a>
        </div>
      </div>
    </div>

    <!-- ══ AUTH MODAL OVERLAY ══ -->
    <div id="authModalOverlay" class="modal-overlay">
      <div style="background:#FFF; width:100%; max-width:440px; border-radius:20px; box-shadow:0 20px 50px rgba(0,0,0,0.2); padding:32px; position:relative; margin:20px;">
        <button id="authModalCloseBtn" style="position:absolute; top:20px; right:20px; background:none; border:none; font-size:1.2rem; cursor:pointer; color:var(--text-muted);">✕</button>
        
        <div style="text-align:center; margin-bottom:24px;">
          <h3 style="margin:0 0 6px 0; font-size:1.4rem;">Beauty<span style="color:var(--accent);">AI</span> Account</h3>
          <p style="margin:0; font-size:0.9rem; color:var(--text-muted);">Cá nhân hóa chu trình chăm sóc da cùng AI</p>
        </div>

        <div style="display:flex; border-bottom:1px solid var(--border-subtle); margin-bottom:20px;">
          <button class="auth-tab-btn active" data-tab="login" onclick="switchAuthTab('login')" style="flex:1; padding:10px; border:none; background:none; font-weight:600; cursor:pointer; border-bottom:2px solid var(--primary);">Đăng nhập</button>
          <button class="auth-tab-btn" data-tab="register" onclick="switchAuthTab('register')" style="flex:1; padding:10px; border:none; background:none; font-weight:600; cursor:pointer; color:var(--text-muted);">Đăng ký</button>
        </div>

        <!-- Login Form -->
        <div id="authLoginForm">
          <div style="margin-bottom:16px;">
            <label style="display:block; font-size:0.85rem; font-weight:600; margin-bottom:6px;">Email</label>
            <input type="email" placeholder="ban@gmail.com" value="demo@beautyai.vn" style="width:100%; padding:10px 14px; border:1px solid #DDD; border-radius:10px; box-sizing:border-box;">
          </div>
          <div style="margin-bottom:20px;">
            <label style="display:block; font-size:0.85rem; font-weight:600; margin-bottom:6px;">Mật khẩu</label>
            <input type="password" value="••••••••" style="width:100%; padding:10px 14px; border:1px solid #DDD; border-radius:10px; box-sizing:border-box;">
          </div>
          <button onclick="closeAuthModal(); showToast('Đăng nhập thành công! Chào bạn 👋');" class="btn btn-primary" style="width:100%; padding:12px; border-radius:10px; background:var(--primary); color:#FFF; border:none; font-weight:600; cursor:pointer;">
            Đăng nhập ngay
          </button>
        </div>

        <!-- Register Form -->
        <div id="authRegisterForm" style="display:none;">
          <div style="margin-bottom:14px;">
            <label style="display:block; font-size:0.85rem; font-weight:600; margin-bottom:6px;">Họ tên</label>
            <input type="text" placeholder="Nguyễn Thị An" style="width:100%; padding:10px 14px; border:1px solid #DDD; border-radius:10px; box-sizing:border-box;">
          </div>
          <div style="margin-bottom:14px;">
            <label style="display:block; font-size:0.85rem; font-weight:600; margin-bottom:6px;">Loại da của bạn</label>
            <select style="width:100%; padding:10px 14px; border:1px solid #DDD; border-radius:10px; box-sizing:border-box;">
              <option>Da dầu (Oily)</option>
              <option>Da khô (Dry)</option>
              <option>Da hỗn hợp (Combination)</option>
              <option>Da nhạy cảm (Sensitive)</option>
            </select>
          </div>
          <div style="margin-bottom:14px;">
            <label style="display:block; font-size:0.85rem; font-weight:600; margin-bottom:6px;">Email</label>
            <input type="email" placeholder="an@gmail.com" style="width:100%; padding:10px 14px; border:1px solid #DDD; border-radius:10px; box-sizing:border-box;">
          </div>
          <div style="margin-bottom:20px;">
            <label style="display:block; font-size:0.85rem; font-weight:600; margin-bottom:6px;">Mật khẩu</label>
            <input type="password" placeholder="Tối thiểu 6 ký tự" style="width:100%; padding:10px 14px; border:1px solid #DDD; border-radius:10px; box-sizing:border-box;">
          </div>
          <button onclick="closeAuthModal(); showToast('Tạo tài khoản thành công! 🎉');" class="btn btn-primary" style="width:100%; padding:12px; border-radius:10px; background:var(--primary); color:#FFF; border:none; font-weight:600; cursor:pointer;">
            Tạo tài khoản mới
          </button>
        </div>
      </div>
    </div>
    """

def render_footer():
    return """
    <!-- ══ FOOTER ══ -->
    <footer class="footer">
      <div class="footer-inner container">
        <div class="footer-brand">
          <a href="index.html" class="footer-logo">
            <span style="font-size:1.2rem;">✨</span>
            <span class="logo-text">Beauty<span class="logo-accent">AI</span></span>
          </a>
          <p class="footer-desc">
            Nền tảng thương mại điện tử mỹ phẩm cao cấp tích hợp AI tư vấn da liễu & đọc vị thành phần chuyên sâu từ 8,494 sản phẩm chính hãng.
          </p>
          <div style="display:flex; gap:12px; margin-top:16px;">
            <span style="background:rgba(74,55,40,0.08); padding:8px 12px; border-radius:20px; font-size:0.8rem; font-weight:600;">🌿 Clean Beauty</span>
            <span style="background:rgba(74,55,40,0.08); padding:8px 12px; border-radius:20px; font-size:0.8rem; font-weight:600;">🤖 Multi-Engine AI</span>
            <span style="background:rgba(74,55,40,0.08); padding:8px 12px; border-radius:20px; font-size:0.8rem; font-weight:600;">💵 Song tệ VND/USD</span>
          </div>
        </div>

        <div class="footer-col">
          <h4 class="footer-title">Khám phá</h4>
          <ul class="footer-links">
            <li><a href="products.html">📦 Tất cả sản phẩm</a></li>
            <li><a href="skin-quiz.html">🧪 Skin Quiz 4 tầng</a></li>
            <li><a href="ingredient-analyzer.html">🔬 Phân tích thành phần</a></li>
            <li><a href="compare.html">⚖️ So sánh mỹ phẩm</a></li>
          </ul>
        </div>

        <div class="footer-col">
          <h4 class="footer-title">Hỗ trợ & Chăm sóc</h4>
          <ul class="footer-links">
            <li><a href="expert-consult.html">💬 Trợ lý ảo Lumi AI</a></li>
            <li><a href="support.html">🛟 Trung tâm trợ giúp & FAQ</a></li>
            <li><a href="profile.html">📋 Quản lý Digital Skin ID</a></li>
            <li><a href="cart.html">🛍️ Kiểm tra giỏ hàng</a></li>
          </ul>
        </div>

        <div class="footer-col">
          <h4 class="footer-title">Dữ liệu & Pháp lý</h4>
          <p style="font-size:0.85rem; color:var(--text-muted); line-height:1.6; margin:0 0 12px 0;">
            Hệ thống khai phá từ 8,494 sản phẩm Sephora và hơn 1.1 triệu đánh giá thực tế. Hỗ trợ thanh toán bảo mật COD & VNPay Sandbox.
          </p>
          <div style="font-size:0.8rem; color:var(--text-muted);">
            © 2026 BeautyAI Platform. Bản quyền đồ án tốt nghiệp.
          </div>
        </div>
      </div>
    </footer>
    <script src="js/main.js"></script>
    </body>
    </html>
    """

def wrap_html(title, body_content, current_page=""):
    return f"""<!DOCTYPE html>
<html lang="vi">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>{title} — BeautyAI Platform</title>
  <link rel="stylesheet" href="css/style.css">
  <link rel="icon" type="image/svg+xml" href="assets/vite.svg">
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=DM+Sans:ital,opsz,wght@0,9..40,300;0,9..40,400;0,9..40,500;0,9..40,600;0,9..40,700;1,9..40,300;1,9..40,400&family=Playfair+Display:wght@600;700&display=swap" rel="stylesheet">
</head>
<body>
{render_header(current_page)}
<main class="main-content">
{body_content}
</main>
{render_footer()}
"""

print("  [OK] HTML Builders ready")

# ── 4. BUILD EACH SPECIFIC PAGE ────────────────────────────────────────────────
print("[4/4] Generating 13 standalone HTML pages...")

# ── PAGE 1: index.html (Home) ──
home_body = """
  <!-- Hero Section -->
  <section class="home-hero" style="background:var(--gradient-hero); padding:60px 0; border-bottom:1px solid var(--border-subtle);">
    <div class="container" style="display:flex; align-items:center; justify-content:space-between; gap:40px; flex-wrap:wrap;">
      <div style="flex:1; min-width:320px;">
        <div style="display:inline-flex; align-items:center; gap:8px; background:rgba(74,55,40,0.08); padding:6px 16px; border-radius:20px; font-size:0.85rem; font-weight:600; margin-bottom:16px;">
          <span>✨</span> Thế Hệ Mỹ Phẩm Thông Minh
        </div>
        <h1 class="display-font" style="font-size:3rem; line-height:1.2; margin:0 0 20px 0; color:var(--text-primary);">
          Khoa Học Làn Da &<br><span style="color:var(--accent); font-style:italic;">Mỹ Phẩm Cá Nhân Hóa</span>
        </h1>
        <p style="font-size:1.1rem; line-height:1.6; color:var(--text-secondary); margin-bottom:32px; max-width:540px;">
          Hệ thống gợi ý đa mô hình AI kết hợp phân tích chuyên sâu bảng thành phần INCI từ 8,494 sản phẩm Sephora và hơn 1.1 triệu đánh giá thực tế.
        </p>
        <div style="display:flex; gap:16px; flex-wrap:wrap;">
          <a href="products.html" class="btn btn-primary" style="padding:14px 28px; font-weight:600; border-radius:12px; background:var(--primary); color:#FFF; text-decoration:none; display:inline-flex; align-items:center; gap:8px;">
            Khám phá 8,494 sản phẩm →
          </a>
          <a href="skin-quiz.html" class="btn" style="padding:14px 28px; font-weight:600; border-radius:12px; background:#FFF; border:1px solid var(--border-subtle); color:var(--text-primary); text-decoration:none; display:inline-flex; align-items:center; gap:8px;">
            <span>🧪</span> Làm Skin Quiz 4 tầng
          </a>
        </div>
      </div>
      <div style="flex:1; min-width:320px; display:flex; justify-content:center;">
        <div style="position:relative; width:100%; max-width:440px;">
          <img src="assets/hero.png" alt="BeautyAI Hero" style="width:100%; border-radius:24px; box-shadow:0 25px 60px rgba(74,55,40,0.18); object-fit:cover;">
          <div style="position:absolute; bottom:-16px; left:-16px; background:#FFFFFF; padding:16px 20px; border-radius:16px; box-shadow:0 12px 30px rgba(0,0,0,0.12); display:flex; align-items:center; gap:14px;">
            <div style="background:#EAF3ED; color:#2E6F4E; width:44px; height:44px; border-radius:12px; display:flex; align-items:center; justify-content:center; font-size:1.4rem;">✓</div>
            <div>
              <div style="font-size:0.8rem; color:var(--text-muted); text-transform:uppercase;">Kiểm chứng an toàn</div>
              <div style="font-weight:700; font-size:1rem; color:var(--text-primary);">Zero Toxic Actives</div>
            </div>
          </div>
        </div>
      </div>
    </div>
  </section>

  <!-- Categories Strip -->
  <section class="section container">
    <div style="text-align:center; margin-bottom:32px;">
      <h2 class="display-font" style="font-size:2rem; margin:0 0 8px 0;">Danh Mục Mỹ Phẩm Nổi Bật</h2>
      <p style="color:var(--text-muted); margin:0;">Phân loại theo tiêu chuẩn ngành hàng cao cấp Sephora</p>
    </div>
    <div style="display:grid; grid-template-columns:repeat(auto-fit, minmax(130px, 1fr)); gap:16px;">
      <a href="products.html?category=Moisturizers" style="text-decoration:none; text-align:center; padding:20px; background:#FFF; border-radius:16px; border:1px solid var(--border-subtle); transition:all 0.2s ease;" onmouseover="this.style.transform='translateY(-4px)'" onmouseout="this.style.transform='translateY(0)'">
        <div style="font-size:2.4rem; margin-bottom:8px;">🧴</div>
        <div style="font-weight:600; color:var(--text-primary); font-size:0.95rem;">Moisturizers</div>
        <div style="font-size:0.8rem; color:var(--text-muted);">Kem dưỡng ẩm</div>
      </a>
      <a href="products.html?category=Serums" style="text-decoration:none; text-align:center; padding:20px; background:#FFF; border-radius:16px; border:1px solid var(--border-subtle); transition:all 0.2s ease;" onmouseover="this.style.transform='translateY(-4px)'" onmouseout="this.style.transform='translateY(0)'">
        <div style="font-size:2.4rem; margin-bottom:8px;">💧</div>
        <div style="font-weight:600; color:var(--text-primary); font-size:0.95rem;">Serums</div>
        <div style="font-size:0.8rem; color:var(--text-muted);">Tinh chất đặc trị</div>
      </a>
      <a href="products.html?category=Cleansers" style="text-decoration:none; text-align:center; padding:20px; background:#FFF; border-radius:16px; border:1px solid var(--border-subtle); transition:all 0.2s ease;" onmouseover="this.style.transform='translateY(-4px)'" onmouseout="this.style.transform='translateY(0)'">
        <div style="font-size:2.4rem; margin-bottom:8px;">🫧</div>
        <div style="font-weight:600; color:var(--text-primary); font-size:0.95rem;">Cleansers</div>
        <div style="font-size:0.8rem; color:var(--text-muted);">Sữa rửa mặt</div>
      </a>
      <a href="products.html?category=Sunscreen" style="text-decoration:none; text-align:center; padding:20px; background:#FFF; border-radius:16px; border:1px solid var(--border-subtle); transition:all 0.2s ease;" onmouseover="this.style.transform='translateY(-4px)'" onmouseout="this.style.transform='translateY(0)'">
        <div style="font-size:2.4rem; margin-bottom:8px;">☀️</div>
        <div style="font-weight:600; color:var(--text-primary); font-size:0.95rem;">Sunscreen</div>
        <div style="font-size:0.8rem; color:var(--text-muted);">Chống nắng</div>
      </a>
      <a href="products.html?category=Face+Masks" style="text-decoration:none; text-align:center; padding:20px; background:#FFF; border-radius:16px; border:1px solid var(--border-subtle); transition:all 0.2s ease;" onmouseover="this.style.transform='translateY(-4px)'" onmouseout="this.style.transform='translateY(0)'">
        <div style="font-size:2.4rem; margin-bottom:8px;">🎭</div>
        <div style="font-weight:600; color:var(--text-primary); font-size:0.95rem;">Face Masks</div>
        <div style="font-size:0.8rem; color:var(--text-muted);">Mặt nạ dưỡng</div>
      </a>
      <a href="products.html?category=Eye+Creams" style="text-decoration:none; text-align:center; padding:20px; background:#FFF; border-radius:16px; border:1px solid var(--border-subtle); transition:all 0.2s ease;" onmouseover="this.style.transform='translateY(-4px)'" onmouseout="this.style.transform='translateY(0)'">
        <div style="font-size:2.4rem; margin-bottom:8px;">👁️</div>
        <div style="font-weight:600; color:var(--text-primary); font-size:0.95rem;">Eye Creams</div>
        <div style="font-size:0.8rem; color:var(--text-muted);">Kem mắt</div>
      </a>
    </div>
  </section>

  <!-- Featured Products -->
  <section class="section container" style="background:#FFF; padding:48px; border-radius:24px; border:1px solid var(--border-subtle); margin-bottom:60px;">
    <div style="display:flex; justify-content:space-between; align-items:flex-end; margin-bottom:32px; flex-wrap:wrap; gap:16px;">
      <div>
        <span style="font-size:0.85rem; font-weight:700; color:var(--accent); text-transform:uppercase;">Tuyển Chọn Hàng Đầu</span>
        <h2 class="display-font" style="font-size:2rem; margin:4px 0 0 0;">Sản Phẩm Đánh Giá Cao Nhất</h2>
      </div>
      <a href="products.html" style="font-weight:600; color:var(--primary); text-decoration:none; display:flex; align-items:center; gap:6px;">
        Xem tất cả 8,494 sản phẩm →
      </a>
    </div>

    <!-- Product Grid -->
    <div style="display:grid; grid-template-columns:repeat(auto-fill, minmax(240px, 1fr)); gap:24px;">
      <!-- Product 1 -->
      <div class="product-card" style="background:#FFF; border:1px solid var(--border-subtle); border-radius:16px; overflow:hidden; display:flex; flex-direction:column;">
        <div style="position:relative; background:#F2ECE2; padding-top:100%; overflow:hidden;">
          <img src="https://www.sephora.com/productimages/sku/s2031391-main-zoom.jpg" alt="The Ordinary" style="position:absolute; inset:0; width:100%; height:100%; object-fit:cover;">
          <span style="position:absolute; top:12px; left:12px; background:#2E6F4E; color:#FFF; font-size:0.75rem; font-weight:700; padding:4px 8px; border-radius:6px;">Clean + Vegan</span>
        </div>
        <div style="padding:16px; flex:1; display:flex; flex-direction:column;">
          <div style="font-size:0.8rem; text-transform:uppercase; color:var(--text-muted); font-weight:600;">The Ordinary</div>
          <a href="product-detail.html" style="font-size:0.95rem; font-weight:700; color:var(--text-primary); text-decoration:none; margin:4px 0 8px 0; line-height:1.4;">Niacinamide 10% + Zinc 1% Oil Control Serum</a>
          <div style="display:flex; align-items:center; gap:6px; font-size:0.85rem; margin-bottom:12px;">
            <span style="color:#D97706;">★ 4.6</span>
            <span style="color:var(--text-muted);">(2,450)</span>
          </div>
          <div style="margin-top:auto; display:flex; justify-content:space-between; align-items:center;">
            <div style="font-size:1.15rem; font-weight:700; color:var(--primary);" data-price-usd="10.80">$10.80</div>
            <button onclick="addToCart('P427417', 'Niacinamide 10% + Zinc 1%', 'The Ordinary', 10.80, 'https://www.sephora.com/productimages/sku/s2031391-main-zoom.jpg')" class="btn" style="padding:8px 14px; background:var(--primary); color:#FFF; border:none; border-radius:8px; font-weight:600; cursor:pointer;">+ Thêm</button>
          </div>
        </div>
      </div>

      <!-- Product 2 -->
      <div class="product-card" style="background:#FFF; border:1px solid var(--border-subtle); border-radius:16px; overflow:hidden; display:flex; flex-direction:column;">
        <div style="position:relative; background:#F2ECE2; padding-top:100%; overflow:hidden;">
          <img src="https://www.sephora.com/productimages/sku/s1966258-main-zoom.jpg" alt="LANEIGE" style="position:absolute; inset:0; width:100%; height:100%; object-fit:cover;">
          <span style="position:absolute; top:12px; left:12px; background:var(--accent); color:#FFF; font-size:0.75rem; font-weight:700; padding:4px 8px; border-radius:6px;">Bestseller</span>
        </div>
        <div style="padding:16px; flex:1; display:flex; flex-direction:column;">
          <div style="font-size:0.8rem; text-transform:uppercase; color:var(--text-muted); font-weight:600;">LANEIGE</div>
          <a href="product-detail.html" style="font-size:0.95rem; font-weight:700; color:var(--text-primary); text-decoration:none; margin:4px 0 8px 0; line-height:1.4;">Lip Sleeping Mask Intense Hydration Vitamin C</a>
          <div style="display:flex; align-items:center; gap:6px; font-size:0.85rem; margin-bottom:12px;">
            <span style="color:#D97706;">★ 4.8</span>
            <span style="color:var(--text-muted);">(14,200)</span>
          </div>
          <div style="margin-top:auto; display:flex; justify-content:space-between; align-items:center;">
            <div style="font-size:1.15rem; font-weight:700; color:var(--primary);" data-price-usd="24.00">$24.00</div>
            <button onclick="addToCart('P420652', 'Lip Sleeping Mask', 'LANEIGE', 24.00, 'https://www.sephora.com/productimages/sku/s1966258-main-zoom.jpg')" class="btn" style="padding:8px 14px; background:var(--primary); color:#FFF; border:none; border-radius:8px; font-weight:600; cursor:pointer;">+ Thêm</button>
          </div>
        </div>
      </div>

      <!-- Product 3 -->
      <div class="product-card" style="background:#FFF; border:1px solid var(--border-subtle); border-radius:16px; overflow:hidden; display:flex; flex-direction:column;">
        <div style="position:relative; background:#F2ECE2; padding-top:100%; overflow:hidden;">
          <img src="https://www.sephora.com/productimages/sku/s2031375-main-zoom.jpg" alt="The Ordinary" style="position:absolute; inset:0; width:100%; height:100%; object-fit:cover;">
          <span style="position:absolute; top:12px; left:12px; background:#2E6F4E; color:#FFF; font-size:0.75rem; font-weight:700; padding:4px 8px; border-radius:6px;">Clean at Sephora</span>
        </div>
        <div style="padding:16px; flex:1; display:flex; flex-direction:column;">
          <div style="font-size:0.8rem; text-transform:uppercase; color:var(--text-muted); font-weight:600;">The Ordinary</div>
          <a href="product-detail.html" style="font-size:0.95rem; font-weight:700; color:var(--text-primary); text-decoration:none; margin:4px 0 8px 0; line-height:1.4;">Hyaluronic Acid 2% + B5 Hydrating Serum</a>
          <div style="display:flex; align-items:center; gap:6px; font-size:0.85rem; margin-bottom:12px;">
            <span style="color:#D97706;">★ 4.5</span>
            <span style="color:var(--text-muted);">(3,100)</span>
          </div>
          <div style="margin-top:auto; display:flex; justify-content:space-between; align-items:center;">
            <div style="font-size:1.15rem; font-weight:700; color:var(--primary);" data-price-usd="8.90">$8.90</div>
            <button onclick="addToCart('P427419', 'Hyaluronic Acid 2% + B5', 'The Ordinary', 8.90, 'https://www.sephora.com/productimages/sku/s2031375-main-zoom.jpg')" class="btn" style="padding:8px 14px; background:var(--primary); color:#FFF; border:none; border-radius:8px; font-weight:600; cursor:pointer;">+ Thêm</button>
          </div>
        </div>
      </div>

      <!-- Product 4 -->
      <div class="product-card" style="background:#FFF; border:1px solid var(--border-subtle); border-radius:16px; overflow:hidden; display:flex; flex-direction:column;">
        <div style="position:relative; background:#F2ECE2; padding-top:100%; overflow:hidden;">
          <img src="https://www.sephora.com/productimages/sku/s2210722-main-zoom.jpg" alt="The Ordinary Peeling" style="position:absolute; inset:0; width:100%; height:100%; object-fit:cover;">
          <span style="position:absolute; top:12px; left:12px; background:#EA580C; color:#FFF; font-size:0.75rem; font-weight:700; padding:4px 8px; border-radius:6px;">High Active</span>
        </div>
        <div style="padding:16px; flex:1; display:flex; flex-direction:column;">
          <div style="font-size:0.8rem; text-transform:uppercase; color:var(--text-muted); font-weight:600;">The Ordinary</div>
          <a href="product-detail.html" style="font-size:0.95rem; font-weight:700; color:var(--text-primary); text-decoration:none; margin:4px 0 8px 0; line-height:1.4;">AHA 30% + BHA 2% Exfoliating Peeling Solution</a>
          <div style="display:flex; align-items:center; gap:6px; font-size:0.85rem; margin-bottom:12px;">
            <span style="color:#D97706;">★ 4.7</span>
            <span style="color:var(--text-muted);">(8,900)</span>
          </div>
          <div style="margin-top:auto; display:flex; justify-content:space-between; align-items:center;">
            <div style="font-size:1.15rem; font-weight:700; color:var(--primary);" data-price-usd="9.50">$9.50</div>
            <button onclick="addToCart('P442563', 'AHA 30% + BHA 2% Peeling', 'The Ordinary', 9.50, 'https://www.sephora.com/productimages/sku/s2210722-main-zoom.jpg')" class="btn" style="padding:8px 14px; background:var(--primary); color:#FFF; border:none; border-radius:8px; font-weight:600; cursor:pointer;">+ Thêm</button>
          </div>
        </div>
      </div>
    </div>
  </section>

  <!-- AI Highlights Strip -->
  <section class="section container" style="margin-bottom:60px;">
    <div style="background:linear-gradient(135deg, #4A3728, #36271C); color:#FFF; border-radius:24px; padding:48px; display:grid; grid-template-columns:repeat(auto-fit, minmax(280px, 1fr)); gap:32px;">
      <div>
        <div style="font-size:2rem; margin-bottom:12px;">🤖</div>
        <h3 style="font-size:1.3rem; margin:0 0 8px 0;">Skin Quiz 4 Tầng</h3>
        <p style="color:#C8BCB0; font-size:0.95rem; line-height:1.6; margin:0;">
          Lọc chính xác danh mục, đối chiếu từ khóa loại da (+3đ), giải quyết vấn đề da (+2đ) và lọc ngân sách thông minh.
        </p>
        <a href="skin-quiz.html" style="color:#FDF2F8; font-weight:600; text-decoration:none; display:inline-block; margin-top:12px;">Làm Quiz ngay →</a>
      </div>
      <div>
        <div style="font-size:2rem; margin-bottom:12px;">🔬</div>
        <h3 style="font-size:1.3rem; margin:0 0 8px 0;">Phân Tích Bảng INCI</h3>
        <p style="color:#C8BCB0; font-size:0.95rem; line-height:1.6; margin:0;">
          Chấm điểm độ an toàn Safety Score (1-10) và mức độ bít tắc chân lông Comedogenic (0-5) cho từng hoạt chất.
        </p>
        <a href="ingredient-analyzer.html" style="color:#FDF2F8; font-weight:600; text-decoration:none; display:inline-block; margin-top:12px;">Tra cứu hoạt chất →</a>
      </div>
      <div>
        <div style="font-size:2rem; margin-bottom:12px;">⚠️</div>
        <h3 style="font-size:1.3rem; margin:0 0 8px 0;">Smart Conflict Detector</h3>
        <p style="color:#C8BCB0; font-size:0.95rem; line-height:1.6; margin:0;">
          Tự động phát hiện các cặp chất kỵ nhau trong giỏ hàng (BHA + Retinol, AHA + Vitamin C) bảo vệ làn da của bạn.
        </p>
        <a href="cart.html" style="color:#FDF2F8; font-weight:600; text-decoration:none; display:inline-block; margin-top:12px;">Xem giỏ hàng →</a>
      </div>
    </div>
  </section>
"""

with open(os.path.join(OUTPUT_DIR, "index.html"), "w", encoding="utf-8") as f:
    f.write(wrap_html("Trang chủ — Mỹ Phẩm Thông Minh & Chăm Sóc Da AI", home_body, "home"))

print("  [OK] Saved index.html")

# ── PAGE 2: products.html (Catalog with Smart Filter) ──
products_body = """
<div class="container section">
  <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:24px; flex-wrap:wrap; gap:16px;">
    <div>
      <h1 class="display-font" style="font-size:2.4rem; margin:0 0 6px 0;">Danh Mục Mỹ Phẩm</h1>
      <p style="color:var(--text-muted); margin:0;">Hiển thị 8,494 sản phẩm chính hãng với bộ lọc thông minh Smart Filter</p>
    </div>
    <div style="display:flex; gap:12px; align-items:center;">
      <span style="font-size:0.9rem; color:var(--text-muted);">Sắp xếp:</span>
      <select style="padding:8px 14px; border:1px solid #DDD; border-radius:10px; background:#FFF; font-size:0.9rem;">
        <option>Đánh giá cao nhất (Bayesian Average)</option>
        <option>Nhiều lượt yêu thích (Loves Count)</option>
        <option>Giá: Thấp đến Cao</option>
        <option>Giá: Cao đến Thấp</option>
      </select>
    </div>
  </div>

  <div style="display:grid; grid-template-columns: 260px 1fr; gap:32px;">
    <!-- Sidebar Filters -->
    <aside style="background:#FFF; padding:24px; border-radius:16px; border:1px solid var(--border-subtle); height:fit-content;">
      <h3 style="margin:0 0 16px 0; font-size:1.1rem; padding-bottom:10px; border-bottom:1px solid var(--border-subtle);">Bộ Lọc Thông Minh</h3>

      <!-- Smart Filter Clean Beauty -->
      <div style="margin-bottom:24px;">
        <h4 style="font-size:0.95rem; margin:0 0 10px 0; color:var(--primary);">Chứng Nhận & Lành Tính</h4>
        <label style="display:flex; align-items:center; gap:8px; font-size:0.88rem; margin-bottom:8px; cursor:pointer;">
          <input type="checkbox" checked> Thuần chay (Vegan: 2,623)
        </label>
        <label style="display:flex; align-items:center; gap:8px; font-size:0.88rem; margin-bottom:8px; cursor:pointer;">
          <input type="checkbox"> Cruelty-Free (1,775)
        </label>
        <label style="display:flex; align-items:center; gap:8px; font-size:0.88rem; margin-bottom:8px; cursor:pointer;">
          <input type="checkbox"> Clean at Sephora (1,534)
        </label>
        <label style="display:flex; align-items:center; gap:8px; font-size:0.88rem; margin-bottom:8px; cursor:pointer;">
          <input type="checkbox"> Không hương liệu (Fragrance-free)
        </label>
        <label style="display:flex; align-items:center; gap:8px; font-size:0.88rem; margin-bottom:8px; cursor:pointer;">
          <input type="checkbox"> Không cồn khô (Alcohol-free)
        </label>
      </div>

      <!-- Active Ingredients Filter -->
      <div style="margin-bottom:24px;">
        <h4 style="font-size:0.95rem; margin:0 0 10px 0; color:var(--primary);">Hoạt Chất Trọng Tâm</h4>
        <label style="display:flex; align-items:center; gap:8px; font-size:0.88rem; margin-bottom:8px; cursor:pointer;">
          <input type="checkbox"> Niacinamide (516)
        </label>
        <label style="display:flex; align-items:center; gap:8px; font-size:0.88rem; margin-bottom:8px; cursor:pointer;">
          <input type="checkbox"> BHA / Salicylic Acid (402)
        </label>
        <label style="display:flex; align-items:center; gap:8px; font-size:0.88rem; margin-bottom:8px; cursor:pointer;">
          <input type="checkbox"> Vitamin C (379)
        </label>
        <label style="display:flex; align-items:center; gap:8px; font-size:0.88rem; margin-bottom:8px; cursor:pointer;">
          <input type="checkbox"> Hyaluronic Acid (289)
        </label>
        <label style="display:flex; align-items:center; gap:8px; font-size:0.88rem; margin-bottom:8px; cursor:pointer;">
          <input type="checkbox"> Retinol (106)
        </label>
      </div>

      <!-- Price Range Filter -->
      <div style="margin-bottom:20px;">
        <h4 style="font-size:0.95rem; margin:0 0 10px 0; color:var(--primary);">Khoảng Ngân Sách</h4>
        <label style="display:flex; align-items:center; gap:8px; font-size:0.88rem; margin-bottom:8px; cursor:pointer;">
          <input type="checkbox"> Dưới $20 (Budget)
        </label>
        <label style="display:flex; align-items:center; gap:8px; font-size:0.88rem; margin-bottom:8px; cursor:pointer;">
          <input type="checkbox" checked> $20 - $50 (Mid-range)
        </label>
        <label style="display:flex; align-items:center; gap:8px; font-size:0.88rem; margin-bottom:8px; cursor:pointer;">
          <input type="checkbox"> $50 - $100 (Luxury)
        </label>
        <label style="display:flex; align-items:center; gap:8px; font-size:0.88rem; margin-bottom:8px; cursor:pointer;">
          <input type="checkbox"> Trên $100 (Premium)
        </label>
      </div>
      
      <button class="btn btn-primary" onclick="showToast('Đã áp dụng bộ lọc! 🔍');" style="width:100%; padding:10px; background:var(--primary); color:#FFF; border:none; border-radius:8px; font-weight:600; cursor:pointer;">
        Áp dụng bộ lọc
      </button>
    </aside>

    <!-- Products Grid -->
    <div>
      <div style="display:grid; grid-template-columns:repeat(auto-fill, minmax(220px, 1fr)); gap:20px;">
        <!-- Card 1 -->
        <div class="product-card" style="background:#FFF; border:1px solid var(--border-subtle); border-radius:14px; overflow:hidden; display:flex; flex-direction:column;">
          <div style="position:relative; background:#F2ECE2; padding-top:100%;">
            <img src="https://www.sephora.com/productimages/sku/s2031391-main-zoom.jpg" style="position:absolute; inset:0; width:100%; height:100%; object-fit:cover;">
            <span style="position:absolute; top:8px; left:8px; background:#2E6F4E; color:#FFF; font-size:0.7rem; font-weight:700; padding:2px 6px; border-radius:4px;">Vegan</span>
          </div>
          <div style="padding:14px; flex:1; display:flex; flex-direction:column;">
            <div style="font-size:0.75rem; color:var(--text-muted); text-transform:uppercase;">The Ordinary</div>
            <a href="product-detail.html" style="font-size:0.9rem; font-weight:700; color:var(--text-primary); text-decoration:none; margin:4px 0 6px 0; line-height:1.3;">Niacinamide 10% + Zinc 1% Oil Control Serum</a>
            <div style="font-size:0.8rem; color:#D97706; margin-bottom:8px;">★ 4.6 (2,450)</div>
            <div style="margin-top:auto; display:flex; justify-content:space-between; align-items:center;">
              <span style="font-weight:700; color:var(--primary);" data-price-usd="10.80">$10.80</span>
              <button onclick="addToCart('P427417', 'Niacinamide 10% + Zinc 1%', 'The Ordinary', 10.80, 'https://www.sephora.com/productimages/sku/s2031391-main-zoom.jpg')" style="background:var(--primary); color:#FFF; border:none; padding:6px 10px; border-radius:6px; cursor:pointer;">+ Giỏ</button>
            </div>
          </div>
        </div>

        <!-- Card 2 -->
        <div class="product-card" style="background:#FFF; border:1px solid var(--border-subtle); border-radius:14px; overflow:hidden; display:flex; flex-direction:column;">
          <div style="position:relative; background:#F2ECE2; padding-top:100%;">
            <img src="https://www.sephora.com/productimages/sku/s2031375-main-zoom.jpg" style="position:absolute; inset:0; width:100%; height:100%; object-fit:cover;">
            <span style="position:absolute; top:8px; left:8px; background:#2E6F4E; color:#FFF; font-size:0.7rem; font-weight:700; padding:2px 6px; border-radius:4px;">Hydrating</span>
          </div>
          <div style="padding:14px; flex:1; display:flex; flex-direction:column;">
            <div style="font-size:0.75rem; color:var(--text-muted); text-transform:uppercase;">The Ordinary</div>
            <a href="product-detail.html" style="font-size:0.9rem; font-weight:700; color:var(--text-primary); text-decoration:none; margin:4px 0 6px 0; line-height:1.3;">Hyaluronic Acid 2% + B5 Hydrating Serum</a>
            <div style="font-size:0.8rem; color:#D97706; margin-bottom:8px;">★ 4.5 (3,100)</div>
            <div style="margin-top:auto; display:flex; justify-content:space-between; align-items:center;">
              <span style="font-weight:700; color:var(--primary);" data-price-usd="8.90">$8.90</span>
              <button onclick="addToCart('P427419', 'Hyaluronic Acid 2% + B5', 'The Ordinary', 8.90, 'https://www.sephora.com/productimages/sku/s2031375-main-zoom.jpg')" style="background:var(--primary); color:#FFF; border:none; padding:6px 10px; border-radius:6px; cursor:pointer;">+ Giỏ</button>
            </div>
          </div>
        </div>

        <!-- Card 3 -->
        <div class="product-card" style="background:#FFF; border:1px solid var(--border-subtle); border-radius:14px; overflow:hidden; display:flex; flex-direction:column;">
          <div style="position:relative; background:#F2ECE2; padding-top:100%;">
            <img src="https://www.sephora.com/productimages/sku/s2031508-main-zoom.jpg" style="position:absolute; inset:0; width:100%; height:100%; object-fit:cover;">
            <span style="position:absolute; top:8px; left:8px; background:#EA580C; color:#FFF; font-size:0.7rem; font-weight:700; padding:2px 6px; border-radius:4px;">AHA 7%</span>
          </div>
          <div style="padding:14px; flex:1; display:flex; flex-direction:column;">
            <div style="font-size:0.75rem; color:var(--text-muted); text-transform:uppercase;">The Ordinary</div>
            <a href="product-detail.html" style="font-size:0.9rem; font-weight:700; color:var(--text-primary); text-decoration:none; margin:4px 0 6px 0; line-height:1.3;">Glycolic Acid 7% Exfoliating Toning Solution</a>
            <div style="font-size:0.8rem; color:#D97706; margin-bottom:8px;">★ 4.7 (5,600)</div>
            <div style="margin-top:auto; display:flex; justify-content:space-between; align-items:center;">
              <span style="font-weight:700; color:var(--primary);" data-price-usd="13.00">$13.00</span>
              <button onclick="addToCart('P427406', 'Glycolic Acid 7% Toner', 'The Ordinary', 13.00, 'https://www.sephora.com/productimages/sku/s2031508-main-zoom.jpg')" style="background:var(--primary); color:#FFF; border:none; padding:6px 10px; border-radius:6px; cursor:pointer;">+ Giỏ</button>
            </div>
          </div>
        </div>

        <!-- Card 4 -->
        <div class="product-card" style="background:#FFF; border:1px solid var(--border-subtle); border-radius:14px; overflow:hidden; display:flex; flex-direction:column;">
          <div style="position:relative; background:#F2ECE2; padding-top:100%;">
            <img src="https://www.sephora.com/productimages/sku/s1966258-main-zoom.jpg" style="position:absolute; inset:0; width:100%; height:100%; object-fit:cover;">
            <span style="position:absolute; top:8px; left:8px; background:var(--accent); color:#FFF; font-size:0.7rem; font-weight:700; padding:2px 6px; border-radius:4px;">Bestseller</span>
          </div>
          <div style="padding:14px; flex:1; display:flex; flex-direction:column;">
            <div style="font-size:0.75rem; color:var(--text-muted); text-transform:uppercase;">LANEIGE</div>
            <a href="product-detail.html" style="font-size:0.9rem; font-weight:700; color:var(--text-primary); text-decoration:none; margin:4px 0 6px 0; line-height:1.3;">Lip Sleeping Mask Intense Hydration</a>
            <div style="font-size:0.8rem; color:#D97706; margin-bottom:8px;">★ 4.8 (14,200)</div>
            <div style="margin-top:auto; display:flex; justify-content:space-between; align-items:center;">
              <span style="font-weight:700; color:var(--primary);" data-price-usd="24.00">$24.00</span>
              <button onclick="addToCart('P420652', 'Lip Sleeping Mask', 'LANEIGE', 24.00, 'https://www.sephora.com/productimages/sku/s1966258-main-zoom.jpg')" style="background:var(--primary); color:#FFF; border:none; padding:6px 10px; border-radius:6px; cursor:pointer;">+ Giỏ</button>
            </div>
          </div>
        </div>

        <!-- Card 5 -->
        <div class="product-card" style="background:#FFF; border:1px solid var(--border-subtle); border-radius:14px; overflow:hidden; display:flex; flex-direction:column;">
          <div style="position:relative; background:#F2ECE2; padding-top:100%;">
            <img src="https://www.sephora.com/productimages/sku/s2033264-main-zoom.jpg" style="position:absolute; inset:0; width:100%; height:100%; object-fit:cover;">
            <span style="position:absolute; top:8px; left:8px; background:#2E6F4E; color:#FFF; font-size:0.7rem; font-weight:700; padding:2px 6px; border-radius:4px;">Repair</span>
          </div>
          <div style="padding:14px; flex:1; display:flex; flex-direction:column;">
            <div style="font-size:0.75rem; color:var(--text-muted); text-transform:uppercase;">Olaplex</div>
            <a href="product-detail.html" style="font-size:0.9rem; font-weight:700; color:var(--text-primary); text-decoration:none; margin:4px 0 6px 0; line-height:1.3;">No. 3 Hair Repair Perfector Treatment</a>
            <div style="font-size:0.8rem; color:#D97706; margin-bottom:8px;">★ 4.6 (7,800)</div>
            <div style="margin-top:auto; display:flex; justify-content:space-between; align-items:center;">
              <span style="font-weight:700; color:var(--primary);" data-price-usd="30.00">$30.00</span>
              <button onclick="addToCart('P428224', 'No. 3 Hair Perfector', 'Olaplex', 30.00, 'https://www.sephora.com/productimages/sku/s2033264-main-zoom.jpg')" style="background:var(--primary); color:#FFF; border:none; padding:6px 10px; border-radius:6px; cursor:pointer;">+ Giỏ</button>
            </div>
          </div>
        </div>

        <!-- Card 6 -->
        <div class="product-card" style="background:#FFF; border:1px solid var(--border-subtle); border-radius:14px; overflow:hidden; display:flex; flex-direction:column;">
          <div style="position:relative; background:#F2ECE2; padding-top:100%;">
            <img src="https://www.sephora.com/productimages/sku/s1802412-main-zoom.jpg" style="position:absolute; inset:0; width:100%; height:100%; object-fit:cover;">
            <span style="position:absolute; top:8px; left:8px; background:var(--accent); color:#FFF; font-size:0.7rem; font-weight:700; padding:2px 6px; border-radius:4px;">Viral</span>
          </div>
          <div style="padding:14px; flex:1; display:flex; flex-direction:column;">
            <div style="font-size:0.75rem; color:var(--text-muted); text-transform:uppercase;">Sol de Janeiro</div>
            <a href="product-detail.html" style="font-size:0.9rem; font-weight:700; color:var(--text-primary); text-decoration:none; margin:4px 0 6px 0; line-height:1.3;">Brazilian Bum Bum Cream Hydrating Body Cream</a>
            <div style="font-size:0.8rem; color:#D97706; margin-bottom:8px;">★ 4.8 (11,400)</div>
            <div style="margin-top:auto; display:flex; justify-content:space-between; align-items:center;">
              <span style="font-weight:700; color:var(--primary);" data-price-usd="48.00">$48.00</span>
              <button onclick="addToCart('P406080', 'Brazilian Bum Bum Cream', 'Sol de Janeiro', 48.00, 'https://www.sephora.com/productimages/sku/s1802412-main-zoom.jpg')" style="background:var(--primary); color:#FFF; border:none; padding:6px 10px; border-radius:6px; cursor:pointer;">+ Giỏ</button>
            </div>
          </div>
        </div>
      </div>

      <!-- Pagination -->
      <div style="display:flex; justify-content:center; align-items:center; gap:8px; margin-top:40px;">
        <button style="padding:8px 16px; border:1px solid #DDD; border-radius:8px; background:#FFF; cursor:pointer;" disabled>‹ Trước</button>
        <button style="padding:8px 14px; border:1px solid var(--primary); border-radius:8px; background:var(--primary); color:#FFF; font-weight:600;">1</button>
        <button style="padding:8px 14px; border:1px solid #DDD; border-radius:8px; background:#FFF; cursor:pointer;">2</button>
        <button style="padding:8px 14px; border:1px solid #DDD; border-radius:8px; background:#FFF; cursor:pointer;">3</button>
        <span>...</span>
        <button style="padding:8px 14px; border:1px solid #DDD; border-radius:8px; background:#FFF; cursor:pointer;">120</button>
        <button style="padding:8px 16px; border:1px solid #DDD; border-radius:8px; background:#FFF; cursor:pointer;">Sau ›</button>
      </div>
    </div>
  </div>
</div>
"""

with open(os.path.join(OUTPUT_DIR, "products.html"), "w", encoding="utf-8") as f:
    f.write(wrap_html("Tất cả sản phẩm — Danh mục & Smart Filter", products_body, "products"))

print("  [OK] Saved products.html")

# ── PAGE 3: product-detail.html ──
pdp_body = """
<div class="container section">
  <!-- Breadcrumb -->
  <div style="font-size:0.85rem; color:var(--text-muted); margin-bottom:24px;">
    <a href="index.html" style="color:var(--text-muted); text-decoration:none;">Trang chủ</a> › 
    <a href="products.html" style="color:var(--text-muted); text-decoration:none;">Skincare</a> › 
    <a href="products.html" style="color:var(--text-muted); text-decoration:none;">Serums</a> › 
    <span style="color:var(--text-primary); font-weight:600;">Niacinamide 10% + Zinc 1%</span>
  </div>

  <!-- PDP Main Grid -->
  <div style="display:grid; grid-template-columns: 1fr 1.2fr; gap:48px; margin-bottom:60px;">
    <!-- Gallery Left -->
    <div>
      <div style="background:#F2ECE2; border-radius:20px; overflow:hidden; margin-bottom:16px;">
        <img id="mainProductImg" src="https://www.sephora.com/productimages/sku/s2031391-main-zoom.jpg" alt="Product Zoom" style="width:100%; height:auto; display:block;">
      </div>
      <div style="display:flex; gap:12px;">
        <img src="https://www.sephora.com/productimages/sku/s2031391-main-zoom.jpg" onclick="document.getElementById('mainProductImg').src=this.src" style="width:70px; height:70px; object-fit:cover; border-radius:10px; cursor:pointer; border:2px solid var(--primary);">
        <img src="https://www.sephora.com/productimages/sku/s2031375-main-zoom.jpg" onclick="document.getElementById('mainProductImg').src=this.src" style="width:70px; height:70px; object-fit:cover; border-radius:10px; cursor:pointer; border:1px solid #DDD;">
        <img src="https://www.sephora.com/productimages/sku/s2210722-main-zoom.jpg" onclick="document.getElementById('mainProductImg').src=this.src" style="width:70px; height:70px; object-fit:cover; border-radius:10px; cursor:pointer; border:1px solid #DDD;">
      </div>
    </div>

    <!-- Product Info Right -->
    <div>
      <div style="font-size:0.9rem; text-transform:uppercase; color:var(--text-muted); font-weight:700; letter-spacing:1px; margin-bottom:6px;">The Ordinary</div>
      <h1 class="display-font" style="font-size:2.2rem; margin:0 0 12px 0; line-height:1.2;">Niacinamide 10% + Zinc 1% Oil Control Serum</h1>
      
      <div style="display:flex; align-items:center; gap:12px; margin-bottom:16px;">
        <span style="color:#D97706; font-size:1.1rem; font-weight:700;">★ 4.6</span>
        <span style="color:var(--text-muted); font-size:0.9rem;">(2,450 đánh giá thực tế)</span>
        <span style="color:var(--text-muted);">•</span>
        <span style="color:var(--accent); font-size:0.9rem; font-weight:600;">❤️ 85,200 Loves</span>
      </div>

      <!-- Price Block with Dual Currency -->
      <div style="background:#FFF; padding:20px; border-radius:16px; border:1px solid var(--border-subtle); margin-bottom:24px;">
        <div style="display:flex; align-items:baseline; gap:16px;">
          <span style="font-size:2rem; font-weight:700; color:var(--primary);" data-price-usd="10.80">$10.80</span>
          <span style="font-size:1.1rem; color:var(--text-muted); font-weight:500;">(≈ 274.000₫)</span>
        </div>
        <div style="font-size:0.85rem; color:#2E6F4E; font-weight:600; margin-top:4px;">
          ✓ Còn hàng (Tồn kho: 85 chai tại kho TP.HCM)
        </div>
      </div>

      <!-- Highlights tags -->
      <div style="display:flex; flex-wrap:wrap; gap:8px; margin-bottom:24px;">
        <span style="background:#EAF3ED; color:#2E6F4E; padding:6px 12px; border-radius:20px; font-size:0.85rem; font-weight:600;">🌿 Clean at Sephora</span>
        <span style="background:#EAF3ED; color:#2E6F4E; padding:6px 12px; border-radius:20px; font-size:0.85rem; font-weight:600;">🐇 Vegan & Cruelty-Free</span>
        <span style="background:#F2ECE2; color:var(--text-primary); padding:6px 12px; border-radius:20px; font-size:0.85rem; font-weight:600;">Good for: Blemishes & Oiliness</span>
        <span style="background:#F2ECE2; color:var(--text-primary); padding:6px 12px; border-radius:20px; font-size:0.85rem; font-weight:600;">Best for: Oily / Combination Skin</span>
      </div>

      <!-- Action buttons -->
      <div style="display:flex; gap:14px; margin-bottom:24px;">
        <button onclick="addToCart('P427417', 'Niacinamide 10% + Zinc 1%', 'The Ordinary', 10.80, 'https://www.sephora.com/productimages/sku/s2031391-main-zoom.jpg')" class="btn btn-primary" style="flex:2; padding:16px; font-size:1.05rem; font-weight:700; background:var(--primary); color:#FFF; border:none; border-radius:12px; cursor:pointer;">
          🛍️ Thêm vào giỏ hàng
        </button>
        <button onclick="showToast('Đã lưu vào danh sách yêu thích! ❤️')" class="btn" style="flex:1; padding:16px; font-size:1rem; font-weight:600; background:#FFF; border:1px solid var(--border-subtle); border-radius:12px; cursor:pointer;">
          ❤️ Yêu thích
        </button>
      </div>

      <!-- Digital Skin ID Match Banner -->
      <div style="background:#F0FDFA; border:1px solid #99F6E4; border-radius:12px; padding:16px; display:flex; gap:12px; align-items:center;">
        <span style="font-size:1.5rem;">🎯</span>
        <div>
          <div style="font-weight:700; color:#0F766E; font-size:0.95rem;">Độ tương thích hồ sơ da: 96%</div>
          <div style="font-size:0.85rem; color:#115E59;">Phù hợp xuất sắc cho làn da Dầu Mụn & Lỗ Chân Lông To của bạn. Không chứa chất trong danh sách dị ứng.</div>
        </div>
      </div>
    </div>
  </div>

  <!-- Deep Scientific Tabs: INCI, Reviews, How to Use -->
  <div style="background:#FFF; border-radius:20px; border:1px solid var(--border-subtle); padding:32px; margin-bottom:60px;">
    <!-- Tab headers -->
    <div style="display:flex; border-bottom:2px solid var(--border-subtle); gap:24px; margin-bottom:24px;">
      <button onclick="switchPdpTab('inci')" id="tabBtnInci" style="padding:12px 4px; border:none; background:none; font-weight:700; font-size:1.05rem; cursor:pointer; color:var(--primary); border-bottom:3px solid var(--primary);">
        🔬 Bảng Phân Tích INCI Khoa Học
      </button>
      <button onclick="switchPdpTab('reviews')" id="tabBtnReviews" style="padding:12px 4px; border:none; background:none; font-weight:700; font-size:1.05rem; cursor:pointer; color:var(--text-muted); border-bottom:3px solid transparent;">
        ⭐ Đánh Giá Người Dùng Gắn Tag Loại Da
      </button>
      <button onclick="switchPdpTab('usage')" id="tabBtnUsage" style="padding:12px 4px; border:none; background:none; font-weight:700; font-size:1.05rem; cursor:pointer; color:var(--text-muted); border-bottom:3px solid transparent;">
        📋 Hướng Dẫn Dùng & Thứ Tự Routine
      </button>
    </div>

    <!-- TAB 1: INCI Content -->
    <div id="pdpTabInci">
      <div style="display:grid; grid-template-columns:repeat(auto-fit, minmax(260px, 1fr)); gap:24px; margin-bottom:32px;">
        <div style="background:#FAF7F2; padding:20px; border-radius:14px; text-align:center;">
          <div style="font-size:2rem; font-weight:800; color:#2E6F4E;">1 / 10</div>
          <div style="font-weight:700; font-size:1rem; margin:4px 0;">Safety Score (Nội Bộ)</div>
          <div style="font-size:0.85rem; color:var(--text-muted);">Mức độ an toàn cao, lành tính chuẩn y khoa</div>
        </div>
        <div style="background:#FAF7F2; padding:20px; border-radius:14px; text-align:center;">
          <div style="font-size:2rem; font-weight:800; color:#0F766E;">0 / 5</div>
          <div style="font-weight:700; font-size:1rem; margin:4px 0;">Comedogenic Rating</div>
          <div style="font-size:0.85rem; color:var(--text-muted);">Hoàn toàn không gây bít tắc lỗ chân lông sinh mụn</div>
        </div>
        <div style="background:#FAF7F2; padding:20px; border-radius:14px; text-align:center;">
          <div style="font-size:2rem; font-weight:800; color:#2563EB;">10%</div>
          <div style="font-weight:700; font-size:1rem; margin:4px 0;">Nồng Độ Niacinamide</div>
          <div style="font-size:0.85rem; color:var(--text-muted);">Nồng độ tối ưu kiểm soát bã nhờn & thu nhỏ lỗ chân lông</div>
        </div>
      </div>

      <!-- Functional Bar Chart Representation -->
      <h4 style="margin:0 0 12px 0;">Phân Bổ Tỷ Lệ Công Năng Thành Phần (Ingredient Function Chart)</h4>
      <div style="background:#F2ECE2; height:24px; border-radius:12px; overflow:hidden; display:flex; margin-bottom:12px;">
        <div style="background:#2E6F4E; width:45%;" title="Kiềm dầu & Kháng viêm 45%"></div>
        <div style="background:#3B82F6; width:30%;" title="Dưỡng ẩm & Hút ẩm 30%"></div>
        <div style="background:#F59E0B; width:15%;" title="Chống oxy hóa 15%"></div>
        <div style="background:#887A70; width:10%;" title="Tá dược & Bảo quản 10%"></div>
      </div>
      <div style="display:flex; flex-wrap:wrap; gap:16px; font-size:0.85rem; margin-bottom:24px;">
        <span style="display:flex; align-items:center; gap:6px;"><span style="width:12px; height:12px; background:#2E6F4E; border-radius:3px; display:inline-block;"></span> Kiềm dầu & Kháng viêm (45%)</span>
        <span style="display:flex; align-items:center; gap:6px;"><span style="width:12px; height:12px; background:#3B82F6; border-radius:3px; display:inline-block;"></span> Dưỡng ẩm & Cấp nước (30%)</span>
        <span style="display:flex; align-items:center; gap:6px;"><span style="width:12px; height:12px; background:#F59E0B; border-radius:3px; display:inline-block;"></span> Chống oxy hóa (15%)</span>
        <span style="display:flex; align-items:center; gap:6px;"><span style="width:12px; height:12px; background:#887A70; border-radius:3px; display:inline-block;"></span> Tá dược lành tính (10%)</span>
      </div>

      <!-- Ingredient Table -->
      <table style="width:100%; border-collapse:collapse; font-size:0.9rem;">
        <thead>
          <tr style="border-bottom:2px solid var(--border-subtle); text-align:left; color:var(--text-muted);">
            <th style="padding:10px 0;">Thành phần (INCI)</th>
            <th style="padding:10px;">Công năng chính</th>
            <th style="padding:10px; text-align:center;">Safety Score</th>
            <th style="padding:10px; text-align:center;">Comedogenic</th>
          </tr>
        </thead>
        <tbody>
          <tr style="border-bottom:1px solid #EEE;">
            <td style="padding:12px 0; font-weight:700;">Aqua (Water)</td>
            <td style="padding:12px;">Dung môi hòa tan lành tính</td>
            <td style="padding:12px; text-align:center; color:#2E6F4E; font-weight:700;">1</td>
            <td style="padding:12px; text-align:center;">0</td>
          </tr>
          <tr style="border-bottom:1px solid #EEE;">
            <td style="padding:12px 0; font-weight:700;">Niacinamide (Vitamin B3)</td>
            <td style="padding:12px;">Kiểm soát bã nhờn, làm sáng da, mờ thâm mụn</td>
            <td style="padding:12px; text-align:center; color:#2E6F4E; font-weight:700;">1</td>
            <td style="padding:12px; text-align:center;">0</td>
          </tr>
          <tr style="border-bottom:1px solid #EEE;">
            <td style="padding:12px 0; font-weight:700;">Zinc PCA</td>
            <td style="padding:12px;">Kháng khuẩn P.acnes, cân bằng dầu thừa</td>
            <td style="padding:12px; text-align:center; color:#2E6F4E; font-weight:700;">1</td>
            <td style="padding:12px; text-align:center;">0</td>
          </tr>
          <tr style="border-bottom:1px solid #EEE;">
            <td style="padding:12px 0; font-weight:700;">Dimethyl Isosorbide</td>
            <td style="padding:12px;">Tăng cường thẩm thấu hoạt chất vào sâu biểu bì</td>
            <td style="padding:12px; text-align:center; color:#2E6F4E; font-weight:700;">1</td>
            <td style="padding:12px; text-align:center;">0</td>
          </tr>
          <tr>
            <td style="padding:12px 0; font-weight:700;">Phenoxyethanol</td>
            <td style="padding:12px;">Chất bảo quản kháng khuẩn đạt chuẩn EWG xanh</td>
            <td style="padding:12px; text-align:center; color:#D97706; font-weight:700;">3</td>
            <td style="padding:12px; text-align:center;">0</td>
          </tr>
        </tbody>
      </table>
    </div>

    <!-- TAB 2: Reviews -->
    <div id="pdpTabReviews" style="display:none;">
      <div style="display:flex; flex-direction:column; gap:20px;">
        <div style="background:#FAF7F2; padding:20px; border-radius:14px;">
          <div style="display:flex; justify-content:space-between; margin-bottom:8px;">
            <span style="font-weight:700;">Nguyễn Phương Thảo</span>
            <span style="background:#EAF3ED; color:#2E6F4E; font-size:0.75rem; font-weight:700; padding:4px 8px; border-radius:12px;">Loại da: Hỗn hợp thiên dầu (Combination)</span>
          </div>
          <div style="color:#D97706; font-size:0.9rem; margin-bottom:6px;">★★★★★ (5/5)</div>
          <p style="margin:0; font-size:0.95rem; line-height:1.5;">Mình dùng sau 2 tuần thì vùng chữ T bớt tiết dầu hẳn, mụn sưng đỏ gom cồi nhanh. Đặc biệt kết cấu thấm cực nhanh không gây vón cục.</p>
        </div>

        <div style="background:#FAF7F2; padding:20px; border-radius:14px;">
          <div style="display:flex; justify-content:space-between; margin-bottom:8px;">
            <span style="font-weight:700;">Trần Hải Đăng</span>
            <span style="background:#EAF3ED; color:#2E6F4E; font-size:0.75rem; font-weight:700; padding:4px 8px; border-radius:12px;">Loại da: Da dầu mụn (Oily Acne)</span>
          </div>
          <div style="color:#D97706; font-size:0.9rem; margin-bottom:6px;">★★★★★ (5/5)</div>
          <p style="margin:0; font-size:0.95rem; line-height:1.5;">Sản phẩm chân ái cho nam giới da dầu. Giá vừa túi tiền sinh viên mà chất lượng ngang ngửa các dòng serum cao cấp.</p>
        </div>
      </div>
    </div>

    <!-- TAB 3: Usage & Conflict Warning -->
    <div id="pdpTabUsage" style="display:none;">
      <div class="conflict-banner">
        <span class="conflict-banner-icon">⚠️</span>
        <div>
          <h4>Cảnh Báo Xung Đột Hoạt Chất (Conflict Detector)</h4>
          <p>Không nên dùng chung Niacinamide nồng độ cao (10%) với <strong>Vitamin C nguyên chất (L-Ascorbic Acid)</strong> hoặc <strong>AHA/BHA nồng độ cao</strong> trong cùng một buổi để tránh hiện tượng đỏ da châm chích. Nên chia Niacinamide dùng buổi sáng và Acid/Retinol dùng buổi tối.</p>
        </div>
      </div>
      <h4 style="margin:20px 0 10px 0;">Thứ Tự Khuyên Dùng Trong Chu Trình Skincare:</h4>
      <ol style="line-height:1.8; color:var(--text-secondary); margin:0; padding-left:20px;">
        <li><strong>Bước 1:</strong> Rửa sạch mặt với Sữa rửa mặt dịu nhẹ pH 5.5</li>
        <li><strong>Bước 2:</strong> Cân bằng da bằng Toner không cồn</li>
        <li><strong>Bước 3:</strong> Lấy 3 - 4 giọt Serum Niacinamide thoa đều khắp mặt, vỗ nhẹ 30 giây</li>
        <li><strong>Bước 4:</strong> Khóa ẩm bằng Kem dưỡng dạng gel mỏng nhẹ</li>
      </ol>
    </div>
  </div>

  <!-- Frequently Bought Together (Apriori Rules) -->
  <section style="background:#FFF; border-radius:20px; border:1px solid var(--border-subtle); padding:32px; margin-bottom:60px;">
    <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:20px;">
      <div>
        <span style="color:var(--accent); font-weight:700; font-size:0.85rem; text-transform:uppercase;">Khai Phá Dữ Liệu Apriori</span>
        <h3 class="display-font" style="font-size:1.6rem; margin:2px 0 0 0;">Thường Được Mua & Kết Hợp Cùng</h3>
      </div>
      <span style="background:#FEF3C7; color:#B45309; font-size:0.85rem; font-weight:700; padding:6px 12px; border-radius:12px;">Combo Tiết Kiệm 5%</span>
    </div>

    <div style="display:flex; align-items:center; gap:20px; flex-wrap:wrap;">
      <!-- Main item -->
      <div style="flex:1; min-width:180px; text-align:center; padding:16px; border:1px solid var(--border-subtle); border-radius:12px;">
        <img src="https://www.sephora.com/productimages/sku/s2031391-main-zoom.jpg" style="width:80px; height:80px; object-fit:cover; border-radius:10px;">
        <div style="font-size:0.85rem; font-weight:700; margin:8px 0 4px 0;">Niacinamide 10% + Zinc 1%</div>
        <div style="color:var(--primary); font-weight:700;" data-price-usd="10.80">$10.80</div>
      </div>
      <div style="font-size:1.5rem; color:var(--text-muted);">+</div>
      <!-- Add-on item 1 -->
      <div style="flex:1; min-width:180px; text-align:center; padding:16px; border:1px solid var(--border-subtle); border-radius:12px;">
        <img src="https://www.sephora.com/productimages/sku/s2031375-main-zoom.jpg" style="width:80px; height:80px; object-fit:cover; border-radius:10px;">
        <div style="font-size:0.85rem; font-weight:700; margin:8px 0 4px 0;">Hyaluronic Acid 2% + B5</div>
        <div style="color:var(--primary); font-weight:700;" data-price-usd="8.90">$8.90</div>
      </div>
      <div style="font-size:1.5rem; color:var(--text-muted);">=</div>
      <!-- Combo Action Box -->
      <div style="flex:1.2; min-width:240px; background:#FAF7F2; padding:20px; border-radius:16px; text-align:center;">
        <div style="font-size:0.9rem; color:var(--text-muted);">Tổng giá trị combo (2 món):</div>
        <div style="font-size:1.6rem; font-weight:800; color:var(--primary); margin:6px 0;" data-price-usd="18.70">$18.70</div>
        <button onclick="addToCart('P427417', 'Niacinamide 10%', 'The Ordinary', 10.80, 'https://www.sephora.com/productimages/sku/s2031391-main-zoom.jpg'); addToCart('P427419', 'Hyaluronic Acid 2%', 'The Ordinary', 8.90, 'https://www.sephora.com/productimages/sku/s2031375-main-zoom.jpg');" class="btn btn-primary" style="width:100%; padding:12px; background:var(--accent); color:#FFF; border:none; border-radius:10px; font-weight:700; cursor:pointer;">
          Thêm cả combo vào giỏ (Giảm 5%)
        </button>
      </div>
    </div>
  </section>
</div>

<script>
function switchPdpTab(tab) {
  document.getElementById('pdpTabInci').style.display = tab === 'inci' ? 'block' : 'none';
  document.getElementById('pdpTabReviews').style.display = tab === 'reviews' ? 'block' : 'none';
  document.getElementById('pdpTabUsage').style.display = tab === 'usage' ? 'block' : 'none';

  document.getElementById('tabBtnInci').style.color = tab === 'inci' ? 'var(--primary)' : 'var(--text-muted)';
  document.getElementById('tabBtnInci').style.borderBottomColor = tab === 'inci' ? 'var(--primary)' : 'transparent';
  document.getElementById('tabBtnReviews').style.color = tab === 'reviews' ? 'var(--primary)' : 'var(--text-muted)';
  document.getElementById('tabBtnReviews').style.borderBottomColor = tab === 'reviews' ? 'var(--primary)' : 'transparent';
  document.getElementById('tabBtnUsage').style.color = tab === 'usage' ? 'var(--primary)' : 'var(--text-muted)';
  document.getElementById('tabBtnUsage').style.borderBottomColor = tab === 'usage' ? 'var(--primary)' : 'transparent';
}
</script>
"""

with open(os.path.join(OUTPUT_DIR, "product-detail.html"), "w", encoding="utf-8") as f:
    f.write(wrap_html("Chi tiết sản phẩm & Phân tích INCI", pdp_body, "products"))

print("  [OK] Saved product-detail.html")

# ── PAGE 4: skin-quiz.html (Interactive Quiz & Routine Builder) ──
quiz_body = """
<div class="container section" style="max-width:800px;">
  <div style="text-align:center; margin-bottom:40px;">
    <span style="background:rgba(74,55,40,0.08); padding:6px 16px; border-radius:20px; font-size:0.85rem; font-weight:700; color:var(--primary);">
      CHẨN ĐOÁN DA LIỄU AI
    </span>
    <h1 class="display-font" style="font-size:2.6rem; margin:10px 0 8px 0;">Skin Quiz 4 Tầng</h1>
    <p style="color:var(--text-muted); margin:0;">Trả lời 4 câu hỏi nhanh để hệ thống trích xuất chu trình Routine Sáng / Tối tương thích nhất</p>
  </div>

  <div id="quizContainer" style="background:#FFF; padding:40px; border-radius:24px; border:1px solid var(--border-subtle); box-shadow:0 10px 30px rgba(0,0,0,0.04);">
    <!-- Step 1 -->
    <div id="quizStep1">
      <div style="font-size:0.85rem; font-weight:700; color:var(--accent); margin-bottom:8px;">BƯỚC 1 / 4</div>
      <h3 style="margin:0 0 20px 0; font-size:1.4rem;">Làn da của bạn thuộc loại nào sau đây?</h3>
      <div style="display:grid; grid-template-columns:1fr 1fr; gap:16px;">
        <button onclick="nextQuizStep(2)" style="padding:20px; text-align:left; border:1px solid var(--border-subtle); border-radius:14px; background:#FAF7F2; cursor:pointer;">
          <div style="font-size:1.8rem;">✨</div>
          <div style="font-weight:700; margin-top:6px;">Da dầu (Oily)</div>
          <div style="font-size:0.8rem; color:var(--text-muted);">Bóng nhờn toàn mặt, lỗ chân lông to</div>
        </button>
        <button onclick="nextQuizStep(2)" style="padding:20px; text-align:left; border:1px solid var(--border-subtle); border-radius:14px; background:#FAF7F2; cursor:pointer;">
          <div style="font-size:1.8rem;">💧</div>
          <div style="font-weight:700; margin-top:6px;">Da hỗn hợp (Combination)</div>
          <div style="font-size:0.8rem; color:var(--text-muted);">Dầu vùng chữ T, khô hoặc bình thường 2 bên má</div>
        </button>
        <button onclick="nextQuizStep(2)" style="padding:20px; text-align:left; border:1px solid var(--border-subtle); border-radius:14px; background:#FAF7F2; cursor:pointer;">
          <div style="font-size:1.8rem;">🌾</div>
          <div style="font-weight:700; margin-top:6px;">Da khô (Dry)</div>
          <div style="font-size:0.8rem; color:var(--text-muted);">Căng rát, bong tróc, thiếu ẩm</div>
        </button>
        <button onclick="nextQuizStep(2)" style="padding:20px; text-align:left; border:1px solid var(--border-subtle); border-radius:14px; background:#FAF7F2; cursor:pointer;">
          <div style="font-size:1.8rem;">🌸</div>
          <div style="font-weight:700; margin-top:6px;">Da nhạy cảm (Sensitive)</div>
          <div style="font-size:0.8rem; color:var(--text-muted);">Dễ ửng đỏ, ngứa ngáy hoặc dị ứng hóa mỹ phẩm</div>
        </button>
      </div>
    </div>

    <!-- Step 2 -->
    <div id="quizStep2" style="display:none;">
      <div style="font-size:0.85rem; font-weight:700; color:var(--accent); margin-bottom:8px;">BƯỚC 2 / 4</div>
      <h3 style="margin:0 0 20px 0; font-size:1.4rem;">Vấn đề lớn nhất làn da bạn đang gặp phải?</h3>
      <div style="display:flex; flex-direction:column; gap:12px;">
        <button onclick="nextQuizStep(3)" style="padding:16px; text-align:left; border:1px solid var(--border-subtle); border-radius:12px; background:#FAF7F2; font-weight:600; cursor:pointer;">
          🔴 Mụn bọc, mụn ẩn & sợi bã nhờn
        </button>
        <button onclick="nextQuizStep(3)" style="padding:16px; text-align:left; border:1px solid var(--border-subtle); border-radius:12px; background:#FAF7F2; font-weight:600; cursor:pointer;">
          🌑 Thâm sạm, da xỉn màu & không đều màu
        </button>
        <button onclick="nextQuizStep(3)" style="padding:16px; text-align:left; border:1px solid var(--border-subtle); border-radius:12px; background:#FAF7F2; font-weight:600; cursor:pointer;">
          ⏳ Lão hóa, nếp nhăn & kém đàn hồi
        </button>
        <button onclick="nextQuizStep(3)" style="padding:16px; text-align:left; border:1px solid var(--border-subtle); border-radius:12px; background:#FAF7F2; font-weight:600; cursor:pointer;">
          💦 Da thiếu nước, khô ráp & tổn thương hàng rào
        </button>
      </div>
    </div>

    <!-- Step 3 -->
    <div id="quizStep3" style="display:none;">
      <div style="font-size:0.85rem; font-weight:700; color:var(--accent); margin-bottom:8px;">BƯỚC 3 / 4</div>
      <h3 style="margin:0 0 20px 0; font-size:1.4rem;">Khoảng ngân sách dự kiến cho mỗi sản phẩm?</h3>
      <div style="display:grid; grid-template-columns:1fr 1fr; gap:16px;">
        <button onclick="finishQuiz()" style="padding:20px; text-align:center; border:1px solid var(--border-subtle); border-radius:14px; background:#FAF7F2; cursor:pointer;">
          <div style="font-size:1.4rem; font-weight:700;">Dưới $20</div>
          <div style="font-size:0.85rem; color:var(--text-muted);">(Dưới 500.000₫)</div>
        </button>
        <button onclick="finishQuiz()" style="padding:20px; text-align:center; border:1px solid var(--border-subtle); border-radius:14px; background:#FAF7F2; cursor:pointer;">
          <div style="font-size:1.4rem; font-weight:700;">$20 - $50</div>
          <div style="font-size:0.85rem; color:var(--text-muted);">(500.000₫ - 1.250.000₫)</div>
        </button>
        <button onclick="finishQuiz()" style="padding:20px; text-align:center; border:1px solid var(--border-subtle); border-radius:14px; background:#FAF7F2; cursor:pointer;">
          <div style="font-size:1.4rem; font-weight:700;">$50 - $100</div>
          <div style="font-size:0.85rem; color:var(--text-muted);">(1.250.000₫ - 2.500.000₫)</div>
        </button>
        <button onclick="finishQuiz()" style="padding:20px; text-align:center; border:1px solid var(--border-subtle); border-radius:14px; background:#FAF7F2; cursor:pointer;">
          <div style="font-size:1.4rem; font-weight:700;">Không giới hạn</div>
          <div style="font-size:0.85rem; color:var(--text-muted);">(Dòng High-End)</div>
        </button>
      </div>
    </div>

    <!-- Results: Routine Builder Output -->
    <div id="quizResults" style="display:none;">
      <div style="text-align:center; margin-bottom:28px;">
        <span style="font-size:2.5rem;">🎉</span>
        <h3 style="font-size:1.8rem; margin:8px 0 4px 0;">Chu Trình Routine Đề Xuất Cho Bạn</h3>
        <p style="color:var(--text-muted); margin:0;">Hồ sơ: <strong>Da Hỗn Hợp Thiên Dầu • Mụn Ẩn & Thâm</strong> (Độ khớp: 96%)</p>
      </div>

      <!-- Day & Night Routine -->
      <div style="display:flex; flex-direction:column; gap:16px; margin-bottom:24px;">
        <div style="display:flex; gap:16px; padding:16px; background:#FAF7F2; border-radius:14px; align-items:center;">
          <span style="background:var(--primary); color:#FFF; font-weight:700; width:30px; height:30px; border-radius:50%; display:flex; align-items:center; justify-content:center; flex-shrink:0;">1</span>
          <img src="https://www.sephora.com/productimages/sku/s2031391-main-zoom.jpg" style="width:60px; height:60px; object-fit:cover; border-radius:10px;">
          <div style="flex:1;">
            <div style="font-size:0.8rem; color:var(--text-muted);">Sáng & Tối • Bước Đặc Trị</div>
            <div style="font-weight:700; font-size:0.95rem;">Niacinamide 10% + Zinc 1% Oil Control</div>
            <div style="color:var(--primary); font-weight:700;" data-price-usd="10.80">$10.80</div>
          </div>
        </div>

        <div style="display:flex; gap:16px; padding:16px; background:#FAF7F2; border-radius:14px; align-items:center;">
          <span style="background:var(--primary); color:#FFF; font-weight:700; width:30px; height:30px; border-radius:50%; display:flex; align-items:center; justify-content:center; flex-shrink:0;">2</span>
          <img src="https://www.sephora.com/productimages/sku/s2031375-main-zoom.jpg" style="width:60px; height:60px; object-fit:cover; border-radius:10px;">
          <div style="flex:1;">
            <div style="font-size:0.8rem; color:var(--text-muted);">Sáng & Tối • Cấp Nước</div>
            <div style="font-weight:700; font-size:0.95rem;">Hyaluronic Acid 2% + B5 Serum</div>
            <div style="color:var(--primary); font-weight:700;" data-price-usd="8.90">$8.90</div>
          </div>
        </div>
      </div>

      <!-- Chat-to-Cart Action Button -->
      <button onclick="addToCart('P427417', 'Niacinamide 10%', 'The Ordinary', 10.80, 'https://www.sephora.com/productimages/sku/s2031391-main-zoom.jpg'); addToCart('P427419', 'Hyaluronic Acid 2%', 'The Ordinary', 8.90, 'https://www.sephora.com/productimages/sku/s2031375-main-zoom.jpg');" class="btn btn-primary" style="width:100%; padding:16px; background:var(--accent); color:#FFF; border:none; border-radius:12px; font-size:1.05rem; font-weight:700; cursor:pointer;">
        🛍️ Thêm toàn bộ Routine vào giỏ hàng (Ưu đãi Combo giảm 5%)
      </button>
    </div>
  </div>
</div>

<script>
function nextQuizStep(step) {
  document.getElementById('quizStep1').style.display = 'none';
  document.getElementById('quizStep2').style.display = 'none';
  document.getElementById('quizStep3').style.display = 'none';
  if (step === 2) document.getElementById('quizStep2').style.display = 'block';
  if (step === 3) document.getElementById('quizStep3').style.display = 'block';
}

function finishQuiz() {
  document.getElementById('quizStep3').style.display = 'none';
  document.getElementById('quizResults').style.display = 'block';
  showToast('Chẩn đoán hoàn tất! Đã xây dựng Routine cho bạn ✨');
}
</script>
"""

with open(os.path.join(OUTPUT_DIR, "skin-quiz.html"), "w", encoding="utf-8") as f:
    f.write(wrap_html("Skin Quiz 4 Tầng — Chẩn đoán da & Routine Builder", quiz_body, "explore"))

print("  [OK] Saved skin-quiz.html")

# ── PAGE 5: ingredient-analyzer.html ──
analyzer_body = """
<div class="container section" style="max-width:900px;">
  <div style="text-align:center; margin-bottom:32px;">
    <span style="background:rgba(74,55,40,0.08); padding:6px 16px; border-radius:20px; font-size:0.85rem; font-weight:700; color:var(--primary);">
      KHOA HỌC DƯỢC MỸ PHẨM
    </span>
    <h1 class="display-font" style="font-size:2.5rem; margin:10px 0 8px 0;">Phân Tích Bảng Thành Phần (INCI)</h1>
    <p style="color:var(--text-muted); margin:0;">Dán toàn bộ danh sách thành phần trên vỏ hộp để nhận diện chất gây mụn, chất kích ứng và hoạt chất có lợi</p>
  </div>

  <div style="background:#FFF; padding:32px; border-radius:20px; border:1px solid var(--border-subtle); margin-bottom:32px;">
    <textarea id="inciInput" rows="5" placeholder="Dán danh sách thành phần tại đây (vd: Water, Niacinamide, Glycerin, Salicylic Acid, Fragrance...)" style="width:100%; padding:16px; border:1px solid #DDD; border-radius:12px; box-sizing:border-box; font-family:inherit; font-size:0.95rem; line-height:1.5; margin-bottom:16px;">Aqua (Water), Niacinamide, Pentylene Glycol, Zinc PCA, Dimethyl Isosorbide, Tamarindus Indica Seed Gum, Xanthan Gum, Isoceteth-20, Ethoxydiglycol, Phenoxyethanol, Chlorphenesin.</textarea>
    
    <div style="display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:12px;">
      <div style="display:flex; gap:8px;">
        <button onclick="document.getElementById('inciInput').value='Water, Glycerin, Niacinamide, Ceramide NP, Hyaluronic Acid, Centella Asiatica Extract, Dimethicone';" style="font-size:0.8rem; padding:6px 12px; border:1px solid #DDD; border-radius:20px; background:#FAF7F2; cursor:pointer;">Mẫu Serum Phục Hồi</button>
        <button onclick="document.getElementById('inciInput').value='Alcohol Denat, Parfum (Fragrance), Salicylic Acid, Mineral Oil, Isopropyl Myristate, Red 40';" style="font-size:0.8rem; padding:6px 12px; border:1px solid #DDD; border-radius:20px; background:#FAF7F2; cursor:pointer;">Mẫu Chứa Kích Ứng</button>
      </div>
      <button onclick="analyzeInci()" class="btn btn-primary" style="padding:12px 28px; background:var(--primary); color:#FFF; border:none; border-radius:10px; font-weight:700; cursor:pointer;">
        🔬 Phân tích ngay
      </button>
    </div>
  </div>

  <!-- Analysis Results -->
  <div id="analyzerResults" style="background:#FFF; padding:32px; border-radius:20px; border:1px solid var(--border-subtle);">
    <h3 style="margin:0 0 20px 0; font-size:1.3rem;">Kết Quả Phân Tích Độ An Toàn</h3>
    
    <div style="display:grid; grid-template-columns:repeat(auto-fit, minmax(200px, 1fr)); gap:16px; margin-bottom:28px;">
      <div style="background:#F0FDFA; padding:16px; border-radius:12px; border:1px solid #99F6E4;">
        <div style="font-size:1.8rem; font-weight:800; color:#0F766E;">11 / 11</div>
        <div style="font-size:0.85rem; color:#115E59; font-weight:600;">Thành phần nhận diện</div>
      </div>
      <div style="background:#ECFDF5; padding:16px; border-radius:12px; border:1px solid #A7F3D0;">
        <div style="font-size:1.8rem; font-weight:800; color:#059669;">0</div>
        <div style="font-size:0.85rem; color:#065F46; font-weight:600;">Chất bít tắc Comedogenic</div>
      </div>
      <div style="background:#FEF2F2; padding:16px; border-radius:12px; border:1px solid #FECACA;">
        <div style="font-size:1.8rem; font-weight:800; color:#DC2626;">0</div>
        <div style="font-size:0.85rem; color:#991B1B; font-weight:600;">Cồn khô & Hương liệu</div>
      </div>
      <div style="background:#FAF7F2; padding:16px; border-radius:12px; border:1px solid #E5E7EB;">
        <div style="font-size:1.8rem; font-weight:800; color:var(--primary);">1 / 10</div>
        <div style="font-size:0.85rem; color:var(--text-secondary); font-weight:600;">EWG Average Score</div>
      </div>
    </div>

    <!-- Active compounds details -->
    <h4 style="margin:0 0 12px 0;">Hoạt Chất Nổi Bật Được Tìm Thấy:</h4>
    <div style="display:flex; flex-direction:column; gap:12px;">
      <div style="padding:14px; background:#FAF7F2; border-radius:12px; display:flex; justify-content:space-between; align-items:center;">
        <div>
          <span style="font-weight:700;">Niacinamide (Vitamin B3)</span>
          <span style="font-size:0.8rem; color:var(--text-muted); display:block;">Kiểm soát bã nhờn, làm sáng đều màu da, thu nhỏ lỗ chân lông</span>
        </div>
        <span style="background:#EAF3ED; color:#2E6F4E; font-size:0.8rem; font-weight:700; padding:4px 10px; border-radius:20px;">Safety: 1 (Lành tính)</span>
      </div>

      <div style="padding:14px; background:#FAF7F2; border-radius:12px; display:flex; justify-content:space-between; align-items:center;">
        <div>
          <span style="font-weight:700;">Zinc PCA</span>
          <span style="font-size:0.8rem; color:var(--text-muted); display:block;">Muối kẽm kháng viêm mụn và giảm bóng nhờn</span>
        </div>
        <span style="background:#EAF3ED; color:#2E6F4E; font-size:0.8rem; font-weight:700; padding:4px 10px; border-radius:20px;">Safety: 1 (Lành tính)</span>
      </div>
    </div>
  </div>
</div>

<script>
function analyzeInci() {
  showToast('Đã quét và phân tích xong bảng thành phần! 🔬');
}
</script>
"""

with open(os.path.join(OUTPUT_DIR, "ingredient-analyzer.html"), "w", encoding="utf-8") as f:
    f.write(wrap_html("Phân tích thành phần mỹ phẩm (INCI)", analyzer_body, "explore"))

print("  [OK] Saved ingredient-analyzer.html")

# ── PAGE 6: compare.html ──
compare_body = """
<div class="container section">
  <div style="text-align:center; margin-bottom:36px;">
    <h1 class="display-font" style="font-size:2.4rem; margin:0 0 8px 0;">So Sánh Mỹ Phẩm Side-by-Side</h1>
    <p style="color:var(--text-muted); margin:0;">Đối chiếu chi tiết công năng, thành phần, giá thành và đánh giá an toàn giữa các sản phẩm</p>
  </div>

  <div style="background:#FFF; border-radius:20px; border:1px solid var(--border-subtle); overflow-x:auto;">
    <table style="width:100%; border-collapse:collapse; min-width:700px; text-align:center;">
      <thead>
        <tr style="border-bottom:2px solid var(--border-subtle); background:#FAF7F2;">
          <th style="padding:20px; text-align:left; width:25%;">Tiêu chí so sánh</th>
          <th style="padding:20px; width:37%;">
            <img src="https://www.sephora.com/productimages/sku/s2031391-main-zoom.jpg" style="width:90px; height:90px; object-fit:cover; border-radius:12px; margin-bottom:8px;">
            <div style="font-weight:700; font-size:1rem;">Niacinamide 10% + Zinc 1%</div>
            <div style="font-size:0.8rem; color:var(--text-muted);">The Ordinary</div>
          </th>
          <th style="padding:20px; width:38%;">
            <img src="https://www.sephora.com/productimages/sku/s2031375-main-zoom.jpg" style="width:90px; height:90px; object-fit:cover; border-radius:12px; margin-bottom:8px;">
            <div style="font-weight:700; font-size:1rem;">Hyaluronic Acid 2% + B5</div>
            <div style="font-size:0.8rem; color:var(--text-muted);">The Ordinary</div>
          </th>
        </tr>
      </thead>
      <tbody style="font-size:0.95rem;">
        <tr style="border-bottom:1px solid #EEE;">
          <td style="padding:16px 20px; text-align:left; font-weight:700; color:var(--text-secondary);">Giá bán niêm yết</td>
          <td style="padding:16px; font-weight:700; color:var(--primary);" data-price-usd="10.80">$10.80 (≈ 274.000₫)</td>
          <td style="padding:16px; font-weight:700; color:var(--primary);" data-price-usd="8.90">$8.90 (≈ 226.000₫)</td>
        </tr>
        <tr style="border-bottom:1px solid #EEE;">
          <td style="padding:16px 20px; text-align:left; font-weight:700; color:var(--text-secondary);">Công năng chủ đạo</td>
          <td style="padding:16px;">Kiềm dầu, thu nhỏ lỗ chân lông & giảm thâm</td>
          <td style="padding:16px;">Cấp nước đa tầng, phục hồi màng ẩm & căng bóng</td>
        </tr>
        <tr style="border-bottom:1px solid #EEE;">
          <td style="padding:16px 20px; text-align:left; font-weight:700; color:var(--text-secondary);">Loại da tối ưu</td>
          <td style="padding:16px;">Da dầu, da hỗn hợp thiên dầu</td>
          <td style="padding:16px;">Mọi loại da (Đặc biệt da khô & mất nước)</td>
        </tr>
        <tr style="border-bottom:1px solid #EEE;">
          <td style="padding:16px 20px; text-align:left; font-weight:700; color:var(--text-secondary);">Đánh giá sao (Bayesian)</td>
          <td style="padding:16px; color:#D97706; font-weight:700;">★ 4.6 / 5 (2,450 reviews)</td>
          <td style="padding:16px; color:#D97706; font-weight:700;">★ 4.5 / 5 (3,100 reviews)</td>
        </tr>
        <tr style="border-bottom:1px solid #EEE;">
          <td style="padding:16px 20px; text-align:left; font-weight:700; color:var(--text-secondary);">Điểm an toàn Safety Score</td>
          <td style="padding:16px; color:#2E6F4E; font-weight:700;">1 / 10 (Rất lành tính)</td>
          <td style="padding:16px; color:#2E6F4E; font-weight:700;">1 / 10 (Rất lành tính)</td>
        </tr>
        <tr style="border-bottom:1px solid #EEE;">
          <td style="padding:16px 20px; text-align:left; font-weight:700; color:var(--text-secondary);">Độ bít tắc Comedogenic</td>
          <td style="padding:16px;">0 / 5 (Không bít tắc)</td>
          <td style="padding:16px;">0 / 5 (Không bít tắc)</td>
        </tr>
        <tr>
          <td style="padding:20px; text-align:left; font-weight:700; color:var(--text-secondary);">Hành động</td>
          <td style="padding:20px;">
            <button onclick="addToCart('P427417', 'Niacinamide 10%', 'The Ordinary', 10.80, 'https://www.sephora.com/productimages/sku/s2031391-main-zoom.jpg')" class="btn btn-primary" style="padding:10px 20px; background:var(--primary); color:#FFF; border:none; border-radius:8px; font-weight:600; cursor:pointer;">
              Chọn mua Niacinamide
            </button>
          </td>
          <td style="padding:20px;">
            <button onclick="addToCart('P427419', 'Hyaluronic Acid 2%', 'The Ordinary', 8.90, 'https://www.sephora.com/productimages/sku/s2031375-main-zoom.jpg')" class="btn btn-primary" style="padding:10px 20px; background:var(--primary); color:#FFF; border:none; border-radius:8px; font-weight:600; cursor:pointer;">
              Chọn mua HA 2%
            </button>
          </td>
        </tr>
      </tbody>
    </table>
  </div>
</div>
"""

with open(os.path.join(OUTPUT_DIR, "compare.html"), "w", encoding="utf-8") as f:
    f.write(wrap_html("So sánh sản phẩm side-by-side", compare_body, "explore"))

print("  [OK] Saved compare.html")

# ── PAGE 7: cart.html (Cart with Conflict Alert & Vouchers) ──
cart_body = """
<div class="container section" style="max-width:960px;">
  <div style="text-align:center; margin-bottom:32px;">
    <h1 class="display-font" style="font-size:2.4rem; margin:0 0 6px 0;">Giỏ Hàng Của Bạn</h1>
    <p style="color:var(--text-muted); margin:0;">Kiểm tra danh mục sản phẩm, xung đột hoạt chất và áp dụng voucher đa tầng</p>
  </div>

  <!-- Smart Conflict Detector Alert Banner -->
  <div class="conflict-banner">
    <span class="conflict-banner-icon">⚠️</span>
    <div>
      <h4>Phát Hiện Xung Đột Hoạt Chất (Smart Conflict Detector)</h4>
      <p>
        Giỏ hàng của bạn đang có <strong>AHA 30% + BHA 2% Peeling</strong> và <strong>Niacinamide 10%</strong>. Chuyên gia AI khuyến cáo: Không nên dùng chung 2 sản phẩm nồng độ cao này cùng một buổi. Hãy dùng Niacinamide buổi sáng và Peeling 1 lần/tuần vào buổi tối!
      </p>
    </div>
  </div>

  <div style="display:grid; grid-template-columns:1fr 340px; gap:32px;">
    <!-- Items List -->
    <div style="background:#FFF; padding:24px; border-radius:20px; border:1px solid var(--border-subtle);">
      <h3 style="margin:0 0 20px 0; font-size:1.2rem; border-bottom:1px solid var(--border-subtle); padding-bottom:12px;">2 Sản phẩm trong giỏ</h3>
      
      <!-- Item 1 -->
      <div style="display:flex; gap:16px; padding:16px 0; border-bottom:1px solid #EEE; align-items:center;">
        <img src="https://www.sephora.com/productimages/sku/s2031391-main-zoom.jpg" style="width:75px; height:75px; object-fit:cover; border-radius:12px; background:#F2ECE2;">
        <div style="flex:1;">
          <div style="font-size:0.75rem; text-transform:uppercase; color:var(--text-muted);">The Ordinary</div>
          <a href="product-detail.html" style="font-weight:700; color:var(--text-primary); text-decoration:none; font-size:0.95rem;">Niacinamide 10% + Zinc 1% Oil Control Serum</a>
          <div style="font-weight:700; color:var(--primary); margin-top:4px;" data-price-usd="10.80">$10.80</div>
        </div>
        <div style="display:flex; align-items:center; gap:8px;">
          <button style="width:28px; height:28px; border:1px solid #DDD; border-radius:6px; background:#FFF; cursor:pointer;">-</button>
          <span style="font-weight:700;">1</span>
          <button style="width:28px; height:28px; border:1px solid #DDD; border-radius:6px; background:#FFF; cursor:pointer;">+</button>
        </div>
        <button style="background:none; border:none; color:#B85D3B; cursor:pointer; font-size:1.2rem;" onclick="showToast('Đã xóa sản phẩm khỏi giỏ hàng')">✕</button>
      </div>

      <!-- Item 2 -->
      <div style="display:flex; gap:16px; padding:16px 0; align-items:center;">
        <img src="https://www.sephora.com/productimages/sku/s2210722-main-zoom.jpg" style="width:75px; height:75px; object-fit:cover; border-radius:12px; background:#F2ECE2;">
        <div style="flex:1;">
          <div style="font-size:0.75rem; text-transform:uppercase; color:var(--text-muted);">The Ordinary</div>
          <a href="product-detail.html" style="font-weight:700; color:var(--text-primary); text-decoration:none; font-size:0.95rem;">AHA 30% + BHA 2% Exfoliating Peeling Solution</a>
          <div style="font-weight:700; color:var(--primary); margin-top:4px;" data-price-usd="9.50">$9.50</div>
        </div>
        <div style="display:flex; align-items:center; gap:8px;">
          <button style="width:28px; height:28px; border:1px solid #DDD; border-radius:6px; background:#FFF; cursor:pointer;">-</button>
          <span style="font-weight:700;">1</span>
          <button style="width:28px; height:28px; border:1px solid #DDD; border-radius:6px; background:#FFF; cursor:pointer;">+</button>
        </div>
        <button style="background:none; border:none; color:#B85D3B; cursor:pointer; font-size:1.2rem;" onclick="showToast('Đã xóa sản phẩm khỏi giỏ hàng')">✕</button>
      </div>
    </div>

    <!-- Summary & Vouchers -->
    <div style="background:#FFF; padding:24px; border-radius:20px; border:1px solid var(--border-subtle); height:fit-content;">
      <h3 style="margin:0 0 16px 0; font-size:1.2rem;">Tóm Tắt Đơn Hàng</h3>

      <!-- Multi-tier Voucher Input -->
      <div style="margin-bottom:20px;">
        <label style="display:block; font-size:0.85rem; font-weight:600; margin-bottom:6px;">Mã Ưu Đãi / Voucher</label>
        <div style="display:flex; gap:8px;">
          <input type="text" placeholder="Nhập mã BEAUTYAI10" value="BEAUTYAI10" style="flex:1; padding:10px 12px; border:1px solid #DDD; border-radius:8px; font-size:0.9rem;">
          <button onclick="showToast('Áp dụng mã giảm 10% thành công! 🎉')" style="padding:10px 14px; background:var(--primary); color:#FFF; border:none; border-radius:8px; font-weight:600; cursor:pointer;">Áp dụng</button>
        </div>
      </div>

      <div style="display:flex; flex-direction:column; gap:10px; font-size:0.95rem; border-bottom:1px solid #EEE; padding-bottom:16px; margin-bottom:16px;">
        <div style="display:flex; justify-content:space-between;">
          <span style="color:var(--text-muted);">Tạm tính (2 món):</span>
          <span style="font-weight:600;" data-price-usd="20.30">$20.30</span>
        </div>
        <div style="display:flex; justify-content:space-between;">
          <span style="color:var(--text-muted);">Giảm giá (Voucher Sàn 10%):</span>
          <span style="color:#2E6F4E; font-weight:600;" data-price-usd="-2.03">-$2.03</span>
        </div>
        <div style="display:flex; justify-content:space-between;">
          <span style="color:var(--text-muted);">Phí vận chuyển:</span>
          <span style="color:#2E6F4E; font-weight:600;">Miễn phí (Freeship)</span>
        </div>
      </div>

      <!-- Total Price -->
      <div style="display:flex; justify-content:space-between; align-items:baseline; margin-bottom:20px;">
        <span style="font-weight:700; font-size:1.1rem;">Tổng thanh toán:</span>
        <div style="text-align:right;">
          <div style="font-size:1.5rem; font-weight:800; color:var(--primary);" data-price-usd="18.27">$18.27</div>
          <div style="font-size:0.85rem; color:var(--text-muted);">(Tương đương ≈ 464.000₫)</div>
        </div>
      </div>

      <a href="checkout.html" class="btn btn-primary" style="display:block; text-align:center; padding:14px; font-weight:700; background:var(--primary); color:#FFF; text-decoration:none; border-radius:12px; font-size:1rem;">
        Tiến hành đặt hàng →
      </a>
    </div>
  </div>
</div>
"""

with open(os.path.join(OUTPUT_DIR, "cart.html"), "w", encoding="utf-8") as f:
    f.write(wrap_html("Giỏ hàng & Cảnh báo xung đột hoạt chất", cart_body, "cart"))

print("  [OK] Saved cart.html")

# ── PAGE 8: checkout.html (Checkout with VNPay & COD) ──
checkout_body = """
<div class="container section" style="max-width:860px;">
  <div style="text-align:center; margin-bottom:32px;">
    <h1 class="display-font" style="font-size:2.4rem; margin:0 0 6px 0;">Thanh Toán Đơn Hàng</h1>
    <p style="color:var(--text-muted); margin:0;">Hỗ trợ giao hàng COD toàn quốc và thanh toán online qua VNPay Sandbox</p>
  </div>

  <div style="display:grid; grid-template-columns:1.2fr 1fr; gap:32px;">
    <!-- Shipping Form Left -->
    <div style="background:#FFF; padding:28px; border-radius:20px; border:1px solid var(--border-subtle);">
      <h3 style="margin:0 0 20px 0; font-size:1.2rem;">Thông Tin Nhận Hàng</h3>
      
      <div style="margin-bottom:16px;">
        <label style="display:block; font-size:0.85rem; font-weight:600; margin-bottom:6px;">Họ tên người nhận *</label>
        <input type="text" value="Nguyễn Phương Thảo" style="width:100%; padding:10px 14px; border:1px solid #DDD; border-radius:10px; box-sizing:border-box;">
      </div>

      <div style="margin-bottom:16px;">
        <label style="display:block; font-size:0.85rem; font-weight:600; margin-bottom:6px;">Số điện thoại liên hệ *</label>
        <input type="tel" value="0908 123 456" style="width:100%; padding:10px 14px; border:1px solid #DDD; border-radius:10px; box-sizing:border-box;">
      </div>

      <div style="margin-bottom:16px;">
        <label style="display:block; font-size:0.85rem; font-weight:600; margin-bottom:6px;">Địa chỉ giao hàng chi tiết *</label>
        <input type="text" value="123 Nguyễn Huệ, Phường Bến Nghé, Quận 1, TP. Hồ Chí Minh" style="width:100%; padding:10px 14px; border:1px solid #DDD; border-radius:10px; box-sizing:border-box;">
      </div>

      <h3 style="margin:24px 0 16px 0; font-size:1.2rem;">Phương Thức Thanh Toán</h3>
      <div style="display:flex; flex-direction:column; gap:12px;">
        <label style="display:flex; align-items:center; gap:12px; padding:14px; border:1px solid var(--primary); border-radius:12px; background:#FAF7F2; cursor:pointer;">
          <input type="radio" name="payment" checked>
          <div>
            <div style="font-weight:700;">Thanh toán khi nhận hàng (COD)</div>
            <div style="font-size:0.8rem; color:var(--text-muted);">Kiểm tra hàng trước khi thanh toán tiền mặt</div>
          </div>
        </label>
        <label style="display:flex; align-items:center; gap:12px; padding:14px; border:1px solid #DDD; border-radius:12px; background:#FFF; cursor:pointer;">
          <input type="radio" name="payment">
          <div>
            <div style="font-weight:700; color:#005BAA;">Cổng VNPay QR / Thẻ ATM / Visa (Sandbox)</div>
            <div style="font-size:0.8rem; color:var(--text-muted);">Tự động quy đổi tỷ giá 1 USD = 25.400 VND để quét mã QR</div>
          </div>
        </label>
      </div>
    </div>

    <!-- Order Review Right -->
    <div style="background:#FFF; padding:28px; border-radius:20px; border:1px solid var(--border-subtle); height:fit-content;">
      <h3 style="margin:0 0 16px 0; font-size:1.2rem;">Kiểm Tra Đơn</h3>

      <div style="border-bottom:1px solid #EEE; padding-bottom:16px; margin-bottom:16px; display:flex; flex-direction:column; gap:12px;">
        <div style="display:flex; justify-content:space-between; font-size:0.9rem;">
          <span>Niacinamide 10% (x1)</span>
          <span style="font-weight:600;" data-price-usd="10.80">$10.80</span>
        </div>
        <div style="display:flex; justify-content:space-between; font-size:0.9rem;">
          <span>AHA 30% Peeling (x1)</span>
          <span style="font-weight:600;" data-price-usd="9.50">$9.50</span>
        </div>
        <div style="display:flex; justify-content:space-between; font-size:0.9rem; color:#2E6F4E;">
          <span>Voucher BEAUTYAI10</span>
          <span>-$2.03</span>
        </div>
      </div>

      <div style="margin-bottom:20px;">
        <div style="font-size:0.85rem; color:var(--text-muted);">Tổng thanh toán đã quy đổi:</div>
        <div style="font-size:1.8rem; font-weight:800; color:var(--primary); margin:4px 0;" data-price-usd="18.27">$18.27</div>
        <div style="font-size:1.05rem; font-weight:700; color:#2E6F4E;">464.000₫ (Tỷ giá: 25.400)</div>
      </div>

      <button onclick="placeOrder()" class="btn btn-primary" style="width:100%; padding:16px; font-size:1.05rem; font-weight:700; background:var(--primary); color:#FFF; border:none; border-radius:12px; cursor:pointer;">
        Xác nhận đặt hàng ✓
      </button>
    </div>
  </div>
</div>

<script>
function placeOrder() {
  showToast('Đặt hàng thành công! Mã đơn: #BA-8921 🎉');
  setTimeout(() => {
    window.location.href = 'profile.html';
  }, 1200);
}
</script>
"""

with open(os.path.join(OUTPUT_DIR, "checkout.html"), "w", encoding="utf-8") as f:
    f.write(wrap_html("Thanh toán đơn hàng — COD & VNPay", checkout_body, "checkout"))

print("  [OK] Saved checkout.html")

# ── PAGE 9: wishlist.html ──
wishlist_body = """
<div class="container section">
  <div style="text-align:center; margin-bottom:32px;">
    <h1 class="display-font" style="font-size:2.4rem; margin:0 0 6px 0;">Danh Sách Yêu Thích (Wishlist)</h1>
    <p style="color:var(--text-muted); margin:0;">3 sản phẩm bạn đang theo dõi giá và lưu lại để mua sau</p>
  </div>

  <div style="display:grid; grid-template-columns:repeat(auto-fill, minmax(240px, 1fr)); gap:24px;">
    <!-- Wishlist Item 1 -->
    <div class="product-card" style="background:#FFF; border:1px solid var(--border-subtle); border-radius:16px; overflow:hidden;">
      <div style="position:relative; background:#F2ECE2; padding-top:100%;">
        <img src="https://www.sephora.com/productimages/sku/s2031391-main-zoom.jpg" style="position:absolute; inset:0; width:100%; height:100%; object-fit:cover;">
        <button onclick="showToast('Đã xóa khỏi yêu thích'); this.parentElement.parentElement.remove();" style="position:absolute; top:12px; right:12px; background:#FFF; border:none; border-radius:50%; width:32px; height:32px; cursor:pointer; font-size:1rem;">✕</button>
      </div>
      <div style="padding:16px;">
        <div style="font-size:0.75rem; text-transform:uppercase; color:var(--text-muted);">The Ordinary</div>
        <a href="product-detail.html" style="font-size:0.95rem; font-weight:700; color:var(--text-primary); text-decoration:none;">Niacinamide 10% + Zinc 1%</a>
        <div style="font-size:1.1rem; font-weight:700; color:var(--primary); margin:8px 0;" data-price-usd="10.80">$10.80</div>
        <button onclick="addToCart('P427417', 'Niacinamide 10%', 'The Ordinary', 10.80, 'https://www.sephora.com/productimages/sku/s2031391-main-zoom.jpg')" class="btn btn-primary" style="width:100%; padding:10px; background:var(--primary); color:#FFF; border:none; border-radius:8px; font-weight:600; cursor:pointer;">
          Chuyển vào giỏ hàng
        </button>
      </div>
    </div>

    <!-- Wishlist Item 2 -->
    <div class="product-card" style="background:#FFF; border:1px solid var(--border-subtle); border-radius:16px; overflow:hidden;">
      <div style="position:relative; background:#F2ECE2; padding-top:100%;">
        <img src="https://www.sephora.com/productimages/sku/s1966258-main-zoom.jpg" style="position:absolute; inset:0; width:100%; height:100%; object-fit:cover;">
        <button onclick="showToast('Đã xóa khỏi yêu thích'); this.parentElement.parentElement.remove();" style="position:absolute; top:12px; right:12px; background:#FFF; border:none; border-radius:50%; width:32px; height:32px; cursor:pointer; font-size:1rem;">✕</button>
      </div>
      <div style="padding:16px;">
        <div style="font-size:0.75rem; text-transform:uppercase; color:var(--text-muted);">LANEIGE</div>
        <a href="product-detail.html" style="font-size:0.95rem; font-weight:700; color:var(--text-primary); text-decoration:none;">Lip Sleeping Mask Berry</a>
        <div style="font-size:1.1rem; font-weight:700; color:var(--primary); margin:8px 0;" data-price-usd="24.00">$24.00</div>
        <button onclick="addToCart('P420652', 'Lip Sleeping Mask', 'LANEIGE', 24.00, 'https://www.sephora.com/productimages/sku/s1966258-main-zoom.jpg')" class="btn btn-primary" style="width:100%; padding:10px; background:var(--primary); color:#FFF; border:none; border-radius:8px; font-weight:600; cursor:pointer;">
          Chuyển vào giỏ hàng
        </button>
      </div>
    </div>

    <!-- Wishlist Item 3 -->
    <div class="product-card" style="background:#FFF; border:1px solid var(--border-subtle); border-radius:16px; overflow:hidden;">
      <div style="position:relative; background:#F2ECE2; padding-top:100%;">
        <img src="https://www.sephora.com/productimages/sku/s2033264-main-zoom.jpg" style="position:absolute; inset:0; width:100%; height:100%; object-fit:cover;">
        <button onclick="showToast('Đã xóa khỏi yêu thích'); this.parentElement.parentElement.remove();" style="position:absolute; top:12px; right:12px; background:#FFF; border:none; border-radius:50%; width:32px; height:32px; cursor:pointer; font-size:1rem;">✕</button>
      </div>
      <div style="padding:16px;">
        <div style="font-size:0.75rem; text-transform:uppercase; color:var(--text-muted);">Olaplex</div>
        <a href="product-detail.html" style="font-size:0.95rem; font-weight:700; color:var(--text-primary); text-decoration:none;">No. 3 Hair Repair Perfector</a>
        <div style="font-size:1.1rem; font-weight:700; color:var(--primary); margin:8px 0;" data-price-usd="30.00">$30.00</div>
        <button onclick="addToCart('P428224', 'No. 3 Hair Perfector', 'Olaplex', 30.00, 'https://www.sephora.com/productimages/sku/s2033264-main-zoom.jpg')" class="btn btn-primary" style="width:100%; padding:10px; background:var(--primary); color:#FFF; border:none; border-radius:8px; font-weight:600; cursor:pointer;">
          Chuyển vào giỏ hàng
        </button>
      </div>
    </div>
  </div>
</div>
"""

with open(os.path.join(OUTPUT_DIR, "wishlist.html"), "w", encoding="utf-8") as f:
    f.write(wrap_html("Danh sách yêu thích — Wishlist", wishlist_body, "wishlist"))

print("  [OK] Saved wishlist.html")

# ── PAGE 10: profile.html (Digital Skin ID & Orders) ──
profile_body = """
<div class="container section" style="max-width:960px;">
  <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:32px; flex-wrap:wrap; gap:16px;">
    <div>
      <h1 class="display-font" style="font-size:2.4rem; margin:0 0 6px 0;">Hồ Sơ Của Bạn</h1>
      <p style="color:var(--text-muted); margin:0;">Quản lý thông tin cá nhân, Digital Skin ID và lịch sử đơn hàng</p>
    </div>
    <button onclick="showToast('Đã lưu thay đổi hồ sơ ✓')" class="btn btn-primary" style="padding:10px 20px; background:var(--primary); color:#FFF; border:none; border-radius:10px; font-weight:600; cursor:pointer;">
      Lưu thay đổi
    </button>
  </div>

  <div style="display:grid; grid-template-columns:1fr 1.6fr; gap:32px;">
    <!-- Digital Skin ID Card Left -->
    <div style="background:linear-gradient(135deg, #FAF7F2, #F4EFE6); padding:28px; border-radius:20px; border:1px solid #D5C7B8; height:fit-content;">
      <div style="display:flex; align-items:center; gap:12px; margin-bottom:20px;">
        <div style="background:var(--primary); color:#FFF; width:44px; height:44px; border-radius:50%; display:flex; align-items:center; justify-content:center; font-size:1.3rem;">👤</div>
        <div>
          <div style="font-weight:700; font-size:1.1rem;">Nguyễn Phương Thảo</div>
          <div style="font-size:0.85rem; color:var(--text-muted);">Thành viên Vàng (Gold)</div>
        </div>
      </div>

      <div style="background:#FFF; padding:20px; border-radius:16px; border:1px solid var(--border-subtle); margin-bottom:20px;">
        <div style="font-size:0.75rem; text-transform:uppercase; color:var(--accent); font-weight:800; letter-spacing:1px; margin-bottom:8px;">DIGITAL SKIN ID</div>
        <div style="font-size:1.15rem; font-weight:700; margin-bottom:4px;">Hỗn hợp thiên dầu (Combination)</div>
        <div style="font-size:0.85rem; color:var(--text-muted); line-height:1.5;">Vùng chữ T tiết dầu, lỗ chân lông to, dễ lên mụn ẩn khi thức khuya</div>
      </div>

      <!-- Allergy Blacklist -->
      <div style="background:#FFF; padding:20px; border-radius:16px; border:1px solid var(--border-subtle);">
        <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:10px;">
          <span style="font-weight:700; font-size:0.95rem; color:#DC2626;">🚫 Allergy Blacklist (Dị ứng)</span>
          <span style="font-size:0.8rem; color:var(--text-muted);">3 chất</span>
        </div>
        <div style="display:flex; flex-wrap:wrap; gap:8px;">
          <span style="background:#FEF2F2; color:#991B1B; padding:4px 10px; border-radius:12px; font-size:0.8rem; font-weight:600;">Fragrance (Hương liệu)</span>
          <span style="background:#FEF2F2; color:#991B1B; padding:4px 10px; border-radius:12px; font-size:0.8rem; font-weight:600;">Alcohol Denat</span>
          <span style="background:#FEF2F2; color:#991B1B; padding:4px 10px; border-radius:12px; font-size:0.8rem; font-weight:600;">Essential Oils</span>
        </div>
        <p style="font-size:0.8rem; color:var(--text-muted); margin:10px 0 0 0; line-height:1.4;">
          * Hệ thống sẽ tự động cảnh báo viền đỏ khi bạn duyệt xem sản phẩm chứa các chất này.
        </p>
      </div>
    </div>

    <!-- Order History Right -->
    <div style="background:#FFF; padding:28px; border-radius:20px; border:1px solid var(--border-subtle);">
      <h3 style="margin:0 0 20px 0; font-size:1.3rem;">Lịch Sử Đơn Hàng</h3>

      <!-- Order 1 -->
      <div style="border:1px solid var(--border-subtle); border-radius:14px; padding:18px; margin-bottom:16px;">
        <div style="display:flex; justify-content:space-between; margin-bottom:10px; align-items:center;">
          <div>
            <span style="font-weight:700; font-size:1rem;">Đơn hàng #BA-8921</span>
            <span style="color:var(--text-muted); font-size:0.85rem; display:block;">18/10/2026 • Thanh toán COD</span>
          </div>
          <span style="background:#ECFDF5; color:#065F46; font-size:0.8rem; font-weight:700; padding:4px 10px; border-radius:20px;">Đã giao thành công</span>
        </div>
        <div style="font-size:0.9rem; color:var(--text-secondary); margin-bottom:12px;">
          • Niacinamide 10% + Zinc 1% (x1)<br>
          • AHA 30% + BHA 2% Peeling Solution (x1)
        </div>
        <div style="display:flex; justify-content:space-between; align-items:center; border-top:1px solid #EEE; padding-top:12px;">
          <span style="font-size:0.85rem; color:var(--text-muted);">Tổng thanh toán:</span>
          <span style="font-size:1.15rem; font-weight:700; color:var(--primary);" data-price-usd="18.27">$18.27 (464.000₫)</span>
        </div>
      </div>

      <!-- Order 2 -->
      <div style="border:1px solid var(--border-subtle); border-radius:14px; padding:18px;">
        <div style="display:flex; justify-content:space-between; margin-bottom:10px; align-items:center;">
          <div>
            <span style="font-weight:700; font-size:1rem;">Đơn hàng #BA-7410</span>
            <span style="color:var(--text-muted); font-size:0.85rem; display:block;">02/09/2026 • VNPay Sandbox</span>
          </div>
          <span style="background:#ECFDF5; color:#065F46; font-size:0.8rem; font-weight:700; padding:4px 10px; border-radius:20px;">Đã giao thành công</span>
        </div>
        <div style="font-size:0.9rem; color:var(--text-secondary); margin-bottom:12px;">
          • LANEIGE Lip Sleeping Mask Berry (x1)
        </div>
        <div style="display:flex; justify-content:space-between; align-items:center; border-top:1px solid #EEE; padding-top:12px;">
          <span style="font-size:0.85rem; color:var(--text-muted);">Tổng thanh toán:</span>
          <span style="font-size:1.15rem; font-weight:700; color:var(--primary);" data-price-usd="24.00">$24.00 (610.000₫)</span>
        </div>
      </div>
    </div>
  </div>
</div>
"""

with open(os.path.join(OUTPUT_DIR, "profile.html"), "w", encoding="utf-8") as f:
    f.write(wrap_html("Hồ sơ & Digital Skin ID", profile_body, "profile"))

print("  [OK] Saved profile.html")

# ── PAGE 11: expert-consult.html ──
consult_body = """
<div class="container section" style="max-width:960px;">
  <div style="text-align:center; margin-bottom:32px;">
    <span style="background:rgba(74,55,40,0.08); padding:6px 16px; border-radius:20px; font-size:0.85rem; font-weight:700; color:var(--primary);">
      AI BEAUTY CONSULTANT
    </span>
    <h1 class="display-font" style="font-size:2.4rem; margin:10px 0 6px 0;">Trợ Lý Làn Da AI "Lumi"</h1>
    <p style="color:var(--text-muted); margin:0;">Hỏi đáp khoa học về thành phần, kết hợp hoạt chất và nhận tư vấn chu trình trực tiếp</p>
  </div>

  <div style="background:#FFF; border-radius:24px; border:1px solid var(--border-subtle); overflow:hidden; display:flex; flex-direction:column; height:600px; box-shadow:0 10px 30px rgba(0,0,0,0.05);">
    <!-- Chat Header with Zalo Routing -->
    <div style="background:#FAF7F2; padding:16px 24px; border-bottom:1px solid var(--border-subtle); display:flex; align-items:center; gap:12px; flex-wrap:wrap;">
      <div style="display:flex; align-items:center; gap:12px;">
        <div style="background:var(--primary); color:#FFF; width:40px; height:40px; border-radius:50%; display:flex; align-items:center; justify-content:center; font-size:1.2rem;">🤖</div>
        <div>
          <div style="font-weight:700; font-size:1rem;">Lumi — Trợ Lý Làn Da AI (Gemini + Rules)</div>
          <div style="font-size:0.75rem; color:#2E6F4E; font-weight:600;">● Đang trực tuyến (Tư vấn cá nhân hóa)</div>
        </div>
      </div>
      <!-- Zalo routing deep link button -->
      <a href="https://zalo.me/0908123456" target="_blank" rel="noopener noreferrer" style="margin-left:auto; background:#0068FF; color:#FFF; padding:8px 16px; border-radius:20px; font-size:0.85rem; font-weight:700; text-decoration:none; display:flex; align-items:center; gap:6px; box-shadow:0 4px 12px rgba(0,104,255,0.2);">
        <span>💬</span> Kết Nối Chuyên Gia Da Liễu Zalo 1-1
      </a>
    </div>

    <!-- Chat Messages Scroll -->
    <div id="chatMessages" style="flex:1; overflow-y:auto; padding:24px; display:flex; flex-direction:column; gap:16px;">
      <!-- Bot Message 1 -->
      <div style="display:flex; gap:12px; max-width:80%;">
        <div style="background:#FAF7F2; padding:16px 20px; border-radius:18px; border-top-left-radius:4px; font-size:0.95rem; line-height:1.6;">
          Chào bạn! Mình là Lumi 🌸. Bạn đang muốn tìm sản phẩm cho vấn đề da nào, hoặc có hoạt chất nào cần kiểm tra độ tương thích không?
        </div>
      </div>

      <!-- User Message -->
      <div style="display:flex; gap:12px; max-width:80%; align-self:flex-end;">
        <div style="background:var(--primary); color:#FFF; padding:14px 20px; border-radius:18px; border-top-right-radius:4px; font-size:0.95rem;">
          Da mình bị mụn ẩn và đổ nhiều dầu ở mũi, nên dùng hoạt chất gì vậy Lumi?
        </div>
      </div>

      <!-- Bot Message 2 with Recommendations and Chat-to-Cart -->
      <div style="display:flex; gap:12px; max-width:85%;">
        <div style="background:#FAF7F2; padding:20px; border-radius:18px; border-top-left-radius:4px; font-size:0.95rem; line-height:1.6;">
          <p style="margin:0 0 12px 0;">
            Với tình trạng da dầu có mụn ẩn, "bộ đôi vàng" khoa học nhất là:
            <br>1. <strong>Salicylic Acid (BHA 2%)</strong>: Tan trong dầu, đi sâu vào lỗ chân lông để bẻ gãy bã nhờn gây mụn.
            <br>2. <strong>Niacinamide 10% + Zinc 1%</strong>: Kháng viêm, điều tiết lượng dầu tiết ra và làm dịu nốt mụn.
          </p>

          <div style="background:#FFF; padding:16px; border-radius:12px; border:1px solid var(--border-subtle); margin-bottom:14px;">
            <div style="font-weight:700; font-size:0.9rem; margin-bottom:8px;">Gợi ý sản phẩm chuẩn khớp 96%:</div>
            <div style="display:flex; align-items:center; gap:12px;">
              <img src="https://www.sephora.com/productimages/sku/s2031391-main-zoom.jpg" style="width:50px; height:50px; object-fit:cover; border-radius:8px;">
              <div style="flex:1;">
                <div style="font-weight:700; font-size:0.9rem;">Niacinamide 10% + Zinc 1%</div>
                <div style="color:var(--primary); font-weight:700; font-size:0.85rem;" data-price-usd="10.80">$10.80 (274.000₫)</div>
              </div>
            </div>
          </div>

          <button onclick="addToCart('P427417', 'Niacinamide 10%', 'The Ordinary', 10.80, 'https://www.sephora.com/productimages/sku/s2031391-main-zoom.jpg')" class="btn btn-primary" style="padding:10px 18px; background:var(--accent); color:#FFF; border:none; border-radius:8px; font-weight:700; cursor:pointer; font-size:0.9rem;">
            🛒 Thêm sản phẩm này vào giỏ hàng
          </button>
        </div>
      </div>
    </div>

    <!-- Suggested questions pills -->
    <div style="padding:10px 24px; background:#FAF7F2; border-top:1px solid var(--border-subtle); display:flex; gap:8px; overflow-x:auto;">
      <button onclick="sendQuickMsg('BHA có dùng chung Retinol được không?')" style="padding:6px 14px; border:1px solid #DDD; border-radius:20px; background:#FFF; font-size:0.8rem; cursor:pointer; white-space:nowrap;">BHA có dùng chung Retinol được không?</button>
      <button onclick="sendQuickMsg('Gợi ý kem chống nắng kiềm dầu')" style="padding:6px 14px; border:1px solid #DDD; border-radius:20px; background:#FFF; font-size:0.8rem; cursor:pointer; white-space:nowrap;">Gợi ý kem chống nắng kiềm dầu</button>
      <button onclick="sendQuickMsg('Da nhạy cảm dùng gì phục hồi?')" style="padding:6px 14px; border:1px solid #DDD; border-radius:20px; background:#FFF; font-size:0.8rem; cursor:pointer; white-space:nowrap;">Da nhạy cảm dùng gì phục hồi?</button>
      <button onclick="sendQuickMsg('🚨 Da tôi bị viêm đỏ mưng mủ nặng sau khi dùng kem trộn (Ca bệnh lý)')" style="padding:6px 14px; border:1px solid #DC2626; color:#DC2626; border-radius:20px; background:#FFF; font-size:0.8rem; font-weight:700; cursor:pointer; white-space:nowrap;">🚨 Ca bệnh lý phức tạp (Chuyển Zalo)</button>
    </div>

    <!-- Chat Input Form -->
    <form onsubmit="handleSendChat(event)" style="padding:16px 24px; background:#FFF; border-top:1px solid var(--border-subtle); display:flex; gap:12px;">
      <input id="chatInput" type="text" placeholder="Nhập câu hỏi của bạn cho Lumi..." style="flex:1; padding:12px 16px; border:1px solid #DDD; border-radius:12px; font-size:0.95rem; outline:none;">
      <button type="submit" class="btn btn-primary" style="padding:12px 24px; background:var(--primary); color:#FFF; border:none; border-radius:12px; font-weight:700; cursor:pointer;">Gửi</button>
    </form>
  </div>
</div>

<script>
function sendQuickMsg(text) {
  document.getElementById('chatInput').value = text;
  handleSendChat(new Event('submit'));
}

function handleSendChat(e) {
  e.preventDefault();
  const input = document.getElementById('chatInput');
  const msg = input.value.trim();
  if (!msg) return;

  const chatContainer = document.getElementById('chatMessages');
  
  // User bubble
  const userDiv = document.createElement('div');
  userDiv.style.cssText = 'display:flex; gap:12px; max-width:80%; align-self:flex-end;';
  userDiv.innerHTML = '<div style="background:var(--primary); color:#FFF; padding:14px 20px; border-radius:18px; border-top-right-radius:4px; font-size:0.95rem;">' + msg + '</div>';
  chatContainer.appendChild(userDiv);
  input.value = '';
  chatContainer.scrollTop = chatContainer.scrollHeight;

  // Bot response simulation with pathology routing detection
  setTimeout(() => {
    const botDiv = document.createElement('div');
    botDiv.style.cssText = 'display:flex; gap:12px; max-width:85%;';
    
    const lower = msg.toLowerCase();
    const isPathology = lower.includes('viêm') || lower.includes('mủ') || lower.includes('corticoid') || 
                        lower.includes('dị ứng nặng') || lower.includes('kem trộn') || lower.includes('nhiễm trùng') || 
                        lower.includes('bệnh lý') || lower.includes('lở loét');

    if (isPathology) {
      botDiv.innerHTML = `
        <div style="background:#FFF5F5; border:1.5px solid #FEB2B2; padding:20px; border-radius:18px; border-top-left-radius:4px; font-size:0.95rem; line-height:1.6; color:#9B2C2C;">
          <div style="display:flex; align-items:center; gap:8px; font-weight:800; font-size:1.05rem; margin-bottom:8px; color:#C53030;">
            <span>⚠️</span> PHÁT HIỆN DẤU HIỆU BỆNH LÝ DA LIỄU PHỨC TẠP
          </div>
          <p style="margin:0 0 10px 0; color:#4A5568;">
            Chào bạn, theo quy định y khoa và tiêu chuẩn an toàn của BeautyAI, các triệu chứng viêm nhiễm cấp tính, mụn mủ diện rộng hoặc nghi ngờ teo da nhiễm Corticoid <strong>nằm ngoài phạm vi tư vấn mỹ phẩm của Trợ lý AI</strong>. Bạn không nên tự ý bôi thêm hoạt chất mới!
          </p>
          <div style="background:#FFF; padding:14px; border-radius:12px; border:1px solid #FEB2B2; margin-bottom:14px;">
            <div style="font-weight:700; color:#2D3748; margin-bottom:4px;">Quy trình xử lý khẩn cấp:</div>
            <ul style="margin:0; padding-left:20px; font-size:0.88rem; color:#4A5568;">
              <li>Tạm ngưng tất cả các sản phẩm treatment (AHA/BHA, Retinol, Vitamin C).</li>
              <li>Chỉ rửa mặt nhẹ nhàng bằng nước muối sinh lý 0.9%.</li>
              <li>Chuyển tiếp hồ sơ sang bác sĩ chuyên khoa da liễu để chẩn đoán lâm sàng.</li>
            </ul>
          </div>
          <a href="https://zalo.me/0908123456" target="_blank" rel="noopener noreferrer" style="display:inline-flex; align-items:center; gap:8px; background:#0068FF; color:#FFF; padding:12px 22px; border-radius:10px; font-weight:700; text-decoration:none; box-shadow:0 4px 12px rgba(0,104,255,0.25);">
            <span>💬</span> Mở Zalo Chat 1-1 Với Bác Sĩ Da Liễu Ngay
          </a>
          <span style="display:block; font-size:0.75rem; color:#718096; margin-top:8px;">Bác sĩ trực tuyến 8:00 - 22:00 hằng ngày • Hoàn toàn bảo mật</span>
        </div>
      `;
    } else {
      botDiv.innerHTML = '<div style="background:#FAF7F2; padding:16px 20px; border-radius:18px; border-top-left-radius:4px; font-size:0.95rem; line-height:1.6;">Cảm ơn bạn đã hỏi! Dựa trên hồ sơ dữ liệu thành phần Sephora, mình khuyên bạn nên thử <strong>Hyaluronic Acid 2% + B5</strong> để phục hồi màng ẩm mà không hề gây bít tắc chân lông nhé ✨.</div>';
    }

    chatContainer.appendChild(botDiv);
    chatContainer.scrollTop = chatContainer.scrollHeight;
  }, 600);
}
</script>
"""

with open(os.path.join(OUTPUT_DIR, "expert-consult.html"), "w", encoding="utf-8") as f:
    f.write(wrap_html("Trợ lý AI tư vấn da liễu — Lumi", consult_body, "consult"))

print("  [OK] Saved expert-consult.html")

# ── PAGE 12: support.html ──
support_body = """
<div class="container section" style="max-width:860px;">
  <div style="text-align:center; margin-bottom:40px;">
    <h1 class="display-font" style="font-size:2.5rem; margin:0 0 8px 0;">Trung Tâm Hỗ Trợ Khách Hàng</h1>
    <p style="color:var(--text-muted); margin:0;">Giải đáp các thắc mắc về đơn hàng, vận chuyển, đổi trả và an toàn sản phẩm</p>
  </div>

  <div style="display:grid; grid-template-columns:repeat(auto-fit, minmax(180px, 1fr)); gap:20px; margin-bottom:48px;">
    <div style="background:#FFF; padding:24px; border-radius:16px; border:1px solid var(--border-subtle); text-align:center;">
      <div style="font-size:2rem; margin-bottom:10px;">🚚</div>
      <div style="font-weight:700; margin-bottom:4px;">Giao Hàng & Phí Ship</div>
      <div style="font-size:0.85rem; color:var(--text-muted);">Freeship toàn quốc đơn từ 500k</div>
    </div>
    <div style="background:#FFF; padding:24px; border-radius:16px; border:1px solid var(--border-subtle); text-align:center;">
      <div style="font-size:2rem; margin-bottom:10px;">🔄</div>
      <div style="font-weight:700; margin-bottom:4px;">Đổi Trả 7 Ngày</div>
      <div style="font-size:0.85rem; color:var(--text-muted);">Cam kết hoàn tiền nếu kích ứng</div>
    </div>
    <div style="background:#FFF; padding:24px; border-radius:16px; border:1px solid var(--border-subtle); text-align:center;">
      <div style="font-size:2rem; margin-bottom:10px;">🛡️</div>
      <div style="font-weight:700; margin-bottom:4px;">100% Chính Hãng</div>
      <div style="font-size:0.85rem; color:var(--text-muted);">Dữ liệu chuẩn Sephora USA</div>
    </div>
  </div>

  <!-- FAQ Accordion -->
  <div style="background:#FFF; padding:32px; border-radius:20px; border:1px solid var(--border-subtle); margin-bottom:40px;">
    <h3 style="margin:0 0 24px 0; font-size:1.3rem;">Câu Hỏi Thường Gặp (FAQ)</h3>

    <details style="padding:16px 0; border-bottom:1px solid #EEE; cursor:pointer;" open>
      <summary style="font-weight:700; font-size:1rem; color:var(--text-primary);">BeautyAI tính toán điểm an toàn Safety Score như thế nào?</summary>
      <p style="margin:10px 0 0 0; font-size:0.95rem; color:var(--text-secondary); line-height:1.6;">
        Hệ thống phân tích từng chất trong bảng INCI dựa trên từ điển nghiên cứu khoa học công khai (CosIng, FDA, CIR). Thang điểm từ 1 đến 10 với mức 1-2 là siêu lành tính, 3-6 là mức độ vừa phải và 7-10 là nhóm có nguy cơ gây kích ứng cao.
      </p>
    </details>

    <details style="padding:16px 0; border-bottom:1px solid #EEE; cursor:pointer;">
      <summary style="font-weight:700; font-size:1rem; color:var(--text-primary);">Nếu mua hàng bằng tiền VND thì tỷ giá tính như thế nào?</summary>
      <p style="margin:10px 0 0 0; font-size:0.95rem; color:var(--text-secondary); line-height:1.6;">
        Giá gốc của sản phẩm lưu theo đơn vị USD. Khi bạn chọn xem hoặc thanh toán bằng VND, hệ thống tự động quy đổi theo tỷ giá niêm yết (mặc định 1 USD = 25.400 VND). Đơn hàng sẽ lưu lại chính xác tỷ giá lúc bạn đặt để đảm bảo minh bạch tuyệt đối.
      </p>
    </details>

    <details style="padding:16px 0; cursor:pointer;">
      <summary style="font-weight:700; font-size:1rem; color:var(--text-primary);">Tôi có thể nhận tư vấn trực tiếp từ AI mà không cần đăng nhập không?</summary>
      <p style="margin:10px 0 0 0; font-size:0.95rem; color:var(--text-secondary); line-height:1.6;">
        Hoàn toàn được! Bạn có thể sử dụng Skin Quiz, Phân tích thành phần và Chat với Lumi hoàn toàn miễn phí. Tuy nhiên khi đăng nhập, hệ thống sẽ lưu Digital Skin ID và danh sách dị ứng để tự động bảo vệ bạn khi duyệt web.
      </p>
    </details>
  </div>
</div>
"""

with open(os.path.join(OUTPUT_DIR, "support.html"), "w", encoding="utf-8") as f:
    f.write(wrap_html("Trung tâm hỗ trợ & FAQ", support_body, "support"))

print("  [OK] Saved support.html")

# ── PAGE 13: admin.html (Admin Dashboard) ──
admin_body = """
<div class="container section">
  <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:32px; flex-wrap:wrap; gap:16px;">
    <div>
      <span style="background:var(--primary); color:#FFF; padding:4px 12px; border-radius:20px; font-size:0.75rem; font-weight:700;">ADMINISTRATION</span>
      <h1 class="display-font" style="font-size:2.2rem; margin:6px 0 0 0;">Bảng Điều Khiển Quản Trị</h1>
    </div>
    <div style="display:flex; gap:12px; align-items:center;">
      <!-- Exchange Rate Config Block -->
      <div style="background:#FFF; padding:8px 16px; border-radius:12px; border:1px solid var(--border-subtle); display:flex; align-items:center; gap:8px;">
        <span style="font-size:0.85rem; font-weight:600; color:var(--text-muted);">Tỷ giá USD/VND:</span>
        <input type="number" value="25400" id="adminRateInput" style="width:85px; padding:4px 8px; border:1px solid #DDD; border-radius:6px; font-weight:700;">
        <button onclick="showToast('Đã cập nhật tỷ giá toàn sàn: 25.400đ ✓')" style="background:var(--primary); color:#FFF; border:none; padding:4px 10px; border-radius:6px; font-size:0.8rem; cursor:pointer;">Lưu</button>
      </div>
    </div>
  </div>

  <!-- KPI Cards -->
  <div style="display:grid; grid-template-columns:repeat(auto-fit, minmax(200px, 1fr)); gap:20px; margin-bottom:36px;">
    <div style="background:#FFF; padding:24px; border-radius:16px; border:1px solid var(--border-subtle);">
      <div style="font-size:0.85rem; color:var(--text-muted); font-weight:600; text-transform:uppercase;">Doanh Thu Tháng</div>
      <div style="font-size:1.8rem; font-weight:800; color:var(--primary); margin:6px 0;" data-price-usd="124500">$124,500</div>
      <div style="font-size:0.8rem; color:#2E6F4E; font-weight:700;">↑ +14.2% so với tháng trước</div>
    </div>

    <div style="background:#FFF; padding:24px; border-radius:16px; border:1px solid var(--border-subtle);">
      <div style="font-size:0.85rem; color:var(--text-muted); font-weight:600; text-transform:uppercase;">Tổng Đơn Hàng</div>
      <div style="font-size:1.8rem; font-weight:800; color:var(--primary); margin:6px 0;">3,842</div>
      <div style="font-size:0.8rem; color:#2E6F4E; font-weight:700;">98.4% giao thành công</div>
    </div>

    <div style="background:#FFF; padding:24px; border-radius:16px; border:1px solid var(--border-subtle);">
      <div style="font-size:0.85rem; color:var(--text-muted); font-weight:600; text-transform:uppercase;">Sản Phẩm Trong Kho</div>
      <div style="font-size:1.8rem; font-weight:800; color:var(--primary); margin:6px 0;">8,494</div>
      <div style="font-size:0.8rem; color:var(--text-muted);">9 danh mục lớn</div>
    </div>

    <div style="background:#FFF; padding:24px; border-radius:16px; border:1px solid var(--border-subtle);">
      <div style="font-size:0.85rem; color:var(--text-muted); font-weight:600; text-transform:uppercase;">Lượt Khảo Sát Quiz</div>
      <div style="font-size:1.8rem; font-weight:800; color:var(--primary); margin:6px 0;">18,920</div>
      <div style="font-size:0.8rem; color:var(--accent); font-weight:700;">Chat-to-Cart tỷ lệ 34%</div>
    </div>
  </div>

  <!-- Charts & Tables Grid -->
  <div style="display:grid; grid-template-columns:1.5fr 1fr; gap:24px; margin-bottom:36px;">
    <!-- Revenue Chart SVG Representation -->
    <div style="background:#FFF; padding:24px; border-radius:16px; border:1px solid var(--border-subtle);">
      <h3 style="margin:0 0 16px 0; font-size:1.1rem;">Biểu Đồ Doanh Thu 7 Ngày Gần Nhất (Stored Procedure sp_revenue)</h3>
      <svg viewBox="0 0 500 200" style="width:100%; height:auto;">
        <!-- Grid lines -->
        <line x1="40" y1="20" x2="480" y2="20" stroke="#EEE" />
        <line x1="40" y1="70" x2="480" y2="70" stroke="#EEE" />
        <line x1="40" y1="120" x2="480" y2="120" stroke="#EEE" />
        <line x1="40" y1="170" x2="480" y2="170" stroke="#EEE" />
        
        <!-- Bars -->
        <rect x="70" y="80" width="30" height="90" fill="#4A3728" rx="6" />
        <rect x="130" y="60" width="30" height="110" fill="#4A3728" rx="6" />
        <rect x="190" y="95" width="30" height="75" fill="#4A3728" rx="6" />
        <rect x="250" y="45" width="30" height="125" fill="#C46D4E" rx="6" />
        <rect x="310" y="70" width="30" height="100" fill="#4A3728" rx="6" />
        <rect x="370" y="40" width="30" height="130" fill="#4A3728" rx="6" />
        <rect x="430" y="30" width="30" height="140" fill="#2E6F4E" rx="6" />
        
        <!-- Labels -->
        <text x="85" y="190" font-size="12" fill="#887A70" text-anchor="middle">T2</text>
        <text x="145" y="190" font-size="12" fill="#887A70" text-anchor="middle">T3</text>
        <text x="205" y="190" font-size="12" fill="#887A70" text-anchor="middle">T4</text>
        <text x="265" y="190" font-size="12" fill="#887A70" text-anchor="middle">T5</text>
        <text x="325" y="190" font-size="12" fill="#887A70" text-anchor="middle">T6</text>
        <text x="385" y="190" font-size="12" fill="#887A70" text-anchor="middle">T7</text>
        <text x="445" y="190" font-size="12" fill="#887A70" text-anchor="middle">CN</text>
      </svg>
    </div>

    <!-- Category Share -->
    <div style="background:#FFF; padding:24px; border-radius:16px; border:1px solid var(--border-subtle);">
      <h3 style="margin:0 0 16px 0; font-size:1.1rem;">Cơ Cấu Doanh Số Theo Danh Mục</h3>
      <div style="display:flex; flex-direction:column; gap:14px;">
        <div>
          <div style="display:flex; justify-content:space-between; font-size:0.85rem; font-weight:600; margin-bottom:4px;">
            <span>Chăm sóc da (Skincare)</span>
            <span>48%</span>
          </div>
          <div style="background:#EEE; height:10px; border-radius:5px; overflow:hidden;">
            <div style="background:#4A3728; width:48%; height:100%;"></div>
          </div>
        </div>

        <div>
          <div style="display:flex; justify-content:space-between; font-size:0.85rem; font-weight:600; margin-bottom:4px;">
            <span>Trang điểm (Makeup)</span>
            <span>28%</span>
          </div>
          <div style="background:#EEE; height:10px; border-radius:5px; overflow:hidden;">
            <div style="background:#C46D4E; width:28%; height:100%;"></div>
          </div>
        </div>

        <div>
          <div style="display:flex; justify-content:space-between; font-size:0.85rem; font-weight:600; margin-bottom:4px;">
            <span>Nước hoa (Fragrance)</span>
            <span>14%</span>
          </div>
          <div style="background:#EEE; height:10px; border-radius:5px; overflow:hidden;">
            <div style="background:#2E6F4E; width:14%; height:100%;"></div>
          </div>
        </div>

        <div>
          <div style="display:flex; justify-content:space-between; font-size:0.85rem; font-weight:600; margin-bottom:4px;">
            <span>Chăm sóc tóc & Khác</span>
            <span>10%</span>
          </div>
          <div style="background:#EEE; height:10px; border-radius:5px; overflow:hidden;">
            <div style="background:#887A70; width:10%; height:100%;"></div>
          </div>
        </div>
      </div>
    </div>
  </div>
</div>
"""

with open(os.path.join(OUTPUT_DIR, "admin.html"), "w", encoding="utf-8") as f:
    f.write(wrap_html("Bảng điều khiển quản trị — Admin Dashboard", admin_body, "admin"))

print("  [OK] Saved admin.html")

# ── 5. CREATE A COMPREHENSIVE README IN FOLDER ─────────────────────────────────
readme_content = """# BeautyAI — Standalone Frontend Export

Thư mục này chứa toàn bộ các trang giao diện người dùng của **BeautyAI** được trích xuất thành các file HTML/CSS/JS độc lập, có thể mở trực tiếp trong bất kỳ trình duyệt web nào (Chrome, Safari, Edge, Firefox) mà không cần cài đặt Node.js hay khởi chạy máy chủ backend.

---

## 1. Cách Mở & Xem Trang Trực Tiếp (Local Viewing)

### Cách 1: Mở trực tiếp bằng trình duyệt (Nhanh nhất)
Chỉ cần nhấp đúp (Double-click) vào tệp:
👉 `frontend_beautyai/index.html`

### Cách 2: Chạy máy chủ tĩnh cục bộ (Khuyên dùng)
Mở terminal tại thư mục này và gõ:
```bash
python3 -m http.server 3000
```
Sau đó mở trình duyệt truy cập: `http://localhost:3000`

---

## 2. Danh Mục 13 Trang HTML Hoàn Chỉnh

| Tên File | Chức Năng Chính |
|---|---|
| **`index.html`** | Trang chủ: Hero banner, danh mục nổi bật, sản phẩm tuyển chọn, slider sản phẩm thịnh hành. |
| **`products.html`** | Danh mục 8,494 sản phẩm: Smart Filter (Vegan, Cruelty-free, Niacinamide, BHA...), lọc giá, phân trang. |
| **`product-detail.html`** | Chi tiết sản phẩm: Tab INCI khoa học (Safety Score, Comedogenic), Biểu đồ công năng, Combo mua kèm (Apriori). |
| **`skin-quiz.html`** | Chẩn đoán da 4 tầng: 4 bước câu hỏi tương tác & Routine Builder Sáng/Tối kèm nút Chat-to-Cart. |
| **`ingredient-analyzer.html`** | Phân tích thành phần INCI: Nhận diện hoạt chất, cảnh báo kích ứng & bít tắc lỗ chân lông tức thì. |
| **`compare.html`** | Bảng so sánh trực quan sản phẩm side-by-side theo tiêu chí thành phần, giá bán và an toàn. |
| **`cart.html`** | Giỏ hàng: Cảnh báo Xung đột hoạt chất (Smart Conflict Detector), áp dụng Voucher đa tầng. |
| **`checkout.html`** | Thanh toán đơn hàng: Địa chỉ nhận hàng, phương thức COD & Cổng thanh toán VNPay Sandbox. |
| **`wishlist.html`** | Danh sách sản phẩm yêu thích đã thả tim, chuyển nhanh vào giỏ hàng. |
| **`profile.html`** | Quản lý tài khoản: Thẻ Digital Skin ID, Danh sách đen dị ứng (Allergy Blacklist) & Lịch sử đơn hàng. |
| **`expert-consult.html`** | Trợ lý ảo da liễu Lumi: Khung chat AI thông minh, tư vấn giải đáp y khoa & thêm combo vào giỏ. |
| **`support.html`** | Trung tâm hỗ trợ: 4 nhóm chính sách và FAQ giải đáp câu hỏi thường gặp dạng accordion. |
| **`admin.html`** | Bảng điều khiển quản trị: Thống kê doanh thu, biểu đồ phân bổ danh mục & cấu hình tỷ giá USD/VND. |

---

## 3. Các Tính Năng Tương Tác Có Sẵn Trên File HTML

- **Chuyển đổi Tiền Tệ Tức Thời (VND ↔ USD):** Bấm nút `₫ VND` hoặc `$ USD` trên thanh điều hướng Navbar để cập nhật lại toàn bộ giá trên màn hình theo tỷ giá `1 USD = 25.400 VND`.
- **Ngăn Kéo Giỏ Hàng (Cart Drawer):** Bấm vào biểu tượng giỏ hàng 🛍️ để mở drawer trượt mượt mà từ cạnh phải màn hình.
- **Cửa Sổ Đăng Nhập / Đăng Ký (Auth Modal):** Bấm vào biểu tượng tài khoản 👤 để mở modal pop-up.
- **Chuyển Tab Chuyên Sâu (Tabs Switching):** Hoạt động mượt mà trên trang Chi tiết sản phẩm (INCI / Đánh giá / Hướng dẫn dùng) và Skin Quiz.
"""

with open(os.path.join(OUTPUT_DIR, "README.md"), "w", encoding="utf-8") as f:
    f.write(readme_content)

print(f"\\n[HOÀN THÀNH] Toàn bộ 13 trang HTML đã được export thành công vào: {OUTPUT_DIR}")
