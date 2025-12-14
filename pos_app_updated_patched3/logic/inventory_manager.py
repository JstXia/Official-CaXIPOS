# logic/inventory_manager.py
from database.db import get_conn
from PyQt6.QtWidgets import QTableWidgetItem

def load_inventory_to_table(qtable):
    with get_conn() as (conn, cur):
        cur.execute("SELECT id, sku, name, price, quantity FROM inventory ORDER BY name ASC")
        rows = cur.fetchall()
    qtable.setRowCount(0)
    for r_idx, row in enumerate(rows):
        qtable.insertRow(r_idx)
        qtable.setItem(r_idx, 0, QTableWidgetItem(str(row['id'])))
        qtable.setItem(r_idx, 1, QTableWidgetItem(row.get('sku') or ''))
        qtable.setItem(r_idx, 2, QTableWidgetItem(row['name']))
        qtable.setItem(r_idx, 3, QTableWidgetItem(f"{float(row['price']):.2f}"))
        qtable.setItem(r_idx, 4, QTableWidgetItem(str(row['quantity'])))

def get_inventory_by_sku(sku):
    with get_conn() as (conn, cur):
        cur.execute("SELECT * FROM inventory WHERE sku=%s", (sku,))
        return cur.fetchone()

def get_inventory_by_id(iid):
    with get_conn() as (conn, cur):
        cur.execute("SELECT * FROM inventory WHERE id=%s", (iid,))
        return cur.fetchone()
