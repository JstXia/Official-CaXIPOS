from PyQt6.QtWidgets import QDialog, QVBoxLayout, QLabel, QTextEdit, QPushButton, QFileDialog
from PyQt6.QtCore import Qt
from datetime import datetime

class ReceiptWindow(QDialog):
    def __init__(self, store_name, cashier, items, total, cash, change):
        super().__init__()
        self.setWindowTitle('Receipt')
        self.setMinimumSize(360, 480)
        self.store_name = store_name
        self.cashier = cashier
        self.items = items
        self.total = total
        self.cash = cash
        self.change = change
        self.setup_ui()

    def setup_ui(self):
        layout = QVBoxLayout(self)

        # Store title
        title = QLabel(self.store_name)
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title.setStyleSheet("font-weight: bold; font-size: 16px;")
        layout.addWidget(title)

        # Receipt text area
        self.text = QTextEdit()
        self.text.setReadOnly(True)
        layout.addWidget(self.text)

        # Buttons
        btn_save = QPushButton('Save Receipt (txt)')
        btn_save.clicked.connect(self.save_receipt)
        btn_close = QPushButton('Close')
        btn_close.clicked.connect(self.close)
        layout.addWidget(btn_save)
        layout.addWidget(btn_close)

        self.render_receipt()

        # Make modal
        self.setWindowModality(Qt.WindowModality.ApplicationModal)

    def render_receipt(self):
        lines = []
        lines.append(self.store_name)
        lines.append('Date: ' + datetime.now().strftime('%Y-%m-%d %H:%M:%S'))
        lines.append('Cashier: ' + str(self.cashier))
        lines.append('-' * 30)
        for it in self.items:
            lines.append(f"{it['name']} x{it['qty']} @ {it['price']:.2f} = {it['qty']*it['price']:.2f}")
        lines.append('-' * 30)
        lines.append(f"Total: {self.total:.2f}")
        lines.append(f"Cash: {self.cash:.2f}")
        lines.append(f"Change: {self.change:.2f}")
        lines.append('\nThank you!')
        self.text.setPlainText('\n'.join(lines))

    def save_receipt(self):
        path, _ = QFileDialog.getSaveFileName(self, 'Save Receipt', '', 'Text Files (*.txt)')
        if not path:
            return
        with open(path, 'w') as f:
            f.write(self.text.toPlainText())
