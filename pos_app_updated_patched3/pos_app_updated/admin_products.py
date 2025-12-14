from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QLabel, QTableWidget, QTableWidgetItem,
    QPushButton, QHBoxLayout, QInputDialog, QMessageBox
)
import requests

class AdminProducts(QWidget):
    def __init__(self):
        super().__init__()
        self.setup_ui()

    def setup_ui(self):
        layout = QVBoxLayout(self)
        title = QLabel('Product Management')
        layout.addWidget(title)

        self.table = QTableWidget(0, 4)
        self.table.setHorizontalHeaderLabels(['ID', 'Name', 'Price', 'Stock'])
        self.table.horizontalHeader().setStretchLastSection(True)
        layout.addWidget(self.table)

        btn_layout = QHBoxLayout()
        btn_add = QPushButton('Add Product')
        btn_edit = QPushButton('Edit Selected')
        btn_delete = QPushButton('Delete Selected')
        btn_restock = QPushButton('Restock')
        btn_add.clicked.connect(self.add_product)
        btn_edit.clicked.connect(self.edit_selected)
        btn_delete.clicked.connect(self.delete_selected)
        btn_restock.clicked.connect(self.restock_selected)
        btn_layout.addWidget(btn_add)
        btn_layout.addWidget(btn_edit)
        btn_layout.addWidget(btn_delete)
        btn_layout.addWidget(btn_restock)
        layout.addLayout(btn_layout)

    def refresh_table(self):
        self.table.setRowCount(0)
        data = requests.get("http://127.0.0.1:5000/products").json()

        for p in data:
            r = self.table.rowCount()
            self.table.insertRow(r)
            self.table.setItem(r, 0, QTableWidgetItem(str(p["id"])))
            self.table.setItem(r, 1, QTableWidgetItem(p["name"]))
            self.table.setItem(r, 2, QTableWidgetItem(f"{p['price']:.2f}"))
            self.table.setItem(r, 3, QTableWidgetItem(str(p["stock"])))

    def add_product(self):
        name, ok = QInputDialog.getText(self, 'Add', 'Product name:')
        if not ok or not name:
            return
        price, ok = QInputDialog.getDouble(self, 'Add', 'Price:', decimals=2)
        if not ok:
            return
        stock, ok = QInputDialog.getInt(self, 'Add', 'Stock:', value=0)
        if not ok:
            return
        p = {'id': self.next_id, 'name': name, 'price': price, 'stock': stock}
        self.next_id += 1
        self.products.append(p)
        self.refresh_table()

    def get_selected_product(self):
        r = self.table.currentRow()
        if r < 0:
            return None
        pid = int(self.table.item(r, 0).text())
        for p in self.products:
            if p['id'] == pid:
                return p
        return None

    def edit_selected(self):
        p = self.get_selected_product()
        if not p:
            QMessageBox.warning(self, 'Select', 'Choose a product first')
            return
        name, ok = QInputDialog.getText(self, 'Edit', 'Name:', text=p['name'])
        if not ok or not name:
            return
        price, ok = QInputDialog.getDouble(self, 'Edit', 'Price:', value=p['price'], decimals=2)
        if not ok:
            return
        stock, ok = QInputDialog.getInt(self, 'Edit', 'Stock:', value=p['stock'])
        if not ok:
            return
        p.update({'name': name, 'price': price, 'stock': stock})
        self.refresh_table()

    def delete_selected(self):
        p = self.get_selected_product()
        if not p:
            QMessageBox.warning(self, 'Select', 'Choose a product first')
            return
        confirm = QMessageBox.question(self, 'Delete', 'Delete selected product?')
        if confirm == QMessageBox.StandardButton.Yes:
            self.products = [x for x in self.products if x['id'] != p['id']]
            self.refresh_table()

    def restock_selected(self):
        p = self.get_selected_product()
        if not p:
            QMessageBox.warning(self, 'Select', 'Choose a product first')
            return
        added, ok = QInputDialog.getInt(self, 'Restock', 'Amount to add:', value=1, min=1)
        if not ok:
            return
        p['stock'] += added
        self.refresh_table()
