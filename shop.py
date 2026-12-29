from storage import load_json, save_json


class Shop:
    def __init__(self, username):
        self.username = username
        self.products_file = "products.json"
        self.orders_file = "orders.json"
        self.carts_file = "carts.json"
        # List of dicts: {"product_id", "name", "price", "quantity"}
        self.cart = self._load_json(self.carts_file, default={}).get(username, [])

    def _load_json(self, filename, default=None):
        return load_json(filename, default)

    def _save_json(self, filename, data):
        return save_json(filename, data)

    def _save_cart(self):
        carts = self._load_json(self.carts_file, default={})
        carts[self.username] = self.cart
        self._save_json(self.carts_file, carts)

    def show_products(self):
        products = self._load_json(self.products_file, default=[])
        if not products:
            print("No products available.")
            return

        print("\nID\tName\t\tPrice\t\tQuantity")
        print("-" * 55)
        for p in products:
            qty_str = str(p["quantity"]) if p["quantity"] > 0 else "Out of Stock"
            print(f"{p['id']}\t{p['name']}\t\t{p['price']}\t\t{qty_str}")

    def add_to_cart(self):
        products = self._load_json(self.products_file, default=[])
        if not products:
            print("No products available.")
            return

        try:
            product_id = int(input("Enter product ID: ").strip())
        except ValueError:
            print("Error: Product ID must be a valid integer.")
            return

        product = None
        for p in products:
            if p["id"] == product_id:
                product = p
                break

        if product is None:
            print("Error: Product not found.")
            return

        if product["quantity"] <= 0:
            print("Error: Product is out of stock.")
            return

        try:
            quantity = int(input("Enter quantity: ").strip())
            if quantity <= 0:
                print("Error: Quantity must be greater than zero.")
                return
        except ValueError:
            print("Error: Quantity must be a valid integer.")
            return

        # Check existing quantity in cart for this product
        current_in_cart = 0
        for item in self.cart:
            if item["product_id"] == product_id:
                current_in_cart = item["quantity"]
                break

        if current_in_cart + quantity > product["quantity"]:
            print(f"Error: Not enough stock. Available: {product['quantity']}, "
                  f"Already in cart: {current_in_cart}")
            return

        # Add or update cart
        found = False
        for item in self.cart:
            if item["product_id"] == product_id:
                item["quantity"] += quantity
                found = True
                break

        if not found:
            self.cart.append({
                "product_id": product_id,
                "name": product["name"],
                "price": product["price"],
                "quantity": quantity
            })

        self._save_cart()
        print(f"Added {quantity} x '{product['name']}' to cart.")

    def show_cart(self):
        if not self.cart:
            print("Your cart is empty.")
            return

        print("\n========================")
        print("Shopping Cart")
        print("========================")
        print("Name\t\tQty\tTotal")
        print("-" * 40)
        grand_total = 0
        for item in self.cart:
            total = item["price"] * item["quantity"]
            grand_total += total
            print(f"{item['name']}\t\t{item['quantity']}\t{total}")
        print("-" * 40)
        print(f"Total: {grand_total}")
        print("========================")

    def remove_from_cart(self):
        if not self.cart:
            print("Your cart is empty.")
            return

        try:
            product_id = int(input("Enter product ID: ").strip())
        except ValueError:
            print("Error: Product ID must be a valid integer.")
            return

        found = False
        for i, item in enumerate(self.cart):
            if item["product_id"] == product_id:
                removed_name = item["name"]
                self.cart.pop(i)
                self._save_cart()
                found = True
                print(f"'{removed_name}' removed from cart.")
                break

        if not found:
            print("Error: Product not found in cart.")

    def checkout(self):
        if not self.cart:
            print("Error: Your cart is empty. Cannot checkout.")
            return

        # Calculate total
        grand_total = sum(item["price"] * item["quantity"] for item in self.cart)

        print("\n========================")
        print("Checkout")
        print("========================")
        print(f"Total Price: {grand_total}")
        confirm = input("Confirm purchase? (y/n): ").strip().lower()

        if confirm != "y":
            print("Purchase cancelled.")
            return

        # Re-check stock
        products = self._load_json(self.products_file, default=[])
        for item in self.cart:
            product = None
            for p in products:
                if p["id"] == item["product_id"]:
                    product = p
                    break
            if product is None:
                print(f"Error: Product '{item['name']}' no longer exists.")
                return
            if product["name"] != item["name"]:
                print(f"Error: '{item['name']}' has changed. Remove it from your cart.")
                return
            if product["price"] != item["price"]:
                item["price"] = product["price"]
                self._save_cart()
                new_total = sum(i["price"] * i["quantity"] for i in self.cart)
                print(f"Price of '{item['name']}' changed. New total: {new_total}. "
                      "Please checkout again.")
                return
            if product["quantity"] < item["quantity"]:
                print(f"Error: Not enough stock for '{item['name']}'. "
                      f"Available: {product['quantity']}")
                return

        # Read orders before changing stock
        orders = self._load_json(self.orders_file, default=[])
        try:
            self._save_json(self.orders_file, orders)
        except OSError:
            return

        # Deduct quantities
        for item in self.cart:
            for p in products:
                if p["id"] == item["product_id"]:
                    p["quantity"] -= item["quantity"]
                    break

        if not self._save_json(self.products_file, products):
            print("Error: Failed to update product stock.")
            return

        # Save order
        order = {
            "username": self.username,
            "products": [
                {
                    "product_id": item["product_id"],
                    "name": item["name"],
                    "quantity": item["quantity"],
                    "price": item["price"]
                }
                for item in self.cart
            ],
            "total": grand_total
        }

        orders.append(order)
        if not self._save_json(self.orders_file, orders):
            print("Error: Failed to save order.")
            return

        # Clear cart
        self.cart = []
        self._save_cart()
        print("Purchase completed successfully!")

    def purchase_history(self):
        orders = self._load_json(self.orders_file, default=[])
        user_orders = [o for o in orders if o.get("username") == self.username]

        if not user_orders:
            print("No purchase history found.")
            return

        print("\n========================")
        print("My Purchase History")
        print("========================")
        for order in user_orders:
            for prod in order.get("products", []):
                total = prod.get("quantity", 0) * prod.get("price", 0)
                print(f"Product: {prod.get('name', 'Unknown')}")
                print(f"Quantity: {prod.get('quantity', 0)}")
                print(f"Total: {total}")
                print("-" * 30)
        print("========================")

    def shop_menu(self):
        while True:
            print("\n========================")
            print("Shop Menu")
            print("========================")
            print("1. Show Products")
            print("2. Add to Cart")
            print("3. Show Cart")
            print("4. Remove from Cart")
            print("5. Checkout")
            print("6. Purchase History")
            print("0. Logout")
            print("========================")
            choice = input("Enter your choice: ").strip()

            if choice == "1":
                self.show_products()
            elif choice == "2":
                self.add_to_cart()
            elif choice == "3":
                self.show_cart()
            elif choice == "4":
                self.remove_from_cart()
            elif choice == "5":
                self.checkout()
            elif choice == "6":
                self.purchase_history()
            elif choice == "0":
                print("Logged out from Shop.")
                break
            else:
                print("Error: Invalid choice. Please try again.")
