from storage import load_json, save_json


class Admin:
    def __init__(self):
        self.admin_file = "admin.json"
        self.products_file = "products.json"
        self.users_file = "users.json"
        self.orders_file = "orders.json"

    def _load_json(self, filename, default=None):
        return load_json(filename, default)

    def _save_json(self, filename, data):
        return save_json(filename, data)

    def login(self):
        admin_data = self._load_json(self.admin_file, default={})
        if not isinstance(admin_data, dict) or "username" not in admin_data:
            print("Error: Admin credentials not found.")
            return False

        username = input("Enter admin username: ").strip()
        password = input("Enter admin password: ").strip()

        if username == admin_data.get("username") and password == admin_data.get("password"):
            print("Admin login successful!")
            return True
        else:
            print("Error: Invalid username or password.")
            return False

    def show_products(self):
        products = self._load_json(self.products_file, default=[])
        if not products:
            print("No products available.")
            return

        print("\nID\tName\t\tPrice\t\tQuantity")
        print("-" * 50)
        for p in products:
            print(f"{p['id']}\t{p['name']}\t\t{p['price']}\t\t{p['quantity']}")

    def add_product(self):
        products = self._load_json(self.products_file, default=[])

        name = input("Enter product name: ").strip()
        if not name:
            print("Error: Product name cannot be empty.")
            return

        try:
            price = int(input("Enter product price: ").strip())
            if price <= 0:
                print("Error: Price must be greater than zero.")
                return
        except ValueError:
            print("Error: Price must be a whole number.")
            return

        try:
            quantity = int(input("Enter product quantity: ").strip())
            if quantity < 0:
                print("Error: Quantity cannot be negative.")
                return
        except ValueError:
            print("Error: Quantity must be a valid integer.")
            return

        # Generate unique ID
        if products:
            new_id = max(p["id"] for p in products) + 1
        else:
            new_id = 1

        new_product = {
            "id": new_id,
            "name": name,
            "price": price,
            "quantity": quantity
        }
        products.append(new_product)
        if self._save_json(self.products_file, products):
            print(f"Product '{name}' added successfully with ID {new_id}.")

    def delete_product(self):
        products = self._load_json(self.products_file, default=[])
        if not products:
            print("No products available.")
            return

        try:
            product_id = int(input("Enter product ID: ").strip())
        except ValueError:
            print("Error: Product ID must be a valid integer.")
            return

        found = False
        for i, p in enumerate(products):
            if p["id"] == product_id:
                deleted_name = p["name"]
                products.pop(i)
                found = True
                break

        if found:
            if self._save_json(self.products_file, products):
                print(f"Product '{deleted_name}' (ID: {product_id}) deleted successfully.")
        else:
            print("Error: Product not found.")

    def update_product(self):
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

        while True:
            print("\n========================")
            print("1. Update Name")
            print("2. Update Price")
            print("3. Update Quantity")
            print("0. Back")
            print("========================")
            choice = input("Enter your choice: ").strip()

            if choice == "1":
                new_name = input("Enter new name: ").strip()
                if not new_name:
                    print("Error: Name cannot be empty.")
                    continue
                product["name"] = new_name
                if self._save_json(self.products_file, products):
                    print("Product name updated successfully.")

            elif choice == "2":
                try:
                    new_price = int(input("Enter new price: ").strip())
                    if new_price <= 0:
                        print("Error: Price must be greater than zero.")
                        continue
                    product["price"] = new_price
                    if self._save_json(self.products_file, products):
                        print("Product price updated successfully.")
                except ValueError:
                    print("Error: Price must be a whole number.")

            elif choice == "3":
                try:
                    new_qty = int(input("Enter new quantity: ").strip())
                    if new_qty < 0:
                        print("Error: Quantity cannot be negative.")
                        continue
                    product["quantity"] = new_qty
                    if self._save_json(self.products_file, products):
                        print("Product quantity updated successfully.")
                except ValueError:
                    print("Error: Quantity must be a valid integer.")

            elif choice == "0":
                break
            else:
                print("Error: Invalid choice. Please try again.")

    def show_users(self):
        users = self._load_json(self.users_file, default=[])
        if not users:
            print("No registered users.")
            return

        print("\n========================")
        print("Registered Users")
        print("========================")
        for u in users:
            print(u["username"])
        print("========================")

    def show_purchases(self):
        orders = self._load_json(self.orders_file, default=[])
        if not orders:
            print("No purchase history available.")
            return

        print("\n========================")
        print("Purchase History")
        print("========================")
        for order in orders:
            username = order.get("username", "Unknown")
            products = order.get("products", [])
            for prod in products:
                print(f"Username: {username}")
                print(f"Product: {prod.get('name', 'Unknown')}")
                print(f"Quantity: {prod.get('quantity', 0)}")
                total = prod.get("quantity", 0) * prod.get("price", 0)
                print(f"Total: {total}")
                print("-" * 30)
        print("========================")

    def admin_panel(self):
        while True:
            print("\n========================")
            print("Admin Panel")
            print("========================")
            print("1. Show Products")
            print("2. Add Product")
            print("3. Delete Product")
            print("4. Update Product")
            print("5. Show Users")
            print("6. Show Purchases")
            print("0. Logout")
            print("========================")
            choice = input("Enter your choice: ").strip()

            if choice == "1":
                self.show_products()
            elif choice == "2":
                self.add_product()
            elif choice == "3":
                self.delete_product()
            elif choice == "4":
                self.update_product()
            elif choice == "5":
                self.show_users()
            elif choice == "6":
                self.show_purchases()
            elif choice == "0":
                print("Logged out from Admin Panel.")
                break
            else:
                print("Error: Invalid choice. Please try again.")
