# logic/sales.py
from database.db import get_conn
from decimal import Decimal

class Cart:
    def __init__(self):
        self.items = []

    def add_item(self, inventory_id, sku, name, qty, unit_price):
        for it in self.items:
            if it['inventory_id'] == inventory_id:
                it['qty'] += qty
                return
        self.items.append({
            "inventory_id": inventory_id,
            "sku": sku,
            "name": name,
            "qty": int(qty),
            "unit_price": float(unit_price)
        })

    def remove_item(self, inventory_id):
        self.items = [it for it in self.items if it['inventory_id'] != inventory_id]

    def totals(self):
        t = Decimal("0.00")
        for it in self.items:
            t += Decimal(str(it['unit_price'])) * int(it['qty'])
        return t

    def clear(self):
        self.items = []

def checkout_cart(cart: Cart, cashier_name=None):
    if not cart.items:
        raise ValueError("Cart is empty")

    with get_conn_cursor() as (conn, cur):
        try:
            total = cart.totals()
            cur.execute("INSERT INTO sales (total, cashier) VALUES (%s,%s)", (total, cashier_name))
            sale_id = cur.lastrowid

            for it in cart.items:
                cur.execute("SELECT id, quantity FROM inventory WHERE id=%s FOR UPDATE", (it['inventory_id'],))
                row = cur.fetchone()
                if row is None:
                    raise Exception(f"Inventory ID {it['inventory_id']} not found")
                if row['quantity'] < it['qty']:
                    raise Exception(f"Insufficient stock for '{it['name']}' (need {it['qty']}, have {row['quantity']})")

            for it in cart.items:
                cur.execute("INSERT INTO sale_items (sale_id, inventory_id, qty, unit_price) VALUES (%s,%s,%s,%s)",
                            (sale_id, it['inventory_id'], it['qty'], it['unit_price']))
                cur.execute("UPDATE inventory SET quantity = quantity - %s WHERE id = %s", (it['qty'], it['inventory_id']))

            conn.commit()
            return sale_id
        except Exception as ex:
            conn.rollback()
            raise
