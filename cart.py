import database

# 客製化選項對照表
CUSTOM_OPTIONS = {
    "1": ("加起司", 10),
    "2": ("份量加大", 15),
}

class Cart:
    def __init__(self):
        self.items = []

    def add_item(self, item_id, qty, option_keys=None):
        if option_keys is None:
            option_keys = []

        menu_item = database.get_menu_item(item_id)
        if not menu_item:
            return False

        _, name, base_price, stock = menu_item
        if qty <= 0 or qty > stock:
            return False

        extra_cost = 0
        option_names = []
        for key in option_keys:
            if key in CUSTOM_OPTIONS:
                opt_name, opt_price = CUSTOM_OPTIONS[key]
                option_names.append(opt_name)
                extra_cost += opt_price

        unit_price = base_price + extra_cost
        subtotal = unit_price * qty

        self.items.append({
            "item_id": item_id,
            "name": name,
            "qty": qty,
            "options": option_names,
            "unit_price": unit_price,
            "subtotal": subtotal
        })
        return True

    def remove_item(self, index):
        if 0 <= index < len(self.items):
            self.items.pop(index)

    def get_total(self):
        return sum(item["subtotal"] for item in self.items)

    def clear(self):
        self.items = []