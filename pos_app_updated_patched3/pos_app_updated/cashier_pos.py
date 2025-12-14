from PyQt6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QLabel, QHBoxLayout, QTableWidget, QTableWidgetItem,
    QPushButton, QLineEdit, QMessageBox, QFrame, QSizePolicy
)
from PyQt6.QtCore import Qt
from theme import LogoLabel
from receipt_window import ReceiptWindow
from datetime import datetime
from logic.inventory_manager import load_inventory_to_table, get_inventory_by_sku, get_inventory_by_id
from logic.sales import Cart, checkout_cart
from ui.receipt_window import ReceiptWindow
import requests

class CashierPOSWindow(QMainWindow):
    def __init__(self, cashier_name='cashier', logo_path=None):
        # backend additions
        self.cart_obj = Cart()
        self.receipt_window = None
        try:
            load_inventory_to_table(self.inventory_table)
        except Exception:
            pass
        super().__init__()
        self.cashier_name = cashier_name
        self.logo_path = logo_path
        self.setWindowTitle('CaXiPOS - POS')
        self.setMinimumSize(1000, 600)
        self.setup_ui()
        self.cart = []
        self.load_products()

    def setup_ui(self):
        root = QWidget()
        self.setCentralWidget(root)
        layout = QHBoxLayout(root)

        left = QFrame()
        left.setMinimumWidth(520)
        left_layout = QVBoxLayout(left)
        header = QHBoxLayout()
        logo = LogoLabel(logo_path=self.logo_path, max_width=120)
        logo.setSizePolicy(QSizePolicy.Policy.Fixed, QSizePolicy.Policy.Fixed)
        header.addWidget(logo)
        title = QLabel(f'Cashier: {self.cashier_name}')
        title.setStyleSheet('font-weight:bold; margin-left:8px;')
        header.addWidget(title)
        header.addStretch()
        left_layout.addLayout(header)

        self.search = QLineEdit()
        self.search.setPlaceholderText('Search products (filter by name)')
        self.search.textChanged.connect(self.refresh_products)
        left_layout.addWidget(self.search)

        self.table = QTableWidget(0, 4)
        self.table.setHorizontalHeaderLabels(['ID', 'Name','Price','Stock'])
        left_layout.addWidget(self.table)

        btn_add = QPushButton('Add Selected to Cart')
        btn_add.clicked.connect(self.add_selected_to_cart)
        left_layout.addWidget(btn_add)

        right = QFrame()
        right_layout = QVBoxLayout(right)
        cart_title = QLabel('Cart')
        right_layout.addWidget(cart_title)
        self.cart_table = QTableWidget(0, 4)
        self.cart_table.setHorizontalHeaderLabels(['Name', 'Qty', 'Price', 'Total'])
        right_layout.addWidget(self.cart_table)

        pay_layout = QHBoxLayout()
        self.total_lbl = QLabel('Total: 0.00')
        self.cash_in = QLineEdit()
        self.cash_in.setPlaceholderText('Cash received')
        btn_pay = QPushButton('Pay & Print Receipt')
        btn_pay.clicked.connect(self.handle_payment)
        pay_layout.addWidget(self.total_lbl)
        pay_layout.addWidget(self.cash_in)
        pay_layout.addWidget(btn_pay)
        right_layout.addLayout(pay_layout)

        layout.addWidget(left)
        layout.addWidget(right, 1)

    def load_products(self):
        try:
            self.products = requests.get(
                "http://127.0.0.1:5000/products"
            ).json()
            self.refresh_products()
        except Exception as e:
            QMessageBox.critical(self, "Backend Error", str(e))

    def refresh_products(self):
        q = self.search.text().lower()
        self.table.setRowCount(0)
        for p in self.products:
            if q and q not in p['name'].lower():
                continue
            r = self.table.rowCount()
            self.table.insertRow(r)
            self.table.setItem(r, 0, QTableWidgetItem(str(p['id'])))
            self.table.setItem(r, 1, QTableWidgetItem(p['name']))
            self.table.setItem(r, 2, QTableWidgetItem(f"{p['price']:.2f}"))
            self.table.setItem(r, 3, QTableWidgetItem(str(p['stock'])))

            # Price column
            price_item = QTableWidgetItem(f"{p['price']:.2f}" if p['stock'] > 0 else "Out of Stock")
            if p['stock'] <= 0:
                price_item.setForeground(Qt.GlobalColor.red)
            self.table.setItem(r, 2, price_item)

            # Stock column
            stock_item = QTableWidgetItem(str(p['stock']))
            if p['stock'] <= 0:
                stock_item.setForeground(Qt.GlobalColor.red)
            self.table.setItem(r, 3, stock_item)

    def add_selected_to_cart(self):
        r = self.table.currentRow()
        if r < 0:
            QMessageBox.warning(self, 'Select', 'Choose a product first')
            return
        pid = int(self.table.item(r, 0).text())
        p = next((x for x in self.products if x['id'] == pid), None)
        if not p or p['stock'] <= 0:
            QMessageBox.warning(self, 'Out of Stock', 'Selected product is out of stock')
            return
        qty = 1
        self.cart.append({'name': p['name'], 'qty': qty, 'price': p['price'], 'pid': pid})
        self.refresh_products()
        self.refresh_cart()

    def refresh_cart(self):
        self.cart_table.setRowCount(0)
        total = 0.0
        for it in self.cart:
            r = self.cart_table.rowCount()
            self.cart_table.insertRow(r)
            self.cart_table.setItem(r, 0, QTableWidgetItem(it['name']))
            self.cart_table.setItem(r, 1, QTableWidgetItem(str(it['qty'])))
            self.cart_table.setItem(r, 2, QTableWidgetItem(f"{it['price']:.2f}"))
            self.cart_table.setItem(r, 3, QTableWidgetItem(f"{it['qty']*it['price']:.2f}"))
            total += it['qty'] * it['price']
        self.total = total
        self.total_lbl.setText(f'Total: {total:.2f}')

    def handle_payment(self):
        try:
            cash = float(self.cash_in.text())
        except Exception:
            QMessageBox.warning(self, 'Input', 'Enter valid cash amount')
            return
        if cash < self.total:
            QMessageBox.warning(self, 'Insufficient', 'Cash is less than total')
            return
        change = cash - self.total

        # Show receipt as QDialog modal
        from receipt_window import ReceiptWindow
        self.receipt_window = ReceiptWindow(
            store_name='CaXiPOS',
            cashier=self.cashier_name,
            items=self.cart,
            total=self.total,
            cash=cash,
            change=change
        )
        self.receipt_window.exec()  # modal, blocks until closed

        requests.post(
            "http://127.0.0.1:5000/sell",
            json={
                "cashier": self.cashier_name,
                "items": self.cart,
                "total": self.total
            }
        )

        self.cart.clear()
        self.refresh_cart()
        self.cash_in.clear()
        self.load_products()  # reload stock from DB
