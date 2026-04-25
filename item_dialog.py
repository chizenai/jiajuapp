from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit,
    QTextEdit, QPushButton, QComboBox, QGroupBox, QMessageBox,
    QFileDialog, QFrame, QScrollArea, QWidget, QSpacerItem, QSizePolicy
)
from PyQt6.QtGui import QPixmap, QFont, QDragEnterEvent, QDropEvent
from PyQt6.QtCore import Qt, QMimeData, QSize
from typing import Optional, Dict, Any
import io
from voice_recognition import VoiceInputButton, is_voice_available, get_voice_status_message
from style_manager import IMAGE_LABEL_STYLE


class ImageLabel(QLabel):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setAcceptDrops(True)
        self._original_image_data: Optional[bytes] = None
        self.init_ui()
    
    def init_ui(self):
        self.setMinimumSize(300, 200)
        self.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.setText("拖拽图片到这里\n或点击上传按钮")
        self.setStyleSheet(IMAGE_LABEL_STYLE)
        self.setFont(QFont("Microsoft YaHei", 12))
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
    
    def set_image_data(self, image_data: bytes):
        self._original_image_data = image_data
        pixmap = QPixmap()
        pixmap.loadFromData(image_data)
        
        scaled_pixmap = pixmap.scaled(
            self.size(),
            Qt.AspectRatioMode.KeepAspectRatio,
            Qt.TransformationMode.SmoothTransformation
        )
        self.setPixmap(scaled_pixmap)
        self.setStyleSheet("""
            QLabel {
                border: 2px solid #4a90e2;
                border-radius: 12px;
                background-color: #ffffff;
            }
        """)
    
    def get_image_data(self) -> Optional[bytes]:
        return self._original_image_data
    
    def clear_image(self):
        self._original_image_data = None
        self.clear()
        self.setText("拖拽图片到这里\n或点击上传按钮")
        self.setStyleSheet(IMAGE_LABEL_STYLE)
    
    def dragEnterEvent(self, event: QDragEnterEvent):
        if event.mimeData().hasUrls():
            urls = event.mimeData().urls()
            if urls and self._is_image_file(urls[0].toLocalFile()):
                event.acceptProposedAction()
                self.setStyleSheet("""
                    QLabel {
                        border: 3px dashed #4a90e2;
                        border-radius: 12px;
                        background-color: #e8f4fc;
                    }
                """)
    
    def dragLeaveEvent(self, event):
        if not self._original_image_data:
            self.setStyleSheet(IMAGE_LABEL_STYLE)
    
    def dropEvent(self, event: QDropEvent):
        if event.mimeData().hasUrls():
            urls = event.mimeData().urls()
            if urls:
                file_path = urls[0].toLocalFile()
                if self._is_image_file(file_path):
                    self._load_image_from_file(file_path)
                    event.acceptProposedAction()
        
        if not self._original_image_data:
            self.setStyleSheet(IMAGE_LABEL_STYLE)
    
    def _is_image_file(self, file_path: str) -> bool:
        image_extensions = ['.png', '.jpg', '.jpeg', '.bmp', '.gif', '.webp']
        return any(file_path.lower().endswith(ext) for ext in image_extensions)
    
    def _load_image_from_file(self, file_path: str):
        try:
            with open(file_path, 'rb') as f:
                image_data = f.read()
            self.set_image_data(image_data)
        except Exception as e:
            QMessageBox.warning(self, "错误", f"读取图片失败: {e}")


class ItemDialog(QDialog):
    def __init__(self, db, item_id: Optional[int] = None, parent=None):
        super().__init__(parent)
        self.db = db
        self.item_id = item_id
        self.current_image_data: Optional[bytes] = None
        
        self.setWindowTitle("添加物品" if item_id is None else "编辑物品")
        self.setMinimumSize(600, 700)
        self.setSizeGripEnabled(True)
        self.init_ui()
        
        if item_id is not None:
            self.load_item_data()

    def init_ui(self):
        main_layout = QVBoxLayout(self)
        main_layout.setSpacing(15)
        main_layout.setContentsMargins(20, 20, 20, 20)
        
        title_label = QLabel("📦 " + ("添加新物品" if self.item_id is None else "编辑物品"))
        title_label.setFont(QFont("Microsoft YaHei", 18, QFont.Weight.Bold))
        title_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title_label.setWordWrap(True)
        main_layout.addWidget(title_label)
        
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
        scroll_layout.setSpacing(15)
        scroll_layout.setContentsMargins(10, 10, 10, 10)
        
        info_frame = self._create_info_section()
        scroll_layout.addWidget(info_frame)
        
        desc_frame = self._create_description_section()
        scroll_layout.addWidget(desc_frame)
        
        image_frame = self._create_image_section()
        scroll_layout.addWidget(image_frame)
        
        scroll_layout.addStretch()
        scroll.setWidget(scroll_content)
        main_layout.addWidget(scroll, 1)
        
        btn_frame = self._create_button_section()
        main_layout.addWidget(btn_frame)

    def _create_info_section(self) -> QFrame:
        frame = QFrame()
        frame.setStyleSheet("""
            QFrame {
                background-color: #ffffff;
                border-radius: 12px;
                border: 1px solid #e1e4e8;
            }
        """)
        
        layout = QVBoxLayout(frame)
        layout.setSpacing(12)
        layout.setContentsMargins(20, 20, 20, 20)
        
        header_label = QLabel("📋 基本信息")
        header_label.setFont(QFont("Microsoft YaHei", 14, QFont.Weight.Bold))
        header_label.setStyleSheet("color: #2c3e50;")
        layout.addWidget(header_label)
        
        name_layout = QHBoxLayout()
        name_label = QLabel("物品名称:")
        name_label.setFont(QFont("Microsoft YaHei", 11))
        name_label.setStyleSheet("color: #34495e; font-weight: bold;")
        name_label.setMinimumWidth(75)
        name_label.setWordWrap(True)
        self.name_edit = QLineEdit()
        self.name_edit.setPlaceholderText("例如: 白色棉服外套")
        name_layout.addWidget(name_label)
        name_layout.addWidget(self.name_edit, 1)
        layout.addLayout(name_layout)
        
        loc_layout = QHBoxLayout()
        loc_label = QLabel("存放位置:")
        loc_label.setFont(QFont("Microsoft YaHei", 11))
        loc_label.setStyleSheet("color: #34495e; font-weight: bold;")
        loc_label.setMinimumWidth(75)
        loc_label.setWordWrap(True)
        self.location_edit = QLineEdit()
        self.location_edit.setPlaceholderText("例如: 卧室衣柜第二层抽屉")
        loc_layout.addWidget(loc_label)
        loc_layout.addWidget(self.location_edit, 1)
        layout.addLayout(loc_layout)
        
        cat_layout = QHBoxLayout()
        cat_label = QLabel("分类:")
        cat_label.setFont(QFont("Microsoft YaHei", 11))
        cat_label.setStyleSheet("color: #34495e; font-weight: bold;")
        cat_label.setMinimumWidth(75)
        cat_label.setWordWrap(True)
        self.category_combo = QComboBox()
        self.category_combo.setPlaceholderText("选择分类")
        self._load_categories()
        cat_layout.addWidget(cat_label)
        cat_layout.addWidget(self.category_combo, 1)
        layout.addLayout(cat_layout)
        
        return frame

    def _create_description_section(self) -> QFrame:
        frame = QFrame()
        frame.setStyleSheet("""
            QFrame {
                background-color: #ffffff;
                border-radius: 12px;
                border: 1px solid #e1e4e8;
            }
        """)
        
        layout = QVBoxLayout(frame)
        layout.setSpacing(12)
        layout.setContentsMargins(20, 20, 20, 20)
        
        header_layout = QHBoxLayout()
        header_label = QLabel("📝 详细描述")
        header_label.setFont(QFont("Microsoft YaHei", 14, QFont.Weight.Bold))
        header_label.setStyleSheet("color: #2c3e50;")
        header_layout.addWidget(header_label)
        
        if is_voice_available():
            self.voice_btn = VoiceInputButton(
                self,
                language="zh-CN",
                on_result=self._on_voice_result
            )
            self.voice_btn.setToolTip("点击进行语音输入描述")
            header_layout.addWidget(self.voice_btn)
        else:
            voice_label = QLabel("🎤 语音输入不可用")
            voice_label.setStyleSheet("color: #95a5a6; font-size: 11px;")
            voice_label.setToolTip(get_voice_status_message())
            voice_label.setWordWrap(True)
            header_layout.addWidget(voice_label)
        
        header_layout.addStretch()
        layout.addLayout(header_layout)
        
        self.description_edit = QTextEdit()
        self.description_edit.setPlaceholderText(
            "输入物品的详细描述，包括数量、购买信息、使用方法等...\n\n"
            "提示：可以使用语音输入功能，点击上方麦克风按钮开始录音。"
        )
        self.description_edit.setMinimumHeight(100)
        self.description_edit.setStyleSheet("""
            QTextEdit {
                background-color: #fafafa;
                border: 2px solid #e1e4e8;
                border-radius: 8px;
                padding: 10px;
                font-size: 13px;
                line-height: 1.6;
            }
            QTextEdit:focus {
                border-color: #4a90e2;
                background-color: #ffffff;
            }
        """)
        layout.addWidget(self.description_edit)
        
        return frame

    def _create_image_section(self) -> QFrame:
        frame = QFrame()
        frame.setStyleSheet("""
            QFrame {
                background-color: #ffffff;
                border-radius: 12px;
                border: 1px solid #e1e4e8;
            }
        """)
        
        layout = QVBoxLayout(frame)
        layout.setSpacing(12)
        layout.setContentsMargins(20, 20, 20, 20)
        
        header_label = QLabel("🖼️ 物品图片")
        header_label.setFont(QFont("Microsoft YaHei", 14, QFont.Weight.Bold))
        header_label.setStyleSheet("color: #2c3e50;")
        layout.addWidget(header_label)
        
        image_container = QVBoxLayout()
        image_container.setSpacing(10)
        image_container.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        self.image_label = ImageLabel()
        self.image_label.setToolTip("支持拖拽图片到此处")
        image_container.addWidget(self.image_label)
        
        layout.addLayout(image_container)
        
        btn_layout = QHBoxLayout()
        btn_layout.setSpacing(10)
        
        self.upload_btn = QPushButton("📂 选择图片")
        self.upload_btn.setMinimumWidth(100)
        self.upload_btn.setStyleSheet("""
            QPushButton {
                background-color: #3498db;
            }
            QPushButton:hover {
                background-color: #2980b9;
            }
        """)
        self.upload_btn.clicked.connect(self.upload_image)
        btn_layout.addWidget(self.upload_btn)
        
        self.clear_btn = QPushButton("🗑️ 清除图片")
        self.clear_btn.setMinimumWidth(100)
        self.clear_btn.setEnabled(False)
        self.clear_btn.setStyleSheet("""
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
        self.clear_btn.clicked.connect(self.clear_image)
        btn_layout.addWidget(self.clear_btn)
        
        btn_layout.addStretch()
        layout.addLayout(btn_layout)
        
        tip_label = QLabel("💡 提示：支持拖拽图片到上方区域，或点击选择图片按钮上传")
        tip_label.setStyleSheet("color: #95a5a6; font-size: 11px;")
        tip_label.setWordWrap(True)
        layout.addWidget(tip_label)
        
        return frame

    def _create_button_section(self) -> QFrame:
        frame = QFrame()
        frame.setStyleSheet("""
            QFrame {
                background-color: transparent;
                border: none;
            }
        """)
        
        layout = QHBoxLayout(frame)
        layout.setSpacing(15)
        layout.setContentsMargins(0, 10, 0, 0)
        
        layout.addStretch()
        
        self.save_btn = QPushButton("💾 保存")
        self.save_btn.setMinimumWidth(100)
        self.save_btn.setStyleSheet("""
            QPushButton {
                background-color: #27ae60;
                font-size: 14px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #219a52;
            }
        """)
        self.save_btn.clicked.connect(self.save_item)
        layout.addWidget(self.save_btn)
        
        self.cancel_btn = QPushButton("✕ 取消")
        self.cancel_btn.setMinimumWidth(100)
        self.cancel_btn.setStyleSheet("""
            QPushButton {
                background-color: #95a5a6;
                font-size: 14px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #7f8c8d;
            }
        """)
        self.cancel_btn.clicked.connect(self.reject)
        layout.addWidget(self.cancel_btn)
        
        layout.addStretch()
        
        return frame

    def _on_voice_result(self, text: str):
        current_text = self.description_edit.toPlainText()
        if current_text:
            new_text = current_text + "\n" + text
        else:
            new_text = text
        self.description_edit.setPlainText(new_text)
        
        cursor = self.description_edit.textCursor()
        cursor.movePosition(cursor.MoveOperation.End)
        self.description_edit.setTextCursor(cursor)

    def _load_categories(self):
        categories = self.db.get_category_names()
        self.category_combo.addItems([""] + categories)

    def load_item_data(self):
        item = self.db.get_item(self.item_id)
        if item:
            self.name_edit.setText(item.get("name", ""))
            self.location_edit.setText(item.get("location", ""))
            
            category = item.get("category", "")
            if category:
                index = self.category_combo.findText(category)
                if index >= 0:
                    self.category_combo.setCurrentIndex(index)
            
            self.description_edit.setPlainText(item.get("description", ""))
            
            image_data = item.get("image")
            if image_data:
                self.current_image_data = image_data
                self.image_label.set_image_data(image_data)
                self.clear_btn.setEnabled(True)

    def upload_image(self):
        file_path, _ = QFileDialog.getOpenFileName(
            self, "选择图片", "",
            "图片文件 (*.png *.jpg *.jpeg *.bmp *.gif *.webp)"
        )
        
        if file_path:
            try:
                with open(file_path, 'rb') as f:
                    self.current_image_data = f.read()
                self.image_label.set_image_data(self.current_image_data)
                self.clear_btn.setEnabled(True)
            except Exception as e:
                QMessageBox.warning(self, "错误", f"读取图片失败: {e}")

    def clear_image(self):
        self.current_image_data = None
        self.image_label.clear_image()
        self.clear_btn.setEnabled(False)

    def save_item(self):
        name = self.name_edit.text().strip()
        location = self.location_edit.text().strip()
        category = self.category_combo.currentText().strip()
        description = self.description_edit.toPlainText().strip()
        
        image_data = self.image_label.get_image_data()
        if image_data:
            self.current_image_data = image_data
        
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
        image_data = self.image_label.get_image_data()
        if image_data:
            self.current_image_data = image_data
        
        return {
            "name": self.name_edit.text().strip(),
            "location": self.location_edit.text().strip(),
            "category": self.category_combo.currentText().strip(),
            "description": self.description_edit.toPlainText().strip(),
            "image": self.current_image_data
        }
