# ui/receipt_window.py
from PyQt6.QtWidgets import QDialog, QVBoxLayout, QLabel, QPushButton
from database.db import get_conn

class ReceiptWindow(QDialog):
    def __init__(self, sale_id, parent=None):
        super().__init__(parent)
        self.sale_id = sale_id
        self.setWindowTitle(f"Receipt #{sale_id}")
        self.setup_ui()
        self.load_sale()

    def setup_ui(self):
        self.layout = QVBoxLayout(self)
        self.label = QLabel("Loading receipt...", self)
        self.layout.addWidget(self.label)
        self.print_btn = QPushButton("Print/Save", self)
        self.print_btn.clicked.connect(self.on_print)
        self.layout.addWidget(self.print_btn)

    def load_sale(self):
        with get_conn() as (conn, cur):
            cur.execute("SELECT * FROM sales WHERE id=%s", (self.sale_id,))
            sale = cur.fetchone()
            cur.execute("""SELECT si.qty, si.unit_price, i.name
                           FROM sale_items si
                           JOIN inventory i ON i.id = si.inventory_id
                           WHERE si.sale_id = %s""", (self.sale_id,))
            items = cur.fetchall()

        if not sale:
            self.label.setText("Sale not found.")
            return

        lines = [f"Sale ID: {sale['id']}", f"Date: {sale['created_at']}", "Items:"]
        for it in items:
            lines.append(f"{it['name']} x{it['qty']} @ {float(it['unit_price']):.2f}")
        lines.append(f"TOTAL: {float(sale['total']):.2f}")
        self.label.setText("\n".join(lines))
