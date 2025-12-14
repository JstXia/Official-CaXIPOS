from PyQt6.QtWidgets import (
    QWidget, QLabel, QLineEdit, QPushButton, QVBoxLayout, QHBoxLayout,
    QMessageBox, QFrame, QSizePolicy
)
from PyQt6.QtGui import QFont
from PyQt6.QtCore import Qt
from theme import LogoLabel
from admin_main import AdminMainWindow
from cashier_pos import CashierPOSWindow
from logic.inventory_manager import load_inventory_to_table, get_inventory_by_sku, get_inventory_by_id
from logic.sales import Cart, checkout_cart
from ui.receipt_window import ReceiptWindow
import requests

class LoginWindow(QWidget):
    def __init__(self, logo_path=None):
        # backend additions
        self.cart_obj = Cart()
        self.receipt_window = None
        try:
            load_inventory_to_table(self.inventory_table)
        except Exception:
            pass
        super().__init__()
        self.logo_path = logo_path
        self.main_window = None  # keep reference to main window
        self.setWindowTitle('CaXiPOS - Login')
        self.setMinimumSize(900, 520)
        self.setup_ui()

    def setup_ui(self):
        main_layout = QHBoxLayout(self)

        # Left: logo area (replaces Welcome text)
        left = QFrame()
        left.setObjectName('sidebar')
        left.setMinimumWidth(320)
        left_layout = QVBoxLayout(left)
        left_layout.setContentsMargins(18, 18, 18, 18)
        left_layout.setSpacing(12)

        # Proportional logo that scales with left frame
        logo = LogoLabel(logo_path=self.logo_path, max_width=260)
        logo.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
        left_layout.addStretch()
        left_layout.addWidget(logo)
        left_layout.addStretch()

        # Right: login form
        right = QFrame()
        right_layout = QVBoxLayout(right)
        right_layout.setContentsMargins(60, 40, 60, 40)
        right_layout.setSpacing(12)

        lbl = QLabel('Sign in to CaXiPOS')
        lbl.setFont(QFont('Arial', 16))
        lbl.setStyleSheet('color: #032f4b;')  # ensure readable text
        user_lbl = QLabel('Username')
        user_lbl.setStyleSheet('color: #032f4b;')
        self.user_in = QLineEdit()
        pass_lbl = QLabel('Password')
        pass_lbl.setStyleSheet('color: #032f4b;')
        self.pass_in = QLineEdit()
        self.pass_in.setEchoMode(QLineEdit.EchoMode.Password)

        btn_login = QPushButton('Login')
        btn_exit = QPushButton('Exit')
        btn_login.clicked.connect(self.handle_login)
        btn_exit.clicked.connect(self.close)

        right_layout.addWidget(lbl)
        right_layout.addSpacing(10)
        right_layout.addWidget(user_lbl)
        right_layout.addWidget(self.user_in)
        right_layout.addWidget(pass_lbl)
        right_layout.addWidget(self.pass_in)
        right_layout.addSpacing(20)
        right_layout.addWidget(btn_login)
        right_layout.addWidget(btn_exit)
        right_layout.addStretch()

        main_layout.addWidget(left)
        main_layout.addWidget(right, 1)

    def handle_login(self):
        try:
            import requests

            # send login request
            res = requests.post(
                "http://127.0.0.1:5000/login",
                json={
                    "username": self.user_in.text().strip(),
                    "password": self.pass_in.text().strip()
                },
                timeout=5  # don't hang forever
            )
            res.raise_for_status()  # raise HTTP errors
            data = res.json()

            if "error" in data:
                QMessageBox.warning(self, "Login Failed", "Invalid credentials")
                return

            role = data.get("role")
            if role == "admin":
                self.main_window = AdminMainWindow(username=self.user_in.text(), logo_path=self.logo_path)
            else:
                self.main_window = CashierPOSWindow(
                    cashier_name=self.user_in.text(),
                    logo_path=self.logo_path
                )

            self.main_window.show()
            self.hide()  # hide login instead of close

        except requests.exceptions.ConnectionError:
            QMessageBox.critical(self, "Connection Error", "Cannot connect to backend. Make sure Flask is running.")
        except Exception as e:
            QMessageBox.critical(self, "Login Error", str(e))
