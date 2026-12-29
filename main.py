import os

from admin import Admin
from user import User
from shop import Shop
from storage import DataError


def main():
    admin = Admin()
    user_manager = User()

    while True:
        print("\n========================")
        print("PyMarket")
        print("========================")
        print("1. Admin")
        print("2. User")
        print("0. Exit")
        print("========================")
        choice = input("Enter your choice: ").strip()

        if choice == "1":
            if admin.login():
                admin.admin_panel()

        elif choice == "2":
            while True:
                print("\n========================")
                print("User Menu")
                print("========================")
                print("1. Login")
                print("2. Sign Up")
                print("0. Back")
                print("========================")
                user_choice = input("Enter your choice: ").strip()

                if user_choice == "1":
                    if user_manager.login():
                        shop = Shop(user_manager.get_current_user())
                        shop.shop_menu()
                        user_manager.logout()

                elif user_choice == "2":
                    user_manager.signup()

                elif user_choice == "0":
                    break

                else:
                    print("Error: Invalid choice. Please try again.")

        elif choice == "0":
            print("Thank you for using PyMarket. Goodbye!")
            break

        else:
            print("Error: Invalid choice. Please try again.")


if __name__ == "__main__":
    # Data files live next to this script, wherever it is launched from
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    try:
        main()
    except DataError as exc:
        print(f"\nError: {exc} Please fix the file and run again.")
    except (KeyError, TypeError, ValueError):
        print("\nError: A data file has a damaged record. Please fix it.")
    except (KeyboardInterrupt, EOFError):
        print("\nGoodbye!")
