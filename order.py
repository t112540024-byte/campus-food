import json
import random
from datetime import datetime
import database

def generate_pickup_number():
    date_part = datetime.now().strftime("%m%d")
    rand_part = random.randint(100, 999)
    return f"A{date_part}-{rand_part}"

def create_order(cart):
    if not cart.items:
        return None

    # 檢查並扣除庫存
    for item in cart.items:
        menu_item = database.get_menu_item(item["item_id"])
        if not menu_item or menu_item[3] < item["qty"]:
            return None

    for item in cart.items:
        menu_item = database.get_menu_item(item["item_id"])
        new_stock = menu_item[3] - item["qty"]
        database.update_stock(item["item_id"], new_stock)

    pickup_number = generate_pickup_number()
    items_json = json.dumps(cart.items, ensure_ascii=False)
    total_price = cart.get_total()

    database.save_order(pickup_number, items_json, total_price, status="已接單")
    cart.clear()
    return pickup_number