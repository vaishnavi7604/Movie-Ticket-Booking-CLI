import mysql.connector

def get_connection():
    conn = mysql.connector.connect(
        host="localhost",
        user="root",
        password="Vaishu@07",  
        database="bookmyshow"    
    )
    cursor = conn.cursor(buffered=True)
    return conn, cursor
