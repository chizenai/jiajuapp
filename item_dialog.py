from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit,
    QTextEdit, QPushButton, QComboBox, QGroupBox, QMessageBox,
    QFileDialog
)
from PyQt6.QtGui import QPixmap
from PyQt6.QtCore import Qt
from typing import Optional, Dict, Any
import io


class ItemDialog(QDialog):
    def __init__(self, db, item_id: Optional[int] = None, parent=None):
        super().__init__(parent)
        self.db = db
        self.item_id = item_id
        self.current_image_data: Optional[bytes] = None
        
        self.setWindowTitle("添加物品" if item_id is None else "编辑物品")
        self.setMinimumSize(500, 600)
        self.init_ui()
        
        if item_id is not None:
            self.load_item_data()

    def init_ui(self):
        layout = QVBoxLayout(self)
        
        info_group = QGroupBox("基本信息")
        info_layout = QVBoxLayout(info_group)
        
        name_layout = QHBoxLayout()
        name_label = QLabel("物品名称:")
        name_label.setFixedWidth(70)
        self.name_edit = QLineEdit()
        self.name_edit.setPlaceholderText("请输入物品名称")
        name_layout.addWidget(name_label)
        name_layout.addWidget(self.name_edit)
        info_layout.addLayout(name_layout)
        
        loc_layout = QHBoxLayout()
        loc_label = QLabel("存放位置:")
        loc_label.setFixedWidth(70)
        self.location_edit = QLineEdit()
        self.location_edit.setPlaceholderText("例如: 卧室衣柜第二层")
        loc_layout.addWidget(loc_label)
        loc_layout.addWidget(self.location_edit)
        info_layout.addLayout(loc_layout)
        
        cat_layout = QHBoxLayout()
        cat_label = QLabel("分类:")
        cat_label.setFixedWidth(70)
        self.category_combo = QComboBox()
        self.category_combo.setEditable(True)
        self.category_combo.setPlaceholderText("选择或输入分类")
        self._load_categories()
        cat_layout.addWidget(cat_label)
        cat_layout.addWidget(self.category_combo)
        info_layout.addLayout(cat_layout)
        
        layout.addWidget(info_group)
        
        desc_group = QGroupBox("详细描述")
        desc_layout = QVBoxLayout(desc_group)
        self.description_edit = QTextEdit()
        self.description_edit.setPlaceholderText("输入物品的详细描述、数量、购买信息等...")
        self.description_edit.setMaximumHeight(150)
        desc_layout.addWidget(self.description_edit)
        layout.addWidget(desc_group)
        
        image_group = QGroupBox("物品图片")
        image_layout = QVBoxLayout(image_group)
        
        self.image_label = QLabel("未上传图片")
        self.image_label.setFixedSize(300, 200)
        self.image_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.image_label.setStyleSheet("""
            QLabel {
                border: 2px dashed #aaa;
                border-radius: 5px;
                background-color: #f8f8f8;
            }
        """)
        
        btn_layout = QHBoxLayout()
        self.upload_btn = QPushButton("上传图片")
        self.clear_btn = QPushButton("清除图片")
        self.clear_btn.setEnabled(False)
        btn_layout.addWidget(self.upload_btn)
        btn_layout.addWidget(self.clear_btn)
        
        image_layout.addWidget(self.image_label)
        image_layout.addLayout(btn_layout)
        layout.addWidget(image_group)
        
        self.upload_btn.clicked.connect(self.upload_image)
        self.clear_btn.clicked.connect(self.clear_image)
        
        btn_box = QHBoxLayout()
        self.save_btn = QPushButton("保存")
        self.cancel_btn = QPushButton("取消")
        btn_box.addStretch()
        btn_box.addWidget(self.save_btn)
        btn_box.addWidget(self.cancel_btn)
        layout.addLayout(btn_box)
        
        self.save_btn.clicked.connect(self.save_item)
        self.cancel_btn.clicked.connect(self.reject)

    def _load_categories(self):
        categories = self.db.get_categories()
        self.category_combo.addItems([""] + categories)

    def load_item_data(self):
        item = self.db.get_item(self.item_id)
        if item:
            self.name_edit.setText(item.get("name", ""))
            self.location_edit.setText(item.get("location", ""))
            
            category = item.get("category", "")
            index = self.category_combo.findText(category)
            if index >= 0:
                self.category_combo.setCurrentIndex(index)
            else:
                self.category_combo.setEditText(category)
            
            self.description_edit.setPlainText(item.get("description", ""))
            
            image_data = item.get("image")
            if image_data:
                self.current_image_data = image_data
                self._display_image(image_data)
                self.clear_btn.setEnabled(True)

    def upload_image(self):
        file_path, _ = QFileDialog.getOpenFileName(
            self, "选择图片", "",
            "图片文件 (*.png *.jpg *.jpeg *.bmp *.gif)"
        )
        
        if file_path:
            try:
                with open(file_path, 'rb') as f:
                    self.current_image_data = f.read()
                self._display_image(self.current_image_data)
                self.clear_btn.setEnabled(True)
            except Exception as e:
                QMessageBox.warning(self, "错误", f"读取图片失败: {e}")

    def _display_image(self, image_data: bytes):
        pixmap = QPixmap()
        pixmap.loadFromData(image_data)
        
        scaled_pixmap = pixmap.scaled(
            self.image_label.size(),
            Qt.AspectRatioMode.KeepAspectRatio,
            Qt.TransformationMode.SmoothTransformation
        )
        self.image_label.setPixmap(scaled_pixmap)

    def clear_image(self):
        self.current_image_data = None
        self.image_label.setText("未上传图片")
        self.image_label.clear()
        self.clear_btn.setEnabled(False)

    def save_item(self):
        name = self.name_edit.text().strip()
        location = self.location_edit.text().strip()
        category = self.category_combo.currentText().strip()
        description = self.description_edit.toPlainText().strip()
        
        if not name:
            QMessageBox.warning(self, "提示", "请输入物品名称")
            self.name_edit.setFocus()
            return
        
        if not location:
            QMessageBox.warning(self, "提示", "请输入存放位置")
            self.location_edit.setFocus()
            return
        
        try:
            if self.item_id is None:
                self.db.add_item(
                    name=name,
                    location=location,
                    category=category,
                    description=description,
                    image=self.current_image_data
                )
            else:
                self.db.update_item(
                    item_id=self.item_id,
                    name=name,
                    location=location,
                    category=category,
                    description=description,
                    image=self.current_image_data
                )
            
            QMessageBox.information(self, "成功", "保存成功！")
            self.accept()
            
        except Exception as e:
            QMessageBox.critical(self, "错误", f"保存失败: {e}")

    def get_result(self) -> Dict[str, Any]:
        return {
            "name": self.name_edit.text().strip(),
            "location": self.location_edit.text().strip(),
            "category": self.category_combo.currentText().strip(),
            "description": self.description_edit.toPlainText().strip(),
            "image": self.current_image_data
        }
