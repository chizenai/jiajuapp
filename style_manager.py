GLOBAL_STYLE = """
QWidget {
    font-family: "Microsoft YaHei", "Segoe UI", Arial, sans-serif;
    font-size: 13px;
    color: #333333;
    background-color: #f5f7fa;
}

QMainWindow {
    background-color: #f5f7fa;
}

QDialog {
    background-color: #f5f7fa;
}

QGroupBox {
    font-weight: bold;
    font-size: 14px;
    border: 1px solid #e1e4e8;
    border-radius: 12px;
    margin-top: 20px;
    padding-top: 15px;
    background-color: #ffffff;
    color: #2c3e50;
}

QGroupBox::title {
    subcontrol-origin: margin;
    subcontrol-position: top left;
    left: 15px;
    padding: 0 8px;
    background-color: #ffffff;
    color: #2c3e50;
}

QPushButton {
    background-color: #4a90e2;
    color: white;
    border: none;
    border-radius: 8px;
    padding: 10px 20px;
    font-size: 13px;
    font-weight: bold;
    min-height: 20px;
    min-width: 80px;
}

QPushButton:hover {
    background-color: #357abd;
}

QPushButton:pressed {
    background-color: #2968a8;
}

QPushButton:disabled {
    background-color: #bdc3c7;
    color: #7f8c8d;
}

QPushButton[class="danger"] {
    background-color: #e74c3c;
}

QPushButton[class="danger"]:hover {
    background-color: #c0392b;
}

QPushButton[class="success"] {
    background-color: #27ae60;
}

QPushButton[class="success"]:hover {
    background-color: #219a52;
}

QPushButton[class="warning"] {
    background-color: #f39c12;
}

QPushButton[class="warning"]:hover {
    background-color: #e67e22;
}

QPushButton[class="secondary"] {
    background-color: #95a5a6;
}

QPushButton[class="secondary"]:hover {
    background-color: #7f8c8d;
}

QLineEdit {
    background-color: #ffffff;
    border: 2px solid #e1e4e8;
    border-radius: 8px;
    padding: 10px 12px;
    color: #333333;
    selection-background-color: #4a90e2;
    selection-color: white;
}

QLineEdit:focus {
    border-color: #4a90e2;
}

QLineEdit:disabled {
    background-color: #f8f9fa;
    color: #95a5a6;
}

QTextEdit {
    background-color: #ffffff;
    border: 2px solid #e1e4e8;
    border-radius: 8px;
    padding: 10px 12px;
    color: #333333;
    selection-background-color: #4a90e2;
    selection-color: white;
}

QTextEdit:focus {
    border-color: #4a90e2;
}

QComboBox {
    background-color: #ffffff;
    border: 2px solid #e1e4e8;
    border-radius: 8px;
    padding: 8px 12px;
    min-height: 20px;
    color: #333333;
}

QComboBox:focus {
    border-color: #4a90e2;
}

QComboBox::drop-down {
    border: none;
    width: 30px;
    border-top-right-radius: 8px;
    border-bottom-right-radius: 8px;
}

QComboBox::down-arrow {
    image: none;
    border-left: 5px solid transparent;
    border-right: 5px solid transparent;
    border-top: 6px solid #666666;
    margin-right: 10px;
}

QComboBox QAbstractItemView {
    background-color: #ffffff;
    border: 1px solid #e1e4e8;
    border-radius: 8px;
    selection-background-color: #4a90e2;
    selection-color: white;
    outline: none;
    padding: 5px;
}

QComboBox QAbstractItemView::item {
    padding: 8px 12px;
    border-radius: 4px;
}

QComboBox QAbstractItemView::item:hover {
    background-color: #e8f4fc;
}

QTableWidget {
    background-color: #ffffff;
    border: 1px solid #e1e4e8;
    border-radius: 12px;
    gridline-color: #f0f2f5;
    selection-background-color: #e8f4fc;
    selection-color: #333333;
    outline: none;
}

QTableWidget::item {
    padding: 10px;
    border-bottom: 1px solid #f0f2f5;
}

QTableWidget::item:selected {
    background-color: #e8f4fc;
    color: #333333;
}

QTableWidget::item:hover {
    background-color: #f8f9fa;
}

QHeaderView::section {
    background-color: #f8f9fa;
    color: #2c3e50;
    font-weight: bold;
    border: none;
    border-bottom: 2px solid #e1e4e8;
    padding: 12px 8px;
}

QHeaderView::section:first {
    border-top-left-radius: 12px;
}

QHeaderView::section:last {
    border-top-right-radius: 12px;
}

QScrollBar:vertical {
    background-color: #f5f7fa;
    width: 12px;
    border-radius: 6px;
    margin: 0px;
}

QScrollBar::handle:vertical {
    background-color: #bdc3c7;
    border-radius: 6px;
    min-height: 30px;
    margin: 2px;
}

QScrollBar::handle:vertical:hover {
    background-color: #95a5a6;
}

QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {
    height: 0px;
}

QScrollBar::add-page:vertical, QScrollBar::sub-page:vertical {
    background: none;
}

QScrollBar:horizontal {
    background-color: #f5f7fa;
    height: 12px;
    border-radius: 6px;
    margin: 0px;
}

QScrollBar::handle:horizontal {
    background-color: #bdc3c7;
    border-radius: 6px;
    min-width: 30px;
    margin: 2px;
}

QScrollBar::handle:horizontal:hover {
    background-color: #95a5a6;
}

QScrollBar::add-line:horizontal, QScrollBar::sub-line:horizontal {
    width: 0px;
}

QScrollBar::add-page:horizontal, QScrollBar::sub-page:horizontal {
    background: none;
}

QSplitter::handle {
    background-color: #e1e4e8;
}

QSplitter::handle:horizontal {
    width: 2px;
}

QSplitter::handle:vertical {
    height: 2px;
}

QFrame {
    border-radius: 12px;
    background-color: #ffffff;
}

QStatusBar {
    background-color: #2c3e50;
    color: white;
    padding: 8px 15px;
}

QListWidget {
    background-color: #ffffff;
    border: 1px solid #e1e4e8;
    border-radius: 12px;
    outline: none;
}

QListWidget::item {
    padding: 12px 15px;
    border-bottom: 1px solid #f0f2f5;
}

QListWidget::item:selected {
    background-color: #e8f4fc;
    color: #333333;
}

QListWidget::item:hover {
    background-color: #f8f9fa;
}

QLabel {
    color: #333333;
    background-color: transparent;
}

QLabel[class="title"] {
    font-size: 18px;
    font-weight: bold;
    color: #2c3e50;
}

QLabel[class="subtitle"] {
    font-size: 14px;
    color: #7f8c8d;
}

QMessageBox {
    background-color: #ffffff;
}

QMessageBox QLabel {
    color: #333333;
    font-size: 13px;
}

QMessageBox QPushButton {
    min-width: 80px;
}

QInputDialog {
    background-color: #ffffff;
}

QSpinBox, QDoubleSpinBox {
    background-color: #ffffff;
    border: 2px solid #e1e4e8;
    border-radius: 8px;
    padding: 8px 12px;
    color: #333333;
}

QSpinBox:focus, QDoubleSpinBox:focus {
    border-color: #4a90e2;
}

QSpinBox::up-button, QDoubleSpinBox::up-button,
QSpinBox::down-button, QDoubleSpinBox::down-button {
    border: none;
    background-color: #f5f7fa;
    width: 20px;
}

QSpinBox::up-button:hover, QDoubleSpinBox::up-button:hover,
QSpinBox::down-button:hover, QDoubleSpinBox::down-button:hover {
    background-color: #e1e4e8;
}

QTabWidget::pane {
    border: 1px solid #e1e4e8;
    border-radius: 12px;
    background-color: #ffffff;
}

QTabBar::tab {
    background-color: #f5f7fa;
    color: #7f8c8d;
    border: none;
    border-top-left-radius: 8px;
    border-top-right-radius: 8px;
    padding: 10px 20px;
    margin-right: 2px;
}

QTabBar::tab:selected {
    background-color: #ffffff;
    color: #2c3e50;
    font-weight: bold;
}

QTabBar::tab:hover {
    background-color: #e8f4fc;
}

QToolTip {
    background-color: #2c3e50;
    color: white;
    border: none;
    border-radius: 6px;
    padding: 8px 12px;
}

QCheckBox {
    spacing: 10px;
    color: #333333;
}

QCheckBox::indicator {
    width: 20px;
    height: 20px;
    border-radius: 4px;
    border: 2px solid #e1e4e8;
    background-color: #ffffff;
}

QCheckBox::indicator:checked {
    background-color: #4a90e2;
    border-color: #4a90e2;
}

QCheckBox::indicator:hover {
    border-color: #4a90e2;
}

QRadioButton {
    spacing: 10px;
    color: #333333;
}

QRadioButton::indicator {
    width: 20px;
    height: 20px;
    border-radius: 10px;
    border: 2px solid #e1e4e8;
    background-color: #ffffff;
}

QRadioButton::indicator:checked {
    background-color: #4a90e2;
    border-color: #4a90e2;
}

QRadioButton::indicator:hover {
    border-color: #4a90e2;
}

QSlider::groove:horizontal {
    height: 8px;
    background-color: #e1e4e8;
    border-radius: 4px;
}

QSlider::handle:horizontal {
    background-color: #4a90e2;
    width: 20px;
    height: 20px;
    border-radius: 10px;
    margin: -6px 0;
}

QSlider::handle:horizontal:hover {
    background-color: #357abd;
}

QSlider::sub-page:horizontal {
    background-color: #4a90e2;
    border-radius: 4px;
}
"""


IMAGE_LABEL_STYLE = """
QLabel {
    border: 2px dashed #bdc3c7;
    border-radius: 12px;
    background-color: #fafafa;
    color: #95a5a6;
    font-size: 14px;
}
"""


CARD_STYLE = """
QFrame {
    background-color: #ffffff;
    border: 1px solid #e1e4e8;
    border-radius: 16px;
}
"""


def apply_styles(app):
    app.setStyleSheet(GLOBAL_STYLE)
