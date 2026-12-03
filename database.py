import sqlite3

DB_NAME = "canteen.db"

def get_connection():
    return sqlite3.connect(DB_NAME, check_same_thread=False)

def init_db():
    conn = get_connection()
    cursor = conn.cursor()

    # 建立菜單資料表
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS menu (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT UNIQUE NOT NULL,
            price INTEGER NOT NULL,
            stock INTEGER NOT NULL
        )
    """)

    # 建立訂單資料表
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS orders (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            pickup_number TEXT UNIQUE NOT NULL,
            items_json TEXT NOT NULL,
            total_price INTEGER NOT NULL,
            status TEXT NOT NULL
        )
    """)

    # 若菜單為空，自動寫入預設餐點
    cursor.execute("SELECT COUNT(*) FROM menu")
    if cursor.fetchone()[0] == 0:
        default_items = [
            ("招牌雞腿飯", 95, 20),
            ("香酥排骨飯", 85, 20),
            ("牛肉起司堡", 75, 15),
            ("日式豬排丼", 90, 15),
            ("古早味紅茶", 25, 50),
        ]
        cursor.executemany("INSERT INTO menu (name, price, stock) VALUES (?, ?, ?)", default_items)

    conn.commit()
    conn.close()

def get_all_menu():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT id, name, price, stock FROM menu")
    rows = cursor.fetchall()
    conn.close()
    return rows

def get_menu_item(item_id):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT id, name, price, stock FROM menu WHERE id = ?", (item_id,))
    row = cursor.fetchone()
    conn.close()
    return row

def update_stock(item_id, new_stock):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("UPDATE menu SET stock = ? WHERE id = ?", (new_stock, item_id))
    conn.commit()
    conn.close()

def save_order(pickup_number, items_json, total_price, status="已接單"):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO orders (pickup_number, items_json, total_price, status) VALUES (?, ?, ?, ?)",
        (pickup_number, items_json, total_price, status)
    )
    conn.commit()
    conn.close()

def get_order_by_pickup(pickup_number):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "SELECT id, pickup_number, items_json, total_price, status FROM orders WHERE pickup_number = ?",
        (pickup_number,)
    )
    row = cursor.fetchone()
    conn.close()
    return row

def get_all_orders():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT id, pickup_number, items_json, total_price, status FROM orders ORDER BY id DESC")
    rows = cursor.fetchall()
    conn.close()
    return rows

def update_order_status(order_id, new_status):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("UPDATE orders SET status = ? WHERE id = ?", (new_status, order_id))
    conn.commit()
    conn.close()