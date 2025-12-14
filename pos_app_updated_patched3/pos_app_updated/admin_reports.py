from PyQt6.QtWidgets import QWidget, QVBoxLayout, QLabel, QDateEdit, QPushButton, QTextEdit, QFileDialog
from PyQt6.QtCore import QDate
from datetime import datetime

class AdminReports(QWidget):
    def __init__(self):
        super().__init__()
        self.transactions = []  # list of dicts: {'datetime':..., 'cashier':..., 'items':[], 'total':...}
        self.setup_ui()

    def setup_ui(self):
        layout = QVBoxLayout(self)
        title = QLabel('Sales Reports')
        layout.addWidget(title)

        self.date_edit = QDateEdit()
        self.date_edit.setDate(QDate.currentDate())
        btn_view = QPushButton('View')
        btn_export = QPushButton('Export CSV')
        btn_view.clicked.connect(self.view_for_date)
        btn_export.clicked.connect(self.export_csv)
        h = QVBoxLayout()
        h.addWidget(self.date_edit)
        h.addWidget(btn_view)
        h.addWidget(btn_export)
        layout.addLayout(h)

        self.output = QTextEdit()
        layout.addWidget(self.output)

    def view_for_date(self):
        d = self.date_edit.date().toPyDate()
        lines = []
        total = 0.0
        for t in self.transactions:
            td = datetime.fromisoformat(t['datetime']).date()
            if td == d:
                lines.append(f"{t['datetime']} | {t['cashier']} | {t['total']:.2f}")
                total += t['total']
        self.output.setPlainText('\n'.join(lines) + f"\n\nTotal: {total:.2f}")

    def export_csv(self):
        path, _ = QFileDialog.getSaveFileName(self, 'Save CSV', '', 'CSV Files (*.csv)')
        if not path:
            return
        with open(path, 'w', newline='') as f:
            import csv
            w = csv.writer(f)
            w.writerow(['datetime', 'cashier', 'total'])
            for t in self.transactions:
                w.writerow([t['datetime'], t['cashier'], f"{t['total']:.2f}"])
