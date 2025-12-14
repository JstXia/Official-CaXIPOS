from PyQt6.QtWidgets import QWidget, QLabel, QHBoxLayout, QVBoxLayout, QFrame
from PyQt6.QtGui import QFont

class StatTile(QFrame): #admin-dashboard
    def __init__(self, title, value):
        super().__init__()
        self.setMinimumHeight(100)
        self.setStyleSheet('border-radius:8px; padding:12px; background: white;')
        layout = QVBoxLayout(self)
        t = QLabel(title)
        t.setStyleSheet('color: #032f4b;')
        v = QLabel(str(value))
        v.setFont(QFont('Arial', 20))
        layout.addWidget(t)
        layout.addWidget(v)

class AdminDashboard(QWidget):
    def __init__(self):
        super().__init__()
        self.setup_ui()

    def setup_ui(self):
        layout = QVBoxLayout(self)
        title = QLabel('Dashboard')
        title.setFont(QFont('Arial', 18))
        layout.addWidget(title)

        tiles = QHBoxLayout()
        tiles.addWidget(StatTile('Total Products', 0))
        tiles.addWidget(StatTile('Total Sales Today', '0.00'))
        tiles.addWidget(StatTile('Total Transactions', 0))
        layout.addLayout(tiles)
        layout.addStretch()
