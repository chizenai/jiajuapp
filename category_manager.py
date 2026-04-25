from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit,
    QPushButton, QListWidget, QListWidgetItem, QMessageBox,
    QGroupBox, QInputDialog
)
from PyQt6.QtGui import QFont
from PyQt6.QtCore import Qt
from typing import Optional, List
from database import Database


class CategoryManagerDialog(QDialog):
    def __init__(self, db: Database, parent=None):
        super().__init__(parent)
        self.db = db
        self.selected_category_id: Optional[int] = None
        self.selected_category_name: str = ""
        
        self.setWindowTitle("分类管理")
        self.setMinimumSize(500, 400)
        self.init_ui()
        self.load_categories()

    def init_ui(self):
        layout = QVBoxLayout(self)
        
        title_label = QLabel("🏷️ 分类管理")
        title_label.setFont(QFont("Microsoft YaHei", 14, QFont.Weight.Bold))
        layout.addWidget(title_label)
        
        content_layout = QHBoxLayout()
        
        list_group = QGroupBox("分类列表")
        list_layout = QVBoxLayout(list_group)
        
        self.category_list = QListWidget()
        self.category_list.setMinimumWidth(250)
        self.category_list.itemSelectionChanged.connect(self.on_selection_changed)
        list_layout.addWidget(self.category_list)
        
        add_layout = QHBoxLayout()
        self.new_category_edit = QLineEdit()
        self.new_category_edit.setPlaceholderText("输入新分类名称")
        self.new_category_edit.returnPressed.connect(self.add_category)
        self.add_btn = QPushButton("➕ 添加")
        self.add_btn.clicked.connect(self.add_category)
        add_layout.addWidget(self.new_category_edit)
        add_layout.addWidget(self.add_btn)
        list_layout.addLayout(add_layout)
        
        content_layout.addWidget(list_group)
        
        action_group = QGroupBox("操作")
        action_layout = QVBoxLayout(action_group)
        
        self.rename_btn = QPushButton("✏️ 重命名")
        self.rename_btn.setEnabled(False)
        self.rename_btn.clicked.connect(self.rename_category)
        action_layout.addWidget(self.rename_btn)
        
        self.delete_btn = QPushButton("🗑️ 删除")
        self.delete_btn.setEnabled(False)
        self.delete_btn.clicked.connect(self.delete_category)
        action_layout.addWidget(self.delete_btn)
        
        self.item_count_label = QLabel("")
        self.item_count_label.setStyleSheet("color: #666;")
        action_layout.addWidget(self.item_count_label)
        
        action_layout.addStretch()
        
        tip_label = QLabel("提示：删除分类不会\n删除该分类下的物品，\n物品分类将变为空。")
        tip_label.setStyleSheet("color: #888; font-size: 11px;")
        action_layout.addWidget(tip_label)
        
        content_layout.addWidget(action_group)
        
        layout.addLayout(content_layout)
        
        btn_layout = QHBoxLayout()
        btn_layout.addStretch()
        self.close_btn = QPushButton("关闭")
        self.close_btn.clicked.connect(self.accept)
        btn_layout.addWidget(self.close_btn)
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
            self.item_count_label.setText(f"该分类下有 {count} 个物品")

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
