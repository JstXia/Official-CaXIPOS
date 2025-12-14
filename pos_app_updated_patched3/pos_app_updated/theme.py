# Theme definitions and a reusable LogoLabel widget that scales the logo proportionally.
from PyQt6.QtWidgets import QLabel
from PyQt6.QtGui import QPixmap
from PyQt6.QtCore import Qt

# Colors
COLOR_DARK = '#032f4b'
COLOR_PRIMARY = '#0b6fa4'
COLOR_ACCENT = '#50bfe6'
COLOR_BG = '#e6f7ff'
TEXT_COLOR = '#032f4b'  # dark text for readability

# Path to logo used by the app. Default expects file at assets/caxipos_logo.png
LOGO_PATH = 'assets/caxipos_logo.png'

APP_STYLE = """
QWidget {
    background: #e6f7ff;
    color: #032f4b;  /* dark text for readability */
    font-family: Arial, Helvetica, sans-serif;
    font-size: 12px;
}
QFrame#sidebar { background: #032f4b; }
QLabel#title { color: white; font-weight: bold; font-size: 16px; }
QPushButton { background: #0b6fa4; color: white; border-radius:6px; padding:6px 10px; }
QPushButton#flat { background: transparent; color: #032f4b; }
QLineEdit, QComboBox, QSpinBox, QTextEdit { background: white; border: 1px solid #cfd8e3; border-radius:4px; padding:4px; color: #032f4b; }
QTableWidget { background: white; gridline-color: #dfeaf2; color: #032f4b; }
QHeaderView::section { background: #0b6fa4; color: white; padding:6px; }
"""

class LogoLabel(QLabel):
    """
    QLabel that keeps the original pixmap and rescales it proportionally on resize.
    Use max_width to limit the width (optional). The label will choose ~90% of available width.
    """
    def __init__(self, logo_path=None, max_width=None, parent=None):
        super().__init__(parent)
        self.setScaledContents(False)
        self.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.logo_path = logo_path
        self._pix = QPixmap(logo_path) if logo_path else None
        self.max_width = max_width

    def resizeEvent(self, event):
        super().resizeEvent(event)
        if not self._pix or self._pix.isNull():
            return
        available_w = int(self.width() * 0.9)
        if self.max_width:
            target_w = min(available_w, self.max_width)
        else:
            target_w = available_w
        if target_w <= 0:
            return
        scaled = self._pix.scaledToWidth(target_w, Qt.TransformationMode.SmoothTransformation)
        self.setPixmap(scaled)
