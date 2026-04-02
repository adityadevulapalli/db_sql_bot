import sqlite3
import random
from datetime import datetime, timedelta

DB_NAME = "enterprise.db"


FIRST_NAMES = ["John", "Emma", "Raj", "Sophia", "Liam", "Olivia", "Amit", "Noah"]
LAST_NAMES = ["Smith", "Patel", "Kumar", "Brown", "Lee", "Garcia"]
CITIES = ["New York", "Mumbai", "London", "Bangalore", "Sydney"]

PRODUCTS = [
    ("iPhone 14", 999, "Electronics"),
    ("Samsung TV", 1200, "Electronics"),
    ("Nike Shoes", 150, "Clothing"),
    ("Levi Jeans", 80, "Clothing"),
    ("Pizza", 20, "Food"),
    ("Burger", 10, "Food"),
    ("Laptop", 1500, "Electronics"),
    ("Headphones", 200, "Electronics"),
]


def create_tables(cur):
    cur.executescript("""
    DROP TABLE IF EXISTS order_items;
    DROP TABLE IF EXISTS orders;
    DROP TABLE IF EXISTS customers;
    DROP TABLE IF EXISTS products;

    CREATE TABLE customers (
        id INTEGER PRIMARY KEY,
        name TEXT,
        email TEXT,
        city TEXT
    );

    CREATE TABLE products (
        id INTEGER PRIMARY KEY,
        name TEXT,
        price REAL,
        category TEXT
    );

    CREATE TABLE orders (
        id INTEGER PRIMARY KEY,
        customer_id INTEGER,
        order_date TEXT,
        FOREIGN KEY(customer_id) REFERENCES customers(id)
    );

    CREATE TABLE order_items (
        id INTEGER PRIMARY KEY,
        order_id INTEGER,
        product_id INTEGER,
        quantity INTEGER,
        FOREIGN KEY(order_id) REFERENCES orders(id),
        FOREIGN KEY(product_id) REFERENCES products(id)
    );
    """)


def seed_customers(cur):
    for i in range(1, 101):
        name = f"{random.choice(FIRST_NAMES)} {random.choice(LAST_NAMES)}"
        email = name.lower().replace(" ", ".") + f"{i}@mail.com"
        city = random.choice(CITIES)

        cur.execute("INSERT INTO customers VALUES (?, ?, ?, ?)",
                    (i, name, email, city))


def seed_products(cur):
    for i in range(1, 101):
        name, price, category = random.choice(PRODUCTS)
        cur.execute("INSERT INTO products VALUES (?, ?, ?, ?)",
                    (i, f"{name} {i}", price, category))


def seed_orders(cur):
    order_id = 1
    item_id = 1

    for customer_id in range(1, 101):
        for _ in range(random.randint(1, 5)):
            order_date = datetime.now() - timedelta(days=random.randint(0, 365))

            cur.execute("INSERT INTO orders VALUES (?, ?, ?)",
                        (order_id, customer_id, order_date.strftime("%Y-%m-%d")))

            for _ in range(random.randint(1, 4)):
                product_id = random.randint(1, 100)

                cur.execute("INSERT INTO order_items VALUES (?, ?, ?, ?)",
                            (item_id, order_id, product_id, random.randint(1, 5)))

                item_id += 1

            order_id += 1


def main():
    conn = sqlite3.connect(DB_NAME)
    cur = conn.cursor()

    create_tables(cur)
    seed_customers(cur)
    seed_products(cur)
    seed_orders(cur)

    conn.commit()
    conn.close()

    print("Realistic DB created")


if __name__ == "__main__":
    main()