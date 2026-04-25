from PyQt6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QLineEdit, QPushButton, QTableWidget, QTableWidgetItem,
    QHeaderView, QMessageBox, QSplitter, QGroupBox, QFrame,
    QComboBox, QDialog, QStatusBar
)
from PyQt6.QtGui import QPixmap, QFont
from PyQt6.QtCore import Qt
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
        main_layout.setContentsMargins(10, 10, 10, 10)
        main_layout.setSpacing(10)
        
        toolbar = self.create_toolbar()
        main_layout.addWidget(toolbar)
        
        splitter = QSplitter(Qt.Orientation.Horizontal)
        
        left_widget = self.create_list_widget()
        splitter.addWidget(left_widget)
        
        right_widget = self.create_detail_widget()
        splitter.addWidget(right_widget)
        
        splitter.setSizes([600, 400])
        main_layout.addWidget(splitter)
        
        self.status_bar = QStatusBar()
        self.setStatusBar(self.status_bar)
        self.update_status()

    def create_toolbar(self) -> QFrame:
        toolbar = QFrame()
        toolbar.setFrameStyle(QFrame.Shape.StyledPanel)
        toolbar.setMaximumHeight(60)
        
        layout = QHBoxLayout(toolbar)
        layout.setContentsMargins(5, 5, 5, 5)
        
        title_label = QLabel("🔍 快速搜索:")
        title_label.setFont(QFont("Microsoft YaHei", 11, QFont.Weight.Bold))
        layout.addWidget(title_label)
        
        self.search_edit = QLineEdit()
        self.search_edit.setPlaceholderText("输入物品名称、位置或描述进行搜索...")
        self.search_edit.setMinimumWidth(300)
        self.search_edit.textChanged.connect(self.on_search_text_changed)
        self.search_edit.returnPressed.connect(self.perform_search)
        layout.addWidget(self.search_edit)
        
        self.search_btn = QPushButton("搜索")
        self.search_btn.clicked.connect(self.perform_search)
        layout.addWidget(self.search_btn)
        
        self.clear_search_btn = QPushButton("清除")
        self.clear_search_btn.clicked.connect(self.clear_search)
        layout.addWidget(self.clear_search_btn)
        
        layout.addStretch()
        
        self.manage_category_btn = QPushButton("🏷️ 管理分类")
        self.manage_category_btn.clicked.connect(self.manage_categories)
        layout.addWidget(self.manage_category_btn)
        
        self.add_btn = QPushButton("➕ 添加物品")
        self.add_btn.setMinimumWidth(100)
        self.add_btn.clicked.connect(self.add_item)
        layout.addWidget(self.add_btn)
        
        self.refresh_btn = QPushButton("🔄 刷新")
        self.refresh_btn.clicked.connect(self.refresh_items)
        layout.addWidget(self.refresh_btn)
        
        return toolbar

    def create_list_widget(self) -> QWidget:
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.setContentsMargins(0, 0, 0, 0)
        
        filter_group = QGroupBox("筛选条件")
        filter_layout = QHBoxLayout(filter_group)
        
        filter_layout.addWidget(QLabel("分类:"))
        self.category_filter = QComboBox()
        self.category_filter.setMinimumWidth(120)
        self.category_filter.currentTextChanged.connect(self.on_filter_changed)
        filter_layout.addWidget(self.category_filter)
        
        filter_layout.addWidget(QLabel("位置:"))
        self.location_filter = QComboBox()
        self.location_filter.setMinimumWidth(120)
        self.location_filter.currentTextChanged.connect(self.on_filter_changed)
        filter_layout.addWidget(self.location_filter)
        
        filter_layout.addStretch()
        
        layout.addWidget(filter_group)
        
        self.items_table = QTableWidget()
        self.items_table.setColumnCount(5)
        self.items_table.setHorizontalHeaderLabels([
            "ID", "物品名称", "存放位置", "分类", "更新时间"
        ])
        
        header = self.items_table.horizontalHeader()
        header.setSectionResizeMode(0, QHeaderView.ResizeMode.Fixed)
        header.setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)
        header.setSectionResizeMode(2, QHeaderView.ResizeMode.Stretch)
        header.setSectionResizeMode(3, QHeaderView.ResizeMode.Fixed)
        header.setSectionResizeMode(4, QHeaderView.ResizeMode.Fixed)
        
        self.items_table.setColumnWidth(0, 50)
        self.items_table.setColumnWidth(3, 100)
        self.items_table.setColumnWidth(4, 160)
        
        self.items_table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.items_table.setSelectionMode(QTableWidget.SelectionMode.SingleSelection)
        self.items_table.setAlternatingRowColors(True)
        self.items_table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        
        self.items_table.itemSelectionChanged.connect(self.on_item_selected)
        self.items_table.doubleClicked.connect(self.on_item_double_clicked)
        
        layout.addWidget(self.items_table)
        
        btn_layout = QHBoxLayout()
        self.edit_btn = QPushButton("✏️ 编辑")
        self.edit_btn.setEnabled(False)
        self.edit_btn.clicked.connect(self.edit_item)
        
        self.delete_btn = QPushButton("🗑️ 删除")
        self.delete_btn.setEnabled(False)
        self.delete_btn.clicked.connect(self.delete_item)
        
        btn_layout.addWidget(self.edit_btn)
        btn_layout.addWidget(self.delete_btn)
        btn_layout.addStretch()
        
        layout.addLayout(btn_layout)
        
        return widget

    def create_detail_widget(self) -> QWidget:
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.setContentsMargins(0, 0, 0, 0)
        
        detail_group = QGroupBox("物品详情")
        detail_layout = QVBoxLayout(detail_group)
        
        self.detail_name_label = QLabel("请选择一个物品查看详情")
        self.detail_name_label.setFont(QFont("Microsoft YaHei", 14, QFont.Weight.Bold))
        detail_layout.addWidget(self.detail_name_label)
        
        self.detail_location_label = QLabel("")
        self.detail_location_label.setStyleSheet("color: #2c3e50; font-size: 12px;")
        detail_layout.addWidget(self.detail_location_label)
        
        self.detail_category_label = QLabel("")
        detail_layout.addWidget(self.detail_category_label)
        
        desc_label = QLabel("描述:")
        desc_label.setFont(QFont("Microsoft YaHei", 10, QFont.Weight.Bold))
        detail_layout.addWidget(desc_label)
        
        self.detail_desc_text = QLabel("")
        self.detail_desc_text.setWordWrap(True)
        self.detail_desc_text.setStyleSheet("background-color: #f8f8f8; padding: 10px; border-radius: 5px;")
        detail_layout.addWidget(self.detail_desc_text)
        
        detail_layout.addWidget(QLabel("图片:"))
        
        self.detail_image_label = QLabel("暂无图片")
        self.detail_image_label.setFixedHeight(250)
        self.detail_image_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.detail_image_label.setStyleSheet("""
            QLabel {
                border: 1px solid #ddd;
                border-radius: 5px;
                background-color: #fafafa;
            }
        """)
        detail_layout.addWidget(self.detail_image_label)
        
        time_label = QLabel("时间信息:")
        time_label.setFont(QFont("Microsoft YaHei", 10, QFont.Weight.Bold))
        detail_layout.addWidget(time_label)
        
        self.detail_time_label = QLabel("")
        self.detail_time_label.setStyleSheet("color: #666;")
        detail_layout.addWidget(self.detail_time_label)
        
        detail_layout.addStretch()
        
        layout.addWidget(detail_group)
        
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
            self.items_table.setItem(row, 0, QTableWidgetItem(str(item["id"])))
            self.items_table.setItem(row, 1, QTableWidgetItem(item.get("name", "")))
            self.items_table.setItem(row, 2, QTableWidgetItem(item.get("location", "")))
            self.items_table.setItem(row, 3, QTableWidgetItem(item.get("category", "")))
            
            updated_at = item.get("updated_at", "")
            if updated_at:
                updated_at = updated_at.replace("T", " ")[:19]
            self.items_table.setItem(row, 4, QTableWidgetItem(updated_at))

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
        else:
            self.detail_category_label.setText("🏷️ 分类: 未分类")
        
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
        else:
            self.detail_image_label.clear()
            self.detail_image_label.setText("暂无图片")
        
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
        self.detail_desc_text.setText("")
        self.detail_image_label.clear()
        self.detail_image_label.setText("暂无图片")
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
            self.status_bar.showMessage(f"搜索结果: 找到 {count} 个物品")
        else:
            self.status_bar.showMessage(f"共 {count} 个物品")
