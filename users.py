from db_connection import get_connection
from datetime import datetime

conn, cursor = get_connection()

# -------------------- User Functions --------------------

def register():
    username = input("Enter username: ")
    password = input("Enter password: ")  # Note: visible
    cursor.execute("INSERT INTO users(username, password) VALUES (%s, %s)", (username, password))
    conn.commit()
    print("Registration successful")

def login():
    username = input("Enter username: ")
    password = input("Enter password: ")
    cursor.execute("SELECT user_id FROM users WHERE username=%s AND password=%s", (username, password))
    user = cursor.fetchone()
    if user:
        print("Login successful")
        return user[0]
    else:
        print("Invalid credentials")
        return None

# -------------------- View Functions --------------------

def view_movies():
    cursor.execute("SELECT * FROM movies")
    movies = cursor.fetchall()
    if len(movies) == 0:
        print("No movies found.")
    else:
        for m in movies:
            print(f"{m[0]} | {m[1]} | {m[2]} | {m[3]} mins")

def view_shows():
    cursor.execute("""
        SELECT s.show_id, m.title, s.show_time, s.available_seats 
        FROM shows s 
        JOIN movies m ON s.movie_id = m.movie_id
    """)
    shows = cursor.fetchall()
    if len(shows) == 0:
        print("No shows found.")
    else:
        for s in shows:
            print(f"{s[0]} | {s[1]} | {s[2]} | Seats: {s[3]}")

# -------------------- Booking Functions --------------------

def book_ticket(user_id):
    view_shows()
    show_id = int(input("Enter show ID to book: "))

    # Fetch available seats count
    cursor.execute("SELECT available_seats FROM shows WHERE show_id=%s", (show_id,))
    result = cursor.fetchone()
    if not result:
        print("Show not found.")
        return
    available_seats = result[0]
    if available_seats <= 0:
        print("No seats available for this show.")
        return

    # Generate seat map (70 seats: 7 rows x 10 seats)
    rows = 7
    seats_per_row = 10
    all_seats = []
    for r in range(rows):
        row_label = chr(ord('A') + r)
        for s in range(1, seats_per_row + 1):
            all_seats.append(f"{row_label}{s}")

    # Fetch already booked seats
    cursor.execute("SELECT seats_booked FROM bookings WHERE show_id=%s", (show_id,))
    booked = cursor.fetchall()
    booked_seats = []
    for b in booked:
        seats_str = str(b[0])  # convert int to str for old bookings
        seats_list = seats_str.split(",")
        booked_seats.extend(seats_list)

    # Create seat map for display
    seat_map = []
    for r in range(rows):
        row_label = chr(ord('A') + r)
        row = []
        for s in range(1, seats_per_row + 1):
            seat_code = f"{row_label}{s}"
            if seat_code in booked_seats:
                row.append("X")
            else:
                row.append(seat_code)
        seat_map.append(row)

    # Display seat map
    print("\nSeat Map (X = booked):")
    for r in seat_map:
        print("  ".join(r))

    # User chooses exact seats
    seat_choice = input(f"\nEnter seat(s) to book (comma-separated, max {available_seats} seats): ")
    seats_to_book = [s.strip() for s in seat_choice.split(",")]

    # Validate seats
    for seat in seats_to_book:
        if seat in booked_seats:
            print(f"Seat {seat} is already booked! Try again.")
            return
        if seat not in all_seats:
            print(f"Seat {seat} is invalid! Try again.")
            return
    if len(seats_to_book) > available_seats:
        print("Not enough seats available.")
        return

    # Payment mode
    print("\nChoose Payment Mode:")
    print("1. UPI\n2. Debit Card\n3. Net Banking\n4. Cash")
    payment_choice = input("Enter choice: ")
    payment_modes = {"1": "UPI", "2": "Debit Card", "3": "Net Banking", "4": "Cash"}
    payment_mode = payment_modes.get(payment_choice, "Cash")

    # Update DB
    cursor.execute("UPDATE shows SET available_seats = available_seats - %s WHERE show_id=%s",
                   (len(seats_to_book), show_id))
    cursor.execute("""INSERT INTO bookings(user_id, show_id, seats_booked, booking_time, payment_mode)
                      VALUES (%s, %s, %s, %s, %s)""",
                   (user_id, show_id, ",".join(seats_to_book), datetime.now(), payment_mode))
    conn.commit()

    print(f"\nBooking successful! Seats booked: {', '.join(seats_to_book)} | Paid via {payment_mode}")

# -------------------- View / Cancel Bookings --------------------

def view_bookings(user_id):
    cursor.execute("""
        SELECT b.booking_id, m.title, s.show_time, b.seats_booked, b.booking_time, b.payment_mode
        FROM bookings b
        JOIN shows s ON b.show_id = s.show_id
        JOIN movies m ON s.movie_id = m.movie_id
        WHERE b.user_id=%s
    """, (user_id,))
    bookings = cursor.fetchall()
    if len(bookings) == 0:
        print("No bookings found.")
    else:
        for b in bookings:
            print(f"Booking ID: {b[0]} | {b[1]} | {b[2]} | Seats: {b[3]} | Time: {b[4]} | Payment: {b[5]}")

def cancel_booking(user_id):
    cursor.execute("""
        SELECT b.booking_id, m.title, s.show_time, b.seats_booked
        FROM bookings b
        JOIN shows s ON b.show_id = s.show_id
        JOIN movies m ON s.movie_id = m.movie_id
        WHERE b.user_id=%s
    """, (user_id,))
    bookings = cursor.fetchall()

    if len(bookings) == 0:
        print("You have no bookings.")
        return

    print("\nYour Bookings:")
    for i, b in enumerate(bookings, start=1):
        print(f"{i}. Booking ID: {b[0]} | Movie: {b[1]} | Show: {b[2]} | Seats: {b[3]}")

    choice = int(input("Enter the number of the booking to cancel: "))
    if choice < 1 or choice > len(bookings):
        print("Invalid choice")
        return

    booking_id, _, _, seats_str = bookings[choice - 1]

    # Convert old integer bookings to string
    seats_str = str(seats_str)
    seats_to_cancel = seats_str.split(",")
    num_seats = len(seats_to_cancel)

    # Update available seats in shows table
    cursor.execute("""
        UPDATE shows 
        SET available_seats = available_seats + %s 
        WHERE show_id = (SELECT show_id FROM bookings WHERE booking_id=%s)
    """, (num_seats, booking_id))

    # Delete booking
    cursor.execute("DELETE FROM bookings WHERE booking_id=%s", (booking_id,))
    conn.commit()

    print(f"Booking cancelled successfully! Seats freed: {', '.join(seats_to_cancel)}")
