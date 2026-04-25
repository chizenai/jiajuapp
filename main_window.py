from PyQt6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QLineEdit, QPushButton, QTableWidget, QTableWidgetItem,
    QHeaderView, QMessageBox, QSplitter, QGroupBox, QFrame,
    QComboBox, QDialog, QStatusBar, QScrollArea, QSizePolicy
)
from PyQt6.QtGui import QPixmap, QFont, QColor, QPalette
from PyQt6.QtCore import Qt, QSize
from typing import Optional, List, Dict
from database import Database
from item_dialog import ItemDialog
from category_manager import CategoryManagerDialog
from config import APP_NAME, DEFAULT_WINDOW_SIZE


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.db = Database()
        self.current_items: List[Dict] = []
        self.selected_item_id: Optional[int] = None
        
        self.setWindowTitle(APP_NAME)
        self.setMinimumSize(*DEFAULT_WINDOW_SIZE)
        self.init_ui()
        self.refresh_items()

    def init_ui(self):
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        main_layout = QVBoxLayout(central_widget)
        main_layout.setContentsMargins(15, 15, 15, 15)
        main_layout.setSpacing(15)
        
        header_frame = self.create_header()
        main_layout.addWidget(header_frame)
        
        toolbar = self.create_toolbar()
        main_layout.addWidget(toolbar)
        
        splitter = QSplitter(Qt.Orientation.Horizontal)
        splitter.setStyleSheet("""
            QSplitter::handle {
                background-color: #e1e4e8;
                width: 3px;
            }
        """)
        
        left_widget = self.create_list_widget()
        splitter.addWidget(left_widget)
        
        right_widget = self.create_detail_widget()
        splitter.addWidget(right_widget)
        
        splitter.setSizes([600, 500])
        main_layout.addWidget(splitter, 1)
        
        self.status_bar = QStatusBar()
        self.setStatusBar(self.status_bar)
        self.update_status()

    def create_header(self) -> QFrame:
        frame = QFrame()
        frame.setStyleSheet("""
            QFrame {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #667eea, stop:1 #764ba2);
                border-radius: 16px;
                border: none;
            }
        """)
        frame.setMinimumHeight(70)
        
        layout = QHBoxLayout(frame)
        layout.setContentsMargins(25, 10, 25, 10)
        
        left_layout = QVBoxLayout()
        left_layout.setSpacing(5)
        
        title_label = QLabel("🏠 家居物品管理系统")
        title_label.setFont(QFont("Microsoft YaHei", 18, QFont.Weight.Bold))
        title_label.setStyleSheet("color: white;")
        left_layout.addWidget(title_label)
        
        subtitle_label = QLabel("轻松管理您家中的每一件物品")
        subtitle_label.setFont(QFont("Microsoft YaHei", 11))
        subtitle_label.setStyleSheet("color: rgba(255, 255, 255, 0.85);")
        left_layout.addWidget(subtitle_label)
        
        layout.addLayout(left_layout)
        layout.addStretch()
        
        return frame

    def create_toolbar(self) -> QFrame:
        toolbar = QFrame()
        toolbar.setStyleSheet("""
            QFrame {
                background-color: #ffffff;
                border-radius: 12px;
                border: 1px solid #e1e4e8;
            }
        """)
        toolbar.setMinimumHeight(55)
        
        layout = QHBoxLayout(toolbar)
        layout.setContentsMargins(15, 8, 15, 8)
        layout.setSpacing(8)
        
        search_label = QLabel("🔍")
        search_label.setFont(QFont("Microsoft YaHei", 14))
        layout.addWidget(search_label)
        
        self.search_edit = QLineEdit()
        self.search_edit.setPlaceholderText("搜索物品名称、位置或描述...")
        self.search_edit.setMinimumWidth(300)
        self.search_edit.setMinimumHeight(32)
        self.search_edit.textChanged.connect(self.on_search_text_changed)
        self.search_edit.returnPressed.connect(self.perform_search)
        layout.addWidget(self.search_edit, 1)
        
        self.search_btn = QPushButton("搜索")
        self.search_btn.setMinimumWidth(75)
        self.search_btn.setMinimumHeight(32)
        self.search_btn.clicked.connect(self.perform_search)
        layout.addWidget(self.search_btn)
        
        self.clear_search_btn = QPushButton("清除")
        self.clear_search_btn.setMinimumWidth(75)
        self.clear_search_btn.setMinimumHeight(32)
        self.clear_search_btn.setStyleSheet("""
            QPushButton {
                background-color: #95a5a6;
            }
            QPushButton:hover {
                background-color: #7f8c8d;
            }
        """)
        self.clear_search_btn.clicked.connect(self.clear_search)
        layout.addWidget(self.clear_search_btn)
        
        layout.addStretch()
        
        self.manage_category_btn = QPushButton("🏷️ 管理分类")
        self.manage_category_btn.setMinimumWidth(100)
        self.manage_category_btn.setMinimumHeight(32)
        self.manage_category_btn.setStyleSheet("""
            QPushButton {
                background-color: #f39c12;
            }
            QPushButton:hover {
                background-color: #e67e22;
            }
        """)
        self.manage_category_btn.clicked.connect(self.manage_categories)
        layout.addWidget(self.manage_category_btn)
        
        self.add_btn = QPushButton("➕ 添加物品")
        self.add_btn.setMinimumWidth(100)
        self.add_btn.setMinimumHeight(32)
        self.add_btn.setStyleSheet("""
            QPushButton {
                background-color: #27ae60;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #219a52;
            }
        """)
        self.add_btn.clicked.connect(self.add_item)
        layout.addWidget(self.add_btn)
        
        self.refresh_btn = QPushButton("🔄 刷新")
        self.refresh_btn.setMinimumWidth(75)
        self.refresh_btn.setMinimumHeight(32)
        self.refresh_btn.setStyleSheet("""
            QPushButton {
                background-color: #3498db;
            }
            QPushButton:hover {
                background-color: #2980b9;
            }
        """)
        self.refresh_btn.clicked.connect(self.refresh_items)
        layout.addWidget(self.refresh_btn)
        
        return toolbar

    def create_list_widget(self) -> QWidget:
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(10)
        
        filter_frame = QFrame()
        filter_frame.setStyleSheet("""
            QFrame {
                background-color: #ffffff;
                border-radius: 12px;
                border: 1px solid #e1e4e8;
            }
        """)
        filter_layout = QHBoxLayout(filter_frame)
        filter_layout.setContentsMargins(15, 10, 15, 10)
        filter_layout.setSpacing(10)
        
        filter_label = QLabel("📊 筛选:")
        filter_label.setFont(QFont("Microsoft YaHei", 11, QFont.Weight.Bold))
        filter_label.setStyleSheet("color: #2c3e50;")
        filter_layout.addWidget(filter_label)
        
        filter_layout.addWidget(QLabel("分类:"))
        self.category_filter = QComboBox()
        self.category_filter.setMinimumWidth(100)
        self.category_filter.currentTextChanged.connect(self.on_filter_changed)
        filter_layout.addWidget(self.category_filter)
        
        filter_layout.addWidget(QLabel("位置:"))
        self.location_filter = QComboBox()
        self.location_filter.setMinimumWidth(100)
        self.location_filter.currentTextChanged.connect(self.on_filter_changed)
        filter_layout.addWidget(self.location_filter)
        
        filter_layout.addStretch()
        
        layout.addWidget(filter_frame)
        
        table_frame = QFrame()
        table_frame.setStyleSheet("""
            QFrame {
                background-color: #ffffff;
                border-radius: 12px;
                border: 1px solid #e1e4e8;
            }
        """)
        table_layout = QVBoxLayout(table_frame)
        table_layout.setContentsMargins(10, 10, 10, 10)
        table_layout.setSpacing(10)
        
        table_title = QLabel("📋 物品列表")
        table_title.setFont(QFont("Microsoft YaHei", 12, QFont.Weight.Bold))
        table_title.setStyleSheet("color: #2c3e50;")
        table_layout.addWidget(table_title)
        
        self.items_table = QTableWidget()
        self.items_table.setColumnCount(5)
        self.items_table.setHorizontalHeaderLabels([
            "ID", "物品名称", "存放位置", "分类", "更新时间"
        ])
        self.items_table.setStyleSheet("""
            QTableWidget {
                border: none;
                background-color: transparent;
                gridline-color: #f0f2f5;
                selection-background-color: #e8f4fc;
                selection-color: #333333;
                outline: none;
            }
            QTableWidget::item {
                padding: 10px 5px;
                border-bottom: 1px solid #f0f2f5;
            }
            QTableWidget::item:selected {
                background-color: #e8f4fc;
            }
            QTableWidget::item:hover {
                background-color: #f8f9fa;
            }
        """)
        
        header = self.items_table.horizontalHeader()
        header.setStyleSheet("""
            QHeaderView::section {
                background-color: #f8f9fa;
                color: #2c3e50;
                font-weight: bold;
                font-size: 12px;
                border: none;
                border-bottom: 2px solid #e1e4e8;
                padding: 10px 5px;
            }
        """)
        header.setSectionResizeMode(0, QHeaderView.ResizeMode.Fixed)
        header.setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)
        header.setSectionResizeMode(2, QHeaderView.ResizeMode.Stretch)
        header.setSectionResizeMode(3, QHeaderView.ResizeMode.Fixed)
        header.setSectionResizeMode(4, QHeaderView.ResizeMode.Fixed)
        
        self.items_table.setColumnWidth(0, 50)
        self.items_table.setColumnWidth(3, 80)
        self.items_table.setColumnWidth(4, 150)
        
        self.items_table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.items_table.setSelectionMode(QTableWidget.SelectionMode.SingleSelection)
        self.items_table.setAlternatingRowColors(False)
        self.items_table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.items_table.verticalHeader().setVisible(False)
        self.items_table.setShowGrid(False)
        
        self.items_table.itemSelectionChanged.connect(self.on_item_selected)
        self.items_table.doubleClicked.connect(self.on_item_double_clicked)
        
        table_layout.addWidget(self.items_table, 1)
        
        btn_layout = QHBoxLayout()
        self.edit_btn = QPushButton("✏️ 编辑")
        self.edit_btn.setEnabled(False)
        self.edit_btn.setMinimumWidth(75)
        self.edit_btn.clicked.connect(self.edit_item)
        
        self.delete_btn = QPushButton("🗑️ 删除")
        self.delete_btn.setEnabled(False)
        self.delete_btn.setMinimumWidth(75)
        self.delete_btn.setStyleSheet("""
            QPushButton {
                background-color: #e74c3c;
            }
            QPushButton:hover {
                background-color: #c0392b;
            }
            QPushButton:disabled {
                background-color: #bdc3c7;
            }
        """)
        self.delete_btn.clicked.connect(self.delete_item)
        
        btn_layout.addWidget(self.edit_btn)
        btn_layout.addWidget(self.delete_btn)
        btn_layout.addStretch()
        
        table_layout.addLayout(btn_layout)
        
        layout.addWidget(table_frame, 1)
        
        return widget

    def create_detail_widget(self) -> QWidget:
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)
        
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        scroll.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        scroll.setStyleSheet("""
            QScrollArea {
                border: none;
                background-color: transparent;
            }
        """)
        
        scroll_content = QWidget()
        scroll_layout = QVBoxLayout(scroll_content)
        scroll_layout.setContentsMargins(15, 15, 15, 15)
        scroll_layout.setSpacing(12)
        
        detail_frame = QFrame()
        detail_frame.setStyleSheet("""
            QFrame {
                background-color: #ffffff;
                border-radius: 12px;
                border: 1px solid #e1e4e8;
            }
        """)
        
        detail_layout = QVBoxLayout(detail_frame)
        detail_layout.setContentsMargins(20, 20, 20, 20)
        detail_layout.setSpacing(12)
        
        header_label = QLabel("📦 物品详情")
        header_label.setFont(QFont("Microsoft YaHei", 13, QFont.Weight.Bold))
        header_label.setStyleSheet("color: #2c3e50;")
        detail_layout.addWidget(header_label)
        
        self.detail_name_label = QLabel("请选择一个物品查看详情")
        self.detail_name_label.setFont(QFont("Microsoft YaHei", 14, QFont.Weight.Bold))
        self.detail_name_label.setStyleSheet("color: #2c3e50;")
        self.detail_name_label.setWordWrap(True)
        detail_layout.addWidget(self.detail_name_label)
        
        info_container = QVBoxLayout()
        info_container.setSpacing(8)
        
        self.detail_location_label = QLabel("")
        self.detail_location_label.setStyleSheet("""
            QLabel {
                background-color: #e8f4fc;
                color: #2980b9;
                padding: 10px 12px;
                border-radius: 8px;
                font-size: 13px;
            }
        """)
        self.detail_location_label.setWordWrap(True)
        info_container.addWidget(self.detail_location_label)
        
        self.detail_category_label = QLabel("")
        self.detail_category_label.setStyleSheet("""
            QLabel {
                background-color: #fef9e7;
                color: #d35400;
                padding: 10px 12px;
                border-radius: 8px;
                font-size: 13px;
            }
        """)
        self.detail_category_label.setWordWrap(True)
        info_container.addWidget(self.detail_category_label)
        
        detail_layout.addLayout(info_container)
        
        desc_label = QLabel("📝 描述")
        desc_label.setFont(QFont("Microsoft YaHei", 11, QFont.Weight.Bold))
        desc_label.setStyleSheet("color: #2c3e50;")
        detail_layout.addWidget(desc_label)
        
        self.detail_desc_text = QLabel("")
        self.detail_desc_text.setWordWrap(True)
        self.detail_desc_text.setStyleSheet("""
            QLabel {
                background-color: #f8f9fa;
                padding: 12px;
                border-radius: 8px;
                border: 1px solid #e1e4e8;
                color: #555555;
            }
        """)
        self.detail_desc_text.setAlignment(Qt.AlignmentFlag.AlignTop | Qt.AlignmentFlag.AlignLeft)
        self.detail_desc_text.setMinimumHeight(60)
        detail_layout.addWidget(self.detail_desc_text)
        
        image_container = QVBoxLayout()
        image_container.setSpacing(8)
        
        image_label_header = QLabel("🖼️ 图片")
        image_label_header.setFont(QFont("Microsoft YaHei", 11, QFont.Weight.Bold))
        image_label_header.setStyleSheet("color: #2c3e50;")
        image_container.addWidget(image_label_header)
        
        self.detail_image_label = QLabel("暂无图片")
        self.detail_image_label.setMinimumHeight(180)
        self.detail_image_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.detail_image_label.setStyleSheet("""
            QLabel {
                border: 2px dashed #bdc3c7;
                border-radius: 12px;
                background-color: #fafafa;
                color: #95a5a6;
                font-size: 14px;
            }
        """)
        image_container.addWidget(self.detail_image_label)
        
        detail_layout.addLayout(image_container)
        
        time_container = QVBoxLayout()
        time_container.setSpacing(5)
        
        time_label = QLabel("🕐 时间信息")
        time_label.setFont(QFont("Microsoft YaHei", 11, QFont.Weight.Bold))
        time_label.setStyleSheet("color: #2c3e50;")
        time_container.addWidget(time_label)
        
        self.detail_time_label = QLabel("")
        self.detail_time_label.setStyleSheet("""
            QLabel {
                color: #7f8c8d;
                font-size: 12px;
                line-height: 1.8;
            }
        """)
        self.detail_time_label.setWordWrap(True)
        time_container.addWidget(self.detail_time_label)
        
        detail_layout.addLayout(time_container)
        
        detail_layout.addStretch()
        
        scroll_layout.addWidget(detail_frame)
        scroll_layout.addStretch()
        
        scroll.setWidget(scroll_content)
        layout.addWidget(scroll)
        
        return widget

    def manage_categories(self):
        dialog = CategoryManagerDialog(self.db, parent=self)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            self.refresh_items()

    def refresh_items(self):
        self._load_filters()
        self._load_items()
        self.update_status()

    def _load_filters(self):
        current_category = self.category_filter.currentText()
        current_location = self.location_filter.currentText()
        
        self.category_filter.blockSignals(True)
        self.category_filter.clear()
        categories = ["全部"] + self.db.get_category_names()
        self.category_filter.addItems(categories)
        if current_category in categories:
            self.category_filter.setCurrentText(current_category)
        self.category_filter.blockSignals(False)
        
        self.location_filter.blockSignals(True)
        self.location_filter.clear()
        locations = ["全部"] + self.db.get_locations()
        self.location_filter.addItems(locations)
        if current_location in locations:
            self.location_filter.setCurrentText(current_location)
        self.location_filter.blockSignals(False)

    def _load_items(self):
        keyword = self.search_edit.text().strip()
        category = self.category_filter.currentText()
        location = self.location_filter.currentText()
        
        if keyword:
            self.current_items = self.db.search_items(keyword)
        else:
            self.current_items = self.db.get_all_items()
        
        if category != "全部":
            self.current_items = [
                item for item in self.current_items 
                if item.get("category", "") == category
            ]
        
        if location != "全部":
            self.current_items = [
                item for item in self.current_items 
                if item.get("location", "") == location
            ]
        
        self._update_table()
        self.update_status()

    def _update_table(self):
        self.items_table.setRowCount(len(self.current_items))
        
        for row, item in enumerate(self.current_items):
            id_item = QTableWidgetItem(str(item["id"]))
            id_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            self.items_table.setItem(row, 0, id_item)
            
            name_item = QTableWidgetItem(item.get("name", ""))
            name_item.setForeground(QColor("#2c3e50"))
            self.items_table.setItem(row, 1, name_item)
            
            self.items_table.setItem(row, 2, QTableWidgetItem(item.get("location", "")))
            
            cat_item = QTableWidgetItem(item.get("category", ""))
            cat_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            self.items_table.setItem(row, 3, cat_item)
            
            updated_at = item.get("updated_at", "")
            if updated_at:
                updated_at = updated_at.replace("T", " ")[:19]
            time_item = QTableWidgetItem(updated_at)
            time_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            self.items_table.setItem(row, 4, time_item)

    def on_search_text_changed(self, text: str):
        if not text:
            self._load_items()

    def perform_search(self):
        self._load_items()

    def clear_search(self):
        self.search_edit.clear()
        self.category_filter.setCurrentText("全部")
        self.location_filter.setCurrentText("全部")
        self._load_items()

    def on_filter_changed(self, text: str):
        self._load_items()

    def on_item_selected(self):
        selected_rows = self.items_table.selectedItems()
        has_selection = len(selected_rows) > 0
        
        self.edit_btn.setEnabled(has_selection)
        self.delete_btn.setEnabled(has_selection)
        
        if has_selection:
            row = selected_rows[0].row()
            item = self.current_items[row]
            self.selected_item_id = item["id"]
            self._display_item_detail(item)
        else:
            self.selected_item_id = None
            self._clear_item_detail()

    def on_item_double_clicked(self, index):
        row = index.row()
        if 0 <= row < len(self.current_items):
            item = self.current_items[row]
            self._open_edit_dialog(item["id"])

    def _display_item_detail(self, item: dict):
        self.detail_name_label.setText(f"📦 {item.get('name', '未知物品')}")
        self.detail_location_label.setText(f"📍 存放位置: {item.get('location', '未记录')}")
        
        category = item.get("category", "")
        if category:
            self.detail_category_label.setText(f"🏷️ 分类: {category}")
            self.detail_category_label.setVisible(True)
        else:
            self.detail_category_label.setText("🏷️ 分类: 未分类")
            self.detail_category_label.setVisible(True)
        
        description = item.get("description", "")
        if description:
            self.detail_desc_text.setText(description)
        else:
            self.detail_desc_text.setText("暂无描述")
        
        image_data = item.get("image")
        if image_data:
            pixmap = QPixmap()
            pixmap.loadFromData(image_data)
            scaled_pixmap = pixmap.scaled(
                self.detail_image_label.size(),
                Qt.AspectRatioMode.KeepAspectRatio,
                Qt.TransformationMode.SmoothTransformation
            )
            self.detail_image_label.setPixmap(scaled_pixmap)
            self.detail_image_label.setStyleSheet("""
                QLabel {
                    border: 2px solid #4a90e2;
                    border-radius: 12px;
                    background-color: #ffffff;
                    padding: 5px;
                }
            """)
        else:
            self.detail_image_label.clear()
            self.detail_image_label.setText("暂无图片")
            self.detail_image_label.setStyleSheet("""
                QLabel {
                    border: 2px dashed #bdc3c7;
                    border-radius: 12px;
                    background-color: #fafafa;
                    color: #95a5a6;
                    font-size: 14px;
                }
            """)
        
        created_at = item.get("created_at", "未知")
        updated_at = item.get("updated_at", "未知")
        if created_at:
            created_at = created_at.replace("T", " ")[:19]
        if updated_at:
            updated_at = updated_at.replace("T", " ")[:19]
        self.detail_time_label.setText(f"创建时间: {created_at}\n更新时间: {updated_at}")

    def _clear_item_detail(self):
        self.detail_name_label.setText("请选择一个物品查看详情")
        self.detail_location_label.setText("")
        self.detail_category_label.setText("")
        self.detail_category_label.setVisible(False)
        self.detail_desc_text.setText("")
        self.detail_image_label.clear()
        self.detail_image_label.setText("暂无图片")
        self.detail_image_label.setStyleSheet("""
            QLabel {
                border: 2px dashed #bdc3c7;
                border-radius: 12px;
                background-color: #fafafa;
                color: #95a5a6;
                font-size: 14px;
            }
        """)
        self.detail_time_label.setText("")

    def add_item(self):
        dialog = ItemDialog(self.db, parent=self)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            self.refresh_items()

    def edit_item(self):
        if self.selected_item_id:
            self._open_edit_dialog(self.selected_item_id)

    def _open_edit_dialog(self, item_id: int):
        dialog = ItemDialog(self.db, item_id=item_id, parent=self)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            self.refresh_items()
            
            for i, item in enumerate(self.current_items):
                if item["id"] == item_id:
                    self.items_table.selectRow(i)
                    break

    def delete_item(self):
        if not self.selected_item_id:
            return
        
        item = self.db.get_item(self.selected_item_id)
        if not item:
            return
        
        reply = QMessageBox.question(
            self, "确认删除",
            f"确定要删除物品 \"{item.get('name', '未知物品')}\" 吗？\n\n此操作不可撤销。",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No
        )
        
        if reply == QMessageBox.StandardButton.Yes:
            self.db.delete_item(self.selected_item_id)
            self.refresh_items()
            self._clear_item_detail()
            self.selected_item_id = None
            self.edit_btn.setEnabled(False)
            self.delete_btn.setEnabled(False)
            QMessageBox.information(self, "成功", "物品已删除")

    def update_status(self):
        count = len(self.current_items)
        if self.search_edit.text().strip():
            self.status_bar.showMessage(f"🔍 搜索结果: 找到 {count} 个物品")
        else:
            self.status_bar.showMessage(f"📦 共 {count} 个物品")
