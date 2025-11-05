from db_connection import get_connection
conn, cursor = get_connection()

def add_movie():
    title = input("Enter movie title: ")
    genre = input("Enter genre: ")
    duration = int(input("Enter duration (mins): "))
    cursor.execute("insert into movies(title, genre, duration) values (%s, %s, %s)", 
                (title, genre, duration))
    conn.commit()
    print("Movie added successfully!")

def add_show():
    cursor.execute("select * from movies")
    movies = cursor.fetchall()
    if not movies:
        print("No movies found. Add movies first.")
        return
    for m in movies:
        print(f"{m[0]} | {m[1]} | {m[2]} | {m[3]} mins")
    movie_id = int(input("Enter movie ID to add show for: "))
    show_time = input("Enter show time (YYYY-MM-DD HH:MM:SS): ")
    seats = int(input("Enter available seats: "))
    cursor.execute("insert into shows(movie_id, show_time, available_seats) values (%s, %s, %s)", 
            (movie_id, show_time, seats))
    conn.commit()
    print("Show added successfully!")

def view_movies():
    cursor.execute("select * from movies")
    movies = cursor.fetchall()
    if not movies:
        print("No movies found.")
    else:
        for m in movies:
            print(f"{m[0]} | {m[1]} | {m[2]} | {m[3]} mins")

def view_shows():
    cursor.execute("select s.show_id, m.title, s.show_time, s.available_seats from shows s join movies m on s.movie_id=m.movie_id")
    shows = cursor.fetchall()
    if not shows:
        print("No shows found.")
    else:
        for s in shows:
            print(f"{s[0]} | {s[1]} | {s[2]} | Seats: {s[3]}")
def view_user_bookings():
    cursor.execute("""
        select b.booking_id, u.username, m.title, s.show_time, b.seats_booked, b.booking_time, b.payment_mode
        from bookings b
        join users u on b.user_id = u.user_id
        join shows s on b.show_id = s.show_id
        join movies m on s.movie_id = m.movie_id
        order by b.booking_time
    """)
    bookings = cursor.fetchall()
    if not bookings:
        print("No bookings found.")
        return

    for b in bookings:
        print(f"Booking ID: {b[0]} | User: {b[1]} | Movie: {b[2]} | Show: {b[3]} | Seats: {b[4]} | Time: {b[5]} | Payment: {b[6]}")
