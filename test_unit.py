"""
Unit Tests for PyMarket Project
Run: python test_unit.py
"""

import unittest
import json
import os
import tempfile
import shutil
from io import StringIO
from contextlib import redirect_stdout
from unittest.mock import patch

from product import Product
from admin import Admin
from user import User
from shop import Shop


class TestProduct(unittest.TestCase):
    """Unit tests for Product class"""

    def test_init(self):
        p = Product(1, "Laptop", 25000000, 5)
        self.assertEqual(p.id, 1)
        self.assertEqual(p.name, "Laptop")
        self.assertEqual(p.price, 25000000)
        self.assertEqual(p.quantity, 5)

    def test_to_dict(self):
        p = Product(2, "Mouse", 500000, 10)
        expected = {"id": 2, "name": "Mouse", "price": 500000, "quantity": 10}
        self.assertEqual(p.to_dict(), expected)

    def test_from_dict(self):
        data = {"id": 3, "name": "Keyboard", "price": 1200000, "quantity": 8}
        p = Product.from_dict(data)
        self.assertEqual(p.id, 3)
        self.assertEqual(p.name, "Keyboard")
        self.assertEqual(p.price, 1200000)
        self.assertEqual(p.quantity, 8)

    def test_roundtrip(self):
        original = Product(10, "Monitor", 3500000, 4)
        restored = Product.from_dict(original.to_dict())
        self.assertEqual(original.id, restored.id)
        self.assertEqual(original.name, restored.name)
        self.assertEqual(original.price, restored.price)
        self.assertEqual(original.quantity, restored.quantity)


class BaseJSONTest(unittest.TestCase):
    """Base class that sets up a temporary directory with JSON files"""

    def setUp(self):
        self.test_dir = tempfile.mkdtemp()
        self.old_cwd = os.getcwd()
        os.chdir(self.test_dir)

        with open("admin.json", "w", encoding="utf-8") as f:
            json.dump({"username": "admin", "password": "1234"}, f)

        with open("products.json", "w", encoding="utf-8") as f:
            json.dump([
                {"id": 1, "name": "Laptop", "price": 25000000, "quantity": 5},
                {"id": 2, "name": "Mouse", "price": 500000, "quantity": 10},
                {"id": 3, "name": "Keyboard", "price": 1200000, "quantity": 8},
            ], f)

        with open("users.json", "w", encoding="utf-8") as f:
            json.dump([], f)

        with open("orders.json", "w", encoding="utf-8") as f:
            json.dump([], f)

    def tearDown(self):
        os.chdir(self.old_cwd)
        shutil.rmtree(self.test_dir)


class TestAdmin(BaseJSONTest):
    """Unit tests for Admin class"""

    def setUp(self):
        super().setUp()
        self.admin = Admin()

    # --- Login ---
    def test_login_success(self):
        with patch("builtins.input", side_effect=["admin", "1234"]):
            with redirect_stdout(StringIO()):
                result = self.admin.login()
        self.assertTrue(result)

    def test_login_wrong_username(self):
        with patch("builtins.input", side_effect=["wrong", "1234"]):
            with redirect_stdout(StringIO()):
                result = self.admin.login()
        self.assertFalse(result)

    def test_login_wrong_password(self):
        with patch("builtins.input", side_effect=["admin", "wrong"]):
            with redirect_stdout(StringIO()):
                result = self.admin.login()
        self.assertFalse(result)

    # --- Show Products ---
    def test_show_products(self):
        f = StringIO()
        with redirect_stdout(f):
            self.admin.show_products()
        out = f.getvalue()
        self.assertIn("Laptop", out)
        self.assertIn("Mouse", out)
        self.assertIn("Keyboard", out)
        self.assertIn("25000000", out)

    def test_show_products_empty(self):
        with open("products.json", "w") as f:
            json.dump([], f)
        f = StringIO()
        with redirect_stdout(f):
            self.admin.show_products()
        self.assertIn("No products", f.getvalue())

    # --- Add Product ---
    def test_add_product_success(self):
        with patch("builtins.input", side_effect=["Monitor", "3500000", "7"]):
            with redirect_stdout(StringIO()):
                self.admin.add_product()
        products = json.load(open("products.json"))
        self.assertEqual(len(products), 4)
        monitor = next(p for p in products if p["name"] == "Monitor")
        self.assertEqual(monitor["id"], 4)
        self.assertEqual(monitor["price"], 3500000)
        self.assertEqual(monitor["quantity"], 7)

    def test_add_product_auto_id(self):
        with patch("builtins.input", side_effect=["A", "100", "1"]):
            with redirect_stdout(StringIO()):
                self.admin.add_product()
        with patch("builtins.input", side_effect=["B", "200", "2"]):
            with redirect_stdout(StringIO()):
                self.admin.add_product()
        products = json.load(open("products.json"))
        ids = [p["id"] for p in products]
        self.assertEqual(ids, [1, 2, 3, 4, 5])

    def test_add_product_empty_name(self):
        with patch("builtins.input", side_effect=["", "100", "1"]):
            with redirect_stdout(StringIO()):
                self.admin.add_product()
        products = json.load(open("products.json"))
        self.assertEqual(len(products), 3)

    def test_add_product_zero_price(self):
        with patch("builtins.input", side_effect=["Item", "0", "5"]):
            with redirect_stdout(StringIO()):
                self.admin.add_product()
        products = json.load(open("products.json"))
        self.assertEqual(len(products), 3)

    def test_add_product_negative_price(self):
        with patch("builtins.input", side_effect=["Item", "-50", "5"]):
            with redirect_stdout(StringIO()):
                self.admin.add_product()
        products = json.load(open("products.json"))
        self.assertEqual(len(products), 3)

    def test_add_product_negative_quantity(self):
        with patch("builtins.input", side_effect=["Item", "100", "-1"]):
            with redirect_stdout(StringIO()):
                self.admin.add_product()
        products = json.load(open("products.json"))
        self.assertEqual(len(products), 3)

    def test_add_product_invalid_price_text(self):
        with patch("builtins.input", side_effect=["Item", "abc", "5"]):
            with redirect_stdout(StringIO()):
                self.admin.add_product()
        products = json.load(open("products.json"))
        self.assertEqual(len(products), 3)

    # --- Delete Product ---
    def test_delete_product_success(self):
        with patch("builtins.input", side_effect=["2"]):
            with redirect_stdout(StringIO()):
                self.admin.delete_product()
        products = json.load(open("products.json"))
        self.assertEqual(len(products), 2)
        self.assertFalse(any(p["id"] == 2 for p in products))

    def test_delete_product_not_found(self):
        with patch("builtins.input", side_effect=["999"]):
            f = StringIO()
            with redirect_stdout(f):
                self.admin.delete_product()
        self.assertIn("not found", f.getvalue().lower())
        products = json.load(open("products.json"))
        self.assertEqual(len(products), 3)

    def test_delete_product_invalid_id(self):
        with patch("builtins.input", side_effect=["abc"]):
            f = StringIO()
            with redirect_stdout(f):
                self.admin.delete_product()
        self.assertIn("Error", f.getvalue())

    # --- Update Product ---
    def test_update_product_name(self):
        with patch("builtins.input", side_effect=["1", "1", "Gaming Laptop", "0"]):
            with redirect_stdout(StringIO()):
                self.admin.update_product()
        products = json.load(open("products.json"))
        laptop = next(p for p in products if p["id"] == 1)
        self.assertEqual(laptop["name"], "Gaming Laptop")
        self.assertEqual(laptop["id"], 1)  # ID must not change

    def test_update_product_price(self):
        with patch("builtins.input", side_effect=["1", "2", "30000000", "0"]):
            with redirect_stdout(StringIO()):
                self.admin.update_product()
        products = json.load(open("products.json"))
        laptop = next(p for p in products if p["id"] == 1)
        self.assertEqual(laptop["price"], 30000000)

    def test_update_product_quantity(self):
        with patch("builtins.input", side_effect=["1", "3", "20", "0"]):
            with redirect_stdout(StringIO()):
                self.admin.update_product()
        products = json.load(open("products.json"))
        laptop = next(p for p in products if p["id"] == 1)
        self.assertEqual(laptop["quantity"], 20)

    def test_update_product_not_found(self):
        with patch("builtins.input", side_effect=["999"]):
            f = StringIO()
            with redirect_stdout(f):
                self.admin.update_product()
        self.assertIn("not found", f.getvalue().lower())

    # --- Show Users ---
    def test_show_users_empty(self):
        f = StringIO()
        with redirect_stdout(f):
            self.admin.show_users()
        self.assertIn("No registered", f.getvalue())

    def test_show_users_with_data(self):
        with open("users.json", "w") as f:
            json.dump([
                {"username": "ali", "password": "secret1"},
                {"username": "sara", "password": "secret2"},
            ], f)
        f = StringIO()
        with redirect_stdout(f):
            self.admin.show_users()
        out = f.getvalue()
        self.assertIn("ali", out)
        self.assertIn("sara", out)
        self.assertNotIn("secret1", out)
        self.assertNotIn("secret2", out)

    # --- Show Purchases ---
    def test_show_purchases_empty(self):
        f = StringIO()
        with redirect_stdout(f):
            self.admin.show_purchases()
        self.assertIn("No purchase", f.getvalue())

    def test_show_purchases_with_data(self):
        with open("orders.json", "w") as f:
            json.dump([{
                "username": "ali",
                "products": [{"product_id": 2, "name": "Mouse", "quantity": 3, "price": 500000}],
                "total": 1500000
            }], f)
        f = StringIO()
        with redirect_stdout(f):
            self.admin.show_purchases()
        out = f.getvalue()
        self.assertIn("ali", out)
        self.assertIn("Mouse", out)
        self.assertIn("1500000", out)


class TestUser(BaseJSONTest):
    """Unit tests for User class"""

    def setUp(self):
        super().setUp()
        self.user = User()

    # --- Sign Up ---
    def test_signup_success(self):
        with patch("builtins.input", side_effect=["ali", "pass123"]):
            with redirect_stdout(StringIO()):
                result = self.user.signup()
        self.assertTrue(result)
        users = json.load(open("users.json"))
        self.assertEqual(len(users), 1)
        self.assertEqual(users[0]["username"], "ali")
        self.assertEqual(users[0]["password"], "pass123")

    def test_signup_duplicate(self):
        with open("users.json", "w") as f:
            json.dump([{"username": "ali", "password": "x"}], f)
        with patch("builtins.input", side_effect=["ali", "newpass"]):
            with redirect_stdout(StringIO()):
                result = self.user.signup()
        self.assertFalse(result)
        users = json.load(open("users.json"))
        self.assertEqual(len(users), 1)

    def test_signup_empty_username(self):
        with patch("builtins.input", side_effect=["", "pass"]):
            with redirect_stdout(StringIO()):
                result = self.user.signup()
        self.assertFalse(result)

    def test_signup_empty_password(self):
        with patch("builtins.input", side_effect=["ali", ""]):
            with redirect_stdout(StringIO()):
                result = self.user.signup()
        self.assertFalse(result)

    # --- Login ---
    def test_login_success(self):
        with open("users.json", "w") as f:
            json.dump([{"username": "ali", "password": "pass123"}], f)
        with patch("builtins.input", side_effect=["ali", "pass123"]):
            with redirect_stdout(StringIO()):
                result = self.user.login()
        self.assertTrue(result)
        self.assertEqual(self.user.get_current_user(), "ali")

    def test_login_wrong_password(self):
        with open("users.json", "w") as f:
            json.dump([{"username": "ali", "password": "pass123"}], f)
        with patch("builtins.input", side_effect=["ali", "wrong"]):
            with redirect_stdout(StringIO()):
                result = self.user.login()
        self.assertFalse(result)
        self.assertIsNone(self.user.get_current_user())

    def test_login_nonexistent_user(self):
        with patch("builtins.input", side_effect=["nobody", "pass"]):
            with redirect_stdout(StringIO()):
                result = self.user.login()
        self.assertFalse(result)

    def test_logout(self):
        self.user.current_user = "ali"
        self.user.logout()
        self.assertIsNone(self.user.get_current_user())


class TestShop(BaseJSONTest):
    """Unit tests for Shop class"""

    def setUp(self):
        super().setUp()
        self.shop = Shop("ali")

    # --- Show Products ---
    def test_show_products(self):
        f = StringIO()
        with redirect_stdout(f):
            self.shop.show_products()
        out = f.getvalue()
        self.assertIn("Laptop", out)
        self.assertIn("Mouse", out)

    def test_show_products_out_of_stock(self):
        products = json.load(open("products.json"))
        products[0]["quantity"] = 0
        with open("products.json", "w") as f:
            json.dump(products, f)
        f = StringIO()
        with redirect_stdout(f):
            self.shop.show_products()
        self.assertIn("Out of Stock", f.getvalue())

    # --- Add to Cart ---
    def test_add_to_cart_success(self):
        with patch("builtins.input", side_effect=["2", "3"]):
            with redirect_stdout(StringIO()):
                self.shop.add_to_cart()
        self.assertEqual(len(self.shop.cart), 1)
        self.assertEqual(self.shop.cart[0]["product_id"], 2)
        self.assertEqual(self.shop.cart[0]["quantity"], 3)
        self.assertEqual(self.shop.cart[0]["name"], "Mouse")

    def test_add_to_cart_accumulate(self):
        with patch("builtins.input", side_effect=["2", "2"]):
            with redirect_stdout(StringIO()):
                self.shop.add_to_cart()
        with patch("builtins.input", side_effect=["2", "3"]):
            with redirect_stdout(StringIO()):
                self.shop.add_to_cart()
        self.assertEqual(len(self.shop.cart), 1)
        self.assertEqual(self.shop.cart[0]["quantity"], 5)

    def test_add_to_cart_over_stock(self):
        with patch("builtins.input", side_effect=["2", "100"]):
            f = StringIO()
            with redirect_stdout(f):
                self.shop.add_to_cart()
        self.assertEqual(len(self.shop.cart), 0)
        self.assertIn("not enough", f.getvalue().lower())

    def test_add_to_cart_over_stock_with_existing(self):
        with patch("builtins.input", side_effect=["2", "8"]):
            with redirect_stdout(StringIO()):
                self.shop.add_to_cart()
        with patch("builtins.input", side_effect=["2", "3"]):
            f = StringIO()
            with redirect_stdout(f):
                self.shop.add_to_cart()
        self.assertEqual(self.shop.cart[0]["quantity"], 8)
        self.assertIn("not enough", f.getvalue().lower())

    def test_add_to_cart_product_not_found(self):
        with patch("builtins.input", side_effect=["999", "1"]):
            f = StringIO()
            with redirect_stdout(f):
                self.shop.add_to_cart()
        self.assertIn("not found", f.getvalue().lower())
        self.assertEqual(len(self.shop.cart), 0)

    def test_add_to_cart_zero_quantity(self):
        with patch("builtins.input", side_effect=["2", "0"]):
            f = StringIO()
            with redirect_stdout(f):
                self.shop.add_to_cart()
        self.assertEqual(len(self.shop.cart), 0)

    def test_add_to_cart_negative_quantity(self):
        with patch("builtins.input", side_effect=["2", "-5"]):
            f = StringIO()
            with redirect_stdout(f):
                self.shop.add_to_cart()
        self.assertEqual(len(self.shop.cart), 0)

    def test_add_to_cart_out_of_stock_product(self):
        products = json.load(open("products.json"))
        products[1]["quantity"] = 0  # Mouse
        with open("products.json", "w") as f:
            json.dump(products, f)
        with patch("builtins.input", side_effect=["2", "1"]):
            f = StringIO()
            with redirect_stdout(f):
                self.shop.add_to_cart()
        self.assertIn("out of stock", f.getvalue().lower())
        self.assertEqual(len(self.shop.cart), 0)

    def test_add_to_cart_does_not_reduce_stock(self):
        """Stock must NOT change when adding to cart"""
        with patch("builtins.input", side_effect=["2", "3"]):
            with redirect_stdout(StringIO()):
                self.shop.add_to_cart()
        products = json.load(open("products.json"))
        mouse = next(p for p in products if p["id"] == 2)
        self.assertEqual(mouse["quantity"], 10)

    # --- Show Cart ---
    def test_show_cart_empty(self):
        f = StringIO()
        with redirect_stdout(f):
            self.shop.show_cart()
        self.assertIn("empty", f.getvalue().lower())

    def test_show_cart_with_items(self):
        self.shop.cart = [
            {"product_id": 2, "name": "Mouse", "price": 500000, "quantity": 3},
            {"product_id": 3, "name": "Keyboard", "price": 1200000, "quantity": 2},
        ]
        f = StringIO()
        with redirect_stdout(f):
            self.shop.show_cart()
        out = f.getvalue()
        self.assertIn("Mouse", out)
        self.assertIn("Keyboard", out)
        self.assertIn("3900000", out)  # 3*500000 + 2*1200000

    # --- Remove from Cart ---
    def test_remove_from_cart_success(self):
        self.shop.cart = [
            {"product_id": 2, "name": "Mouse", "price": 500000, "quantity": 3},
            {"product_id": 3, "name": "Keyboard", "price": 1200000, "quantity": 2},
        ]
        with patch("builtins.input", side_effect=["2"]):
            with redirect_stdout(StringIO()):
                self.shop.remove_from_cart()
        self.assertEqual(len(self.shop.cart), 1)
        self.assertEqual(self.shop.cart[0]["product_id"], 3)

    def test_remove_from_cart_not_found(self):
        self.shop.cart = [
            {"product_id": 2, "name": "Mouse", "price": 500000, "quantity": 3},
        ]
        with patch("builtins.input", side_effect=["999"]):
            f = StringIO()
            with redirect_stdout(f):
                self.shop.remove_from_cart()
        self.assertIn("not found", f.getvalue().lower())
        self.assertEqual(len(self.shop.cart), 1)

    def test_remove_from_cart_empty(self):
        f = StringIO()
        with redirect_stdout(f):
            self.shop.remove_from_cart()
        self.assertIn("empty", f.getvalue().lower())

    def test_remove_does_not_change_stock(self):
        self.shop.cart = [
            {"product_id": 2, "name": "Mouse", "price": 500000, "quantity": 3},
        ]
        with patch("builtins.input", side_effect=["2"]):
            with redirect_stdout(StringIO()):
                self.shop.remove_from_cart()
        products = json.load(open("products.json"))
        mouse = next(p for p in products if p["id"] == 2)
        self.assertEqual(mouse["quantity"], 10)

    # --- Checkout ---
    def test_checkout_empty_cart(self):
        f = StringIO()
        with redirect_stdout(f):
            self.shop.checkout()
        self.assertIn("empty", f.getvalue().lower())

    def test_checkout_cancelled(self):
        self.shop.cart = [
            {"product_id": 2, "name": "Mouse", "price": 500000, "quantity": 3},
        ]
        with patch("builtins.input", side_effect=["n"]):
            with redirect_stdout(StringIO()):
                self.shop.checkout()
        self.assertEqual(len(self.shop.cart), 1)
        products = json.load(open("products.json"))
        mouse = next(p for p in products if p["id"] == 2)
        self.assertEqual(mouse["quantity"], 10)

    def test_checkout_success(self):
        self.shop.cart = [
            {"product_id": 2, "name": "Mouse", "price": 500000, "quantity": 3},
            {"product_id": 3, "name": "Keyboard", "price": 1200000, "quantity": 2},
        ]
        with patch("builtins.input", side_effect=["y"]):
            f = StringIO()
            with redirect_stdout(f):
                self.shop.checkout()
        self.assertIn("success", f.getvalue().lower())
        self.assertEqual(len(self.shop.cart), 0)

        products = json.load(open("products.json"))
        mouse = next(p for p in products if p["id"] == 2)
        keyboard = next(p for p in products if p["id"] == 3)
        self.assertEqual(mouse["quantity"], 7)
        self.assertEqual(keyboard["quantity"], 6)

        orders = json.load(open("orders.json"))
        self.assertEqual(len(orders), 1)
        self.assertEqual(orders[0]["username"], "ali")
        self.assertEqual(orders[0]["total"], 3900000)
        self.assertEqual(len(orders[0]["products"]), 2)

    def test_checkout_insufficient_stock_at_confirm(self):
        """Stock reduced by another process between add and checkout"""
        self.shop.cart = [
            {"product_id": 2, "name": "Mouse", "price": 500000, "quantity": 3},
        ]
        products = json.load(open("products.json"))
        products[1]["quantity"] = 1  # only 1 left
        with open("products.json", "w") as f:
            json.dump(products, f)

        with patch("builtins.input", side_effect=["y"]):
            f = StringIO()
            with redirect_stdout(f):
                self.shop.checkout()
        self.assertIn("not enough", f.getvalue().lower())
        # Cart should NOT be cleared
        self.assertEqual(len(self.shop.cart), 1)
        # Order should NOT be saved
        orders = json.load(open("orders.json"))
        self.assertEqual(len(orders), 0)

    # --- Purchase History ---
    def test_purchase_history_empty(self):
        f = StringIO()
        with redirect_stdout(f):
            self.shop.purchase_history()
        self.assertIn("No purchase", f.getvalue())

    def test_purchase_history_own_orders_only(self):
        with open("orders.json", "w") as f:
            json.dump([
                {
                    "username": "ali",
                    "products": [{"product_id": 2, "name": "Mouse", "quantity": 3, "price": 500000}],
                    "total": 1500000
                },
                {
                    "username": "sara",
                    "products": [{"product_id": 1, "name": "Laptop", "quantity": 1, "price": 25000000}],
                    "total": 25000000
                },
            ], f)
        f = StringIO()
        with redirect_stdout(f):
            self.shop.purchase_history()
        out = f.getvalue()
        self.assertIn("Mouse", out)
        self.assertNotIn("Laptop", out)

    def test_purchase_history_shows_details(self):
        with open("orders.json", "w") as f:
            json.dump([{
                "username": "ali",
                "products": [{"product_id": 2, "name": "Mouse", "quantity": 3, "price": 500000}],
                "total": 1500000
            }], f)
        f = StringIO()
        with redirect_stdout(f):
            self.shop.purchase_history()
        out = f.getvalue()
        self.assertIn("Mouse", out)
        self.assertIn("3", out)
        self.assertIn("1500000", out)


class TestJSONPersistence(BaseJSONTest):
    """Tests for JSON load/save and missing file handling"""

    def test_missing_file_creates_default(self):
        os.remove("products.json")
        admin = Admin()
        products = admin._load_json("products.json", default=[])
        self.assertEqual(products, [])
        self.assertTrue(os.path.exists("products.json"))

    def test_corrupt_json_returns_default(self):
        with open("products.json", "w") as f:
            f.write("{invalid json!!!")
        admin = Admin()
        products = admin._load_json("products.json", default=[])
        self.assertEqual(products, [])

    def test_save_and_reload(self):
        admin = Admin()
        data = [{"id": 99, "name": "Test", "price": 1, "quantity": 1}]
        admin._save_json("products.json", data)
        loaded = admin._load_json("products.json", default=[])
        self.assertEqual(loaded, data)

    def test_admin_credentials_not_hardcoded(self):
        """Credentials must come from file, not code"""
        with open("admin.json", "w") as f:
            json.dump({"username": "superadmin", "password": "secret999"}, f)
        admin = Admin()
        with patch("builtins.input", side_effect=["superadmin", "secret999"]):
            with redirect_stdout(StringIO()):
                result = admin.login()
        self.assertTrue(result)


class TestIsolation(BaseJSONTest):
    """Each user has their own cart"""

    def test_separate_carts(self):
        shop_ali = Shop("ali")
        shop_sara = Shop("sara")
        shop_ali.cart.append({"product_id": 2, "name": "Mouse", "price": 500000, "quantity": 1})
        self.assertEqual(len(shop_ali.cart), 1)
        self.assertEqual(len(shop_sara.cart), 0)


if __name__ == "__main__":
    unittest.main(verbosity=2)
