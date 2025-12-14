from PyQt6.QtWidgets import QWidget, QVBoxLayout, QLabel, QListWidget, QPushButton, QHBoxLayout, QInputDialog, QMessageBox
import bcrypt, pymysql
class AdminCashiers(QWidget):
    def __init__(self, db_conn=None):
        # backend additions
        self.cart_obj = Cart()
        self.receipt_window = None
        try:
            load_inventory_to_table(self.inventory_table)
        except Exception:
            pass
        super().__init__()
        self.db = db_conn
        self.cashiers = []
        self.setup_ui()
        self.refresh()
    def setup_ui(self):
        layout = QVBoxLayout(self)
        title = QLabel('Manage Cashiers'); layout.addWidget(title)
        self.listw = QListWidget(); layout.addWidget(self.listw)
        btn_layout = QHBoxLayout()
        btn_add = QPushButton('Add Cashier'); btn_edit = QPushButton('Edit Selected'); btn_delete = QPushButton('Delete Selected')
        btn_add.clicked.connect(self.add_cashier); btn_edit.clicked.connect(self.edit_cashier); btn_delete.clicked.connect(self.delete_cashier)
        btn_layout.addWidget(btn_add); btn_layout.addWidget(btn_edit); btn_layout.addWidget(btn_delete); layout.addLayout(btn_layout)
    def refresh(self):
        try:
            cur = self.db.cursor()
            cur.execute("SELECT username FROM users WHERE role='cashier'")
            rows = cur.fetchall()
            self.cashiers = [r[0] for r in rows]
            self.listw.clear(); self.listw.addItems(self.cashiers)
        except Exception as e:
            QMessageBox.warning(self, 'DB Error', str(e))
    def add_cashier(self):
        name, ok = QInputDialog.getText(self, 'Add', 'Cashier username:')
        if not ok or not name:
            return
        pwd, ok2 = QInputDialog.getText(self, 'Password', 'Password for cashier:')
        if not ok2 or not pwd:
            return
        hashed = bcrypt.hashpw(pwd.encode(), bcrypt.gensalt()).decode()
        try:
            cur = self.db.cursor()
            cur.execute("INSERT INTO users (username, password_hash, role) VALUES (%s,%s,'cashier')", (name, hashed))
            self.db.commit(); self.refresh()
        except pymysql.err.IntegrityError:
            QMessageBox.warning(self, 'Error', 'Username already exists')
        except Exception as e:
            QMessageBox.warning(self, 'Error', str(e))
    def edit_cashier(self):
        r = self.listw.currentRow()
        if r < 0: return
        old = self.cashiers[r]
        name, ok = QInputDialog.getText(self, 'Edit', 'Username:', text=old)
        if not ok or not name: return
        try:
            cur = self.db.cursor()
            cur.execute("UPDATE users SET username=%s WHERE username=%s", (name, old))
            self.db.commit(); self.refresh()
        except Exception as e:
            QMessageBox.warning(self, 'Error', str(e))
    def delete_cashier(self):
        r = self.listw.currentRow()
        if r < 0: return
        confirm = QMessageBox.question(self, 'Delete', 'Delete selected cashier?')
        if confirm == QMessageBox.StandardButton.Yes:
            try:
                cur = self.db.cursor()
                cur.execute("DELETE FROM users WHERE username=%s", (self.cashiers[r],))
                self.db.commit(); self.refresh()
            except Exception as e:
                QMessageBox.warning(self, 'Error', str(e))
from logic.inventory_manager import load_inventory_to_table, get_inventory_by_sku, get_inventory_by_id
from logic.sales import Cart, checkout_cart
from ui.receipt_window import ReceiptWindow

