from storage import load_json, save_json


class User:
    def __init__(self):
        self.users_file = "users.json"
        self.current_user = None

    def _load_json(self, filename, default=None):
        return load_json(filename, default)

    def _save_json(self, filename, data):
        return save_json(filename, data)

    def signup(self):
        users = self._load_json(self.users_file, default=[])

        username = input("Enter username: ").strip()
        if not username:
            print("Error: Username cannot be empty.")
            return False

        # Check if username already exists
        for u in users:
            if str(u.get("username", "")).casefold() == username.casefold():
                print("Error: Username already exists. Please choose another.")
                return False

        password = input("Enter password: ").strip()
        if not password:
            print("Error: Password cannot be empty.")
            return False

        new_user = {
            "username": username,
            "password": password
        }
        users.append(new_user)
        if self._save_json(self.users_file, users):
            print(f"User '{username}' registered successfully!")
            return True
        return False

    def login(self):
        users = self._load_json(self.users_file, default=[])

        username = input("Enter username: ").strip()
        password = input("Enter password: ").strip()

        for u in users:
            name = str(u.get("username", ""))
            if name.casefold() == username.casefold() and u.get("password") == password:
                username = name
                self.current_user = username
                print(f"Welcome, {username}!")
                return True

        print("Error: Invalid username or password.")
        return False

    def get_current_user(self):
        return self.current_user

    def logout(self):
        self.current_user = None
