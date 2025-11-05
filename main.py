from admin import add_movie, add_show, view_movies, view_shows, view_user_bookings
from users import register, login, view_movies as user_view_movies, view_shows as user_view_shows, book_ticket, view_bookings, cancel_booking

ADMIN_PASSWORD = "admin123"

def user_menu(user_id):
    while True:
        print("\n----- User Menu -----")
        print("1. View Movies")
        print("2. View Shows")
        print("3. Book Ticket")
        print("4. My Bookings")
        print("5. Cancel Booking")
        print("6. Logout")

        choice = input("Enter choice: ")
        if choice == "1":
            user_view_movies()
        elif choice == "2":
            user_view_shows()
        elif choice == "3":
            book_ticket(user_id)
        elif choice == "4":
            view_bookings(user_id)
        elif choice == "5":
            cancel_booking(user_id)
        elif choice == "6":
            print("Logged out.")
            break
        else:
            print("Invalid choice")

def admin_menu():
    while True:
        print("\n----- Admin Menu -----")
        print("1. Add Movie")
        print("2. Add Show")
        print("3. View Movies")
        print("4. View Shows")
        print("5. View User Bookings")
        print("6. Logout")


        choice = input("Enter choice: ")
        if choice == "1":
            add_movie()
        elif choice == "2":
            add_show()
        elif choice == "3":
            view_movies()
        elif choice == "4":
            view_shows()
        elif choice == "5":
            view_user_bookings()
        elif choice == "6":
            print("Logged out.")
            break
        else:
            print("Invalid choice")

def main():
    print("Welcome to Movie Ticket Booking CLI")
    while True:
        print("\n1. User\n2. Admin\n3. Exit")
        role = input("Enter choice: ")

        if role == "1":  # User
            print("\n1. New User\n2. Existing User\n3. Back")
            user_choice = input("Enter choice: ")
            if user_choice == "1":
                register()
            elif user_choice == "2":
                user_id = login()
                if user_id:
                    user_menu(user_id)
            elif user_choice == "3":
                continue
            else:
                print("Invalid choice")

        elif role == "2":  # Admin
            password = input("Enter admin password: ")
            if password == ADMIN_PASSWORD:
                admin_menu()
            else:
                print("Wrong password")

        elif role == "3":
            print("Bye!")
            break
        else:
            print("Invalid choice")

if __name__ == "__main__":
    main()
