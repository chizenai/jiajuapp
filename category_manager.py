from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit,
    QPushButton, QListWidget, QListWidgetItem, QMessageBox,
    QGroupBox, QInputDialog, QFrame, QSizePolicy
)
from PyQt6.QtGui import QFont, QColor
from PyQt6.QtCore import Qt, QSize
from typing import Optional, List
from database import Database


class CategoryManagerDialog(QDialog):
    def __init__(self, db: Database, parent=None):
        super().__init__(parent)
        self.db = db
        self.selected_category_id: Optional[int] = None
        self.selected_category_name: str = ""
        
        self.setWindowTitle("🏷️ 分类管理")
        self.setMinimumSize(550, 450)
        self.init_ui()
        self.load_categories()

    def init_ui(self):
        layout = QVBoxLayout(self)
        layout.setSpacing(20)
        layout.setContentsMargins(25, 25, 25, 25)
        
        title_label = QLabel("🏷️ 分类管理")
        title_label.setFont(QFont("Microsoft YaHei", 18, QFont.Weight.Bold))
        title_label.setStyleSheet("color: #2c3e50;")
        title_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(title_label)
        
        content_frame = QFrame()
        content_frame.setStyleSheet("""
            QFrame {
                background-color: #ffffff;
                border-radius: 16px;
                border: 1px solid #e1e4e8;
            }
        """)
        
        content_layout = QHBoxLayout(content_frame)
        content_layout.setContentsMargins(20, 20, 20, 20)
        content_layout.setSpacing(20)
        
        left_frame = QFrame()
        left_frame.setStyleSheet("""
            QFrame {
                background-color: #f8f9fa;
                border-radius: 12px;
                border: none;
            }
        """)
        left_layout = QVBoxLayout(left_frame)
        left_layout.setContentsMargins(15, 15, 15, 15)
        left_layout.setSpacing(15)
        
        list_label = QLabel("📁 分类列表")
        list_label.setFont(QFont("Microsoft YaHei", 13, QFont.Weight.Bold))
        list_label.setStyleSheet("color: #2c3e50;")
        left_layout.addWidget(list_label)
        
        self.category_list = QListWidget()
        self.category_list.setMinimumWidth(250)
        self.category_list.setMinimumHeight(250)
        self.category_list.setStyleSheet("""
            QListWidget {
                border: 2px solid #e1e4e8;
                border-radius: 10px;
                background-color: #ffffff;
                outline: none;
            }
            QListWidget::item {
                padding: 12px 15px;
                border-bottom: 1px solid #f0f2f5;
                font-size: 13px;
            }
            QListWidget::item:selected {
                background-color: #e8f4fc;
                color: #2980b9;
                border-left: 3px solid #4a90e2;
            }
            QListWidget::item:hover {
                background-color: #f5f7fa;
            }
        """)
        self.category_list.itemSelectionChanged.connect(self.on_selection_changed)
        left_layout.addWidget(self.category_list)
        
        add_layout = QHBoxLayout()
        self.new_category_edit = QLineEdit()
        self.new_category_edit.setPlaceholderText("输入新分类名称")
        self.new_category_edit.setMinimumHeight(38)
        self.new_category_edit.setStyleSheet("""
            QLineEdit {
                background-color: #ffffff;
                border: 2px solid #e1e4e8;
                border-radius: 8px;
                padding: 8px 12px;
            }
            QLineEdit:focus {
                border-color: #4a90e2;
            }
        """)
        self.new_category_edit.returnPressed.connect(self.add_category)
        
        self.add_btn = QPushButton("➕ 添加")
        self.add_btn.setMinimumHeight(38)
        self.add_btn.setMinimumWidth(80)
        self.add_btn.setStyleSheet("""
            QPushButton {
                background-color: #27ae60;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #219a52;
            }
        """)
        self.add_btn.clicked.connect(self.add_category)
        
        add_layout.addWidget(self.new_category_edit, 1)
        add_layout.addWidget(self.add_btn)
        left_layout.addLayout(add_layout)
        
        content_layout.addWidget(left_frame, 2)
        
        right_frame = QFrame()
        right_frame.setStyleSheet("""
            QFrame {
                background-color: #f8f9fa;
                border-radius: 12px;
                border: none;
            }
        """)
        right_layout = QVBoxLayout(right_frame)
        right_layout.setContentsMargins(15, 15, 15, 15)
        right_layout.setSpacing(15)
        
        action_label = QLabel("⚙️ 操作")
        action_label.setFont(QFont("Microsoft YaHei", 13, QFont.Weight.Bold))
        action_label.setStyleSheet("color: #2c3e50;")
        right_layout.addWidget(action_label)
        
        self.rename_btn = QPushButton("✏️ 重命名")
        self.rename_btn.setEnabled(False)
        self.rename_btn.setMinimumHeight(40)
        self.rename_btn.setStyleSheet("""
            QPushButton {
                background-color: #3498db;
            }
            QPushButton:hover {
                background-color: #2980b9;
            }
            QPushButton:disabled {
                background-color: #bdc3c7;
            }
        """)
        self.rename_btn.clicked.connect(self.rename_category)
        right_layout.addWidget(self.rename_btn)
        
        self.delete_btn = QPushButton("🗑️ 删除")
        self.delete_btn.setEnabled(False)
        self.delete_btn.setMinimumHeight(40)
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
        self.delete_btn.clicked.connect(self.delete_category)
        right_layout.addWidget(self.delete_btn)
        
        self.item_count_label = QLabel("")
        self.item_count_label.setStyleSheet("""
            QLabel {
                color: #7f8c8d;
                font-size: 12px;
                padding: 10px;
                background-color: #ffffff;
                border-radius: 8px;
            }
        """)
        self.item_count_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        right_layout.addWidget(self.item_count_label)
        
        right_layout.addStretch()
        
        tip_frame = QFrame()
        tip_frame.setStyleSheet("""
            QFrame {
                background-color: #fff3cd;
                border-radius: 8px;
                border: 1px solid #ffc107;
            }
        """)
        tip_layout = QVBoxLayout(tip_frame)
        tip_layout.setContentsMargins(12, 12, 12, 12)
        
        tip_label = QLabel("💡 提示")
        tip_label.setStyleSheet("color: #856404; font-weight: bold; font-size: 12px;")
        tip_layout.addWidget(tip_label)
        
        tip_text = QLabel("删除分类不会删除该分类下的物品，物品分类将变为空。")
        tip_text.setStyleSheet("color: #856404; font-size: 11px;")
        tip_text.setWordWrap(True)
        tip_layout.addWidget(tip_text)
        
        right_layout.addWidget(tip_frame)
        
        content_layout.addWidget(right_frame, 1)
        
        layout.addWidget(content_frame, 1)
        
        btn_layout = QHBoxLayout()
        btn_layout.addStretch()
        
        self.close_btn = QPushButton("✓ 完成")
        self.close_btn.setMinimumHeight(45)
        self.close_btn.setMinimumWidth(120)
        self.close_btn.setStyleSheet("""
            QPushButton {
                background-color: #27ae60;
                font-size: 14px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #219a52;
            }
        """)
        self.close_btn.clicked.connect(self.accept)
        btn_layout.addWidget(self.close_btn)
        
        btn_layout.addStretch()
        layout.addLayout(btn_layout)

    def load_categories(self):
        self.category_list.clear()
        categories = self.db.get_categories()
        
        for cat in categories:
            item = QListWidgetItem(f"📁 {cat['name']}")
            item.setData(Qt.ItemDataRole.UserRole, cat["id"])
            item.setData(Qt.ItemDataRole.UserRole + 1, cat["name"])
            self.category_list.addItem(item)
        
        self.selected_category_id = None
        self.rename_btn.setEnabled(False)
        self.delete_btn.setEnabled(False)
        self.item_count_label.setText("")

    def on_selection_changed(self):
        selected = self.category_list.selectedItems()
        has_selection = len(selected) > 0
        
        self.rename_btn.setEnabled(has_selection)
        self.delete_btn.setEnabled(has_selection)
        
        if has_selection:
            item = selected[0]
            self.selected_category_id = item.data(Qt.ItemDataRole.UserRole)
            self.selected_category_name = item.data(Qt.ItemDataRole.UserRole + 1)
            self._update_item_count()
        else:
            self.selected_category_id = None
            self.selected_category_name = ""
            self.item_count_label.setText("")

    def _update_item_count(self):
        if self.selected_category_name:
            items = self.db.get_items_by_category(self.selected_category_name)
            count = len(items)
            self.item_count_label.setText(f"该分类下有\n{count} 个物品")

    def add_category(self):
        name = self.new_category_edit.text().strip()
        if not name:
            QMessageBox.warning(self, "提示", "请输入分类名称")
            self.new_category_edit.setFocus()
            return
        
        try:
            self.db.add_category(name)
            self.new_category_edit.clear()
            self.load_categories()
            
            for i in range(self.category_list.count()):
                item = self.category_list.item(i)
                if item.data(Qt.ItemDataRole.UserRole + 1) == name:
                    self.category_list.setCurrentItem(item)
                    break
            
        except ValueError as e:
            QMessageBox.warning(self, "错误", str(e))

    def rename_category(self):
        if not self.selected_category_id:
            return
        
        current_name = self.selected_category_name
        new_name, ok = QInputDialog.getText(
            self, "重命名分类",
            f"请输入新的分类名称：",
            text=current_name
        )
        
        if ok and new_name:
            new_name = new_name.strip()
            if not new_name:
                QMessageBox.warning(self, "提示", "分类名称不能为空")
                return
            
            if new_name == current_name:
                return
            
            try:
                self.db.update_category(self.selected_category_id, new_name)
                self.load_categories()
                
                for i in range(self.category_list.count()):
                    item = self.category_list.item(i)
                    if item.data(Qt.ItemDataRole.UserRole + 1) == new_name:
                        self.category_list.setCurrentItem(item)
                        break
                        
            except ValueError as e:
                QMessageBox.warning(self, "错误", str(e))

    def delete_category(self):
        if not self.selected_category_id:
            return
        
        items = self.db.get_items_by_category(self.selected_category_name)
        item_count = len(items)
        
        if item_count > 0:
            message = f"确定要删除分类 \"{self.selected_category_name}\" 吗？\n\n该分类下有 {item_count} 个物品，删除后这些物品的分类将变为空。"
        else:
            message = f"确定要删除分类 \"{self.selected_category_name}\" 吗？"
        
        reply = QMessageBox.question(
            self, "确认删除",
            message,
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No
        )
        
        if reply == QMessageBox.StandardButton.Yes:
            self.db.delete_category(self.selected_category_id)
            self.load_categories()
            QMessageBox.information(self, "成功", "分类已删除")
