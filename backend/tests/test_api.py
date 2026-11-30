"""
Automated Integration & Unit Test Suite for BeautyAI Backend
Runs with standard unittest or pytest:
  python -m unittest discover backend/tests -v
"""
import os
import sys
import unittest
from datetime import datetime, timezone

# Ensure backend is in python path
BACKEND_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if BACKEND_DIR not in sys.path:
    sys.path.insert(0, BACKEND_DIR)

from fastapi.testclient import TestClient
from main import app


class TestBeautyAIAPI(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.client = TestClient(app)
        # Create a unique test user
        cls.test_email = f"test_{int(datetime.now(timezone.utc).timestamp())}@beautyai.test"
        cls.test_password = "SecurePassword123!"

    # ─── 1. Health & Server Info Tests ─────────────────────────
    def test_01_root_endpoint(self):
        """Test root endpoint returns welcome and docs info."""
        response = self.client.get("/")
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual(data.get("version"), "1.0.0")
        self.assertIn("docs", data)

    def test_02_health_endpoint(self):
        """Test healthcheck endpoint."""
        response = self.client.get("/api/health")
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual(data.get("status"), "healthy")
        self.assertEqual(data.get("service"), "BeautyAI")

    # ─── 2. Product Catalog Tests ──────────────────────────────
    def test_03_list_products_pagination(self):
        """Test product list returns paginated items."""
        response = self.client.get("/api/products/?page=1&per_page=5")
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertIn("products", data)
        self.assertIn("total", data)
        self.assertLessEqual(len(data["products"]), 5)

    def test_04_search_products_by_query(self):
        """Test searching products by query keyword."""
        response = self.client.get("/api/products/?query=cleanser&per_page=3")
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertIn("total", data)
        self.assertIn("products", data)
        self.assertGreater(data["total"], 0)
        self.assertGreater(len(data["products"]), 0)
        self.assertIn("product_name", data["products"][0])

    def test_05_get_product_detail(self):
        """Test fetching a single product detail by ID."""
        # P503197 is a known Sephora product in dataset
        response = self.client.get("/api/products/P503197")
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual(data.get("product_id"), "P503197")
        self.assertIn("product_name", data)
        self.assertIn("ingredients", data)

    def test_06_product_qrcode_and_barcode(self):
        """Test QR code and Barcode generation endpoint for product lookup."""
        response = self.client.get("/api/products/P503197/qrcode")
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual(data.get("product_id"), "P503197")
        self.assertTrue(data.get("qr_code_svg", "").startswith("data:image/svg+xml;base64,"))
        self.assertTrue(data.get("barcode_svg", "").startswith("data:image/svg+xml;base64,"))

    def test_07_categories_and_brands(self):
        """Test retrieval of distinct categories and brands."""
        cat_resp = self.client.get("/api/products/categories")
        self.assertEqual(cat_resp.status_code, 200)
        self.assertIn("categories", cat_resp.json())
        self.assertGreater(len(cat_resp.json()["categories"]), 0)

        brand_resp = self.client.get("/api/products/brands")
        self.assertEqual(brand_resp.status_code, 200)
        self.assertIn("brands", brand_resp.json())
        self.assertGreater(len(brand_resp.json()["brands"]), 0)

    # ─── 3. AI Recommendation Engine Tests ─────────────────────
    def test_08_skin_quiz_recommendation_4tier(self):
        """Test 4-tier Skin Quiz recommendation algorithm."""
        payload = {
            "skin_type": "oily",
            "concerns": ["acne", "pores"],
            "category": "Moisturizers",
            "budget_max": 60.0,
            "top_k": 5
        }
        response = self.client.post("/api/recommendations/skinquiz", json=payload)
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertIn("recommendations", data)
        recs = data["recommendations"]
        self.assertGreater(len(recs), 0)
        # Verify budget filter
        for item in recs:
            self.assertLessEqual(float(item.get("price_usd", 0)), 60.0)

    def test_09_trending_and_featured(self):
        """Test trending and featured product recommendations."""
        trend_resp = self.client.get("/api/recommendations/trending?top_k=4")
        self.assertEqual(trend_resp.status_code, 200)
        self.assertEqual(len(trend_resp.json().get("trending", [])), 4)

        feat_resp = self.client.get("/api/recommendations/featured?top_k=4")
        self.assertEqual(feat_resp.status_code, 200)
        self.assertEqual(len(feat_resp.json().get("featured", [])), 4)

    def test_10_similar_products_content_based(self):
        """Test TF-IDF content-based similar product recommendation."""
        response = self.client.get("/api/recommendations/similar/P503197?top_k=3")
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertIn("similar", data)
        self.assertEqual(len(data.get("similar", [])), 3)

    def test_11_frequently_bought_together(self):
        """Test Apriori association rules for co-purchase suggestions."""
        response = self.client.get("/api/recommendations/frequently-bought-together/P503197?top_k=3")
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertIn("recommendations", data)
        self.assertIn("model", data)

    # ─── 4. Ingredient Safety & AI Consultation Tests ─────────
    def test_12_ingredient_analysis(self):
        """Test cosmetic ingredient list analyzer for facial skincare."""
        sample_ingredients = "Water, Glycerin, Niacinamide, Salicylic Acid, Phenoxyethanol, Fragrance"
        response = self.client.post("/api/ingredients/analyze", json={"ingredients_text": sample_ingredients, "target_area": "face"})
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertIn("identified", data)
        self.assertIn("safety_score", data)
        self.assertIn("cautions", data)
        self.assertIn("benefits", data)
        self.assertEqual(data.get("target_area"), "face")

    def test_12b_hair_ingredient_analysis(self):
        """Test ingredient analyzer for hair & scalp products (BondiBoost/Olaplex style)."""
        hair_ingredients = "Water, Cetearyl Alcohol, Behentrimonium Chloride, Argania Spinosa Kernel Oil, Hydrolyzed Keratin, Biotin"
        response = self.client.post("/api/ingredients/analyze", json={
            "ingredients_text": hair_ingredients,
            "target_area": "hair",
            "condition": "dry-damaged"
        })
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertGreaterEqual(len(data.get("identified", [])), 4)
        self.assertEqual(data.get("target_area"), "hair")
        self.assertIn("dry-damaged", data.get("best_for_skin_types", []))
        self.assertIsNotNone(data.get("condition_evaluation"))
        self.assertTrue(data["condition_evaluation"]["is_suitable"])

    def test_12c_body_ingredient_analysis(self):
        """Test ingredient analyzer for body care & Keratosis Pilaris."""
        body_ingredients = "Water, Glycerin, Urea, Colloidal Oatmeal, Shea Butter, Ceramide"
        response = self.client.post("/api/ingredients/analyze", json={
            "ingredients_text": body_ingredients,
            "category": "Bath & Body",
            "condition": "keratosis-pilaris"
        })
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual(data.get("target_area"), "body")
        self.assertGreaterEqual(len(data.get("identified", [])), 4)
        self.assertIn("keratosis-pilaris", data.get("skin_compatibility", {}))

    def test_12d_conflict_detector(self):
        """Test active ingredient conflict detector between BHA/AHA and Retinol products."""
        bha_res = self.client.get("/api/products/", params={"active_ingredients": "salicylic acid", "per_page": 5})
        ret_res = self.client.get("/api/products/", params={"active_ingredients": "retinol", "per_page": 5})
        self.assertEqual(bha_res.status_code, 200)
        self.assertEqual(ret_res.status_code, 200)
        bha_items = bha_res.json().get("products", [])
        ret_items = ret_res.json().get("products", [])
        if bha_items and ret_items:
            bha_id = bha_items[0]["product_id"]
            ret_id = next((p["product_id"] for p in ret_items if p["product_id"] != bha_id), ret_items[0]["product_id"])
            pids = [bha_id, ret_id]
            conf_res = self.client.post("/api/ingredients/check-conflicts", json={"product_ids": pids})
            self.assertEqual(conf_res.status_code, 200)
            conf_data = conf_res.json()
            self.assertIn("has_conflicts", conf_data)
            self.assertTrue(conf_data.get("has_conflicts"))
            self.assertGreaterEqual(conf_data.get("conflict_count", 0), 1)

    def test_12e_smart_filter_and_dual_currency(self):
        """Test Smart Filter (certifications, free_from, active_ingredients) and Dual Currency (VND/USD)."""
        curr_res = self.client.get("/api/products/settings/currency")
        self.assertEqual(curr_res.status_code, 200)
        self.assertIn("usd_vnd_rate", curr_res.json())

        sf_res = self.client.get("/api/products/", params={
            "highlights_filter": "Vegan",
            "free_from": "paraben_free",
            "active_ingredients": "niacinamide",
            "per_page": 5,
        })
        self.assertEqual(sf_res.status_code, 200)
        sf_data = sf_res.json()
        self.assertIn("exchange_rate", sf_data)
        self.assertGreater(sf_data.get("total", 0), 0)
        first_prod = sf_data["products"][0]
        self.assertIn("price_vnd", first_prod)
        self.assertGreater(first_prod["price_vnd"], 0)


    def test_13_consultation_chat(self):
        """Test rule-based AI skincare consultation chatbot."""
        payload = {
            "message": "Tôi có làn da dầu mụn thì nên dùng sản phẩm nào?",
            "user_id": "guest_tester"
        }
        response = self.client.post("/api/consultation/chat", json=payload)
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertIn("bot_response", data)
        self.assertIn("recommended_products", data)

    # ─── 5. Auth, Cart & Order Workflow Tests ──────────────────
    def test_14_user_registration_and_login(self):
        """Test registering a new account and logging in to receive JWT."""
        reg_payload = {
            "name": "Test User",
            "email": self.test_email,
            "password": self.test_password
        }
        reg_resp = self.client.post("/api/users/register", json=reg_payload)
        self.assertEqual(reg_resp.status_code, 200)
        reg_data = reg_resp.json()
        self.assertIn("token", reg_data)

        # Login
        login_resp = self.client.post("/api/users/login", json={
            "email": self.test_email,
            "password": self.test_password
        })
        self.assertEqual(login_resp.status_code, 200)
        login_data = login_resp.json()
        token = login_data.get("token")
        self.assertIsNotNone(token)

        # Test authenticated /me
        auth_headers = {"Authorization": f"Bearer {token}"}
        me_resp = self.client.get("/api/users/me", headers=auth_headers)
        self.assertEqual(me_resp.status_code, 200)
        self.assertEqual(me_resp.json().get("email"), self.test_email)

        # Test Cart operations
        add_cart = self.client.post("/api/cart/add", json={"product_id": "P503197", "quantity": 1}, headers=auth_headers)
        self.assertEqual(add_cart.status_code, 200)

        get_cart = self.client.get("/api/cart/", headers=auth_headers)
        self.assertEqual(get_cart.status_code, 200)
        self.assertGreater(len(get_cart.json().get("cart", [])), 0)

        # Test Checkout
        checkout_payload = {
            "shipping_name": "Test User",
            "shipping_address": "123 Test Street, Hanoi",
            "shipping_phone": "0987654321",
            "payment_method": "cod",
            "note": "Unit test order"
        }
        checkout_resp = self.client.post("/api/cart/checkout", json=checkout_payload, headers=auth_headers)
        self.assertEqual(checkout_resp.status_code, 200)
        self.assertIn("order_id", checkout_resp.json())

    # ─── 6. Global Error Handling Tests ────────────────────────
    def test_15_global_error_handling_404(self):
        """Test global error handler format for missing resource."""
        response = self.client.get("/api/products/INVALID_PRODUCT_999999")
        self.assertEqual(response.status_code, 404)
        data = response.json()
        self.assertFalse(data.get("success", True))
        self.assertEqual(data.get("status_code"), 404)
        self.assertIn("detail", data)

    def test_16_global_error_handling_422_validation(self):
        """Test global error handler for invalid request body validation."""
        # Missing required field 'skin_type'
        response = self.client.post("/api/recommendations/skinquiz", json={"invalid_field": "test"})
        self.assertEqual(response.status_code, 422)
        data = response.json()
        self.assertFalse(data.get("success", True))
        self.assertEqual(data.get("status_code"), 422)


if __name__ == "__main__":
    unittest.main()
