from PyQt6.QtCore import QThread, pyqtSignal, Qt
from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QMessageBox, QProgressBar, QApplication
)
from PyQt6.QtGui import QFont, QColor, QPalette
from typing import Optional, Callable
import threading

try:
    import speech_recognition as sr
    SPEECH_RECOGNITION_AVAILABLE = True
except ImportError:
    SPEECH_RECOGNITION_AVAILABLE = False
    sr = None

try:
    import pyaudio
    PYAUDIO_AVAILABLE = True
except ImportError:
    PYAUDIO_AVAILABLE = False
    pyaudio = None


class VoiceRecognitionThread(QThread):
    result_signal = pyqtSignal(str)
    error_signal = pyqtSignal(str)
    listening_signal = pyqtSignal(bool)
    
    def __init__(self, language: str = "zh-CN"):
        super().__init__()
        self.language = language
        self._is_listening = False
        self._stop_flag = False
    
    def run(self):
        if not SPEECH_RECOGNITION_AVAILABLE:
            self.error_signal.emit("语音识别库未安装，请安装 speech_recognition")
            return
        
        if not PYAUDIO_AVAILABLE:
            self.error_signal.emit("音频设备未安装，请安装 pyaudio")
            return
        
        recognizer = sr.Recognizer()
        self._is_listening = True
        self._stop_flag = False
        
        try:
            with sr.Microphone() as source:
                self.listening_signal.emit(True)
                
                recognizer.adjust_for_ambient_noise(source, duration=0.5)
                
                try:
                    audio = recognizer.listen(source, timeout=10, phrase_time_limit=15)
                    
                    if self._stop_flag:
                        self.listening_signal.emit(False)
                        self._is_listening = False
                        return
                    
                    text = recognizer.recognize_google(audio, language=self.language)
                    
                    if text:
                        self.result_signal.emit(text)
                    else:
                        self.error_signal.emit("未能识别到语音内容")
                        
                except sr.WaitTimeoutError:
                    self.error_signal.emit("等待超时，请重试")
                except sr.UnknownValueError:
                    self.error_signal.emit("无法识别语音，请说清楚一些")
                except sr.RequestError as e:
                    self.error_signal.emit(f"语音识别服务错误: {e}")
                    
        except Exception as e:
            self.error_signal.emit(f"初始化麦克风失败: {str(e)}")
        finally:
            self.listening_signal.emit(False)
            self._is_listening = False
    
    def stop_listening(self):
        self._stop_flag = True
        self._is_listening = False


class VoiceInputDialog(QDialog):
    def __init__(self, parent=None, language: str = "zh-CN"):
        super().__init__(parent)
        self.language = language
        self.recognized_text: str = ""
        self.voice_thread: Optional[VoiceRecognitionThread] = None
        
        self.setWindowTitle("语音输入")
        self.setMinimumSize(400, 250)
        self.setModal(True)
        
        self.init_ui()
    
    def init_ui(self):
        layout = QVBoxLayout(self)
        layout.setSpacing(20)
        layout.setContentsMargins(30, 30, 30, 30)
        
        title_label = QLabel("🎤 语音输入")
        title_label.setFont(QFont("Microsoft YaHei", 18, QFont.Weight.Bold))
        title_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(title_label)
        
        self.status_label = QLabel("点击下方按钮开始录音")
        self.status_label.setFont(QFont("Microsoft YaHei", 12))
        self.status_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.status_label.setStyleSheet("color: #666;")
        layout.addWidget(self.status_label)
        
        self.progress_bar = QProgressBar()
        self.progress_bar.setRange(0, 0)
        self.progress_bar.setVisible(False)
        self.progress_bar.setStyleSheet("""
            QProgressBar {
                border: none;
                border-radius: 5px;
                background-color: #e1e4e8;
                text-align: center;
            }
            QProgressBar::chunk {
                background-color: #4a90e2;
                border-radius: 5px;
            }
        """)
        layout.addWidget(self.progress_bar)
        
        self.result_label = QLabel("")
        self.result_label.setFont(QFont("Microsoft YaHei", 11))
        self.result_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.result_label.setWordWrap(True)
        self.result_label.setStyleSheet("""
            QLabel {
                background-color: #f8f9fa;
                border: 1px solid #e1e4e8;
                border-radius: 8px;
                padding: 15px;
                min-height: 60px;
            }
        """)
        layout.addWidget(self.result_label)
        
        btn_layout = QHBoxLayout()
        btn_layout.setSpacing(15)
        
        self.record_btn = QPushButton("🎤 开始录音")
        self.record_btn.setMinimumHeight(45)
        self.record_btn.setStyleSheet("""
            QPushButton {
                background-color: #27ae60;
                font-size: 14px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #219a52;
            }
        """)
        self.record_btn.clicked.connect(self.toggle_recording)
        btn_layout.addWidget(self.record_btn)
        
        self.confirm_btn = QPushButton("✓ 确认使用")
        self.confirm_btn.setMinimumHeight(45)
        self.confirm_btn.setEnabled(False)
        self.confirm_btn.clicked.connect(self.accept)
        btn_layout.addWidget(self.confirm_btn)
        
        self.cancel_btn = QPushButton("取消")
        self.cancel_btn.setMinimumHeight(45)
        self.cancel_btn.setStyleSheet("""
            QPushButton {
                background-color: #95a5a6;
            }
            QPushButton:hover {
                background-color: #7f8c8d;
            }
        """)
        self.cancel_btn.clicked.connect(self.reject)
        btn_layout.addWidget(self.cancel_btn)
        
        layout.addLayout(btn_layout)
    
    def toggle_recording(self):
        if self.voice_thread and self.voice_thread.isRunning():
            self.stop_recording()
        else:
            self.start_recording()
    
    def start_recording(self):
        self.status_label.setText("正在听...请说话")
        self.status_label.setStyleSheet("color: #27ae60; font-weight: bold;")
        self.progress_bar.setVisible(True)
        self.record_btn.setText("⏹ 停止录音")
        self.record_btn.setStyleSheet("""
            QPushButton {
                background-color: #e74c3c;
                font-size: 14px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #c0392b;
            }
        """)
        
        self.voice_thread = VoiceRecognitionThread(self.language)
        self.voice_thread.result_signal.connect(self.on_recognition_result)
        self.voice_thread.error_signal.connect(self.on_recognition_error)
        self.voice_thread.listening_signal.connect(self.on_listening_status)
        self.voice_thread.start()
    
    def stop_recording(self):
        if self.voice_thread and self.voice_thread.isRunning():
            self.voice_thread.stop_listening()
            self.voice_thread.quit()
            self.voice_thread.wait()
        
        self._reset_ui()
    
    def _reset_ui(self):
        self.status_label.setText("点击下方按钮开始录音")
        self.status_label.setStyleSheet("color: #666;")
        self.progress_bar.setVisible(False)
        self.record_btn.setText("🎤 开始录音")
        self.record_btn.setStyleSheet("""
            QPushButton {
                background-color: #27ae60;
                font-size: 14px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #219a52;
            }
        """)
    
    def on_recognition_result(self, text: str):
        self.recognized_text = text
        self.result_label.setText(f"识别结果:\n{text}")
        self.confirm_btn.setEnabled(True)
        self.status_label.setText("识别成功！")
        self.status_label.setStyleSheet("color: #27ae60; font-weight: bold;")
        self._reset_ui()
    
    def on_recognition_error(self, error: str):
        self.status_label.setText(error)
        self.status_label.setStyleSheet("color: #e74c3c;")
        self._reset_ui()
    
    def on_listening_status(self, is_listening: bool):
        if not is_listening:
            self._reset_ui()
    
    def get_text(self) -> str:
        return self.recognized_text
    
    def closeEvent(self, event):
        self.stop_recording()
        event.accept()


class VoiceInputButton(QPushButton):
    def __init__(self, parent=None, language: str = "zh-CN", 
                 on_result: Optional[Callable[[str], None]] = None):
        super().__init__(parent)
        self.language = language
        self.on_result_callback = on_result
        
        self.setText("🎤 语音输入")
        self.setMinimumHeight(35)
        self.setMinimumWidth(100)
        self.setStyleSheet("""
            QPushButton {
                background-color: #9b59b6;
                font-size: 12px;
                padding: 8px 12px;
            }
            QPushButton:hover {
                background-color: #8e44ad;
            }
        """)
        
        self.clicked.connect(self.show_voice_dialog)
    
    def show_voice_dialog(self):
        dialog = VoiceInputDialog(self, self.language)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            text = dialog.get_text()
            if text and self.on_result_callback:
                self.on_result_callback(text)


def is_voice_available() -> bool:
    return SPEECH_RECOGNITION_AVAILABLE and PYAUDIO_AVAILABLE


def get_voice_status_message() -> str:
    messages = []
    if not SPEECH_RECOGNITION_AVAILABLE:
        messages.append("缺少 speech_recognition 库")
    if not PYAUDIO_AVAILABLE:
        messages.append("缺少 pyaudio 库")
    
    if messages:
        return "语音输入不可用: " + ", ".join(messages)
    return "语音输入可用"
