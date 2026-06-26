import sqlite3


def create_sample_database():
    conn = sqlite3.connect("business.db")
    cursor = conn.cursor()

    # Create customers table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS customers (
            id INTEGER PRIMARY KEY,
            name TEXT,
            email TEXT,
            city TEXT
        )
    """)

    # Create orders table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS orders (
            id INTEGER PRIMARY KEY,
            customer_id INTEGER,
            product TEXT,
            amount REAL,
            order_date TEXT,
            FOREIGN KEY (customer_id) REFERENCES customers(id)
        )
    """)

    # Insert sample customers
    customers = [
        (1, "Vidura Silva",        "vidura@gmail.com",  "Colombo"),
        (2, "Kasun Perera",        "kasun@gmail.com",   "Kandy"),
        (3, "Nimasha Fernando",    "nimasha@gmail.com", "Galle"),
        (4, "Ashan Bandara",       "ashan@gmail.com",   "Colombo"),
        (5, "Dilini Jayawardena",  "dilini@gmail.com",  "Matara"),
    ]
    cursor.executemany(
        "INSERT OR IGNORE INTO customers (id, name, email, city) VALUES (?, ?, ?, ?)",
        customers
    )

    # Insert sample orders
    orders = [
        (1, 1, "Laptop",     75000, "2026-06-01"),
        (2, 1, "Mouse",       2500, "2026-06-10"),
        (3, 2, "Keyboard",    4500, "2026-06-05"),
        (4, 3, "Monitor",    45000, "2026-06-12"),
        (5, 4, "Headphones",  8500, "2026-06-15"),
        (6, 5, "Webcam",      6000, "2026-06-18"),
        (7, 2, "Laptop",     72000, "2026-06-20"),
        (8, 3, "Mouse",       2500, "2026-06-22"),
    ]
    cursor.executemany(
        "INSERT OR IGNORE INTO orders (id, customer_id, product, amount, order_date) VALUES (?, ?, ?, ?, ?)",
        orders
    )

    conn.commit()
    conn.close()

    print("Database created: business.db")


if __name__ == "__main__":
    create_sample_database()
